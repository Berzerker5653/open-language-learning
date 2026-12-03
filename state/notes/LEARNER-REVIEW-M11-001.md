# LEARNER-REVIEW-M11-001 — audit the Month-11 learner experience (days 301-330, RU + JA)

Same frozen contract as LEARNER-REVIEW-M1..M10-001 (read
state/notes/LEARNER-REVIEW-M1-001.md first; it is the contract). Chained
from the M10 card per the owner's per-month program.

## M10-informed focus (defect distribution carried forward, 2026-12-03)

- **HEADLINE: republish confirmation FAILED — re-prove after the fix
  lanes.** FIX-M3 addendum-4 rows rode published 0.5.6 byte-identical to
  HEAD (defect-ledger C1) and M9-D JA rows rode 0.4.13 (C2). If
  FIX-M10-CONTENT-RU-002 / FIX-M10-CONTENT-JA-001 (+ republish) have
  landed by M11 time: PROVE the exact strings gone from published bytes
  via the sha-verified archive method (state/evidence/LEARNER-REVIEW-
  M10-001/sim/{published-archive-proof.json,head-vs-published-text-diff
  .json} — the method now makes HEAD-text == published proof trivial).
  If NOT landed: exposure month 3, re-assert queue position.
- **M10 batch: M10-D-001..040** (39 JA, 1 RU е́щё) + class C3 supply-
  batch audit (FIX-SUPPLY-JA-BATCH-AUDIT-001) — re-count live surfaces.
- **R-15 recovery confirmation**: RU textnew 591 > 550 first recovery
  month (M9 breach was 533). Needs one more month above floor to close;
  if it drops back < 550, RE-ESCALATE immediately.
- **R-18 CLOSED** — keep trough numbers reported monthly.
- **Offer strip: RU max_run 2 WATCH** (personal-details-07; seven prior
  green windows); ja GREEN (watch closed M10). ru.orth.z 24x first
  decline — report trend; R-16 RU-tile open question still open.
- **R-6/R-10 owner ruling still pending** — 5 quants: 0.9/0.8/1.1/0.6/0.6%.
- **R-7 re-armed**: rotation returns surfaces riding fresh archives —
  check whether fixed+republished surfaces re-appear post-fix (the
  короче́/слаще́ pattern).
- **MANDATORY adjudication rule unchanged** (M8 rubric + M4-D-012/
  M5-D-007; M10 FP 0/43 under it). Quote-verbatim programmatic check is
  now mandatory controller-side (copy m10_verify_verdicts pattern).
- Carries: R-1..R-20 manifest updates.

## Method

Sim days 301-330 chained from `~/.hermes/sim-chains/lts-m10/{ru,ja}-data`
(copy to fresh lts-m11 dir, never mutate lts-m10; `scripts/sim_month1.py
--from-day 301 --profile-id <id>` MANDATORY; practice>0 sanity). Profiles:
RU `prof-1a922f83-a38e-4360-9936-05209a85d478`, JA
`prof-eb071f16-c8aa-4fea-b49f-ab4c6c7736f0`. Fidelity selfcheck of the
month's helper on the M10 official logs (state/evidence/LEARNER-REVIEW-
M10-001/sim/raw window_271_300) before trusting any number. Pack
verification: installed-vs-HEAD byte-identity ACCEPTED as sufficient
(also proves published == HEAD when archives are current — M10 method).
Mech pass 100%, per-chunk fresh-context verdicts (disjoint lanes,
INCREMENTAL writes), keys-proof granularity, offer-strip + drill pass-3,
controller completeness-checker over lanes (catches lane-spec gaps).

## Acceptance

Same six bullets as M1-M10 (sim logs 301-330 both packs; mech pass 100%;
per-chunk verdicts; defect ledger with dispositions; residual manifest +
LEARNER-REVIEW-M12-001; gates.log under state/evidence/LEARNER-REVIEW-
M11-001/). ASR tail on omarchy CPU lane ~/lts-qa per M9/M10 recipe
(md5-gate vs HEAD, pilot-20, verify landed rows).

## Budget note

M10 takeover-2 pattern worked: bank evidence EARLY (raw+metrics commit
before any reasoning-heavy work), 5-6 lane waves with explicit
contiguous chunk lists (controller writes the full index.json→lane
mapping programmatically and diffs missing verdicts before close — the
M10 lane-spec gap cost one wave). ASR tail: launch the chain as soon as
ids exist; it survives card death (M10 run-432 tail landed anyway).
