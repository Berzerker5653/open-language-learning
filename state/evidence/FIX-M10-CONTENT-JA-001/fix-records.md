# FIX-M10-CONTENT-JA-001 — per-row fix records

Source of truth: `state/evidence/LEARNER-REVIEW-M10-001/defect-ledger.md` rows
M10-D-001..039 (39 JA rows). The RU row M10-D-040 belongs to FIX-M10-CONTENT-RU-002.
Verdict citations below are the M10 pass-2 adjudication's jmdict-simplified 3.6.2
lookups (particle/collocation rows exempt per hardening rule 3).

**Class reading.** The CONTENT-SUPPLY-JA-001 wave's kanji `text` was mostly sound;
the corruption concentrated in the `reading` (kana) fields, which is what the
lesson plan serves as surface text. Several pass-2 verdicts proposed full-sentence
rewrites because they only ever saw the broken kana — where the kanji text was
already correct, this lane restores the reading to the text's true kana instead of
accepting a rewrite that would orphan the cloze targets and change the lesson's
meaning. Text changes landed only where the text itself was defective
(M10-D-005, -008, -017, -027, and the -028/-035/-036 cloze-particle pair).
Five rows are documented NO-CHANGE misadjudications (M8-D-014 precedent).

## Sentence rows changed (27 ids; ledger rows 001,002,003,005,007,008,009,012,013,015,017,018,019,020,021,022,023,024,026,027,028,029,032,033,034,035,036,037,039)

| ledger | id | old served kana (defect) | new served kana | text/other change | jmdict cite |
|---|---|---|---|---|---|
| 001 | ja.sent.a2sup.rel.20 | あつまりのにっていをちょうせいなかです。 | あつまりのにっていをちょうせいちゅうです。 | — | 調整中 ちょうせいちゅう "being adjusted" (ちょうせいなか has no reading) |
| 002 | ja.sent.a2sup.rel.12 | いいわけはやめてじじつをはしてください。 | いいわけはやめてじじつをはなしてください。 | — | 話す はなす "to talk"; 事実 じじつ "fact" |
| 003 | ja.sent.a2sup.city.09 | きょうはうんこうがおそれているそうです。 | きょうはうんこうがおくれているそうです。 | — | text is 遅れている → 遅れる おくれる "to be late"; 恐れる おそれる "to fear" was the kana's verb, not the text's |
| 005 | ja.sent.a2sup.city.13 | このへやにはよきんがはいっていません。 | このへやにはやちんがはいっていません。 | text 預金→家賃; cloze 預金→家賃; gloss | 預金 よきん "deposit" (wrong word); 家賃 やちん "rent" |
| 007 | ja.sent.a2sup.rel.13 | はがましのことばがうれしかったです。 | はげましのことばがうれしかったです。 | — | 励まし はげまし "encouragement" (はがまし → 0 entries) |
| 008 | ja.sent.a2sup.city.12 | もちぬしにかいわがつうじませんでした。 | もちぬしにでんわがつうじませんでした。 | text 会話→電話; cloze; gloss | 会話 かいわ "conversation" (no collocation with つうじる); 電話 でんわ "telephone call" |
| 009 | ja.sent.a2sup.rel.10 | りんじんにてつたいをたのまれました。 | りんじんにてつだいをたのまれました。 | — | 手伝い てつだい "help" (てつたい → 0 entries) |
| 012 | ja.sent.protest-movements | ちょうしょう を だしました。 | せいがん を だしました。 | cloze ちょうしょう→せいがん | 請願 せいがん "petition" |
| 013 | ja.sent.a2sup.health.15 | けんこうほけんしょうをわすれてうけつけでやめられました。 | けんこうほけんしょうをわすれてうけつけでとめられました。 | — | text is 止められました → 止める とめる "to stop"; やめる cannot mean "was stopped" |
| 015 | ja.sent.a2sup.health.08 | もんしんはかんごしさんがいいました。 | もんしんはかんごしさんがおこないました。 | — | text is 行いました → 行う おこなう; verdict's rewrite would orphan cloze 問診/看護師/行 |
| 017 | ja.sent.a2sup.admin.04 | しめきりがのびるしゅうになりました。 | しめきりがいっしゅうかんのびました。 | text→締切が一週間延びました。; cloze; gloss | structure claim (hardening rule 3); 「延びる週」 not well-formed |
| 018 | ja.sent.a2sup.admin.12 | たいのうするととくそくがくます。 | たいのうするととくそくがきます。 | — | 滞納 たいのう "failure to pay"; 督促 とくそく "dunning notice" — both real; only the 来ます (きます) kana dropped its き. Verdict read たいのう as 体育-typo and とくそく as 体重 — misreads of the broken kana |
| 019 | ja.sent.a2sup.admin.21 | にゅうきょのひにとりきゅうぎひきっこします。 | にゅうきょのひにとりいそぎひっこしします。 | — | 取り急ぎ とりいそぎ "in haste"; 引っ越す ひっこす (とりきゅうぎ/ひきっこ → 0 entries) |
| 020 | ja.sent.a2sup.admin.18 | みつもりしょをさんつくらべてえびました。 | みつもりしょをさんつくらべてえらびました。 | — | 選ぶ えらぶ "to choose" |
| 021 | ja.sent.a2sup.admin.01 | やちんをこうざからひききおとしにしました。 | やちんをこうざからひきおとしにしました。 | — | 引き落とし ひきおとし "debit, withdrawal" |
| 022 | ja.sent.a2sup.admin.07 | パスポートのこうしんとききです。 | パスポートのこうしんじきです。 | — | 更新 こうしん "renewal" + 時期 じき "time, period" |
| 023 | ja.sent.a2sup.comm.07 | あいだちがいをしゅうせいしてもういちどでしました。 | まちがいをしゅうせいしてもういちどだしました。 | — | 間違い まちがい "mistake" (あいだちがい → no entry); 出す→だしました |
| 024 | ja.sent.a2sup.comm.02 | おりへんしはこちらにでんわしてください。 | おりかえしはこちらにでんわしてください。 | — | 折り返し おりかえし "(call) back" (おりへんし → 0 entries) |
| 026 | ja.sent.a2sup.comm.13 | ぜんじつにかくにんのれんらくがはりました。 | ぜんじつにかくにんのれんらくがはいりました。 | — | text is 入りました → 入る はいる "to come in (contact)"; 貼る はる was the kana's verb, not the text's |
| 027 | ja.sent.a2sup.food.11 | いためるぐざいをひにかけるまえによういします。 | なべをひにかけるまえに、いためるやさいをよういします。 | text→鍋を火にかける前に、炒める野菜を用意します。; cloze; gloss | 具材 ぐざい "ingredient" — collocation defect verdict per adjudication |
| 028+035+036 | ja.sent.a2sup.food.02 | こぜるやさいをしおでしたあじをつけました。 | まぜるやさいにはしおでしたあじをつけました。 | text 混ぜる野菜を→混ぜる野菜には | 混ぜる まぜる "to mix" (こぜる → 0 entries); 下味/したあじ — 下味をつける governs the seasoned target with に |
| 029 | ja.sent.a2sup.food.09 | こむぎことぎゅうにゅうをボウルでこぜます。 | こむぎことぎゅうにゅうをボウルでまぜます。 | — | 混ぜる まぜる (こぜます → 0 entries) |
| 032 | ja.sent.a2sup.shop.01 | このみせはてんいんのかぞくがたいですね。 | このみせはてんいんのかずがおおいですね。 | — | text is 店員の数が多い → 数 かず "number", 多い おおい; kana said かぞく(家族)/たい |
| 033 | ja.sent.a2sup.shop.15 | みせさきにあたいしたげのポスターがはってありました。 | みせさきにねさげのポスターがはってありました。 | — | 値下げ ねさげ "markdown" (あたいしたげ → no entry) |
| 034 | ja.sent.a2sup.shop.11 | めだかしょうひんをかいにかいてんまえにならびました。 | めだましょうひんをかいにかいてんまえにならびました。 | — | 目玉商品 めだましょうひん "bargain goods" (rendaku; めだかしょうひん → no entry) |
| 037 | ja.sent.a2sup.sport.07 | こうはん、てんをとりへんしてかちました。 | こうはん、てんをとりかえしてかちました。 | — | 取り返す とりかえす "to regain" (取り変す → nothing) |
| 039 | ja.sent.a2sup.sport.22 | はんそくをとられてとくてんをういました。 | はんそくをとられてとくてんをうしないました。 | — | 失う うしなう — text is 失いました; the bare うう maps only to 植う "to plant" |

## Lexicon rows changed (5 ids)

| ledger | id | old forms | new forms | readings/gloss | jmdict cite |
|---|---|---|---|---|---|
| 004 | ja.lex.politics2.giinkai | ぎいんかい | こっかい + 国会 | readings こっかい/kokkai; gloss "National Diet (parliament)" | ぎいんかい → 0 entries; 国会 こっかい "National Diet" |
| 010 | ja.lex.politics2.chouan | ちょうあん | ちょうきけいかく + 長期計画 | readings ちょうきけいかく/choukikeikaku; gloss "long-term plan" kept | ちょうあん → no "plan" headword; 長期計画 ちょうきけいかく "long-range plan" |
| 011 | ja.lex.politics2.choushou | ちょうしょう + 招請 | せいがん + 請願 | readings せいがん/seigan; gloss "petition" kept | ちょうしょう hits only 弔鐘/嘲笑/… none "petition"; 請願 せいがん "petition" |
| 025 | ja.lex.body.shoukouna | しょうこうな | しょうきぼな + 小規模 | readings しょうきぼな/shoukibona; gloss "small scale" | no しょうこう な-adjective; 小規模 しょうきぼ adj-na "small scale" |
| 038 | ja.lex.sports.tanso-undo | たんそううんどう | ゆうさんそうんどう + 有酸素運動 | readings ゆうさんそうんどう/yuusansoundou; gloss "aerobic exercise" (was "anaerobic exercise") | たんそう → only 単相/炭層; 有酸素運動 ゆうさんそうんどう "aerobic exercise" — adjudicated pick (無酸素運動 also attested; verdict named 有酸素運動 as the standard d299 sports item) |

Lexicon id slugs (`.giinkai`, `.chouan`, `.choushou`, `.shoukouna`, `.tanso-undo`) are
kept as stable identifiers — unit claims reference ids, and id renames are not part
of the fix contract; forms/readings/gloss carry the correction.

## NO-CHANGE rows (5) — misadjudication class, M8-D-014 precedent

| ledger | surface | why no pack change |
|---|---|---|
| M10-D-006 | にじかいにもくるひとがいました。 | Text is 二次会にも来る人がいました。 — "There were people who also came to the second party." The served kana is the text's exact reading; the verdict parsed にじかい as 二回 and rejected a frequency+に pattern that the sentence does not contain. |
| M10-D-014 | ごぜんはくじからじゅうにじです。 | Text is 午前は九時から十二時です。 — the sequence is ごぜんは + くじ (topic は + nine o'clock), and the kana is the text's exact reading. The verdict segmented はくじ as one word (白磁 "white porcelain") and "corrected" 9時 to 8時, contradicting the row's own gloss ("nine to twelve") and cloze target 九時. |
| M10-D-016 | こうねつひがおもうようにへりません。 | Text is 光熱費が思うように減りません。 — 光熱費 (こうねつひ, "utilities bill") is a dictionary word and the sentence is natural; the kana is the exact reading. The verdict read the surface as 高熱 (fever) and demanded 熱が下がる. |
| M10-D-030 | しちゃくしつ | The served d278 surface is exactly しちゃくしつ (chunk verbatim, `review/chunks/ja-031.md` line 741), matching jmdict 試着室/しちゃくしつ "fitting room" — served by `ja.lex.shopping.tryon` (forms+readings correct). The verdict's cited form 「しやくしつ」 appears NOWHERE in the pack tree (grep 0 hits across languages/ja-JP); nothing to fix. |
| M10-D-031 | きょ | The d281 tile is `ja.orth.hira.kyo` — the legitimate hiragana youon drill row (orthography-recognition), confirmed in the sim walk raw logs (sim/raw/ja-day281.json). No vocabulary surface きょ exists. Precedents: M8-D-014 (ja.orth.hira.chu), M6 (ja.orth.hira.nyo). |

## Audio impact

All 32 changed content ids have baked clips in `media/manifest.jsonl` speaking the
DEFECTIVE kana (manifest audit at lane start: 32/32, no audio-less row in the set).
All 32 were re-baked on the pack narrator (qwen3-tts ono_anna,
`generate-pack-audio.py --force --only …`) so audio matches the corrected readings,
then ASR-gated. The 5 no-change ids keep their existing audio (text/reading untouched).
`media/words.jsonl` karaoke rows for the 6 sidecar-covered changed ids were re-written
with the corrected tokens, original word timings scaled proportionally to the new
clip durations (FIX-M6/M8 whole-clip-style precedent).
