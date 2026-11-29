# LEARNER-REVIEW-M5-001 — residual-uncertainty manifest

Same honesty contract as M1-M4: things this audit's mechanical + fresh-agent
passes CANNOT settle. Carries the M4 manifest (R-1..R-14 in
`state/evidence/LEARNER-REVIEW-M4-001/residual-uncertainty.md`); **nothing here
is promoted silently**.

| # | Residual | M5 state | What would settle it |
|---|----------|----------|----------------------|
| R-1 | Native-speaker naturalness verdicts on RU/JA prose | Unchanged: all M5 verdicts from fresh-context AGENT lanes; still no qualified human review. | Qualified human linguistic review (REL-001 posture) |
| R-2 | Register & tone at story scale | Unchanged; M5 lanes surfaced one more greeting-calque (Хорошее утро persisted from M4 — already in FIX-M3-CONTENT-RU-002 queue), no new register classes. | Human review; owner daily-use complaints |
| R-3 | TTS narrator timbre/prosody acceptability | Unchanged; ASR re-verified month-5 subset content-match only (gates.log). | Human listening sample |
| R-4 | Level-appropriateness of ACTIVE content vs teach order | Unchanged; M5 adds on-ramp sound-name LABELS still rotating in the month-5 review strip (R-16) — label wording only, level call stays known-limit. | Teach-set sidecar audit; curriculum owner |
| R-5 | Mixed English/RU unit titles as intended design (M1 D-007) | STILL OPEN (unchanged posture) | Curriculum owner decision |
| R-6 | JA orthography convention (katakana-for-loanwords) not pinned | STILL OPEN. M5 supply fix (ja 0.4.7) added new content in BOTH styles — the cluster's served share needs re-quantification at M6, not re-litigation now. | Written convention doc + mechanical gate |
| R-7 | Contested stress variants accepted by dictionary membership | UNCHANGED posture, but see R-17: the vendored table can currently say nothing at all. | Qualified orthoepic review of the allowlist + comparative coverage |
| R-8 | Marked/unmarked RU duplicate pairs (M1 D-013) | STILL SERVED month 5 (carried; owner-intent pairs class dominates the 391 known-limit flags) | Owner intent, then a dedupe gate |
| R-9 | Far-future catalog title visibility (M1 D-003) | DECISION STILL OPEN: month-5 payload RU 823/158, JA 819/561 locked, identical first→last window | Owner visual pass on the shipped path view |
| R-10 | JA mixed-script surfaces (M2-D-005) | STILL OPEN (see R-6) | Pin surface policy; then gate |
| R-11 | JA audio acceptability flags | Posture unchanged (ja-JP human audio QA retired by owner 2026-11-06); M5 subset flags advisory | Reopen JA audio QA (owner) |
| R-12 | Review-queue backlog growth intended? | THIRD full window post-fix: due growth now +112 RU / +78 JA (was +451/+228 pinned-window inflation); rotation verified fixed 3 windows running. Growth is now honest SRS accumulation — still unjudged whether the daily budget is realistic. | Owner judgment on daily-budget realism |
| R-13 | Fresh-agent RU stress claims unreliable | RECONFIRMED HARDER: M5 lane FP 18/31 not-actionable-as-stated (12 valid / 6 FP / 12 label-class misfiles) vs M4 8/16. Controller adjudication caught all of it; raw lane files preserved. | Qualified human review (R-1) — adjudication rule stays mandatory |
| R-14 | JA coverage bound from M4 starvation | CLOSED for supply claims: ja 0.4.7 supply verified at M5 (30/30 days novelty); M4's thin-verdict bound no longer extends to month-5 quality claims. | (settled) |
| R-15 | **NEW: RU pool horizon** | RU held 287 new / 30/30 days but textnovelty decays (744→652→507 across M3→M4→M5), per-day dips to 3-7 inside rich days, path unlocks static 158 since M3. RU is ~1 month behind JA on the same wall JA hit. | Pool-depth audit before month 6 exhausts; RU content lane if confirmed |
| R-16 | **NEW: on-ramp LABEL material in month-5 review strip** | 16-unit RU rotation includes `ru.unit.on-ramp.cyrillic-*` letter-name labels at day 122+ (sound-name lesson_plan lines; wording correct, level-mix is a feel question). | Curriculum owner: age out on-ramp labels from rotation, or accept |
| R-17 | **NEW: vendored RU stress-paradigm table positions scheme CORRUPT** | `scripts/data/ru-stress-paradigm.json.gz` positions are not stress placements (вода=[[4]], дом=[[2]]). Every table-derived verdict in M4 AND run-1-M5 is suspect (M4-D-003's gate claims included); M5 external-dict adjudication independently re-confirmed the same 4 allowlist defects, so no known result flips. | Rebuild the table from the Zalizniak source (new FIX card), then re-run the allowlist gate once with a valid table |
| R-18 | **NEW: JA text-novelty sawtooth** | ja 0.4.7 supplies flat 10 items/day but textnovelty oscillates 2→67/day (batch vs trough days). Average healthy; lesson_plan density alternates visibly. | Watch at M6; content-plan tuning if the trough days read as repetition to the learner |

ASR subset results ride defect-ledger.md + gates.log. Known-limit severities in
`review/verdicts/` are this manifest's backing detail, NOT resolutions.
