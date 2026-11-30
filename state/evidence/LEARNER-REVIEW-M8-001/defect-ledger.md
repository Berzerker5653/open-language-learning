# LEARNER-REVIEW-M8-001 defect ledger

Controller-adjudicated rows from pass-2 (days 211-240, packs ru 0.5.5 / ja 0.4.10). Every row was quoted-verbatim in served raw bytes (sim/raw) and carries the mandatory external evidence per adjudication rule M4-D-012/M5-D-007. Lanes were fresh-context; lanes never see this ledger. Full evidence text per item: review/tally.json `rows[]`.

## RU rows

- **M8-D-001** [ru] item 161 "" — stress. выхо́дные as 'weekend' → nominal выходны́е (base not in Zalizniak heads; dictionary fallback allowed by tool note; homograph вы́ходные данные exists — fix lane must re-stress the lexeme)
- **M8-D-002** [ru] item 357 "" — template. 'Это ______ да.' template ungrammatical as served (tag да needs comma+?) — controller native-judgement class
- **M8-D-003** [ru] item 552 "" — nonword/typo. крова́ть = transposition of кровать
- **M8-D-004** [ru] item 901 "" — stress. Се́годня claimed placement 2 vs table [[4]] (сего́дня); raw-bytes verified; today-check passed because LEXICON row is correct — sentence-template marking wrong; recommend extending check coverage to sentences
- **M8-D-005** [ru] item 927 "" — stress. same served string second item (same ruling)
- **M8-D-006** [ru] item 1565 "" — stress. обяза́нности: base not in table; ru.wiktionary paradigm обя́занности + gramota
- **M8-D-007** [ru] item 1588 "" — stress. де́длайн: post-2010 loanword, not in Zalizniak; gramota дедла́йн

## JA rows

- **M8-D-008** [ja] item 150 "" — wrong-reading. とうか glossed 'the tenth (day)': jmdict とうか 12 entries none 'tenth'; 十日→とおか (quoted in lane verdict)
- **M8-D-009** [ja] item 224 "" — wrong-reading. 来月十日に引っ越します read as とうか (same defect, second surface)
- **M8-D-010** [ja] item 334 "" — wrong-reading. ほけんじょう jmdict-0; 保険証→ほけんしょう
- **M8-D-011** [ja] item 369 "" — wrong-reading. のうほうしょ — CONTROLLER CORRECTION of M7 spotcheck ('variant' claim): jmdict 納付書 kana [のうふしょ] ONLY, no variant kana; surface unattested
- **M8-D-012** [ja] item 392 "" — wrong-reading. same pack reading row as 369 (second item)
- **M8-D-013** [ja] item 445 "" — nonword/typo. とらいおん jmdict-0; lion=らいおん
- **M8-D-014** [ja] item 641 "" — nonword/tile. ちゅ standalone tile jmdict-0; home_state set にわ/だいどころ/みず → つち
- **M8-D-015** [ja] item 680 "" — foreigner-talk. コーヒーは国がありますか broken coinage (imported?) — controller native-judgement class
- **M8-D-016** [ja] item 1072 "" — collocation. ____で気を中止します frame — 中止 object must be an event (jmdict gloss quoted)
- **M8-D-017** [ja] item 1096 "" — nonword. ぱてん 'roller skates' jmdict-0; pack src lexicon/sports.jsonl ja.lex.sports.paten verified
- **M8-D-018** [ja] item 1104 "" — collocation. よがで気を中止します — same frame, full sentence
- **M8-D-019** [ja] item 1173 "" — nonword. ますーじ jmdict-0; pack src primary form literally ますーじ (ai-drafted). DISTINCT from R-10 katakana-policy class: correct rendering まっさーじ; めっせーじ family unaffected
- **M8-D-020** [ja] item 1192 "" — nonword. きょうふきん 'tuition' jmdict-0; 授業料→じゅぎょうりょう
- **M8-D-021** [ja] item 1305 "" — wrong-reading. さげんを はなしました 'advice' — jmdict さげん only 左舷; pack itself serves くげん elsewhere
- **M8-D-022** [ja] item 1390 "" — truncation/nonword. '…きお が あがりました' jmdict きお-0; 気温→きおん (ja.sent.climate-lowest; audio manifest baked)
- **M8-D-023** [ja] item 1391 "" — truncation/nonword. さいてい きお — 最低気温→さいていきおん (same source row)

## Non-rows

- **M8-D-024 (queued, not new)** item 610 'Хорошее утро, наша кошка.' — the Хорошее утро greeting-calque is already a FIX-M3-CONTENT-RU-002 addendum-3 row; M8 exposure re-counted 26 hits / 16 days (days 211-240). Card stays in the queue; no duplicate row opened.

- **M8 reclass (known-limit, not a defect row)** item 960 'お金を戻してもらえますか' — 戻す for refund is borderline-colloquial; per rubric unsure→known-limit. Surfaced as owner observation only.

- **M7 correction** M7 EXTERNAL-SPOTCHECK dismissed のうほうしょ as 'variant reading' citing jmdict; direct jmdict scan of 納付書 shows kana [のうふしょ] only — no variant kana exists. The M8 independent lane re-flagged the same surface with lookup output pasted; flag upheld. Rows M8-D-015/016 reference pack row ja.lex.admin2.nauhousho.


## ASR served-audio audit (omarchy CPU lane, large-v3-turbo judge, md5-gate 9b02b51c both sides, pilot 20/20 CLEAN)

- **M8-D-025** [ru] served-audio subset (month-8 ids, **1211**): **1208 ok / 3 flagged (0.2%)** — M7 was 6/1167 (0.5%), improving. Double-audit done (live verdict() re-score of stored pairs + deterministic duration recompute): `ru.lex.family.est` 0.56 heard "Есть тюрьмы." = ALREADY-DISPOSITIONED gate blind-spot class (RU-ASR-REPAIR-001 rung 2: clip stays on original silero-baya take, native «Есть ✓») — recurrence, no new lane. `ru.sent.a1.kot-doma.u005` duration-suspect 4.40s > 4.00s cap (+10%) and `ru.sent.a1.podarok-dlya-mamy.u002` 4.32s > 3.55s cap (+21%) = deterministic stretched-delivery class, pronunciation side clean, no garble — follow-up comment posted to RU-ASR-REPAIR-001. 2 rows ok-via-ru_reduce_rescue (`школа`→"Школом." 0.73, `лес`→"Лиас." 0.67) — flagged for native spot-review per rescue policy. **No stable garbles this month.**
- **M8-D-026** [ja] served-clip subset (**1552**): **1438 ok / 114 flagged (7.3%)** — M7 97/1351 = 7.2%, stable band, no escalation. Class split: 90 phonetic-mismatch (dominant = known turbo unfit classes: kanji-converted heard vs kana expected, e.g. ほけんじょう→"保健所。" ratio 0.73; long-vowel/geminate mis-hears でんき→"ねんき", きょうふきん→"キャーフキン"; short-kana hallucinations ひゃく→"100…"), 23 duration-suspect, 1 vocalization-run; 16 jmdict-rescued. Owner policy: ja audio accepted on trust — recorded, NO ja repair lane.
- Gate logging quirk (tooling note, verdict logic unaffected): `qa-asr.py` `check()` stamps EVERY rescued row `rescued:"jmdict"` regardless of rescue path — the two RU rows above passed via `ru_reduce_rescue`, not jmdict. Also the known end-of-run `KeyError:'ratio'` summary crash recurred on both packs; per-row jsonl is fsynced before the summary and is the authoritative aggregate (parsed programmatically).

## Carry-forward notes for fix lanes

- M8-D-001 (выхо́дные): homograph — re-stress the WEEKEND lexeme to выходны́е; do not blind-replace the string (adjectival вы́ходные данные is legitimate elsewhere).

- M8-D-004/005 (Се́годня): lexicon today row is correct; the wrong accent lives in sentence templates — scripts/check-ru-stress-paradigm.py today-check coverage should be extended from lexicon to sentence surfaces (tooling follow-up).

- M8-D-022/023 (きお/さいてい きお): defect is in pack source ja.sent.climate-lowest AND its baked audio manifest — fix requires re-bake/re-audio check (lts-pack-audio-qa).

- ますーじ (M8-D-019) is a pack-source misspelling (lexicon/sports.jsonl primary hiragana form), NOT the R-10 katakana-rendering policy class; めっせーじ family stays parked pending owner ruling.

- Note on numbering: the M7 のうほうしょ correction paragraph's row refs (M8-D-015/016) predate the final row numbering — the affected rows are **M8-D-011/M8-D-012** (pack row ja.lex.admin2.nauhousho).

