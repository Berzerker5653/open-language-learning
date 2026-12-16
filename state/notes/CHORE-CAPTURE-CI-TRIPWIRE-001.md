# CHORE-CAPTURE-CI-TRIPWIRE-001 — the capture harnesses get a scheduled tripwire

Board: `t_845149ce` (parent `t_0ed59bcb` = FIX-PATH-MOTION-CAPTURE-REPIN-001).
Shipped 2026-12-15. Owner: `default` (planner/worker same lane — tooling card).

## Why this card exists

`scripts/path-motion-capture.mjs` was green 17/17 on 2026-11-23
(`state/evidence/PATH-FEEL-MOTION-001/gates.log`) and then sat RED at pristine
main for ~3 weeks while nobody looked. Two shipped product features moved the
ground under it — FIX-LETTER-DRILLS-001 `cfaf1538` (sound-mode letter prompts
the drill matcher could not answer) and TODAY-FIRSTSCREEN-001 `6c84d2f6` (the
start pill riding the pinned frontier row) — and the harness stayed
CI-external: `grep -rn path-motion scripts/ci.sh .github/workflows/ci.yml` = 0.

The structural lesson, from `state/notes/FIX-PATH-MOTION-CAPTURE-REPIN-001.md`:
**a capture harness nobody runs is not a gate.** This card makes the three
dev-only path capture harnesses self-reporting on a schedule.

## What ships

- `scripts/capture-tripwire.sh` — the deterministic runner (no LLM, no cron
  judgment; per standing rule, deterministic work is a systemd timer).
- `scripts/systemd/lts-capture-tripwire.{service,timer}` + a section in
  `scripts/systemd/README.md`.

Installed and enabled on the GamingPC as a **user** timer:

    cp scripts/systemd/lts-capture-tripwire.{service,timer} ~/.config/systemd/user/
    systemctl --user daemon-reload
    systemctl --user enable --now lts-capture-tripwire.timer

Schedule `OnCalendar=*-*-* 04:35:00` + up to 15 min jitter (clear of the 04:15
game-dev backup window), `Persistent=true` so a machine that was off catches
up. `Nice=10` / `IOSchedulingPriority=6` — a nightly tripwire must not
out-prioritise a lane's cargo build. The service skips entirely if
`~/gaming-active` exists (owner rule: no agent compute during a session) or if
another run holds the state lock.

## Runner contract

Enumerated harnesses — the existing ones only, no new harness invented:

1. `scripts/path-motion-capture.mjs` (min 17 checks)
2. `scripts/path-visual-capture.mjs` (min 17 checks)
3. `scripts/path-pin-consistency-capture.mjs` (min 10 checks)

Per run:

1. **Build at HEAD, never in the live checkout.** A detached worktree at
   `~/.local/state/lts-capture-tripwire/worktree` pinned to `origin/main`
   (falls back to local `main` if the fetch/ref fails), its own
   `CARGO_TARGET_DIR`, `pnpm install --frozen-lockfile` +
   `pnpm --filter @openlang/desktop build`, then
   `cargo build --bin lts-serve --features serve`.
   The worktree is **force-reset** to `$REF` (`reset --hard` +
   `checkout --detach`) and the run refuses to proceed if any tracked file
   still differs — a plain `git checkout --detach` carries unrelated tracked
   modifications across, which would let a red-proof fixture ride into every
   later scheduled run (measured: the reset discarded 2 such leftovers).
   Building in `~/game-dev/LTS` instead would swap the binary + dist the
   `lts-serve.service` unit serves to the owner mid-run.
2. **Gitignored pack media** (`languages/ru-RU/media/*.wav`, ADR-0016) are
   restored into the worktree with the same two calls `ci.sh` makes; a clean
   worktree otherwise fails every check because `install_pack` answers
   `422 no generated audio is present` (ADR-0024 removed the synthesis
   fallback — measured on this card's first attempt).
3. **Each harness runs in its own `OUT_DIR`** under
   `~/.local/state/lts-capture-tripwire/runs/<stamp>/<harness>/`, with
   `SERVE_BIN` / `SERVE_DIST` pointing at the isolated build and
   `LTS_DATA_DIR` pointing at the state dir. Harnesses are sequential — they
   share the `17900 + (pid % 60)` port window. Per-harness `timeout`
   (default 900 s) plus an orphan sweep (harness serves are the only
   `lts-serve` bound inside that window; the sweep runs only on the timeout
   path so a human's concurrent capture is never clipped).
4. **Verdict per harness**, in this order: exit code ≠ 0 → `FAIL(exit N)`;
   missing `result.json` → `FAIL(no result.json)`; check count below the
   floor → `FAIL(vacuous: N checks < floor F)`; otherwise `PASS`. The
   vacuous label never *replaces* an exit failure, it is appended — a
   truncated red run must not be reported as merely thin.
5. **Exit code** = 0 only if every harness passes its own assertions AND its
   floor AND the live-data-dir fingerprint is unchanged. Otherwise non-zero,
   which is what makes the timer loud (`systemctl --user status
   lts-capture-tripwire.service` / `journalctl --user -u
   lts-capture-tripwire.service`).

Floors are each harness's highest banked green check count, not a guess:
path-motion 17 (`state/evidence/FIX-PATH-MOTION-CAPTURE-REPIN-001/result.json`),
path-visual 17 (`state/evidence/FIX-PATH-VISUAL-001-1/result.json` — note the
script now carries 18 `check()` call sites, the 18th, the dashed-stub
geometry check, landed after that banked run, so a green run reports 18 ≥ 17),
path-pin-consistency 10 (`state/evidence/PATH-PIN-CONSISTENCY-001/result.json`).

## Isolation (proven inside every report, not asserted)

- `~/.local/share/openlang` is metadata-fingerprinted before and after
  (`find -printf '%p|%s|%T@' | sha256sum`); a change is itself a FAIL.
  Measured unchanged across every run of this card
  (`33b2cd328891b67fa324b7e6bd5ffdb09cb2be34ee912b27b4fcdfc547a4ed24`).
  Each harness already `mkdtemp`s its own scratch data dir and hands THAT to
  the serve it spawns, so the live store was never reachable; `LTS_DATA_DIR`
  is the belt.
- The `lts-serve.service` port is read from the unit's own `ExecStart`
  (measured `17631`), asserted disjoint from the harness window
  `17900-17959`, and probed before + after (`/api/capabilities` answering) to
  prove the owner's unit was neither killed nor shadowed.

## Reports

`~/.local/state/lts-capture-tripwire/runs/<stamp>/report.md` — every line goes
to stdout (journald) and the file: the table, then each harness's full console
log plus a quoted `failing lines:` block, then the isolation-after block.
`latest` symlinks the last run; `STATUS` is one machine-readable line
`OK|RED|SKIP <stamp> <commit>` for anyone who wants to poll cheaply.

## Red is the expected state until the re-pin lands

First scheduled-quality run, at `0443200b`:

| harness | exit | PASS/FAIL | checks/floor | verdict |
| --- | --- | --- | --- | --- |
| path-motion-capture | 0 | 17 / 0 | 17/17 | PASS |
| path-visual-capture | 1 | 3 / 3 | 6/17 | FAIL(exit 1; vacuous) |
| path-pin-consistency-capture | 1 | 7 / 1 | 8/10 | FAIL(exit 1; vacuous) |

That is real drift of exactly the class this card exists for, not a harness bug:
both red scripts still carry the pre-FIX-LETTER-DRILLS-001 drill matcher
(`grep -c sound` = 0 in each, 8 in the re-pinned path-motion) and zero of the
control-free-press-target logic (0 hits, 3 in path-motion) — `t_0ed59bcb`
fixed only `path-motion-capture.mjs`. Follow-up card (same shape as that
card's `gates.log`): re-pin those two harnesses. Until it lands, the timer
reports RED nightly — that is the intended loud signal, and it is pre-attributed.

**No harness assertion may be weakened to get the tripwire green.** Attribute,
then fix the expectation or the product, whichever the measurement says.

## Pitfalls learned here and in `t_0ed59bcb` (also in `lts-desktop-operations`)

1. A capture script's `OUT_DIR` **defaults to another card's evidence dir**
   (`path-motion-capture.mjs` → `state/evidence/PATH-FEEL-MOTION-001`), so a
   card's verbatim command silently overwrites the ORIGINAL card's
   `result.json` + PNGs. Always set `OUT_DIR`.
2. `CAPTURE_TAG` is **inert** for `path-motion-capture.mjs` (0 grep hits in
   that script) — passing it feels like tagging a run and does nothing.
