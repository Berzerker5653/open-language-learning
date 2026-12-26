# FIX-PNPM-BIN-SHIM-POISON-GUARD-001 — contract

## Origin
Review OBS-1 of REVIEW-FIX-UX-SPEECH-PICKER-OPTION-ID-001
(`state/evidence/REVIEW-FIX-UX-SPEECH-PICKER-OPTION-ID-001/verdicts.md`, closed
2026-12-25): a lane working from a scratch worktree ran pnpm there and
regenerated the SHARED untracked `apps/desktop/node_modules/.bin/{tsc,vitest}`
cmd-shims with hardcoded ABSOLUTE targets under `~/.hermes/cache/scratch/lts-ux24/wt/`
(later deleted). Every later lane's `npx tsc` / `npx vitest` in the main tree
died MODULE_NOT_FOUND; the error named neither the cause nor the guilty lane.
CI structurally cannot see this class (clean checkout); only the shared local
tree carries it. The reviewer repaired ad hoc (`pnpm install --frozen-lockfile`,
lockfile unchanged, poison count 0 after). This card makes the class loud and
cheap to diagnose.

## Measured at base (step 1, BEFORE the guard was landed)
- base `20949910`, tree clean (only foreign untracked `.codegraph/`, `artifacts/`)
- command: `python3 /home/hunter/.hermes/cache/scratch/shim-guard/tools/check-node-shims.py --root /home/hunter/game-dev/LTS --verbose`
  (the guard under the same logic, run from scratch before landing; final banked
  run uses the committed `tools/check-node-shims.py` — byte-identical output)
- result: exit 0 — 82 shim entries in 38 `node_modules/.bin` dirs, 323 targets
  checked, 0 problems. Consistent with the 2026-12-25 reviewer repair; the
  "if live scan finds poison, STOP and report" branch did not fire.
- Shim anatomy on this tree (pnpm 10 cmd-shim, POSIX shell): the last line
  `# cmd-shim-target=<relative>` is the authoritative declared target; exec
  lines carry the target either quoted (`"$basedir_abs"/'../../..'`) or
  concatenated (`"$basedir_abs"/../../../../...`). Header case-globs
  (`*/node_modules/*`) and interpreter paths (`/usr/bin/…`, shebang) must NOT
  be read as targets — the first scratch scan produced 12 false POISONED lines
  from the concatenated shape before `_classify` learned that a token starting
  `/../` is basedir-relative concatenation, never an absolute path.

## Contract
1. `tools/check-node-shims.py` — stdlib-only, regex/backslash-free (same
   posture as `scripts/check_ci_step_inventory.py`), `--root PATH [--verbose]`.
   Walk every `node_modules/.bin` under root; per entry (symlink OR regular
   file) resolve every declared target: the `cmd-shim-target` marker, embedded
   node_modules/JS-suffix path tokens (quoted relative, concatenated relative,
   absolute), symlink link targets. Exit 1 naming EVERY entry whose resolved
   target lies outside root or does not exist; exit 0 with counts. Never
   mutates. Never silently skips: unreadable entry, entry with no discoverable
   target, symlinked `.bin` dir, and subdir under `.bin` are all problems.
   Reports `.bin` dirs scanned / entries scanned / targets checked.
2. `scripts/test_check_node_shims.py` — hermetic under `tempfile`: healthy shim
   (marker + quoted relative), healthy concatenated-relative shape, healthy
   symlink; poisoned shim with a NONEXISTENT absolute target outside the tmp
   root (separate tempfile dir, the deleted-scratch shape); missing-target
   shim; poisoned symlink; restore-to-green. Asserts exit code AND that the
   failure names the offender. Never touches the real tree's node_modules.
3. Wired into BOTH python-leg enumerations, one discover line each:
   `scripts/ci.sh` and the `schemas` job in `.github/workflows/ci.yml`
   (`check_ci_step_inventory.py` R1 enforces both-direction presence).
4. Evidence: live scan banked + CI step-table excerpt of the close commit's
   own run in `state/evidence/FIX-PNPM-BIN-SHIM-POISON-GUARD-001/gates.log`.

## Bounded exclusions (card)
No package-manager migration, no lockfile change, no CI matrix change, no
node_modules deletion. The guard only reads.

## Gates (LANE tier)
- `tools/check-node-shims.py --root .` exit 0 on the live tree (both host
  python3 and the repo venv).
- `scripts/test_check_node_shims.py` green under BOTH interpreters: the repo
  venv `.venv/bin/python` (and CI-pinned `.venv-py312/bin/python`) and system
  python3.
- `scripts/check_ci_step_inventory.py` exit 0 after the wiring.
- `tools/validate_handoff.py --require-explicit-ledger-records` exit 0.
- No apps/ touched → no FE gates. No cargo.

## Deferred / placeholders
- CI step-table excerpt: fill after the close commit's own run completes —
  `gh api repos/Berzerker5653/open-language-learning/actions/runs/<run_id>/jobs --jq '.jobs[]|select(.name=="schemas")|.steps[]|"\(.number) \(.status) \(.conclusion // "-") :: \(.name)"'`
