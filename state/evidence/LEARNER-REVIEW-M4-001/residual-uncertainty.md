# LEARNER-REVIEW-M4-001 — residual-uncertainty manifest

Things this audit's mechanical + fresh-agent passes CANNOT settle. Per the
honesty contract these stay labeled unverified wherever the app states
content confidence (learner-facing copy, docs/18 honesty claims, release
notes). The owner cannot personally confirm language accuracy (owner
statement 2026-11-26) — the app may never claim more than this evidence
supports. Carries the M3 manifest forward; **nothing here is promoted
silently**.

| # | Residual | M4 state | What would settle it |
|---|----------|----------|----------------------|
| R-1 | Native-speaker naturalness verdicts on RU/JA prose | Unchanged: all M4 verdicts from fresh-context AGENT lanes; still no qualified human review. JA slice this month is additionally thin BECAUSE of starvation (M4-D-001) — absence of JA findings is not JA pool health. | Qualified human linguistic review (REL-001 posture) |
| R-2 | Register & tone at story scale | Unchanged; M4 lanes surfaced one greeting-calque naturalness fix (M4-D-006), no new register complaints. | Human review; owner daily-use complaints |
| R-3 | TTS narrator timbre/prosody acceptability | Unchanged; ASR re-verified month-4 subset content-match only. | Human listening sample |
| R-4 | Level-appropriateness of ACTIVE content vs teach order | Unchanged; M4: cloze fragments unjudgeable without task context; JA grammar-label lines (concessive が, ものだ/わけだ) above the month-4 band on a strict A2 reading — level calls stayed known-limit. | Teach-set sidecar audit; curriculum owner |
| R-5 | Mixed English/RU unit titles as intended design (M1 D-007) | STILL OPEN (unchanged posture) | Curriculum owner decision |
| R-6 | JA orthography convention (katakana-for-loanwords) not pinned | STILL OPEN and QUANTIFIED: served 91-120 counts ベッド0/べっど288, ニュース0/にゅーす274, アパート501/あぱーと304, etc. (M4-D-008). | Written convention doc + mechanical gate |
| R-7 | Contested stress variants accepted by dictionary membership | WIDENED two ways: (a) the vendored table lets dictionary-attested-but-non-preferred variants through (спо́рить; paper/stress variants) — SUPPORTED ≠ modern-preferred; (b) comparative forms (интересне́е/спокойне́е) are NOT in the surface table at all, so the gate cannot rule on them (M4-D-005). | Qualified orthoepic review of the allowlist + comparative coverage in the table |
| R-8 | Marked/unmarked RU duplicate pairs (M1 D-013) | STILL SERVED month 4 (314 verdict flags, 166 explicit pairs) | Owner intent, then a dedupe gate |
| R-9 | Far-future catalog title visibility (M1 D-003) | DECISION STILL OPEN: month-4 payload RU 823/158, JA 819/747 locked, identical to M3 | Owner visual pass on the shipped path view |
| R-10 | JA mixed-script surfaces (M2-D-005) | STILL OPEN, quantified on served text (M4-D-008) | Pin surface policy; then gate |
| R-11 | JA audio acceptability flags | Posture unchanged (ja-JP human audio QA retired by owner 2026-11-06); M4 subset flags advisory (0 confirmed defects, M4-D-011) | Reopen JA audio QA (owner) |
| R-12 | Whether the review-queue backlog growth is intended SRS pressure (M3-new) | STILL OPEN, third month: raw levels proven to double-count (d85bba3b replica), growth + pinned rotation persist (+451 RU/+228 JA). Unconfirmed persistence-halt class found in sim DBs (FIX-M3-REVIEW-QUEUE-001 run 1). | FIX-M3-REVIEW-QUEUE-001 fix + owner judgment on daily-budget realism |
| R-13 | NEW: fresh-agent RU stress claims are ~2/3 FP against dictionaries; model intuitions are unreliable at this axis | M4-D-012: 8/16 stress claims refuted (two lanes' proposed "fixes" were themselves wrong stresses), 12/68 verdict files carry Latin-lookalike contamination. Controller adjudication caught all of it; the RAW lane files are preserved as-is. | Qualified human review (R-1) — until then the paradigm-table adjudication rule stays mandatory. |
| R-14 | NEW: JA month-4 quality verdicts (fix=0, kl=50) describe only the 522 served items — the unseen pool depth behind the 6/day wall (M4-D-001) is unmeasured by ANY pass this month | Starvation truncated JA audit coverage structurally; no verdict file can speak for text that was never served. | FIX-M4-SUPPLY-JA-001 lands supply; M5 pass-2 sees real JA month-4-class content |

ASR subset results ride defect-ledger.md M4-D-011 + gates.log. Known-limit
severities in review/verdicts/ are this manifest's backing detail, NOT
resolutions.
