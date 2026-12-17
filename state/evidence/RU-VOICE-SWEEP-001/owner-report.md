# RU-VOICE-SWEEP-001 — P3 Owner Report

Generated 2026-12-17 (MST), run 3. Evidence-only card: NO re-bakes, NO manifest/media/lexicon changes from this card. P4 (re-bake + stratified ear sample) is a future card requiring owner sign-off on this report.

## Verdict (one paragraph)

The 5,897-clip old-voice population was screened with calibrated machine screens (S1 garble, S2 duration, S3 espeak proxy, S4 stress map) plus the citation gate. Result: **456 HARD flags (7.7%)**, **420 BORDER (7.1%)**, **5,021 CLEAN (85.1%)**. Calibration held at population scale: precision 1.0 on the labeled set, zero false flags on the 5 ear-approved GOODs (all 5 re-verified CLEAN in the population run — constraint 3 satisfied). The one stress-flag claim that reached the citation gate (p14 стои́т) was **REFUTED** by citation — no text defect, no fix card, no re-bake. Nothing is queued for auto-rebake. If the owner approves P4, the targeted re-bake set is 456 clips (dima), with ~446 clips of ear sampling first per doctrine; full normalization (all 5,897) remains the deferred owner option at ~13x the volume.

## 1. Population and screens (recap)

- Census: 5,912 rows total; old-voice population **5,897** = qwen3-tts 4,511 (ono_anna 4,509 + serena 1 + baya 1) + piper 1,371 (ruslan 1,095, irina 265, denis 6, dmitri 5) + silero 15 (14 `silero-tts` runtime + 1 `silero`). Kokoro-dima 15 rows excluded (already the standing voice).
- Bucket-label note (disclosed): the tier script's screen mapper keyed on the runtime string, so the 14 `silero-tts` rows landed in a `?` screen bucket and the 1 `silero` row in `C-silero`. Totals reconcile (5,897; missing 0, malformed 0, duplicate keys 0 — tier-summary.json `reconciles: true`). The 3 HARD flags in `?` are real flags on silero-era clips.
- Screens: S1 (ASR word-level garble, turbo pass over all 5,897 on BOSGAME), S2 (duration cap), S3 (espeak-G2P stress proxy, piper rows), S4 (stress-map tiering vs Zalizniak table + whitelist v2).

## 2. Calibration (measured, P1 — full detail in calibration-report.md)

- Labeled set (builder-corrected inventory): 16 known-bad audio + 21 known-good audio; phrasing-only verdicts excluded from audio metrics (structural blind spot disclosed); machine-ASR file excluded (circularity).
- **S1 HARD tier: bad recall 62.5% (10/16), good FP 0/21, precision 1.0. HARD+BORDER: recall 75% (12/16), FP 0/21.**
- The 4 misses are STRUCTURALLY machine-invisible classes, disclosed not papered over: vowel-quality (corn/мозоль — ASR hears the correct word), timbre (wb05.06 «Пациент» — whisper transcription perfect), velar-R/картавит (shipment — ASR-invisible), stress (trv03.04 R2 — ASR stress-blind per doctrine floor). No threshold tuning can catch these; they need ear sampling.
- S2 duration: 0 flags on the calibration set (prospective guard; no duration-defective labeled samples exist).
- S3 espeak proxy: disclosed LOW-CONFIDENCE (system espeak-ng 1.52 diverges from piper's actual rendering — ˈutrʌm vs piper's 2nd-syllable утром). Primary piper screen = S1 + reference large-v3 confirmation (constraint 2b).
- Constraint-3 positive controls: 0/21 known-good flagged at HARD+BORDER in calibration; all 5 R1 old-voice GOODs CLEAN (re-verified against the population run, §5).

## 3. Population flags by class x voice (tier-summary.json + tiered join)

Row tiers (5,897 total):

| screen | total | HARD | BORDER | CLEAN |
|---|---|---|---|---|
| A-qwen3 | 4,511 | 381 | 294 | 3,836 |
| B-piper | 1,371 | 72 | 126 | 1,173 |
| ? (silero-tts runtime) | 14 | 3 | 0 | 11 |
| C-silero | 1 | 0 | 0 | 1 |
| **total** | **5,897** | **456** | **420** | **5,021** |

HARD flag trigger classes (a row can carry multiple triggers; counts over the 456):

| trigger | count | where |
|---|---|---|
| min_word_ratio < 0.75 (garble-class) | 210 | qwen3 179+1, piper 31, ? 1 |
| strong internal insertion (epenthesis/garble) | 187 | qwen3 161, piper 25, ? 1 |
| strong internal deletion (truncation/garble) | 85 | qwen3 66, piper 19 |
| weak insertion + low ratio | 2 | qwen3 2 |
| prod-gate reason | 1 | ? (baya) |

By voice (HARD/BORDER): ono_anna 380/294; ruslan 58/106; irina 12/15; denis 1/3; dmitri 1/2; baya(?) 2/0; xenia(?) 1/0; serena 1/0.

Example HARD flags (raw per-row evidence in s1s2-population-tiered.jsonl):

- ru.contrast.voicing.gk-0 (qwen3|ono_anna): «год» -> heard «Гоот!» (ins-strong, r=0.857) — the R1 й-epenthesis/garble class.
- ru.lex.argue.debaty (qwen3|ono_anna): «дебаты» -> «Де-ба-ты.» (r=0.444).
- ru.lex.argue4.nazhim (piper|ruslan): «нажим» -> «Ножи.» (r=0.667) — espeak-G2P garble class.
- ru.lex.study2.cep (?|xenia, silero): «цепь» -> «Сек» (r=0.25) — the known soft-sign failure class.
- ru.lex.wellbeing.bol (?|baya, silero): «боль» -> «Боли» (r=0.75) — the known kokoro/silero боль class.

S2 duration flags over the whole population: **1** — ru.sent.a1.kot-doma.u005 (qwen3|ono_anna; otherwise CLEAN tier, minwr 1.0; heard «Кошка... Мой друг, правда...» — pause/ellipses delivery). Prospective-guard class; ear-optional.

## 4. Piper reference confirmation (constraint 2b)

All 72 turbo-HARD piper rows re-transcribed with reference large-v3 on BOSGAME (workers 4, ~3.1 s/row measured):

- **CONFIRMED 47** — reference agrees the garble is real (strongest re-bake candidates; e.g. ru.lex.argue2.pogreshnost «погрешность» ins-strong on BOTH models).
- **BORDER_ON_REF 4** — reference moved them to the borderline band; ear check, not auto-rebake.
- **TURBO_ONLY 21** — reference did NOT confirm; turbo-only flag. Ear check before any re-bake (these are the likeliest false positives; calibration precision says trust the tier, doctrine says ear first).
- REF_ERROR 0.
- R2 positive controls (бисер/мазоль/бадминтон/отгруз): **0 control hits** — those R2-era clip ids are not present in the current old-voice population (census text search over all 5,897 rows: no matches). The confirmation subset therefore ran on the 72 hard rows alone. Honest disclosure: the proven-G2P-defect controls could not be re-validated inside this population.

## 5. Constraint 3 — ear-approved GOODs (population re-verification)

All 5 R1 ear-approved GOOD clips re-checked against the population tiered run:

| id | screen/voice | tier | minwr |
|---|---|---|---|
| ru.sent.sup4.srv04.03 | A-qwen3/ono_anna | CLEAN | 1.0 |
| ru.lex.sup4.sp09.campfire | B-piper/irina | CLEAN | 0.875 |
| ru.lex.sup4.instr9.furniture | B-piper/ruslan | CLEAN | 1.0 |
| ru.lex.sup4.ps09.signal | B-piper/ruslan | CLEAN | 0.952 |
| ru.lex.sup4.ws09.graduate | B-piper/ruslan | CLEAN | 1.0 |

**0/5 flagged. Nothing queued for auto-rebake.** All 5 are additionally queued for a sampled re-check in the ear-sampling queue (belt-and-braces per constraint 3: sampled ear re-check, never a silent re-bake).

## 6. Citation gate (constraint 1 hard gate) + p14 correction

Batch 1 (citations-batch1.jsonl; 99 priority forms; ru.wiktionary API + table explain() + sidecar; URL + fetched_at recorded per flag):

- **Resolved 47/99 (47.5%).** By class: S3 risk tokens **21/21** (all heteronym readings recorded: замок [за́мок|замо́к], опера [о́пера|опера́], творог, потом, писать [пи́сать|писа́ть], носки, договор, пережитое...); citation-tier priority 25/75; p14-marked 1/3.
- **p14 стои́т: CLAIM REFUTED by citation** (correction C1 in calibration-report.md, dated, original kept visible). The S4 "mark-table-mismatch" finding was the known class-(c) table artifact: Zalizniak never prints verb personal forms, so the table string carries only the COST headword стОит [3]; the STANDING стои́т [4] is attested on the ru.wiktionary homograph page (source recorded). **The manifest text is correct as served: no text defect, no fix card, no re-bake.** This is constraint 1's hard gate working as designed — the prediction written in P1 was refuted by the gate before it could manufacture a fix round.
- Unresolved 52: 44 no-attestation + 6 fetch-errors (антенну, вокзала, кухне, принёс, соседа, билета — retry candidates) + 2 p14 tokens (Сто́л, ко́мнате — common nouns, wiktionary form pages absent).
- **Citation-tier backlog after batch 1: 1,058 unique forms / 1,285 token instances** (of 1,083 unique / 1,370 instances total; priority set covered the top-75 forms). Characterization of the top-50 unresolved (backlog-top50-pos.json, pymorphy3 POS scan): **29 VERB, 19 NOUN, 2 ADJF**. The verb share is the same class-(c) territory as p14 — high-frequency verb personal/past forms (сказал x8, рассказал x7, смеялись x6, нашёл x5, пришлось x5...) that the headword table structurally cannot attest and that carry stable, low-risk stress. The genuine heteronym-risk tokens (S3's 21) are ALL resolved. Remaining citation work is mostly low-yield for re-bake decisions; gramota paradigm pages are the named fallback for the noun/adj forms.

## 7. Ear-sampling queue (report only — ear-sampling-queue.jsonl, 496 entries)

Per the run-3 recipe: BORDER tier rows (420) + TURBO_ONLY unconfirmed piper rows (21) + top-50 unresolved high-frequency citation forms (50) + sampled re-check of the 5 R1 ear-approved GOODs (5). The queue prioritizes human attention; it never approves (doctrine floor).

## 8. Cost if all flags were acted on (estimates, assumptions labeled)

- **Re-bake volume: 456 clips** (the HARD queue) re-baked in dima. Highest-confidence core: the 47 reference-CONFIRMED piper garbles. The 25 reference-unconfirmed piper rows (TURBO_ONLY 21 + BORDER_ON_REF 4) should pass an ear check first. Machine time: the dima/kokoro bake rate is NOT measured in this campaign's evidence — per pilot-before-marathon doctrine, P4 must measure it on a 1-clip smoke before quoting an ETA. (Reference point only, labeled as a different engine's measured rate: qwen3 re-bakes ran ~10-20 s/clip on the bake box in the R2-era repair campaign; 456 clips at that order would be ~1.5-2.5 h.)
- **Ear spend: ~446 clips** (BORDER 420 + TURBO_ONLY 21 + R1 re-check 5). Observed round sizes on this project: R1 = 18 verdicts/round, R2 = 14. At that pace the queue is **~25-32 audition rounds**. Per-clip ear time is the reviewer's pace — not measured here, not invented.
- **Text-side: 1,058-form citation backlog** — no re-bake without adjudication; mostly verb personal forms (class-c, low risk). Gramota paradigm pages for the 21 noun/adj forms in the top-50; native adjudication for anything that survives.
- **Full normalization option (owner-deferred): 5,897 clips in dima ≈ 13x the targeted volume**, plus a full re-gate (~5,900 clips; the turbo pass measured ~24.6 rows/min on BOSGAME 8 workers ≈ 4 h) and full ear verification. Not recommended as a default; the sweep exists precisely to avoid it.

## 9. Recommendation

1. **Hold the bulk-rebake decision as made** (sweep-first). The population is 85.1% machine-clean; the flagged 14.9% concentrates in garble/epenthesis classes that dima does not reproduce (R2 forensics: й-epenthesis is qwen3-specific).
2. **If the owner approves P4:** scope = the 456 HARD clips in dima, with doctrine-floor ear verification first — stratified ear sample of the HARD queue (confirmed-bad -> re-bake; reference-unconfirmed 25 -> ear decides), then re-bake, re-gate, and a stratified ear sample of the re-baked output. Expected ear spend ~25-32 rounds at observed round sizes; machine ETA to be measured by a P4 pilot clip.
3. **BORDER 420 + TURBO_ONLY 21:** ear-sampling queue only (ear-sampling-queue.jsonl). Never auto-rebake.
4. **Citation backlog:** text-side only; gramota paradigm pages for non-verb forms; the verb-heavy top-50 is class-(c) territory — no action unless a native ear objects.
5. **The 4 machine-invisible defect classes** (vowel-quality, timbre, velar-R, stress) are not addressable by any machine screen — if the owner wants them covered, the only lever is a broader ear sample, which is an owner resourcing decision.

## 10. What this card did NOT do

- No re-bakes (P4 is a future card, owner-gated).
- No manifest/media/lexicon/ROADMAP/task-state changes — evidence-only commits (4f1c849d, 9700f970, this one).
- No screen re-tuning against population data (P1-frozen thresholds ran verbatim; population-tier.py is a verbatim copy of calibrate.py).
- No auto-approval of anything: every flag routes to human attention or citation resolution, per doctrine floor.

## Run-3 verification log

- CHAIN-STATUS=DONE (marker [2026-12-17 02:22:27 -0700]); s1s2-population.jsonl wc -l = 5,897; tier-summary reconciles=true, missing_keys=0, malformed_lines=0, duplicate_keys=0.
- Chain outputs pulled from BOSGAME ~/lts-qa/sweep/ into this evidence dir (tiered join, tier-summary, piper-confirm artifacts, chain.log). Raw per-row turbo evidence stays on BOSGAME per the run-2 handoff.
- Gaming gate checked clear at run start. Sibling WIP in the tree (ux-live-walk.py, WORD-TIMING-001, ADVERSARIAL-UX dirs) untouched — only this card's evidence paths staged.
