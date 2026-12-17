# RU-VOICE-SWEEP-001 — P1 Calibration Report

Generated 2026-12-16 (MST). Screens S1/S2 calibrated on BOSGAME (whisper.cpp turbo, CPU-pinned, 8 workers); text-side S3/S4 on GamingPC.

## Calibration set (measured from disk, per builder's correction)

- 39 human verdicts + 2 stress-pair entries; the 2 stress-pair wavs duplicate R2-dima trv03.04 (bad) and v2-rebake trv03.04 (good) -> 39 unique audios.
- Known-bad AUDIO: 16 (R1 13 + round-3 canary 2 + trv03.04 R2 1).
- Known-good AUDIO: 21 (R1 old-voice 5 = constraint-3 positive controls + dima-era 16).
- Phrasing-excluded: 2 (round-4 p34A/p34G — audio explicitly correct; structural blind spot disclosed).
- EXCLUDED from calibration (circularity): bulk-piper-verdicts.jsonl (machine ASR, not human).

## S1 (ASR word-level garble) + S2 (duration) — measured

- HARD tier: bad recall 0.625 (10/16), good FP 0/21, precision 1.0
- HARD+BORDER: bad recall 0.75 (12/16), good FP 0/21, precision 1.0
- S2 duration flags on calibration set: 0 (prospective guard; no duration-defective samples exist in the labeled set)

Per screen:

- A-qwen3: bad=14 (HARD 10, BORDER 2, CLEAN 2), good=1, good-flagged=0
- B-piper: bad=1 (HARD 0, BORDER 0, CLEAN 1), good=4, good-flagged=0
- D-dima: bad=1 (HARD 0, BORDER 0, CLEAN 1), good=16, good-flagged=0

### Bad clips NOT flagged (machine-invisible classes — disclosed, not papered over)

- R1-old-voice::ru.lex.sup4.wb05.corn: min_word_ratio=1.0 — Первая гласная в этом слове произносится как 'а'
- R1-old-voice::ru.sent.sup4.wb05.06: min_word_ratio=1.0 — Пациент произнесено неправильно 
- R1-old-voice::ru.lex.sup4.srv04.shipment: min_word_ratio=1.0 — Р произнесено неправильно. Голос картавит
- R2-dima::ru.sent.sup4.trv03.04: min_word_ratio=1.0 —  Ударение в словах стул и сломан непраильное

Class breakdown of the 4 misses: vowel-quality (corn/мозоль — ASR hears correct word), timbre («Пациент» wb05.06 — whisper transcription PERFECT, defect inaudible to ASR), velar-R/картавит (shipment — ASR-invisible), stress (trv03.04 R2 — ASR is stress-blind per doctrine floor). These classes cannot be prioritized by S1/S2; they need ear sampling or the audio-side stress probe (below).

### Insertion-rule refinement (measured)

- Initial rule flagged ps09.signal (R1 GOOD, piper): heard «Сигнальные» = word-final +ɪ morphology artifact (edge-only extra, ratio 0.952) -> FALSE POSITIVE.
- Refined: internal extras strong; edge-only extras weak unless ratio < 0.85.
- True positives kept: craft +o (0.933), sp09.01 +ё-class, sp09.06, ps09.05, p36-new Открытый +s (0.941) / утром +j (0.833) — all internal.

## S3 (espeak-G2P stress proxy, piper) — disclosed proxy, measured

- Piper rows: 1371; token stats: {"agree": 1177, "table-miss": 176, "stress-mismatch": 22, "mapping-uncertain": 9}
- Unique risk tokens: 21 (top: замок, опера, сметана, творог, один, потом, метод, писать)
- Divergence disclosed: system espeak-ng 1.52 predicts ˈutrʌm for утром while piper rendered second-syllable stress (canary evidence) -> S3 is a LOW-CONFIDENCE lexeme risk list (heteronyms замок/опера/договор surface correctly), NOT a rendering-defect predictor. Primary piper screen per constraint 2(b) is S1 + reference-large-v3 confirmation on the population run.

## S4 (stress-tier adjudication map) — measured on the full 5,897 population

- Row tiers: {"dict-known-risk": 3390, "whitelisted-only": 220, "mark-verified": 1493, "citation-tier": 793, "mark-table-mismatch": 1}
- Citation tier: 793 rows / 1083 unique forms / 1370 instances (after whitelist v2: 455 tokens; indeclinables included as citation candidates).
- Mark-table-mismatch: 1 row — FINDING: ru.sent.cp.p14 manifest text «Сто́л стои́т в классной ко́мнате.» declares стои́т (pos 4); the only attested reading is стОит (pos 3). Text-mark defect; citation gate confirms; fix is a future card (this card is evidence-only).
- Whitelist v2 measured: monosyllable rule + first-parse function POS + Apro pronominal + curated atonic; v1's strict all-parses rule whitelisted only 34 tokens and missed в/мы/у/с/было (card-named examples). Mark-aware tokenizer fix: v1 split «ве́село» into «ве»+«село» (U+0301 not in [а-яё]) corrupting every marked row.

### Audio-side stress probe (trv03.04 pair) — feasibility evidence, scope-limited

- Known pair measured earlier (stressprobe-results.json + forensics): correct final-stress render (v2, ear-GOOD) energy-argmax frac 0.038 vs wrong-stress render 0.238 in the last-word region; forensic waveform correlation 0.9952 ties the R2-bad wav to the r2_literal_A IPA render.
- A real acoustic stress signal EXISTS for this pair, but generalizing it to the population needs per-clip word-region alignment — out of scope here. Population stress screening = text-side S4 + citation gate (constraint 1 hard gate).

## Constraint-3 positive controls (R1 ear-approved GOODs)

- 0/21 known-good audio flagged at HARD+BORDER. The 5 R1 old-voice GOODs (srv04.03 qwen3 + campfire/furniture/signal/graduate piper) all CLEAN. No ear-approved clip is queued for auto-rebake; any population flag on an R1-GOOD id routes to sampled ear re-check, never silent re-bake.

## Threshold decisions (for the population run)

- HARD: min_word_ratio < 0.75 OR strong insertion/deletion OR prod_reasons OR prod MISMATCH -> re-bake candidate queue (ear sampling first per constraint 3/6).
- BORDER: 0.75 <= min_word_ratio < 0.85 -> ear sampling tier.
- CLEAN: no action; recorded with signals for audit.
- Piper population: S1-flagged rows get reference-large-v3 confirmation (constraint 2b; TV box MC-occupied tonight -> large-v3 downloaded to BOSGAME, 3,095,033,483 bytes, confirmation pass runs there).

## Caveats

- Small n: 16 bad / 21 good. Rates are indicative, not population-grade. The 4 missed classes are structural (ASR-invisible), not threshold-tunable.
- Whisper nondeterminism: single pass per clip; population run keeps raw heard text for audit.
- Round-3 p34/p36 identity: sha256 mismatch vs piper-ruslan STRESSDEFECT wavs resolved by canary notes (run-1: round-3 takes were qwen3 re-bakes, d9c67e74/df9a379e; STRESSDEFECT wavs are the ORIGINAL piper clips).

---

## CORRECTIONS (appended 2026-12-16 ~23:05 MST by run 2 — original text kept visible, not rewritten)

**C1. The S4 mark-table-mismatch FINDING on ru.sent.cp.p14 ("Text-mark defect; citation gate confirms; fix is a future card") is REFUTED by the citation gate — no text defect, no fix card, no re-bake.**

The citation gate (citation-gate.py -> citations-batch1.jsonl / citations-summary.json; ru.wiktionary.org API fetched 2026-12-16) adjudicated the flagged mark стои́т (base стоит, placement [4]): explain() verdict UNVERIFIABLE_VERB_PERSONAL_FORM — the documented known class (c). Zalizniak never prints verb personal forms as surfaces, so the string `стоит` carries only the COST verb headword (стОит [3]); the STANDING стои́т [4] is a personal form the table never prints. The same misreading is on record having manufactured 2 false month-12 fix claims, both on this word (check-ru-stress-paradigm.py `unverifiable_verb` + `explain` docstrings; AUDIT-RU-STRESS-TABLE-001). The ru.wiktionary homograph page (https://ru.wiktionary.org/wiki/стоит, `{{Омонимы|ru|2|омографы=1}}`) attests BOTH readings — сто́ит [3] and стои́т [4] — source recorded per flag. Verdict: the p14 manifest text is CORRECT as served (standing sense). The mark-table-mismatch tier count (1 row) is a table-scope artifact, not a content defect. The P1 sentence "citation gate confirms" was a prediction written before the gate ran; the gate ran in run 2 and refuted it. This is exactly why constraint 1 makes the citation path a HARD GATE before any stress flag can trigger a re-bake recommendation.
