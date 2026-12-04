# REVIEW-APP-SPLIT-003H — STANDARDS axis

Question: repo conventions (AGENTS.md, CODING_STANDARDS.md checklist), commit/ledger
hygiene, and that `state/evidence/APP-SPLIT-003H/gates.log` matches the re-runnable
lane-tier gates (`npx tsc --noEmit` + `npx vitest run`; no cargo for this diff).

**Verdict: PASS.** No defects in this lane. Two out-of-lane observations below.

## Gate reproduction (reviewer-run, detached worktree at 2cbb3dad)

| Gate | gates.log claim | Reviewer re-run |
|---|---|---|
| `npx tsc --noEmit` (apps/desktop) | PASS | exit 0, no output — PASS |
| `npx vitest run` (apps/desktop) | 87 files / 747 tests PASS | 87 passed (87) / 747 passed (747), v5.0.3 — PASS |
| `cargo fmt --all --check` | n/a (no Rust touched) | confirmed: diff touches 0 Rust files — n/a correct |
| `prettier --check` on the three touched files | `--write` applied, no drift elsewhere | `--check` green on all three at 2cbb3dad — PASS |

(The worktree symlinked the main tree's node_modules; safe for this diff — it touches no
package under `packages/`, and the main tree's dirty files are pack content/scripts/state,
not the desktop or ui package sources.)

gates.log is honest: every number it claims reproduced independently (before/after LOC
3902→3659, module 539, test counts, the 14+1 byte-identity claim — the reviewer's own
byte-identity script found 15/15 identical). It also documents the TDZ reasoning and the
full test-tree sweep, which the reviewer re-verified.

## Ledger hygiene (at ledger commit 8db1fcfb)

- `python3 tools/validate_handoff.py --require-explicit-ledger-records` — **PASSED**
  at 8db1fcfb (only pre-existing WARNs for ADV-001/WEB-001/STORY-LISTEN-001).
- task-state record: valid status `done`, `attempts: 1`, `updated` is an ISO date,
  `evidence` points at an existing file (`state/evidence/APP-SPLIT-003H/gates.log`).
- ROADMAP: `APP-SPLIT-003H` entry added with acceptance + `required_for_desktop_1_0:
  false` AND the matching `execution_scope.optional_tasks` pairing (no publication-policy
  mismatch). Created at ledger close — identical shape to every prior slice (verified:
  003G's entry also landed in its ledger commit 9abb07ed), so card-after-code is the
  established slice-chain pattern here, not a fresh card-first violation.
- KANBAN.md row + `state/notes/APP-SPLIT-001.md` slice-table row added; table prose
  updated ("003A through 003H shipped") — no swallowed headers, surgical edit.
- Commits: code and ledger separated, both message-honest (every verification the code
  message asserts actually ran — reproduced above), paths lane-scoped (3 files / 5 files;
  no sweep of the sibling lane's WIP).

## CODING_STANDARDS.md section B relevance

- "Commits are task-scoped; message asserts only verifications that actually ran" — PASS.
- "Out-of-scope additions" — PASS (SPEC axis).
- "Tests assert behavior, not implementation trivia": the loading-feel source-text pins
  are implementation-coupled **by design** (FEEL-LOADING-001 contract pins predating this
  lane); the re-anchor keeps them at equal-or-greater strength and matches the 003G
  precedent (`mineWiring` re-pin in the same file). Not a new violation.
- All remaining B items (persistence/versioning, privacy, offline, a11y, pack trust,
  linguistic claims) — not touched by a zero-behavior TS wiring move.

## Out-of-lane observations (not defects of this diff; no FIX card from this review)

1. **APP-SPLIT-003F ledger hole (pre-existing).** 003F shipped code `28aa93a9` with its
   own gates.log and is recorded in the notes slice-table and the parent task-state
   blocker note, but as of 8db1fcfb it has **no ROADMAP entry and no KANBAN.md row**
   (every other slice 003A–003H has both). `validate_handoff` cannot catch a missing
   optional card, so it passes anyway. Cheap chore(ledger) someday — planner/orchestrator
   call, deliberately not folded into this review's verdict.
2. gates.log could name the reviewer-reproducible commands verbatim (it does name them —
   "npx tsc --noEmit / npx vitest run / cargo fmt n/a"); no action.
