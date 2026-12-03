# LEARNER-REVIEW-M11-001 — experience review (month 11, days 301-330)

## Method
Chained sim from lts-m10 (copied; lts-m10 untouched), profile-pinned walks (RU prof-1a922f83…, JA prof-eb071f16…), days 301-330 from clean git worktree at HEAD so served bytes == HEAD. Fidelity selfcheck of the month helper on M10 official logs: PASS exact (ru 591/294, ja 527/300). Mechanical pass 100%: answer keys ru 2263 / ja 1922 occurrences, all accent variants 0 (CLEAN). Fresh-context pass-2: 161 chunks / 3840 items / 6 lanes (R1-R3, J1-J2, J3a/J3b), 161/161 verdict files, controller verifier (quote-verbatim + numbering + citations) → 34 claims → 23 rows, 1 FP, 10 dedup NON-rows.

## Headline 1: R-15 RE-COLLAPSE (pool depth)
RU textnew 301-330 = **229** against the 550 floor (M9 533 → M10 591 → M11 229). No starve days (days_with_new 30/30, max_starve_run 0) — the learner still gets new material daily; volume is thin (plan-new 290). ja 305. Contract rule executed: RE-ESCALATE immediately — escalation card at close. This is the second collapse inside two months; POOL-DEPTH-AUDIT-001 remains the diagnosis lane.

## Headline 2: republish-window re-proof
Published-vs-HEAD + live-surface recount (sim/exposure.json, published-archive-proof.json): RU published 0.5.6 == HEAD (957/957) so addendum-4 + е́щё + со́звон rows keep riding month 8 — gated on FIX-M10-CONTENT-RU-002, not on republish. JA: the 34 fixed M10-D rows are ZERO on the live walk (repo-side confirmed) and ride published 0.4.13 until the owner-gated republish; supply-audit 0.4.15 WIP must land first (its 6 surviving strings are in HEAD AND in the WIP — republishing the WIP without the scope extension would publish known defects — flag in republish checklist).

## Headline 3: M9-D queue gap
10 exact M9-D JA strings still served 2-3 months after ledgering (exposure hits: ほうもんしょ 29/3d, れいしゅうしょ 36/2d, ねんじ/あんしょ 25/2d, ぐちょう/がんこう 16/2d …). Root cause is a process gap (no fix lane), not a regression — carded at close (R-21).

## Journey metrics
Both packs offers 30/30; RU drill kinds review 915 / introduction 295 (units 13, max unit run 2 — WATCH unit moved to on-ramp.cyrillic-ts-ch-sh); JA review 900 / introduction 300 (units 23, max run 1 GREEN). Due accumulation continues honestly (ru +151, ja +137). Seed-window totals ru 6644 / ja 4988. Path locks ru 823/158, ja 819/203.

## ASR tail (omarchy CPU lane, ~lts-qa per M9/M10 recipe)
md5-gate PASS vs scripts.md5, pilot-20 green gates, RU full 1346 ids and JA full 1744 ids landed — landed-row verification by count + ok-rate below in gates.log (verified per contract: rows, not CHAIN_DONE).
