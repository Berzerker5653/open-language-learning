# REVIEW-ARCH-HOTSPOT-2026-12-23

Two-axis (Pocock) review card of lane ARCH-HOTSPOT-2026-12-23 (board
`t_56668e02`; card-first `f7006978`, code `41fe1970`, ledger close
`b4eda18d`, base `b27bb579`). Third item on the recorded review-debt
queue. Board card `t_d2e8cf0e`. Non-product review lane: the evidence
commit is the record; zero product code fixed here; found defects spawn
FIX cards (A2-lane pattern).

## Contract (reviewer-executed)

AXIS A — SPEC:
1. `git show --stat 41fe1970` touches ONLY the named hotspot (3 consumer
   tests + new `apps/desktop/src/onboarding-fixture.ts`); flag any
   product/pack/engine/gate file.
2. Zero leftover fixture literals: grep the test tree for the three
   former base-fixture literals / the no-op-handler core.
3. Re-run the committed parity proof (`verify_fixture_parity.py
   b27bb579`) at the code commit in a scratch worktree; reconcile the
   key accounting (22 old keys == 20 defaults + 2/2/3 overrides)
   against the banked `parity-proof.txt`.
4. One reviewer-run negative control: mutate one factory default in a
   scratch worktree copy; all three consumers must redden; restore
   sha-verified; re-proof green.
5. Diff the three consumer test files base vs tip and classify every
   changed line (import/fixture-construction vs assertion); any
   assertion line touched is a defect.
6. Re-run the committed guard census and compare sha256 with the banked
   `guard-shapes.txt`; a mismatch flags the LEAVE-IT record stale.
7. Residuals from gates.log §3 (WRITE_COMMANDS pair, childNodes/
   collectButtons pair, goal-map↔home↔path-view import cycle): recorded
   with enough detail to act on? import-cycle board/note home stated.

AXIS B — STANDARDS:
- AGENTS.md / CODING_STANDARDS.md checklist; fixture naming/placement
  vs the mine-fixture / path-node-fixture family; separate code vs
  ledger commits; card-first ordering by author date.
- task-state evidence paths EXIST at HEAD; ROADMAP read_first EXIST;
  required_for_desktop_1_0 false → optional_tasks pairing via
  yaml.safe_load; zero foreign lines swallowed in both ledger commits.
- Gate integrity: base-green-before-edit claim banked (§4), not
  recalled.

Proof discipline: reviewer re-runs at 41fe1970 in a detached scratch
worktree (both node_modules symlink levels — root AND apps/desktop):
`npx tsc --noEmit`, full `npx vitest run` (apps/desktop), eslint
`--max-warnings 0`, prettier `--check` on the touched files; full
un-piped logs banked. `validate_handoff.py
--require-explicit-ledger-records` at HEAD, FAILs attributed by base
existence. Mutating probes run only in scratch worktrees.
