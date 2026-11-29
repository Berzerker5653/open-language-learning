# LEARNER-REVIEW-M6-001 — audit the Month-6 learner experience (days 151-180, RU + JA)

Same frozen contract as LEARNER-REVIEW-M1/M2/M3/M4/M5-001 (read
state/notes/LEARNER-REVIEW-M1-001.md first; it is the contract). Chained from
the M5 card per the owner's per-month program.

## M5-informed focus (defect distribution carried forward, 2026-11-29)

- **TABLE DECISION FIRST**: if `FIX-RU-STRESS-TABLE-001` has NOT shipped, the
  vendored `scripts/data/ru-stress-paradigm.json.gz` is still corrupt
  (вода=[[4]] impossible) — the stress GATE is unusable; all RU adjudication
  must rest on served-string grep + external dictionaries only (M5
  EXTERNAL-SPOTCHECK.md is the method exemplar; M5 lane FP was 18/31). If it
  HAS shipped, re-run `check-ru-stress-paradigm.py --check` once and re-baseline
  the allowlist count before comparing to any historical number.
- **RU pool horizon (R-15)**: textnovelty decayed 744→652→507 across M3→M4→M5
  with per-day dips 3-7; RU path locks static 823/158 since M3. If M6 shows
  continued decay (esp. any zero-ish day runs or <5/day), escalate to a RU
  pool-depth audit card before month 7.
- **JA sawtooth watch (R-18)**: ja 0.4.7 supplies flat 10/day but textnovelty
  oscillates 2→67/day. Re-measure the distribution; escalate only if trough
  days deepen.
- Re-verify before the content audit: FIX-M3-CONTENT-RU-002 (if shipped, prove
  the 4 served tokens + the M5-D-004 addendum rows are gone from served text;
  if not shipped, expect the lesson_plan-only exposure again),
  FIX-M5-CONTENT-JA-001 (9 JA word/collocation defects),
  FIX-M3-REVIEW-QUEUE-001 (4th window — cheap confirmation only).
- **MANDATORY adjudication rule (M4-D-012, hardened by M5-D-007)**: every
  fresh-lane RU stress fix claim passes served-string grep + an external
  dictionary spot-check BEFORE the ledger. The table is NOT authority (see
  above). Lane raw files stay untouched; adjudication lives in tally.json.
- Carries: D-013/M3-D-006/M4-D-007 owner-intent pairs, R-6/R-10 JA surface
  policy (re-quantify served share — ja 0.4.7 added both styles), R-9 owner
  visual pass, R-12 review-budget judgment, R-16 on-ramp labels, residual
  manifest R-1..R-18.
- ASR posture unchanged (large-v3-turbo judge, ALWAYS `CUDA_VISIBLE_DEVICES=''`;
  omarchy CPU lane ~/lts-qa; md5-gate qa-asr.py vs repo HEAD before any run;
  pilot-20 rule).

## Method

Sim days 151-180 chained from the M5 state
(`~/.hermes/sim-chains/lts-m5/{ru,ja}-data`; `scripts/sim_month1.py
--from-day 151 --profile-id <id>` — profile-id flag + practice>0 sanity are
MANDATORY; copy chain state into a fresh lts-m6 chain dir, never mutate the
M5 one). Profiles: RU `prof-1a922f83-a38e-4360-9936-05209a85d478`, JA
`prof-eb071f16-c8aa-4fea-b49f-ab4c6c7736f0`. Raw logs chained 1-180;
worklist days 151-180; days 1-150 are seed. Fidelity selfcheck of the month's
helper on the M5 official logs before trusting any number. Mech pass before
reviewer lanes; fresh-eyeball per-chunk verdicts ja/ru separate lanes with
disjoint file sets. Offer-strip + drill-repetition metrics standing pass-3.
Note: keys_proof granularity MUST be (day, contentId, modality).

## Acceptance

Same six bullets as M1-M5 (sim logs 151-180 both packs; mech pass 100%;
per-chunk fresh-context verdicts; defect ledger with dispositions; residual
manifest + LEARNER-REVIEW-M7-001 created with this contract; gates.log under
state/evidence/LEARNER-REVIEW-M6-001/).
