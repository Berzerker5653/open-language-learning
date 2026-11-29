# LEARNER-REVIEW-M5-001 — audit the Month-5 learner experience (days 121-150, RU + JA)

Same frozen contract as LEARNER-REVIEW-M1/M2/M3/M4-001 (read
state/notes/LEARNER-REVIEW-M1-001.md first; it is the contract). Chained from
the M4 card per the owner's per-month program.

## M4-informed focus (defect distribution carried forward, 2026-11-29)

- **If FIX-M4-SUPPLY-JA-001 has NOT shipped, JA months 5+ are starved by
  construction** — measure JA supply first (same first-move as M4) and
  annotate the audit's JA coverage bound (R-14: verdicts speak only for the
  served slice).
- **RU pool horizon**: RU held 9-10/day (293) but tail-week textnew decayed
  14→4→5→5→3→15 — RU is ~1 month behind JA on the same wall; measure first.
- Re-verify before the content audit: FIX-M4-SUPPLY-JA-001 (blocker),
  FIX-M3-REVIEW-QUEUE-001 (pinned strip + due growth, now 3 windows),
  FIX-M3-CONTENT-RU-002 (156-entry allowlist — M4 proved 4 of its tokens are
  served at scale with audio, one inside an already re-baked WAV row).
- **MANDATORY adjudication rule (M4-D-012)**: every fresh-lane RU stress fix
  claim passes the `check-ru-stress-paradigm.py` table + served-string grep +
  an external dictionary spot-check BEFORE the ledger. Lane raw files stay
  untouched; adjudication lives in tally.json.
- Carries: D-013/M3-D-006/M4-D-007 (owner-intent pairs), R-6/R-10 (JA surface
  policy, now with served counts), R-9 owner visual pass, R-1..R-14 manifest.
- ASR posture unchanged (large-v3-turbo judge, ALWAYS `CUDA_VISIBLE_DEVICES=''`).

## Method

Sim days 121-150 chained from the M4 state
(`~/.hermes/sim-chains/lts-m4/{ru,ja}-data`; `scripts/sim_month1.py
--from-day 121 --profile-id <id>` — profile-id flag + practice>0 sanity are
MANDATORY; copy chain state into a fresh lts-m5 chain dir, never mutate the
M4 one). Profiles: RU `prof-1a922f83-a38e-4360-9936-05209a85d478`, JA
`prof-eb071f16-c8aa-4fea-b49f-ab4c6c7736f0`. Raw logs chained 1-150;
worklist days 121-150; days 1-120 are seed. Fidelity selfcheck of the month's
helper on the M4 official logs before trusting any number. Mech pass before
reviewer lanes; fresh-eyeball per-chunk verdicts ja/ru separate lanes with
disjoint file sets. Offer-strip + drill-repetition metrics standing pass-3.

## Acceptance

Same six bullets as M1-M4 (sim logs 121-150 both packs; mech pass 100%;
per-chunk fresh-context verdicts; defect ledger with dispositions; residual
manifest + M6 card created; gates.log under
state/evidence/LEARNER-REVIEW-M5-001/).
