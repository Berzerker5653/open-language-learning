# FIX-M5-CONTENT-JA-001 — lane report (9 M5 JA defect rows)

Card: FIX-M5-CONTENT-JA-001 (board t_23312bfb). Origin: LEARNER-REVIEW-M5-001
M5-D-005. Data lane only; publishing owner-gated (pack bumped to 0.4.8 in-tree,
catalog untouched).

## Row dispositions

| # | M5 claim | Disposition | Where |
|---|----------|-------------|-------|
| 1 | 409 きいて ならいます (te-form combo) | FIXED — recast 「きいて おぼえます。」 (verdict's primary suggestion); cloze target moved to おぼえます | ja.sent.learn-by-listening |
| 2 | 504 bare mora ぎゃ day-131 drill | KNOWN-LIMIT — engine-designed on-ramp orthography-recognition review drill, not a data defect (see §ぎゃ below); follow-up card created | ja.orth.hira.gya (unchanged) |
| 3 | 513 見舞い read みばい | FIXED — みまい (jmdict 見舞い = get-well call); old gloss "surveillance camera" was itself wrong, corrected to "get-well visit". Audio kept: みまい/みばい mora-identical (§mibai) | ja.lex.city.mibai |
| 4 | 517 post-office deliver-address | FIXED — 「やくばで じゅうしょを かきます。」 (verdict's primary recast); gloss updated | ja.sent.report-address |
| 5 | 734 あっぷ for "app" | FIXED — アプリ (romaji apuri). NOTE: duplicate surface with ja.lex.health3.appu (also "app") recorded for the owner dedupe decision (M5-D-012 class) | ja.lex.communication.app |
| 6 | 744 めっせー truncated | ALREADY-CLEAN — stored row is the complete hiragana loanword めっせーじ; M5 ASR heard メッセージ ratio 1.0; truncated spelling confirmed absent from pack (grep below) | ja.lex.communication.messeji (note-only) |
| 7 | 783 いんとねーしょん | FIXED per contract surface directive, with recorded adjudication: the claim's premise ("no standard word") misread the gloss — the row IS standard "intonation" (ASR heard イントネーション 1.0). Contract prescribed インターナショナル; shipped that (katakana form+reading, gloss international) to honor the frozen contract; the intonation lesson gap rides follow-up card JA-INTONATION-LESSON-001 | ja.lex.communication.intoneeshon |
| 8 | 788 せいおん label | FIXED — row replaced by はつおん "pronunciation". The はつおん lexeme ALREADY existed as ja.lex.communication.hatsuon, so the defective seion row was DELETED and unit 166-sounds refs repointed to the existing row (first attempt renamed into a duplicate id; the dedupe landed in the controller run-2 pass (see gates.log §Run 2 controller fixes) — final state has exactly one hatsuon row). Old clip discarded (ASR heard せーおう 0.5) | seion deleted; refs -> ja.lex.communication.hatsuon |
| 9 | 799 やくし stem-as-vocab | FIXED — dictionary form やくす "to translate" + kanji form 訳す (jmdict exact-reading, ai-assisted); id renamed communication.yakushi -> admin.yakusu, unit 168-translation refs repointed. Adjudication note: as authored (gloss "interpreter") the row was the non-standard やくし spelling of "interpreter"; the contract's やくす prescription applied and fills a real pack gap (no やくす verb row existed). The correct interpreter rows (ling2 つうやくしゃ/ほんやくしゃ) untouched | ja.lex.admin.yakusu |

## ぎゃ (row 2) — evidence for the known-limit call
- Served item: `{"item_id":"ja.orth.hira.gya:orthographyrecognition","reason":"weak-skill","kind":"review"}` (sim/raw/ja-day131.json, calls[2] practice_plan).
- Month-5 window served bare-youon kana drills 9x (6 orthography-recognition / 2 comprehension-listening / 1 recall-meaning); pass-2 reviewers accepted 8 of 9 — only one occurrence flagged.
- Same mechanism as RU M5-D-011 (cyrillic letter labels day-122+, ruled curriculum-owner).
- "Replace with ぎゃく / remove" would break unit 014-kana-hiragana-youon's teaching contract (33 youon rows, all legitimately taught).
- Follow-up: board card JA-ONRAMP-KANA-DRILL-AGING-001 (notes carry decision options + engine sketch).

## Media / audio
Re-baked (generate-pack-audio.py, qwen3-tts ono_anna, OMP=1 single worker):
ja.sent.learn-by-listening, ja.sent.report-address, ja.lex.communication.app,
ja.lex.communication.intoneeshon, ja.lex.communication.hatsuon (shared clip),
ja.lex.admin.yakusu.
- First gate pass: 6/8 ok; はつおん genuine mis-render (heard あつお 0.57) and
  intoneeshon sigh-prefix take went through bake-bestof K=8: はつおん pass@1,
  intoneeshon pass@5 (both auto-applied, manifest rewritten).
- Final ASR (qa-asr.py --ids 7): 8 rows checked, 7 ok, 1 advisory MISMATCH =
  ja.lex.city.mibai (§below). Gate logs: asr-rebake.jsonl, bestof.jsonl.
- mibai (row 3) advisory-class proof: verdict() on (みまい, 見舞い) = PASS 1.0,
  (みまい, みまい) = PASS 1.0; the flag is whisper's kanji substitution 見栄え
  (みえ, 3-mora) — an orthography FP of the same class as month-5's 55 rows
  (M5-D-019, advisory posture unchanged per owner R-11).
- Karaoke sidecar (media/words.jsonl) swapped for all touched rows; spans for
  re-baked clips aligned to [0.0, clip-duration] (the shipped shape from
  FIX-RU-SIDECAR-DELIVERY-001).
- Manifest-row integrity: sha256/bytes/duration vs on-disk wavs verified 8/8 OK
  (verify.py output in gates.log).
- Old clips preserved in this lane's scratch (old-seion.wav, old-yakushi.wav);
  the rest superseded in place.

## Reference repaints
- curriculum/units/166-sounds.yaml: seion -> communication.hatsuon.
- curriculum/units/168-translation.yaml: yakushi -> admin.yakusu.
- languages/ja-JP/reviews.jsonl: same id repaint (referential integrity; review
  history rows otherwise untouched).
- `.sim-data/` (gitignored sim store) intentionally NOT touched.

## Version
languages/ja-JP/manifest.yaml 0.4.7 -> 0.4.8 (in-tree only; catalog/packs.json
and releases stay owner-gated per card).
