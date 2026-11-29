# FIX-RU-STRESS-TABLE-001 — rebuild the corrupt vendored RU stress-paradigm table

Origin: LEARNER-REVIEW-M5-001 M5-D-006 (`state/evidence/LEARNER-REVIEW-M5-001/defect-ledger.md`,
full proof + per-claim adjudication in `review/EXTERNAL-SPOTCHECK.md`).

The vendored `scripts/data/ru-stress-paradigm.json.gz` `positions` field is NOT
1-based stressed-vowel placement: вода → [[4]] (word has 2 vowels), дом → [[2]],
хлеб → [[3]], запчасть → [[6]] (acute after с — impossible). The recipe
validation pair carried since M4 (вода[[4]]/город[[2]]) does not hold — город's
coincidence masked it. Consequences:

- `scripts/check-ru-stress-paradigm.py` gate outputs are INVALID (incl. the M4
  "156 allowlisted violations" baseline).
- Every table-derived verdict in M4 and M5 run-1 is suspect. Known results have
  NOT flipped (M5's external-dictionary adjudication independently re-confirmed
  the same 4 allowlist defects), but the gate cannot currently say anything.

Fix contract: RCA how the scheme diverged; rebuild from the Zalizniak source
with a mechanical invariant test (positions == 1-based index of stressed vowel
in the stripped base, against hand-checked ground truth); re-run
`--check` once; record the NEW baseline. Until this ships, RU stress
adjudication is served-string grep + external dictionaries ONLY (M5 method
exemplar). M5-D-008 (обслуживать) stays in the human-review queue.
