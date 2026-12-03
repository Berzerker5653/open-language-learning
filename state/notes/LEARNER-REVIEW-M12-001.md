# LEARNER-REVIEW-M12-001 — month-12 learner review contract (days 331-360)

Frozen monthly contract: read state/notes/LEARNER-REVIEW-M1-001.md first. This leg is scoped by the M11 defect distribution (state/evidence/LEARNER-REVIEW-M11-001/).

## Method (unchanged, mandatory)
- Chain from ~/.hermes/sim-chains/lts-m11-{ru,ja}-data — COPY to lts-m12, never mutate lts-m11.
- scripts/sim_month1.py --pack <p> --days 360 --from-day 331 --profile-id per pins (RU prof-1a922f83-a38e-4360-9936-05209a85d478, JA prof-eb071f16-c8aa-4fea-b49f-ab4c6c7736f0); practice>0 sanity; run from a clean git worktree at HEAD so served bytes == HEAD.
- Fidelity selfcheck of the month helper against the M11 official logs (window 301-330) BEFORE trusting any number; --build-worklist then chunker; incremental per-chunk verdict writes; ja/ru disjoint lanes; controller writes the index→lane mapping programmatically and diffs missing verdicts before close.
- Adjudication rule unchanged (M8 rubric + M4-D-012/M5-D-007 + quote-verbatim programmatic controller check; M11 FP 1/34 under it). Verdict files use LOCAL item numbering (lanes: number positions 1..n within the chunk file; chunk files print global numbers — normalize, 113 files needed it in M11).
- ASR tail on omarchy ~/lts-qa CPU lane per M9/M10/M11 recipe (md5-gate vs scripts.md5, pilot-20 green gates, then ru full → ja full; verify LANDED ROW COUNTS vs asr-ids line counts + ok rates, not CHAIN_DONE). Launch ASAP once ids exist — the chain survives card death.

## Headlines this month
1. **R-15 escalation follow-through**: RU textnew 229 < 550 RE-COLLAPSE (M11). Report M12 textnew against the 550 floor; POOL-DEPTH-AUDIT-001 / escalation card outcome determines whether M12 carries the breach or the recovery.
2. **Republish-window state**: RU published 0.5.6 == HEAD (957/957) — addendum-4 + е́щё + со́звон rows are gated on FIX-M10-CONTENT-RU-002 (t_23acbf84), re-prove after it lands. JA: if 0.4.14/0.4.15 got owner-gated republish, re-count published-vs-HEAD per the M11 method (published-archive-proof + head-vs-published-text-diff artifacts); if supply-audit (FIX-SUPPLY-JA-BATCH-AUDIT-001, t_358a62b1) is still blocked/WIP, record that 0.4.15 WIP carries M11-D-003/004/005/008/011/014/015 defects until the scope extension lands.
3. **Re-count M11-D-001..023 + M9-D JA queue-gap rows** (FIX cards filed at M11 close): landed → prove ZERO live surfaces; unlanded → exposure months +.
4. Carried rows: R-6/R-10 owner ruling (6th+ quant pending); R-7 post-RU-002 re-check; R-9 path locks; R-12 due accumulation; R-16 RU strip max_run-2 WATCH (unit on-ramp.cyrillic-ts-ch-sh) + orth.z ceiling 24 FLAT two months; R-18 closed (keep reporting); R-19 supply QA gap (M11 proved 6 surviving strings in audited WIP — verify closure honestly); R-21 queue-gap fix verification.

## R-15 escalation outcome (appended by ESCALATE-R15-DEPTHS-001, 2026-12-03)
Diagnosis: one batch = one recovery month (M10's 591 was CONTENT-SUPPLY-RU-001 novelty
consumed via lesson delivery; M11's 229 is the post-batch floor). See
`state/evidence/ESCALATE-R15-DEPTHS-001/diagnosis.md` + `remedy-plan.md`. For headline 1
the M12 walk body must ALSO report: (a) whether any RU/JA supply rows landed inside the
walk's served pack (land date + card), and (b) the day-330 frontier pool at walk start
(RU 257 / JA 229, `state/evidence/ESCALATE-R15-DEPTHS-001/census-day330.json`) — a
below-floor textnew with no fresh supply in the served pack is the EXPECTED mechanism
outcome, not a new mystery. Standing runway tripwire from this month: if a review month
opens with frontier < 350/pack on the live chain, carry `SUPPLY-RUNWAY-WATCH` as a
headline (rolling 2-week cadence decision D1-a; follow-up cards
CONTENT-SUPPLY-RU-002 / CONTENT-SUPPLY-JA-002 / SUPPLY-CADENCE-OPS-001).
