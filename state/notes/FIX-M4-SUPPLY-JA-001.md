# FIX-M4-SUPPLY-JA-001 — JA pool wall: exactly-6/day floor and total novelty loss by month 4

Found by LEARNER-REVIEW-M4-001 (M4-D-001, blocker). Month-4 walk (days
91-120, chained from month 3): JA non-review new items were **exactly 6/day
on all 30 days** (180 total) and chained first-seen TEXTS were **32 total,
zero on 27/30 days** (only d107/111/116 had any: 10/10/12). RU held
9-10/day. This is the M2 starvation lesson returning on the JA side, one
month after M3's 10→9→6 taper warning.

## Scope

1. RCA the exactly-6/day mechanics: is 6 a hard introduction cap, or the
   pool exhaust plateau? Where does the JA frontier sit after 120 days
   (units introduced vs pool size, band ladder)? Sim corpus + pack census.
2. Pool depth work: expand the JA introduction pool (path units + lesson
   content) so month 5+ has real new content at the learner's band; provenance
   per AGENTS.md research discipline. Mirror the FIX-M2-SUPPLY-RU-001 recipe
   (engine fix + supply verification walk 30/30 days at target/day).
3. 30-day verification walk chained from the M4 state
   (`~/.hermes/sim-chains/lts-m4/ja-data` — profile
   `prof-eb071f16-c8aa-4fea-b49f-ab4c6c7736f0`, `--from-day 121
   --profile-id`, practice>0 sanity mandatory): new non-review/day back to
   the 8-10 band AND textnew > 0 on >=25/30 days.
4. RU watch (from M4 §1): RU tail-week textnew decay 14→4→5→5→3→15 — report
   the RU pool horizon in the RCA even if RU needs no fix yet.

## Boundaries

Pack/content + sim evidence; engine touch only if the cap itself is the
defect (then ADR + tests re-pinned not weakened). No product regressions;
gates under state/evidence/FIX-M4-SUPPLY-JA-001/.

Evidence: `state/evidence/LEARNER-REVIEW-M4-001/` (exp-metrics.json,
experience-review.md §1, defect-ledger.md M4-D-001, raw logs).
