# RU-SUPPLY-AUDIT-BATCH-001R2 — round-2 repair decisions (FIX-RU-SUP4-PRON-001, 2026-12-16)

Round-1 verdicts (state/evidence/RU-SUPPLY-AUDIT-BATCH-001/verdicts.jsonl) stay read-only:
18/18 answered, 5 GOOD / 13 BAD. This dir holds the 13 re-bakes (corn ships as 2 labeled
variants => 14 queue cards) + machine evidence.

## Voice decision (owner directive 2026-12-15: male voice)
Voice matrix on BOSGAME (gate_report.jsonl, 52 rows): piper ru_RU-{ruslan,denis,dmitri}
vs kokoro-ru-v2 dima, all 13 items, production qa-asr verdict + word duration tiers.
Piper word clips confirmed garbled by reference large-v3 (ref_report.jsonl): biser,
mozol', badminton, otdgruzka are genuine espeak-G2P defects, not turbo hallucinations.
WINNER: kokoro-ru-v2 dima (male) — 13/13 after the repairs below; 8/8 sentences ratio 1.0.
The round-2 queue presents dima as the batch-voice candidate; publish decision inherits
this choice. ruslan excluded: reviewer-confirmed velar R on otgruzka (round 1).

## Engine + input decisions (agent content calls)
- Engine: kokoro-ru-v2 (RUAccent acute-aware G2P) on BOSGAME via the 2026-11-17 recipe;
  kokoro snapshot materialized at ~/kokoro-work (cp -rL; ru_g2p resolves espeak-data
  next to __file__ and HF-symlinked snapshots break it).
- Stress-mark respect proven objectively: za'mok/zamo'k heteronym renders distinct IPA.
- G2P prediction audit caught 2/8 sentence stress defects in UNMARKED engine output
  (kokoro_render_ipa.json shows them): korobke predicted korobkE, slomana predicted
  slOmana, and marked stula' double-stressed (st'u'l'a). Fixed by manual IPA injection:
  - trv03.04: spʲˈinkə stulˈa bylˈa slɐmɐˈnə.   (спинка стула́ была́ сломана́)
  - sp09.06: f kɐˈropkʲi lʲiʒˈɑl bʲˈisʲir.      (в кОробке)
  Both re-gated at reference large-v3 ratio 1.0 (ref_report.jsonl).
- mozol' final-ь: both engines' G2P folds ль->hard l (IPA mɐzˈol); reference ASR heard
  "Мозол". Fixed by manual IPA injection with explicit lʲ; two vowel-variant cards ship
  because the round-1 complaint was vowel quality itself (ASR-invisible):
  - v1 = məzˈolʲ (dictionary [məˈzolʲ]), v2 = mɐzˈolʲ (stronger orthoepic reduction).
- Word durations: native-comfort ceiling ~1.6 s (round-1 lesson) => words rendered at
  engine speed 1.25 (native length knob, NOT atempo post-processing): badminton 1.45 s,
  craft 1.25 s, shipment 1.38 s, heat 1.32 s, corn v1/v2 1.27/1.23 s. Sentences at 1.0.
- й-epenthesis systematic check (directive #7): NOT reproducible in either male engine —
  G2P IPA for soda/peresdacha show sˈoda / pʲirʲizdˈɑ with no j. The defect was
  qwen3-ono_anna-specific (the old batch voice). All 13 re-bakes IPA-verified.
- udocka 'jo' class: engine IPA ˈudəʧkə — no ё path; otdgruzka IPA ɐdɡrˈuskə, the
  velar-R was voice-specific (ruslan), dima has no such flag.
- Feed input deviating from pack text: trv03.04 fed marked text "Спи́нка стула́ была́
  сломана." then IPA-fixed (recorded above); all other inputs = manifest text verbatim.

## Reproduce exactly (BOSGAME, kokoro-ru venv)
Render model kokoro-ru-v2-dima.pth + voices/dima.pt, model(ipa, pack[len(ipa)-1], spd):
speed 1.0 sentences / 1.25 words; words+unfixed sentences IPA from RuG2P()(marked_text);
the 3 injected IPAs above; then peak-normalize to 0.70, 24 kHz mono pcm_s16le.

## Gate evidence in this dir
- gate_report.jsonl  — 52 candidate rows (4 voices x 13), turbo gate, first pass.
- ref_report.jsonl   — reference large-v3 (TV :8763) re-audit: 14 piper turbo-failures
  (confirmed real) + 8 dima speed variants + injected lines.
- piper_ipa.json / kokoro_ipa.json — G2P stress/й audit for all 26 marked+plain inputs.
- kokoro_render_ipa.json — the IPA actually fed to the renders (prediction audit source).
- texts2.json — final bake inputs (marked; стула́ fix included).

## Round-2 queue
audition_server.py (round-1 pattern, bind 0.0.0.0) --items items.json --port 8795.
Reviewer verdicts land in verdicts.jsonl (gitignored). ru 0.5.7 publish (t_55446456)
requires human GOOD on these 13 ids (corn: at least one variant GOOD); apply recipe:
copy the GOOD wavs over languages/ru-RU/media/<id>.wav, rewrite manifest rows
(synthesizer {runtime:"kokoro", model:"kokoro-ru-v2-dima", voice:"dima"} + sha/bytes/sr,
top-level notes for input deviations), then run the langpack build check + pack version
bump per PACK-VERSION-BUMP. The 5 GOOD round-1 wavs stay byte-identical, untouched.

## Round-2 verdicts banked (2026-12-16 16:05 MST, Ksenka) — 13 ids answered, count-by-id
12 GOOD / 1 BAD. corn: BOTH variants good (gate satisfied for corn). BAD: ru.sent.sup4.trv03.04
— «Ударение в словах стул и сломан неправильное» (stress wrong on стул AND сломан in the clip).
Publish gate (all 13 ids GOOD) NOT met — one re-bake card opened (trv03.04 stress injection,
kokoro-dima) + single-clip ear round before RU 0.5.7 publish. verdicts.jsonl stays local per
this dir's .gitignore; this section is the banked record.

## Round-2 CLOSE executed (2026-12-16 ~21:30 MST, controller-inline per bake-log §8)
Ear round answer: ru.sent.sup4.trv03.04 v2 re-bake GOOD no-comment 2026-12-16T21:12:37-07:00
(REBAKE verdicts.jsonl). **Gate MET: 13/13 ids GOOD.** Applied application recipe:
- Wavs copied to languages/ru-RU/media/: 12 ids from this dir (corn = corn__v1.wav; both
  variants were GOOD, pack row is the v1 id), trv03.04 from the REBAKE dir v2 ship candidate
  (sha256 2250d8056c6edc7e7da05bd2f409a956e2013faf0faa3523d239bf6facdc70a4 — named here per
  bake-log §8 step 3 for the RU-REPUBLISH-057-001 archive spot-check). The flunked R2 trv03.04
  wav was NOT copied (builder trap-pin honored). The 5 GOOD round-1 wavs untouched.
- 13 manifest rows rewritten in place: sha256/bytes/seconds from disk truth, generated
  "2026-12-16" (date-only per schema law), synthesizer per manifest precedent for the same
  engine+voice as the R4 canary rows {runtime kokoro, model kokoro-ru-v2, model_sha256
  658ae47e…db2b24, voice kokoro-ru-v2-dima} — the recipe's shorthand "kokoro-ru-v2-dima/dima"
  names the same pair; model_sha256 sourced from the canary-row precedent (no independent sha
  recorded in R2 evidence; same kokoro-ru-v2 model file). Top-level notes per row: provenance +
  input-deviation record; trv03.04 note carries the full stress adjudication citation chain;
  sp09.06 note records the render-level IPA injection (в кОробке). Non-target rows verified
  byte-identical vs HEAD; re-serialization exact; census 5912 rows == 5912 wavs; integrity
  13/13 sha match. Pack wavs are gitignored by design (.gitignore:26) — the bundle is staged
  from the working tree at publish, hence the sha naming above.
- Version: languages/ru-RU/manifest.yaml already at 0.5.7 (bumped ff18cc08, the 12-03 lane
  close) — the publish target; NO further bump applied (PACK-VERSION-BUMP-001 is the unrelated
  desktop profile-selection gap card, measured not assumed).
- Battery at close: validate_handoff --require-explicit-ledger-records PASSED (14632 files);
  langpack validate/lint/test languages/ru-RU all 0 errors; ru stress-vs-paradigm gate PASS;
  media census + row-level sha integrity as above.
- Board: t_7fdc6b23 (re-bake) + t_881e86fd (audit) completed with evidence; verdicts.jsonl
  files stay local per this dir's .gitignore — this section is the banked record.
