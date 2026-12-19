# RELEASE-EVIDENCE-001 — scripted release-artifact evidence pass (2026-12-19)

Agent-run scripted pass for the 1.0 release-candidate review the owner
authorized on 2026-12-19 ("run the thorough review now and leave me a short
confirmation pass"). The **owner's hands-on acceptance pass against this
artifact remains open** (`docs/21_HUMAN_REVIEW_RUNBOOKS.md` §B, worksheet
`OWNER-CONFIRMATION-PASS-2026-12-19.md`); this file is not that acceptance.

## Provenance

- Commit: `c3206fab2c0a9f31863718252e5ccc849ceb83f3` (main, pushed; includes
  the 2026-12-19 morning refactor series through `6ed9deca` APP-SPLIT-003O).
- Host: GamingPC — CachyOS, Linux 7.3.7-2-cachyos, x86_64.
- Toolchain: `pnpm tauri build --bundles deb` from `apps/desktop` with
  `source ../../scripts/tauri-env.sh` (the tauri CLI lives in the workspace
  deps, not at the repo root — a root-level invocation fails
  `Command "tauri" not found`; recorded for reproducibility).
- Build log: `~/.hermes/cache/scratch/release-build-2026-12-19.log`
  (`BUILD_EXIT=0`). Version stamp `0.5.0-alpha.1` (tauri.conf.json).

## Artifacts

- `target/release/bundle/deb/open-language-learning-platform_0.5.0-alpha.1_amd64.deb`
  - pre-finalize sha256 `2e747ba7ea9c68077aee063b54da43890c440f67ad1b5a470ed0fc4e894115ea` (13,235,086 B)
  - `./scripts/finalize-deb.sh <deb>` → ok, rewrote
    `Depends: … libgtk-3-0` → `libgtk-3-0t64 | libgtk-3-0`
  - post-finalize **13,235,136 B** sha256
    **`031df1c8d3ab2e452e2417f399793fb7c7133b154689992f4c72c40db6506fa4`**
  - control: `Package: open-language-learning-platform`,
    `Version: 0.5.0-alpha.1`, `Architecture: amd64`,
    `Maintainer: openlanguage`,
    `Depends: gstreamer1.0-plugins-good, libwebkit2gtk-4.1-0, libgtk-3-0t64 | libgtk-3-0`;
    payload carries `usr/bin/lts-desktop`, icon set, and the `.desktop` entry.
- Release binary `target/release/lts-desktop` sha256
  `a243a8eebbe7f945ae8a2c50e8592a099f417180dd6d8cc2b34732c838df3e28`.
- Deb payload `usr/bin/lts-desktop` sha256
  `190e0e7358097b7983c5f8d8bef6ffc1870f3de2b7ca0e9a798a8b9dceac2069`
  (40,214,504 B — identical size to the release binary).
- The two binaries differ in exactly **3 bytes**: tauri stamps each copy with
  its own bundle-type marker (`__TAURI_BUNDLE_TYPE_VAR_DEB` in the deb payload
  vs `__TAURI_BUNDLE_TYPE_VAR_UNK` in the standalone target binary). Expected
  toolchain behavior, not a code divergence.

## Deb-payload boot leg

Extracted `usr/bin/lts-desktop` from the finalized deb and launched it under
`xvfb-run` with a disposable `LTS_DATA_DIR`: **home-route ack in ~4 s**
(`DEB-BINARY BOOT OK`). Runtime libs resolved via `scripts/tauri-env.sh`
(sysroot); an installed deb pulls `libwebkit2gtk-4.1-0` per Depends on a user
system. The full 13-route walk of the deb binary itself remains part of the
owner's hands-on pass.

## Scripted smoke leg — partial local pass, CI green, stall under tracking

`LTS_SMOKE_TIMEOUT=… scripts/smoke-desktop.sh` (debug build, disposable
profile, Xvfb):

- **Run 1 (12:01 MST) — FAIL, operator error, not app:** the periodic
  `lts-preview-update.timer` (refreshes the owner's desktop preview) fired
  12:01:51 and its `launch-preview.sh` restarted the preview app 12:01:57;
  the single-instance plugin terminated the harness app mid-walk (exit 143,
  only `smoke-ok home` acked). Fix: preview timer+service stopped for the
  duration of the machine legs and restored afterwards.
- **Run 2 (12:03–12:18, timeout 900):** build 4.94 s; acked `home`, all five
  hub tabs, all eight practice-tab modes, `shadow-buttons:0:0`, the full
  call-ms IPC batch (`home_state:234ms`, `practice_plan:227ms`,
  `unit_path:284ms`, `scenario_list:24`, `installed_packs:2`,
  `catalog_packs:61`, `writing_task:30`, `aligner_status:0`,
  `build_identity:0`), `fresh-plan:5`, `first-run:3`, `mic-picker:present` —
  then **rendering stalled at the scenario leg** (scenario session never
  opened; harness verdict `FAIL: rendering stalled`, timeout kill 12:18:04).
- **Run 3 (12:24–12:31, timeout 420): identical stall signature** — same ack
  progression, same verdict. The local stall is **deterministic**.
- **CI contrast:** GitHub run `50526493374` on this same commit `c3206fab` →
  **desktop-smoke: success** (full walkthrough green, including the scenario
  leg). The earlier green run `50509288511` predates the morning refactor
  commits and is not the contrast point.
- Assessment: local-only, fresh-throwaway-profile stall at the scenario leg.
  Environment difference vs CI: local WebKit is the `~/.wk41` user sysroot,
  CI uses system `webkit2gtk-4.1`. `shadow-buttons:0:0` (October's audit saw
  `4:1`) indicates the fresh-profile Shadowing/scenario content state differs
  from the October pack era. Tracking card filed (NOTES); the owner's
  real-profile sweep is the definitive scenario/shadowing check. Logs:
  `~/.hermes/cache/scratch/smoke-2026-12-19{,-run2,-run3}.log`.
- **Follow-up diagnosis (2026-12-19, board `t_0bde30f9`):** the stall
  was diagnosed as rAF starvation under WM-less Xvfb on the local machine
  stack (NOT scenario content, NOT the WebKit library version — A/B red on
  both local builds; CI runs the same 2.52.6 noble build on noble's frozen
  stack). Owner confirmation items 3–4 remain the definitive check. See
  `state/evidence/SMOKE-XVFB-RAF-STALL-2026-12-19/FINDINGS.md`.


## Accessibility AT-SPI drill (release binary, owner session, real store)

- First launch lands on the onboarding **resume gate** ("Welcome back —
  these profiles live on this device, pick one to continue",
  `apps/desktop/src/onboarding.tsx:321` — designed behavior for existing
  profiles). The drill must click through it.
- With the gate clicked (`Continue Hunter`, activated through the audit
  script's own `activate()`): **PASS: 6 views audited, 0 unnamed actionable
  element(s)** — view-1 as-found 7; Today 10; Practice 7; My Words 9;
  Progress 6; Settings 27.
- Context: October's `audit-2026-10-21.txt` saw richer views (Today 26,
  Settings 50) — profile/content state differs; the pass criterion (zero
  unnamed actionable elements) is met.
- Owner-facing note: confirm the resume gate matches the expected daily
  launch experience.

## Surrounding surfaces

- `lts-serve` unit healthy throughout the pass (`:17631` capabilities JSON
  OK) — the phone/serve surface was not disturbed.
- `lts-preview.service` + `lts-preview-update.timer` stopped during the
  machine legs (single-instance collision avoidance), restored afterwards.

## Owner pass status

OPEN — worksheet: `OWNER-CONFIRMATION-PASS-2026-12-19.md` (same directory).
Per ADR-0017 the agent prepares everything and never marks the human gate
passed; the owner's verdict is recorded by the agent into this directory
verbatim once given.