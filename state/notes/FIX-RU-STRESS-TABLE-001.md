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

## RESOLVED 2026-11-29 (board t_35012b8b) — outcome supersedes the premise above

Full RCA + evidence: `state/evidence/FIX-RU-STRESS-TABLE-001/` (rca.md,
gates.log, spot-audit.md). Verdict in one line: **the corruption was real for
both historical tables (3,997 / 3,234 placements landing on CONSONANTS —
запчасть [[6]], экосистема [[9]]) and FIX-M3-CONTENT-RU-002 RUN 2 (`d7de48f7`)
had already rebuilt it ~2.5 h before this card opened; the card's headline
evidence `вода=[[4]]` is a scheme misread — placements are 1-based character
indexes of the stressed vowel in the stripped base, never vowel-count indexes.**

This card's deliverables:
1. Provenance rebuild from the pinned `c39322c` checkout → **byte-identical**
   to the vendored table (JSON-payload sha256 `eac18e38…`) — the vendored file
   IS the rebuild; zero content change, no data commit.
2. Permanent mechanical guard: `table_invariant()` in
   `scripts/test_check_ru_stress_paradigm.py` (already CI-wired): every
   placement must land on a vowel of the stripped base; dual-stress
   combinations must carry their singletons; placement_heads keys must be
   registered placements; 11 externally hand-checked ground-truth words
   (gramota metaslovar / ru.wikt IPA); self-teeth asserts that reject the
   historical corruption shapes. RUN-0 would fail by 3,997, RUN-1 by 3,234.
3. `--check` re-run ONCE → **new baseline: 81 allowlisted violations, 0 new**
   (5,243 tokens; the old 156 was corrupt-table output — do not compare).
4. Spot audit: **LOUD FLIP — запчасть was a pure gate artifact; the served
   `запча́сть` was norm-correct in every era** (gramota paradigm, ru.wikt IPA
   `[ˌzapˈt͡ɕæsʲtʲ]`, Зализняк `за̀пча́сть` = secondary stress on the grave).
   `я́иц` confirmation stands; `короче́/шире́/слаще́` stand as gate violations
   vs the pinned source with the RUN 2 SOURCE-DISPUTE posture unchanged.
   M5-D-003's allowlist-token defect count effectively 4→3.
5. The table is admissible authority again for RU stress adjudication, always
   alongside external dictionaries for cross-source disputes (M4-D-012 rule).
   LEARNER-REVIEW-M6-001's "not authority until this ships" gate is satisfied.
