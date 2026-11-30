# LEARNER-REVIEW-M7-001 — audit the Month-7 learner experience (days 181-210, RU + JA)

Same frozen contract as LEARNER-REVIEW-M1..M6-001 (read
state/notes/LEARNER-REVIEW-M1-001.md first; it is the contract). Chained from
the M6 card per the owner's per-month program.

## M6-informed focus (defect distribution carried forward, 2026-11-29)

- **Fix-queue pressure is the story**: FIX-M3-CONTENT-RU-002 (now carrying
  12 M5 rows + 8 new M6 stress/register rows, запчасть RETIRED as norm-correct)
  and FIX-M5-CONTENT-JA-001 (9 rows) + FIX-M6-CONTENT-JA-001 (14 rows, incl.
  P1-register しな) are all still `ready`/unshipped. Before the content audit:
  for each shipped card, prove its exact strings gone from served text; for
  each unshipped card, re-count served-day exposure (M6: JA 9/9 strings still
  served; RU new stress rows 8 served lesson_plan-only, zero audio overlap).
- **RU pool horizon (R-15) rebaselined**: textnew recovered 507→729 via 146
  new contentIds (shopping/sent.a2/b1/timeplans/nature/stories202611). Watch
  whether M7 stays >= ~600 without a new supply batch; escalate to pool-depth
  audit if it drops back under ~550 or any zero-ish day runs appear. Path
  locks static 823/158 (ru) / 819/561 (ja) since M3 — carried known-limit.
- **JA sawtooth (R-18)**: troughs stable 2-4/day (supply flat 10/day);
  escalate only if troughs deepen.
- Re-confirm FIX-M3-REVIEW-QUEUE-001 (5th window, cheap — 4 green windows
  already) and drill ceilings (RU 30x, JA 15x).
- **R-6/R-10 owner decision is now quantified**: 20/738 served ja text units
  (2.7%) carry all-hiragana loanword surfaces; lane verdicts park ~67
  known-limit items/month on this question. If the owner rules katakana, an
  M7 addendum batch is required; if hiragana, the M6 JA cluster of 414-class
  items stays parked.
- MANDATORY adjudication rule unchanged (M4-D-012 hardened by M5-D-007,
  re-proven M6: raw-lane FP 5/31=16%): served-string grep + external
  dictionaries before the ledger; rebuilt stress table is corroboration.
  FP class to guard: lane quotes a string that contradicts the raw served
  bytes (M6: 2/5 FPs).
- Carries: R-1..R-18 manifest updates, R-12 owner review-budget judgment,
  R-16 on-ramp labels, owner-intent pairs (D-013/M3-D-006/M4-D-007).
- ASR posture unchanged (large-v3-turbo judge, ALWAYS `CUDA_VISIBLE_DEVICES=''`;
  omarchy CPU lane ~/lts-qa; md5-gate qa-asr.py vs repo HEAD; pilot-20;
  sync tmp/jmdict/ alongside or 1 ja row check-errors).

## Method

Sim days 181-210 chained from `~/.hermes/sim-chains/lts-m6/{ru,ja}-data`
(copy to fresh lts-m7 dir, never mutate lts-m6; `scripts/sim_month1.py
--from-day 181 --profile-id <id>` MANDATORY flags; practice>0 sanity).
Profiles: RU `prof-1a922f83-a38e-4360-9936-05209a85d478`, JA
`prof-eb071f16-c8aa-4fea-b49f-ab4c6c7736f0`. Fidelity selfcheck of the month's
helper on the M6 official logs (state/evidence/LEARNER-REVIEW-M6-001/sim/raw,
window_151_180 per-day arrays) before trusting any number. Mech pass 100%,
per-chunk fresh-context verdicts (ja/ru disjoint lanes), keys_proof
granularity (day, contentId, modality), offer-strip + drill metrics pass-3.

## Acceptance

Same six bullets as M1-M6 (sim logs 181-210 both packs; mech pass 100%;
per-chunk verdicts; defect ledger with dispositions; residual manifest +
LEARNER-REVIEW-M8-001 created with this contract; gates.log under
state/evidence/LEARNER-REVIEW-M7-001/).
