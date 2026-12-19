# SMOKE-XVFB-RAF-STALL-2026-12-19 — desktop-smoke scenario-leg stall: diagnosis

Kanban card: `lts/t_0bde30f9` ("NOTES: desktop-smoke scenario-leg stall").
Observed during the RELEASE-EVIDENCE-001 machine-leg pass (commit `c3206fab`,
evidence `state/evidence/RELEASE-EVIDENCE-001/ARTIFACT-PASS-2026-12-19.md`).
Diagnosis run 2026-12-19 12:34–12:57 MST on GamingPC (CachyOS, Linux
7.3.7-2-cachyos, NVIDIA 620.85.02 open module). Repo HEAD at diagnosis:
`79fff364` (docs-only over `c3206fab`).

## Verdict

**The stall is rAF (requestAnimationFrame) starvation under Xvfb on the local
machine stack — not a scenario/content problem, not a WebKit-library-version
problem, not a code regression.**

1. **Mechanism (minimal probe, this directory: `rafprobe.c`):** WebKitGTK on
   the current local stack reports `document.visibilityState === "hidden"`
   under WM-less Xvfb and throttles the page: rAF fires **0 times per second**
   while `setTimeout` keeps running (clamped to ~1 Hz after an initial burst).
   A plain GTK3 + WebKitWebView program with zero LTS code reproduces it on
   both local WebKit builds and with or without `WEBKIT_DISABLE_DMABUF_RENDERER=1`
   (the value the LTS app forces; see `rafprobe-output.log`).
2. **App signature matches exactly:** every `paintedOrStall` probe in the
   walkthrough (4 rAF frames raced against a 3000 ms `setTimeout`) loses the
   race — 24/24 `paint-stall` acks, `route-ms ≈ 3001–3002` on every route —
   while IPC acks keep flowing (timers alive).
3. **The scenario leg is the amplifier, not the cause:** `walkthrough.tsx`
   lines 345/352 use a bare `await painted(4)` with NO stall guard (the
   `paintedOrStall` helper exists precisely to name frozen rAF). A frozen rAF
   therefore hangs the scenario leg forever; the harness `timeout` kills the
   app; the marker simply stops after `build_identity:0` with no
   `scenario-started/locked`, no `walkthrough-error`, no `routes-complete`.
   The recorded "scenario leg never opens" reading is this hang.
4. **A/B across WebKit builds — both RED:** the sysroot WebKitGTK 2.52.6
   (CachyOS package, extracted 2026-10-02, `~/.wk41` helper patch) and the
   system WebKitGTK 2.54.4 (`/usr/lib`, loaded confirmed via `/proc/PID/maps`)
   produce the identical stall on the identical machine/stack. The NOTES
   card's hypothesis 1 ("sysroot vs CI system webkit") is refined: CI also
   runs **2.52.6** (`2.52.6-0ubuntu0.24.04.2`, noble) — the differentiator is
   the surrounding stack, not the WebKit library or its version.
5. **`shadow-buttons:0:0` is by design, not content drift:** PRACTICE-GATE-001
   (commit `867654e1`, merged 2026-11-22 — AFTER October's audit) gates word
   shadowing on encountered ("met") vocabulary; a day-one profile legitimately
   has an empty pool. Pinned by unit test
   `shadowing_targets_come_from_pack_and_record_no_evidence` (lib.rs ~17976):
   "a zero-encounter profile gets no word shadowing". October's `4:1`
   (`state/evidence/O-06-2026-10-10/owner-report.md`) predates the gate.
   `scenario_list:25` proves scenario content exists on the fresh profile, and
   the hang occurs before any row lookup — hypothesis 2 is dead as a stall
   cause.
6. **Owner-gate scope:** the owner's daily app runs under Plasma (not Xvfb)
   and resolves the SYSTEM WebKit 2.54.4 from `/usr/lib` — verified with a
   clean-environment `ldd` of `target/release/lts-desktop`; the desktop entry
   carries no env wrapper. His real-profile confirmation pass (worksheet
   items 3–4) remains the definitive check and is **NOT cleared by this
   diagnosis**. If scenarios play on his store, the stall is fully scoped to
   local Xvfb smoke on the drifted stack.

## Reproduction ledger (4 deterministic local runs)

| Run | Time (MST) | WebKit runtime | Timeout | Result |
|---|---|---|---|---|
| recorded run 2 | 12:03–12:18 | sysroot 2.52.6 | 900 s | identical stall; killed |
| recorded run 3 | 12:24–12:31 | sysroot 2.52.6 | 420 s | identical stall; killed |
| controlled baseline (this diagnosis) | 12:37–12:44 | sysroot 2.52.6 | 420 s | identical stall; `SMOKE_EXIT=1`, app exit 124 |
| A/B (this diagnosis) | 12:44–12:51 | system 2.54.4 | 420 s | identical stall; app exit 124 |

Common signature (marker transcripts: `marker-2026-12-19-baseline.txt`,
`marker-2026-12-19-ab.txt`): `home` → onboarding/install acks → 24
`paint-stall` acks (every route) → `route-ms ≈ 3001–3002` everywhere →
`shadow-buttons:0:0` → warm IPC batch → marker stops at `build_identity:0` →
harness verdict `FAIL: rendering stalled`. Full host-local logs:
`~/.hermes/cache/scratch/smoke-repro-baseline-2026-12-19.log`,
`ab-system-webkit-2026-12-19.log`, `smoke-2026-12-19-run{2,3}.log`.

Repro commands (baseline = repo script with preview timer stopped):

```
systemctl --user stop lts-preview-update.timer   # restore afterwards
LTS_SMOKE_TIMEOUT=420 ./scripts/smoke-desktop.sh
```

A/B = same binary, launched without `scripts/tauri-env.sh` exports (system
loader path), same `LTS_DATA_DIR`/`LTS_SMOKE_FILE`/`xvfb-run` shape:

```
LTS_DATA_DIR=$DATA LTS_SMOKE_FILE=$MARKER \
  WEBKIT_EXEC_PATH=/usr/lib/webkit2gtk-4.1 \
  GST_PLUGIN_PATH=/usr/lib/gstreamer-1.0 \
  timeout 420 xvfb-run -a -s "-screen 0 1280x800x24" ./target/debug/lts-desktop
```

## Why CI is green — environment matrix

- **Local smoke (red):** sysroot WebKitGTK 2.52.6 (Oct-2 CachyOS build,
  patched helper dir `~/.wk41`) on the drifted Arch/CachyOS stack, WM-less
  Xvfb (xorg-server-xvfb 21.1.25-2).
- **Local A/B (red):** system WebKitGTK 2.54.4 on the same drifted stack.
- **CI (green, run 50526493374 @ `c3206fab`):** Ubuntu noble
  `libwebkit2gtk-4.1-dev 2.52.6-0ubuntu0.24.04.2` on noble's frozen stack,
  same WM-less Xvfb shape.
- **Owner daily (unaffected so far):** Plasma session + system WebKit 2.54.4.

Stack drift since the October green local run (pacman.log; the green run of
2026-10-10 predates all of it): gtk3 3.24.52 (10-12), xorg-server-xvfb
21.1.25 → 21.1.25-2 (10-16, 11-15), mesa 26.2.4 → 26.3.1-5 (10-26 → 12-13),
gstreamer 1.28.7 → 1.28.9 (10-12 → 11-22), harfbuzz 15.x (11-08/11-22),
fontconfig (11-22), **glib2 2.90.1 (11-29)**, pango 1.58.2 (12-06), system
webkit2gtk-4.1 2.54.1 → 2.54.4 (10-26 → 12-04+).

**Unresolved:** which stack component flipped WebKitGTK's WM-less-Xvfb
visibility verdict to "hidden" between October and December. No-WM-alone is
NOT the differentiator (CI is green without a WM). Bisect candidates, in
cheap-first order: xorg-server-xvfb (21.1.24 → 21.1.25-2), glib2 2.90, gtk3
3.24.52 visibility handling, mesa 26.x, glvnd/NVIDIA enumeration (nvidia
device FDs are opened under Xvfb on this box). The probe in this directory is
the clean reproduction vehicle for the bisect.

## Process-level observations (controlled baseline)

- During the stall: UI process healthy (main thread ~8% during the walk),
  WebProcess idle (~0.3–1.9%), **WebKitGPUProcess absent in BOTH runs** (not
  a differentiator). No WebKit warnings/errors in any run log.
- A 100%-CPU `tokio-rt-worker` during onboarding is LEGITIMATE install work
  (~100 s: archive build + sha + extraction + `warm_pack`; DATA dir grows to
  489 MB). Block-IO counters read zero because /tmp is tmpfs and the source
  reads hit page cache — do not misread this as a hang.
- The install phase completes in all runs (all three K-62 stage acks heard);
  the walkthrough then reaches the route walk and stalls exactly as recorded.

## Recommendations (planner/owner triage — this diagnosis opens no card)

1. **Owner gate first** (worksheet items 3–4, unchanged): real-profile
   scenario play + Shadowing controls on his store. Green → stall fully
   scoped to Xvfb/local stack. Red → escalate to a defect card with the
   Plasma-session visibility repro (this diagnosis's probe data applies).
2. **Harness robustness (owner-gate-independent):** stall-guard the scenario
   leg's bare `painted(4)` waits (`paintedOrStall` shape) and/or add an
   explicit rAF-health probe at hub-paint that names "rAF-starved" distinctly
   from "slow paint". A frozen rAF should name itself, per the harness's own
   design comment — today it hangs silently into a timeout. CI green must be
   preserved (no assertion weakened).
3. **Environment bisect (optional/deferred):** use `rafprobe.c` to identify
   the flipped component; or formally document "CI noble = authoritative
   smoke gate; local Xvfb smoke on GamingPC is untrusted until resolved".
4. **Sysroot legacy note:** the `~/.local/opt/tauri-sysroot` workaround
   (built 2026-10-02 for "no sudo available") predates the system webkit
   (present since 2026-10-26, now 2.54.4), and the owner's daily runtime
   already loads the system library. Whether to retire/refresh the sysroot
   for local builds is an ops decision affecting ALL local builds — recorded
   here, NOT executed by this diagnosis.

## Files in this directory

- `FINDINGS.md` — this document.
- `rafprobe.c` — minimal GTK3+WebKitGTK rAF/visibility probe. Build:
  `gcc -Wall rafprobe.c $(pkg-config --cflags --libs gtk+-3.0 webkit2gtk-4.1) -o rafprobe`
  (WebKit 2.54 API note: `webkit_web_view_evaluate_javascript` takes 8 args —
  `world_name`/`source_uri` added — and `_finish` returns `JSCValue*`).
- `rafprobe-output.log` — probe output, both DMABUF modes.
- `marker-2026-12-19-baseline.txt`, `marker-2026-12-19-ab.txt` — smoke-marker
  transcripts (the two controlled runs).

Coordination record: `lts-preview-update.timer` stopped 12:34 MST for the
repro window, restored after (single-instance collision avoidance per the
NOTES card). `lts-serve.service` (owner phone surface) untouched throughout.