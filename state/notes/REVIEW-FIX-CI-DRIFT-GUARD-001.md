# REVIEW-FIX-CI-DRIFT-GUARD-001 - two-axis review (Pocock SPEC + STANDARDS)

Subject: FIX-CI-DRIFT-GUARD-001 - `b77a7216` fix(ci): ignore the versioned local venv + editor-hook cache in prettier/eslint; ledger `4963ce59`. Board card lts-FIX-CI-DRIFT-GUARD-001. Card body + evidence under `state/evidence/FIX-CI-DRIFT-GUARD-001/`.

Read first: the card's diff (`git show b77a7216`), `state/evidence/FIX-CI-DRIFT-GUARD-001/`, skill lesson "Renaming a generated artifact directory must sweep ALL ignore lists in the same commit".

## AXIS A - SPEC
- Does the diff do exactly the ignore-drift repair (the versioned local venv dir + the editor-hook cache dir excluded from prettier/eslint walks) and NOTHING else?
- Enumerate every pattern added and prove each is narrow: a pattern that silences a path class real code could ever live under (bare `*.cache`, over-broad `**/dist` additions, venv wildcards) is a finding - the gate must stay armed against future drift, including NEW generated dirs (an ignore for a name that no longer exists is dead weight worth noting).
- Cross-check completeness: grep `.gitignore`, `.prettierignore`, `eslint.config.js` ignores for the OLD exact dir names from the rename (`b77a7216` message and the skill name it) - a leftover old-name entry in ANY of the three lists is a finding (axis A omission).

## AXIS B - STANDARDS
- Re-run `pnpm fmt:check` (or the repo's prettier-check step) locally at HEAD - must be green with the ignore change and the flagged-file class gone.
- Prove the ignore is load-bearing, not decorative: without it the flagged paths reappear (e.g. run prettier --check scoped at one file under the venv cache path, or revert-locally in a scratch worktree). A scratch worktree only - never weaken the live config.
- Commit/ledger hygiene per AGENTS.md + CODING_STANDARDS.md; commit message claims match what actually ran.

## Output
- Verdicts with file/commit evidence per finding to `state/evidence/REVIEW-FIX-CI-DRIFT-GUARD-001/` (verdicts.md + reviewer-run verify.log + schema-valid review-record.jsonl). Defects, if any, enumerated in the record and filed as follow-up FIX cards with their own notes contract. The reviewer fixes no code.
- No ROADMAP/task-state record for this review card (mirrors REVIEW-FIX-ERROR-TEXT-HOME-001's registration shape); the verdict files are the record. No publish, no tag, no push.
