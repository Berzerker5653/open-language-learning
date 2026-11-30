# LEARNER-REVIEW-M9-001 — residual-uncertainty manifest

Same honesty contract as M1-M8. Carries the M8 manifest
(`state/evidence/LEARNER-REVIEW-M8-001/residual-uncertainty.md`); **nothing
here is promoted silently**.

| # | Residual | M9 state | What would settle it |
|---|----------|----------|----------------------|
| R-1 | Native-speaker naturalness verdicts on RU/JA prose | Unchanged: all M9 verdicts from fresh-context AGENT lanes + controller adjudication; still no qualified human review. | Qualified human linguistic review (REL-001 posture) |
| R-2 | Register & tone at story scale | Unchanged posture; M9 new classes were stress/reading/non-word/collocation + a punctuation-completion generator defect (M9-D-015) — all mechanically-adjacent; whole space stays human-guaranteed only. | Human review; owner daily-use complaints |
| R-3 | TTS narrator timbre/prosody acceptability | Unchanged; M9 ASR subset content-match only (M9-D-019/020). | Human listening sample |
| R-4 | Level-appropriateness of ACTIVE content vs teach order | Unchanged; M9 defects were reading/typo/stress/collocation classes, not level defects. | Teach-set sidecar audit; curriculum owner |
| R-5 | Mixed English/RU unit titles as intended design (M1 D-007) | STILL OPEN (unchanged posture) | Curriculum owner decision |
| R-6 | JA orthography convention (katakana-for-loanwords) not pinned | STILL OPEN, **fourth quantification: 21/3590 served units (0.6%)** — lowest of four months (0.9/0.8/1.1%). Rotation-dependent; still only an owner ruling gates it. | Owner ruling → written convention doc + mechanical gate |
| R-7 | Contested stress variants accepted by dictionary membership | **ROTATION RETURNED, as predicted**: короче́ 31/7d + слаще́ 28/8d served again after ZERO in M8 (worst хо́лодное 68/30d). FIX-M3-CONTENT-RU-002 shipped repo-side 2026-11-30 (allowlist program complete 156→0) — learner-side visibility clears at the republish window. Still unjudged by a human orthoepist for the historical dispute set. | Qualified orthoepic review of the verified.jsonl dispute archive |
| R-8 | Marked/unmarked RU duplicate pairs (M1 D-013) | STILL SERVED month 9 — dominant known-limit class in M9 lanes (~300 verdicts reclassified into it). | Owner intent, then a dedupe gate |
| R-9 | Far-future catalog title visibility (M1 D-003) | DECISION STILL OPEN: M9 payload ru 823/158, ja 819/561, identical first→last window (static **7th** month). | Owner visual pass on the shipped path view |
| R-10 | JA mixed-script surfaces (M2-D-005) | STILL OPEN (see R-6; same quantification covers it). | Pin surface policy; then gate |
| R-11 | JA audio acceptability flags | Posture unchanged (ja human audio QA retired by owner); M9 subset flags advisory (7.6% stable band; several = audio of the fixed wrong-reading rows, corroborating the defect). | Reopen JA audio QA (owner) |
| R-12 | Review-queue backlog growth intended? | SEVENTH window: due +122 RU (1072→1194) / +161 JA (1137→1298) — honest SRS accumulation at 10/day supply; RU strip green 7 windows, ja first 2-run (watch). Daily-budget realism still unjudged. | Owner judgment on daily-budget realism |
| R-13 | Fresh-agent RU stress claims unreliable | **3.6% FP (1/28)** — M8 was 0/25, M7 39%: small-n months make the rate noisy; the dismissed claim was a RU *grammar* claim with a wrong government rule, not a stress-table FP — the stress-claim discipline held (0 wrong-table claims). Adjudication rule stays mandatory. | Qualified human review (R-1) remains the terminal fix |
| R-14 | (CLOSED at M5) | — | — |
| R-15 | RU pool horizon | **ESCALATED: 533 < 550 FLOOR** (M8 663, M7 703, M6 729; -130 step, third declining month, no supply batch). Zero-day runs still none, but the trigger word is BREACHED. POOL-DEPTH-AUDIT-001 opened (with the ja-side below-band trigger folded in: same supply-cadence question). | Pool-depth audit outcome + RU content cadence plan |
| R-16 | On-ramp LABEL material in review rotation | **MOVED, JA SIDE RESOLVED**: first deterministic window shows the shipped ORTH aging gate works for ja (ja.orth.* max 2x vs M8 hira.rya 14x, same pack). **RU side open**: ru.orth.cyrillic.z 27x and rising (M8 18) — needs a deterministic read of gate-vs-RU-tile mastery; STRIP aging-out still unjudged (RU strip still 11/14 labels). | Curriculum owner: read RU tile mastery vs gate; age strip labels out or accept |
| R-17 | Vendored RU stress-paradigm table corrupt | CLOSED (unchanged): table = corroboration authority; M9 adjudication again enforced placement citations controller-side (byte-exact re-verify of Вечерóм → table [[2]]) and refuted one lane grammar rule. | (settled) |
| R-18 | JA text-novelty sawtooth | **ESCALATED: troughs 0,0,1,1 — BELOW the 2-3 band** (was 2-3 for four months), and newitems_nonreview throttled to 6-8/day days 266-270 — first sign the ja queue itself runs short, not just the rotation. Contract trigger met; folded into POOL-DEPTH-AUDIT-001. | Content-plan tuning / ja supply cadence |

NEW candidate residuals considered and NOT added: (a) the ja strip
first-ever max_run 2 — single event, no class, watch in M10; (b) the M9
punctuation-missing class (M9-D-015) is a defect with a fix lane, not a
residual.

ASR subset results ride defect-ledger.md M9-D-019/020 + gates.log ASR
section (chain COMPLETED 2026-11-30: ru 1182/1183 ok — single flag = already-
dispositioned class, double-audited; ja 1556/1684 ok, stable band, no ja
lane per owner policy). Known-limit severities in `review/verdicts/` are
this manifest's backing detail, NOT resolutions.
