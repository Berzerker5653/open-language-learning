# LEARNER-REVIEW-M3-001 — residual-uncertainty manifest

Things this audit's mechanical + fresh-agent passes CANNOT settle. Per the
honesty contract these stay labeled unverified wherever the app states
content confidence (learner-facing copy, docs/18 honesty claims, release
notes). The owner cannot personally confirm language accuracy (owner
statement 2026-11-26) — the app may never claim more than this evidence
supports. Carries the M2 manifest (state/evidence/LEARNER-REVIEW-M2-001/
residual-uncertainty.md) forward; nothing here is ever promoted silently.

| # | Residual | M3 state | What would settle it |
|---|----------|----------|----------------------|
| R-1 | Native-speaker naturalness verdicts on RU/JA prose | Unchanged: all M3 verdicts came from fresh-context AGENT lanes; still no qualified human review (reviews.jsonl agent rows promote nothing) | Qualified human linguistic review (REL-001 posture) |
| R-2 | Register & tone at story scale | Unchanged; month-3 verdicts surfaced no new register complaints | Human review; owner daily-use complaints |
| R-3 | TTS narrator timbre/prosody acceptability | Unchanged; ASR re-verified month-3 subset content-match only | Human listening sample |
| R-4 | Level-appropriateness of ACTIVE content vs teach order | Unchanged; M3 instances: 2 participial-phrase grammar lines above A2 (verdict ru-003 items 56/65), unjudgeable drill fragments without task context (ja-006 #132, ja-014 #313, ja-002 #44, ja-003 #58) | Teach-set sidecar audit; curriculum owner |
| R-5 | Mixed English/RU unit titles as intended design (M1 D-007) | STILL OPEN (unchanged posture) | Curriculum owner decision |
| R-6 | JA orthography convention (katakana-for-loanwords) not pinned in a written style rule | STILL OPEN and WIDER: month-3 serves an all-hiragana loanword style cluster (べっど/きゃんぷ/ぴくにっく/こーち) and same-day アパート/あぱーと (M3-D-005) | Written convention doc + mechanical gate |
| R-7 | Contested stress variants accepted by dictionary membership | STILL OPEN; M3 adds 4 CONTESTED-FREE wrong stresses that mechanical lexicon gates miss because they are dictionary-valid strings with wrong readings (M3-D-002) — the lexicon reading field is outside stress-vs-lexeme verification today | FIX-M3-CONTENT-RU-001 fixes the rows; a reading-vs-paradigm stress gate would settle the class |
| R-8 | Marked/unmarked RU duplicate pairs (M1 D-013) | STILL SERVED month 3 (177 verdict flags) | Owner intent, then a dedupe gate |
| R-9 | Whether the far-future catalog titles should be visible at all (M1 D-003) | SHAPE CHANGED, DECISION STILL OPEN: FIX-M1-PATH-VIS-001 shipped; month-3 payload RU 823/158 locked, JA 819/747 — wall gone, but 645+ unlocked units' titles now render | Owner visual pass on the shipped path view |
| R-10 | JA mixed-script surfaces (M2-D-005) | STILL OPEN, widened (M3-D-005) | Pin surface policy; then gate |
| R-11 | JA audio acceptability flags | Posture unchanged (ja-JP human audio QA retired by owner 2026-11-06); M3 subset flags advisory only | Reopen JA audio QA (owner) |
| R-12 | Whether the review-queue backlog growth is intended SRS pressure (M3-new) | NEW: due counts grow +242..+365/30 days while the offer strip pins one unit; sim shows no learner complaint path, only a number | FIX-M3-REVIEW-QUEUE-001 engine answer + owner judgment on daily-budget realism |

ASR subset results ride defect-ledger.md M3-D-009 + gates.log. Known-limit
severities in review/verdicts/ are this manifest's backing detail, NOT
resolutions.
