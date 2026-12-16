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
