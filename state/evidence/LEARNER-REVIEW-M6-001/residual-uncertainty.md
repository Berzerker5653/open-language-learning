# LEARNER-REVIEW-M6-001 — residual-uncertainty manifest

Same honesty contract as M1-M5. Carries the M5 manifest (R-1..R-18 in
`state/evidence/LEARNER-REVIEW-M5-001/residual-uncertainty.md`); **nothing
here is promoted silently**.

| # | Residual | M6 state | What would settle it |
|---|----------|----------|----------------------|
| R-1 | Native-speaker naturalness verdicts on RU/JA prose | Unchanged: all M6 verdicts from fresh-context AGENT lanes; still no qualified human review. | Qualified human linguistic review (REL-001 posture) |
| R-2 | Register & tone at story scale | M6 adds a NEW register class: `врачи́ха` (coarse "woman doctor") served as neutral vocab, and JA `しな` (archaic/offensive) in the food cluster — register defects are findable mechanically-adjacent, but only humans guarantee the whole space. | Human review; owner daily-use complaints |
| R-3 | TTS narrator timbre/prosody acceptability | Unchanged; M6 ASR subset content-match only (gates.log). | Human listening sample |
| R-4 | Level-appropriateness of ACTIVE content vs teach order | Unchanged; M6 confirms one level defect caught mechanically-adjacent (`みばい` re-served, re-flagged). | Teach-set sidecar audit; curriculum owner |
| R-5 | Mixed English/RU unit titles as intended design (M1 D-007) | STILL OPEN (unchanged posture) | Curriculum owner decision |
| R-6 | JA orthography convention (katakana-for-loanwords) not pinned | STILL OPEN, now QUANTIFIED: 20/738 served ja text units (2.7%) carry all-hiragana loanword surfaces in M6; ~67 known-limit lane items/month park on this question. | Owner ruling → written convention doc + mechanical gate |
| R-7 | Contested stress variants accepted by dictionary membership | REOPENED NARROWLY: rebuilt-table era now separates REAL violations (я́иц, при́вычно, вы́берите — fix-confirmed) from former gate ARTIFACTS (запчасть — retired). Remaining allowlist source-dispute tokens (короче́/шире́/слаще́ class) still unadjudicated by a human orthoepist; zero served in M6. | Qualified orthoepic review of the 81-token allowlist |
| R-8 | Marked/unmarked RU duplicate pairs (M1 D-013) | STILL SERVED month 6 (carried; owner-intent pairs class still dominates known-limit flags). | Owner intent, then a dedupe gate |
| R-9 | Far-future catalog title visibility (M1 D-003) | DECISION STILL OPEN: M6 payload ru 823/158, ja 819/561, identical first→last window (static 4th month). | Owner visual pass on the shipped path view |
| R-10 | JA mixed-script surfaces (M2-D-005) | STILL OPEN (see R-6; same quantification covers it). | Pin surface policy; then gate |
| R-11 | JA audio acceptability flags | Posture unchanged (ja human audio QA retired by owner); M6 subset flags advisory. | Reopen JA audio QA (owner) |
| R-12 | Review-queue backlog growth intended? | FOURTH window post-fix: due +176 RU / +161 JA over 30 days — honest SRS accumulation at 10/day supply, rotation green 4 windows. Daily-budget realism still unjudged. | Owner judgment on daily-budget realism |
| R-13 | Fresh-agent RU stress claims unreliable | IMPROVED, NOT RESOLVED: M6 lane FP 5/31 = 16% (M5 58%, M4 50%) after rubric hardening; 2 of the 5 FPs quoted strings contradicting the raw served bytes. Controller adjudication remains mandatory. | Qualified human review (R-1) — adjudication rule stays mandatory |
| R-14 | (CLOSED at M5) | — | — |
| R-15 | RU pool horizon | REBASELINED, NOT CLOSED: textnew recovered 507→729 because 146 new contentIds landed with 0.5.4; that was a supply EVENT, not a supply LANE. Horizon question simply moved forward: what is served text novelty once this batch is consumed? | M7 trend (escalation floor <550 textnew or zero-ish runs); RU content cadence plan |
| R-16 | On-ramp LABEL material in review rotation | Unchanged: 9 of 15 RU offer-strip units are on-ramp labels (cyrillic-*/numbers/self-intro) in M6 — proportion grew as A1 units exhausted. Wording fine; aging-out is a curriculum call. | Curriculum owner: age out or accept |
| R-17 | Vendored RU stress-paradigm table corrupt | **CLOSED**: FIX-RU-STRESS-TABLE-001 shipped (65503a2e/e1b552cf) — provenance rebuild byte-identical, permanent CI invariant guard, new baseline 81/0, запчасть artifact retired. Table = corroboration authority again. | (settled; historical 156-baseline permanently retired) |
| R-18 | JA text-novelty sawtooth | PERSISTS, STABLE: troughs 2-4/day (M5 2), peak 65 (M5 67). Not deepening; no escalation per contract trigger. | Content-plan tuning if the learner experiences troughs as repetition |

NEW candidate residuals considered and NOT added: JA drill ceiling drift 12→15
(within scheduler class, no learner-visible defect yet) — watched in
experience-review instead.

ASR subset results ride defect-ledger.md + gates.log. Known-limit severities
in `review/verdicts/` are this manifest's backing detail, NOT resolutions.
