# WIRE-ERROR-TEXT-GATE-CI-001 — card notes

Card: wire the FIX-ERROR-TEXT-HOME-002 successor keep-list gate into BOTH CI
step enumerations. Board t_264d4bb6, parent t_0a3a5310 (FIX-ERROR-TEXT-HOME-002).

## Contract (frozen from the card body)
- Wire ONLY the successor: `state/evidence/FIX-ERROR-TEXT-HOME-002/keep_list_check.py`
  into `scripts/ci.sh` and `.github/workflows/ci.yml` (schemas job). The parent
  checker `state/evidence/FIX-ERROR-TEXT-HOME-001/keep_list_check.py` is immutable
  lane evidence, RED by design (finding F-4 rewrote its pinned comment line) —
  wiring it would red the merge gate; wiring nothing is documented; so successor only.
- Non-zero exit must fail the run in both enumerations.
- `scripts/check_ci_step_inventory.py` green (drift 0) + its own pins green.
- One full local `bash scripts/ci.sh` run banked as
  `state/evidence/WIRE-ERROR-TEXT-GATE-CI-001/gates.log` proving the new step EXECUTED.
- Ledger: ROADMAP entry + task-state record + KANBAN.md row;
  `validate_handoff --require-explicit-ledger-records` green at the commit.
- SIM: one entry on ~/.hermes/sim/lts.md threaded onto the 2026-12-16 FIX-ERROR-TEXT-HOME-002 entry.
- No publish, no tag, no version bump, no apps/ product code.

## Landed shape (decision already executed)
- ci.sh: `"$VENV/bin/python" state/evidence/FIX-ERROR-TEXT-HOME-002/keep_list_check.py`
  in the schemas/handoff block, right after the audit_learner_copy pair, before the
  drift-guard pin block. Pinned venv = byte-parity with the CI schemas job's pinned 3.12.
- ci.yml schemas job: same relative position, `- run: python state/evidence/...`.
- Why the drift checker can't police this step (measured, documented in gates.log §1):
  its invocation scan only recognizes `scripts/` and `tools/` paths; a
  `state/evidence/...` step is invisible to R2/R3. The mirror is kept by contract.

## Code commit
- c5346a88 — both files, +14/−0, verified additive (`git diff` deleted-line count 0
  on my paths), staged by explicit pathspec only.

## Known tree hazard (this card's environment, not its code)
- Sibling card t_670a6543 (FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001) gave_up 2/2 leaving
  an UNTRACKED evidence dir whose 0-byte `sidecar-dryrun.json` parse-FAILs
  validate_handoff and fail-fast-kills every full local ci.sh run at
  `== schemas/handoff ==`, upstream of the wired step. Run 1 died there (banked +
  attributed, gates.log §2-§3). Handling: supply-batch md5 hide/restore for the
  banked run; board comment filed on the sibling; takeover needs to regenerate or
  drop the empty JSON. Its dirty lexicon/manifest WIP itself does NOT red the
  runner (run 1 passed media + rust test + conformance on top of it).

## RESUME RECIPE (if a future worker picks this up before close)
1. `git log --oneline -3` — expect c5346a88 among ancestors; `git status --short`
   — expect the sibling WIP listed above (NOT yours), plus this card's evidence dir.
2. If gates.log lacks the §4 run-2 excerpt: run the §RESUME POINT recipe in
   gates.log (hide/restore the sibling 0-byte JSON with md5; run ci.sh to
   ci-sh-raw-run2.log; COPY log bytes into §4, never retype counts; restore + md5-verify).
3. Ledger flip: ROADMAP entry + task-state record + KANBAN done row are DRAFTED
   this run — if the tree lost them, mirror the FIX-ERROR-TEXT-HOME-002 entry
   shape; task-state evidence must name state/evidence/WIRE-ERROR-TEXT-GATE-CI-001/gates.log.
4. SIM entry per skill sim-changelog (append `Observed:` step table onto the
   2026-12-16 FIX-ERROR-TEXT-HOME-002 entry — do not start a new problem).
5. Commit evidence+ledger (explicit pathspecs; NEVER git add -A), validate_handoff
   green, push, close the board card.
