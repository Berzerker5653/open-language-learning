# LEARNER-REVIEW-M8-001 — residual-uncertainty manifest

Same honesty contract as M1-M7. Carries the M7 manifest
(`state/evidence/LEARNER-REVIEW-M7-001/residual-uncertainty.md`); **nothing
here is promoted silently**.

| # | Residual | M8 state | What would settle it |
|---|----------|----------|----------------------|
| R-1 | Native-speaker naturalness verdicts on RU/JA prose | Unchanged: all M8 verdicts from fresh-context AGENT lanes + controller adjudication; still no qualified human review. | Qualified human linguistic review (REL-001 posture) |
| R-2 | Register & tone at story scale | Unchanged posture; M8 found one controller-judged foreigner-talk coinage (M8-D-015 コーヒーは国がありますか) + one RU template ungrammaticality (M8-D-002) — both mechanically-adjacent classes; the whole space stays human-guaranteed only. | Human review; owner daily-use complaints |
| R-3 | TTS narrator timbre/prosody acceptability | Unchanged; M8 ASR subset content-match only (gates.log). | Human listening sample |
| R-4 | Level-appropriateness of ACTIVE content vs teach order | Unchanged; M8 defects were reading/typo/stress classes, not level defects. | Teach-set sidecar audit; curriculum owner |
| R-5 | Mixed English/RU unit titles as intended design (M1 D-007) | STILL OPEN (unchanged posture) | Curriculum owner decision |
| R-6 | JA orthography convention (katakana-for-loanwords) not pinned | STILL OPEN, third quantification: **37/3472 served units (1.1%)** in M8 (M7 25/3139 = 0.8%, M6 24/2712 = 0.9%). Stable, small, slightly up on a bigger base — the number is now well-conditioned; owner ruling is the only gate. ますーじ (M8-D-019) verified as a pack MISSPELLING, deliberately NOT counted into this policy class. | Owner ruling → written convention doc + mechanical gate |
| R-7 | Contested stress variants accepted by dictionary membership | IMPROVED, NOT RESOLVED: R-7 dispute tokens короче́/слаще́ served **ZERO** this month (were 25 hits each in M7) — rotation-dependent, so learner visibility returns on a later month's draw; still unjudged by a human orthoepist. | Qualified orthoepic review of the verified.jsonl/allowlist dispute set |
| R-8 | Marked/unmarked RU duplicate pairs (M1 D-013) | STILL SERVED month 8 (no new lane claims reclassified into this class this month; carried posture unchanged). | Owner intent, then a dedupe gate |
| R-9 | Far-future catalog title visibility (M1 D-003) | DECISION STILL OPEN: M8 payload ru 823/158, ja 819/561, identical first→last window (static **6th** month). | Owner visual pass on the shipped path view |
| R-10 | JA mixed-script surfaces (M2-D-005) | STILL OPEN (see R-6; same quantification covers it). | Pin surface policy; then gate |
| R-11 | JA audio acceptability flags | Posture unchanged (ja human audio QA retired by owner); M8 subset flags advisory. | Reopen JA audio QA (owner) |
| R-12 | Review-queue backlog growth intended? | SIXTH window post-fix: due +147 RU / +170 JA over 30 days (ru 921→1068, ja 960→1130) — honest SRS accumulation at 10/day supply, rotation green 6 windows. Daily-budget realism still unjudged. | Owner judgment on daily-budget realism |
| R-13 | Fresh-agent RU stress claims unreliable | **MATERIALLY IMPROVED this month**: M8 lane FP **0/25 = 0%** (M7 39%, M6 16%, M5 58%, M4 50%) with quote integrity 25/25 verbatim-in-raw-bytes. Attribution: the M8 rubric hardening (cite Zalizniak placement number; paste jmdict entry; claims quoting absent strings auto-FP), not a model change — discipline remains mandatory and one month of 0% is not a trend. | Qualified human review (R-1) remains the terminal fix; adjudication rule stays mandatory |
| R-14 | (CLOSED at M5) | — | — |
| R-15 | RU pool horizon | HOLDING, second declining month: textnew 663 (M7 703, M6 729) vs floor 550, zero zero-day runs (min-day 7), no new supply batch consumed. Trend note for the owner: two consecutive -40/-26 steps with no supply landing puts a third similar month inside the floor band. Structural question unchanged: novelty rests on episodic supply batches, not a lane. | M9 trend (escalation floor <550 or zero-ish runs); RU content cadence plan |
| R-16 | On-ramp LABEL material in review rotation | MOVED AGAIN: drill aging shipped; M8 shows **ja.orth.hira.rya still repeated 14x** (below the aging gate's Independent+ mastery bar in the sim's growth model — expected under the shipped semantics, first deterministic window is M9). RU strip still label-heavy (11/14 offer units on-ramp); STRIP aging-out still unjudged by curriculum. | Curriculum owner: age strip labels out too, or accept; M9 observation of the shipped gate |
| R-17 | Vendored RU stress-paradigm table corrupt | CLOSED (unchanged): table = corroboration authority; M8 adjudication enforced table-placement citations (and refuted one M7 spotcheck that had cited jmdict loosely — のうほうしょ). | (settled) |
| R-18 | JA text-novelty sawtooth | PERSISTS at the old band: troughs min 2 x2 days (M7 3; M5 2, M6 2 — band is 2-3), peak 106 (M7 56). Not deepening below band; no escalation per contract trigger. | Content-plan tuning if the learner experiences troughs as repetition |

NEW candidate residuals considered and NOT added: (a) the M7→M8 drill-
ceiling jump (ja 6→22) is pack-state-confounded (old-pack vs 0.4.10 walk) —
recorded in experience-review as non-comparable, no residual; (b) legacy
item-id `ja.lex.city.shina` naming after the しな→チャーハン fix is an id
hygiene trivia, not a learner-facing residual.

ASR subset results ride defect-ledger.md M8-D-025/026 + gates.log ASR
section (chain COMPLETED 2026-11-30: ru 1208/1211 ok, ja 1438/1552 ok; no
stable garbles; two duration-suspect RU sentences queued to RU-ASR-REPAIR-001;
two ru_reduce_rescue rows awaiting native spot-review). Known-limit severities in
`review/verdicts/` are this manifest's backing detail, NOT resolutions.
