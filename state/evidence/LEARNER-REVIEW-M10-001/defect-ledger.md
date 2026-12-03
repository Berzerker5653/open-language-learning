# LEARNER-REVIEW-M10-001 — defect ledger (M10-D-001+)

Pass-2: 150/150 verdict files, 3587 items — ok 2997 / fix 43 / known-limit 547.
Controller adjudication per M8 rubric + M4-D-012/M5-D-007 (quote-verbatim programmatic;
lookup-helper re-citations; case-gate rule). FP under hardening: 0/43 (2 deduped to
queued rows, see NON-rows). New rows below; class sections C1-C4 carry the systemic finds.

- **M10-D-001** [ja] 18. [lesson_plan d271] あつまりのにっていをちょうせいなかです。
  - verdict (ja-001#18): fix: "あつまりのにっていをちょうせいなかです。" — ちょうせいなか is not a word; the intended suffix is 調整中 read ちょうせいちゅう, and the particle/pattern is broken. Lookup: jmdict "日程" → kanji 日程 kana にってい gloss "schedule, program, agenda"; jmdict "調整" → kanji 調整 kana ちょうせい gloss "adjustment" (n/vs/vt); jmdict "調整中" → kanji 調整中 kana ちょうせいちゅう gloss "under repair, out of service, being adjusted". Suggest "あつまり の にってい の ちょうせいちゅう です。" (or "あつまり の にってい を ちょうせい しています。")
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-002** [ja] 26. [lesson_plan d271] いいわけはやめてじじつをはしてください。
  - verdict (ja-002#26): fix: "いいわけはやめてじじつをはしてください。" — "じじつを は して" is broken: はして is no verb that 事実を can govern. Intended is 話してください. Lookup: jmdict "話す" → kanji 話す/咄す kana はなす gloss "to talk, to speak, to converse" (v5s, vt); jmdict "事実" → kanji 事実 kana じじつ gloss "fact, truth, reality"; jmdict "言い訳" → kana いいわけ gloss "excuse". Suggest "いいわけ は やめて、じじつ を はなして ください。"
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-003** [ja] 84. [lesson_plan d271] きょうはうんこうがおそれているそうです。
  - verdict (ja-004#84): fix: "きょうはうんこうがおそれているそうです。" is broken — jmdict gives 恐れる おそれる (v1, vt) gloss "to fear; to be afraid of", so active voice with subject うんこう says "the flight is afraid"; the news pattern needs passive: suggest "きょうはうんこうがおそれられているそうです。" (jmdict 運航 うんこう "operation (of a ship or aircraft route)... flight" corroborates the subject).
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-004** [ja] 85. [lesson_plan d271] ぎいんかい
  - verdict (ja-004#85): fix: served "ぎいんかい" has no jmdict headword (query "ぎいんかい" → entries: 0; query "議員会" → entries: 0). In this civics-forms cluster (じちたい/せいじか/じゅうみんひょう appear in chunk 006) the intended word is "the Diet/parliament": suggest 国会 (jmdict: kanji ["国会"] kana ["こっかい"] gloss ["National Diet","legislative assembly of Japan (1947-)"]) or 議会 (jmdict: kanji ["議会"] kana ["ぎかい"] gloss ["congress","parliament","diet","legislative assembly"]).
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-005** [ja] 102. [lesson_plan d271] このへやにはよきんがはいっていません。
  - verdict (ja-005#102): fix: served "このへやにはよきんがはいっていません。" — jmdict gives よきん only as 預金 "deposit; bank account" (kanji ["預金"] kana ["よきん"] gloss ["deposit","bank account"]), which is meaningless here; in this room/address-forms cluster the intended word is rent: suggest やちん — jmdict: kanji ["家賃"] kana ["やちん"] gloss ["rent"] — giving "このへやにはやちんがはいっていません。"
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-006** [ja] 175. [lesson_plan d271] にじかいにもくるひとがいました。
  - verdict (ja-008#175): fix: "にじかいにもくるひとがいました。" — the frequency counter takes no particle before も; "二回にも来る" is ungrammatical (に attaches neither to 二回 as a noroshi-phrase here nor to 来る as destination). Suggest "にじかいもくるひとがいました。"
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-007** [ja] 186. [lesson_plan d271] はがましのことばがうれしかったです。
  - verdict (ja-008#186): fix: served "はがましのことばがうれしかったです。" — "はがまし" is not a word (jmdict query "はがまし" → entries: 0); intended is encouragement: suggest はげまし — jmdict: kanji ["励まし"] kana ["はげまし"] gloss ["encouragement","cheering on"] — giving "はげましのことばがうれしかったです。"
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-008** [ja] 226. [lesson_plan d271] もちぬしにかいわがつうじませんでした。
  - verdict (ja-010#226): fix: served "もちぬしにかいわがつうじませんでした。" — jmdict gives 会話 かいわ only as gloss "conversation; talk; chat", which does not collocate with つうじる; the delivery-failure pattern needs the phone: suggest "もちぬしにでんわがつうじませんでした。" (jmdict: kanji ["電話"] kana ["でんわ"] gloss ["telephone call","phone call"]).
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-009** [ja] 240. [lesson_plan d271] りんじんにてつたいをたのまれました。
  - verdict (ja-010#240): fix: served "てつたい" is not a word — jmdict query "てつたい" → entries: 0; the voiced form is attested: jmdict: kanji ["手伝い","手つだい"] kana ["てつだい"] gloss ["help","assistance"]; suggest "りんじんにてつだいをたのまれました。"
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-010** [ja] 309. [lesson_plan d272] ちょうあん
  - verdict (ja-013#309): fix: served "ちょうあん" (served gloss "long-term plan") has no jmdict headword — query "ちょうあん" → entries: 0, so the pack teaches a non-existent word for that gloss; suggest 長期計画 — jmdict: kanji ["長期計画"] kana ["ちょうきけいかく"] gloss ["long-range plan"].
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-011** [ja] 310. [lesson_plan d272] ちょうしょう
  - verdict (ja-013#310): fix: served "ちょうしょう" (served gloss "petition") has no matching jmdict headword — query "ちょうしょう" returns only 弔鐘/嘲笑/招請/徴証/長承/重賞, none meaning "petition"; suggest 請願 — jmdict: kanji ["請願"] kana ["せいがん"] gloss ["petition"].
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-012** [ja] 311. [home_state,lesson_plan d272] ちょうしょう を だしました。
  - verdict (ja-013#311): fix: same non-word as item 310 inside a sentence: served "ちょうしょう を だしました。" (served gloss "I submitted a petition.") — jmdict query "ちょうしょう" has no entry meaning "petition"; suggest "せいがんを だしました。" (jmdict: 請願 せいがん "petition").
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-013** [ja] 365. [lesson_plan d273] けんこうほけんしょうをわすれてうけつけでやめられました。
  - verdict (ja-016#365): fix: "うけつけでやめられました" misuses やめる — jmdict lookup `jmdict "やめる"` prints 止める/やめる gloss "to stop (an activity), to cease, to discontinue, to end" (vt; object is an activity, not a person being halted), so the passive cannot mean "was stopped at the reception desk". Suggested correction: けんこうほけんしょうをわすれてうけつけでとめられました — jmdict lookup `jmdict "とめる"` prints 止める/留める/停める とめる gloss "to stop, to turn off … to prevent".
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-014** [ja] 374. [lesson_plan d273] ごぜんはくじからじゅうにじです。
  - verdict (ja-016#374): fix: "ごぜんはくじからじゅうにじです" — はくじ is not a time word: jmdict lookup `jmdict "はくじ"` prints only 白磁/白瓷 はくじ gloss "white porcelain". Eight o'clock is はちじ: jmdict lookup `jmdict "はちじ"` prints 8時/八時 はちじ gloss "eight o'clock". Suggested correction: ごぜんはちじからじゅうにじです。
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-015** [ja] 429. [lesson_plan d273] もんしんはかんごしさんがいいました。
  - verdict (ja-018#429): fix: 「もんしんはかんごしさんがいいました。」 — in a passive sentence the agent is marked に/から, not が, and 「質問を言う」 is not a natural collocation; suggest 「しゅもん は かんごしさんに いわれました。」 or 「かんごしさんが しつもんに こたえました。」. Particle/collocation claim, not a word-reading claim, so no jmdict citation required under hardening rule 3.
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-016** [ja] 473. [lesson_plan d274] こうねつひがおもうようにへりません。
  - verdict (ja-020#473): fix: 「こうねつひがおもうようにへりません。」 — 「熱が減る」 is not a valid collocation; 熱 pairs with 下がる. Suggest 「こうねつが なかなかがおりません。」 (高熱がなかなか下がりません). Collocation/naturalness claim, not a word-reading claim, so no jmdict citation required under hardening rule 3.
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-017** [ja] 484. [lesson_plan d274] しめきりがのびるしゅうになりました。
  - verdict (ja-021#484): fix: 「しめきりがのびるしゅうになりました。」 — 「延びる週になりました」 is not well-formed Japanese; the intended meaning is a one-week extension. Suggest 「しめきりが いっしゅうかんのびました。」 (締切が一週間延びました). Sentence-structure/naturalness claim, not a word-reading claim, so no jmdict citation required under hardening rule 3.
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-018** [ja] 493. [lesson_plan d274] たいのうするととくそくがくます。
  - verdict (ja-021#493): fix: 「たいのうするととくそくがくます。」 — the sentence does not parse: 「たいのう」 is not a word (体育=たいいく intended?), 「とくそく」 is not 体重(たいじゅう), and 「痩せる」 predicates the person, not 体重. Suggest 「たいいくを すると たいじゅうが へります。」 (体育をすると体重が減ります) or 「たいいくを すると やせます。」. Collocation/typo claims, not word-reading claims, so no jmdict citation required under hardening rule 3.
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-019** [ja] 507. [lesson_plan d274] にゅうきょのひにとりきゅうぎひきっこします。
  - verdict (ja-022#507): fix: 「にゅうきょのひにとりきゅうぎひきっこします。」 — the sentence does not parse: 「とりきゅうぎ」 is not the reading of 取り急ぎ (jmdict: 取り急ぎ/とりいそぎ, adv "in haste, for now"), and 「ひきっこ」 returns 0 jmdict entries; intended proposition unrecoverable. Suggest regeneration, e.g. 「にゅうきょのひに とりいそぎ てつづきます。」.
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-020** [ja] 527. [lesson_plan d274] みつもりしょをさんつくらべてえびました。
  - verdict (ja-022#527): fix: 「みつもりしょをさんつくらべてえびました。」 — 「えびました」 is a typo for 「えらびました」 (jmdict: 選ぶ/えらぶ, "to choose, to select"); jmdict has no entry for 「えび」 as a verb. Suggest 「みつもりしょを さんつくらべて えらびました。」
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-021** [ja] 528. [lesson_plan d274] やちんをこうざからひききおとしにしました。
  - verdict (ja-022#528): fix: 「やちんをこうざからひききおとしにしました。」 — 「ひききおとし」 has 0 jmdict entries; the word is 引き落とし (jmdict: 引き落とし/ひきおとし, "debit, withdrawal"). Suggest 「やちんを こうざから ひきおとしに しました。」
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-022** [ja] 535. [lesson_plan d274] パスポートのこうしんとききです。
  - verdict (ja-023#535): fix: 「パスポートのこうしんとききです。」 — 「こうしんときき」 returns 0 jmdict entries; the intended word is 更新時期 (jmdict: 更新/こうしん "renewal" + 時期/じき "time, season, period"). Suggest 「パスポートの こうしんじき です。」
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-023** [ja] 549. [lesson_plan d275] あいだちがいをしゅうせいしてもういちどでしました。
  - verdict (ja-023#549): fix: 「あいだちがいをしゅうせいしてもういちどでしました。」 — 「あいだちがい」 is not a word (jmdict 違い/ちがい means "difference, mistake" but 「あいだ違い」 has no entry); intended 「まちがい」 (jmdict: 間違い/まちがい, "mistake, error"). Suggest 「まちがいを しゅうせいして、もういちど だしました。」
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-024** [ja] 554. [lesson_plan d275] おりへんしはこちらにでんわしてください。
  - verdict (ja-024#554): fix: 「おりへんしはこちらにでんわしてください。」 — 「おりへんし」 returns 0 jmdict entries; the word is 折り返し (jmdict: 折り返し/おりかえし, adv "by return, (call or write back) without delay"). Suggest 「おりかえしは こちらに でんわ してください。」
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-025** [ja] 570. [lesson_plan d275] しょうこうな
  - verdict (ja-024#570): fix: 「しょうこうな」 — no しょうこう entry in jmdict functions as a な-adjective (the 12 hits are 商工/将校/小康/症候/消耗/昇降/焼香 etc., none "small"); intended word appears to be 小規模 (jmdict: 小規模/しょうきぼ, adj-na, "small scale"). Suggest 「しょうきぼな」.
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-026** [ja] 578. [lesson_plan d275] ぜんじつにかくにんのれんらくがはりました。
  - verdict (ja-025#578): fix: 「ぜんじつにかくにんのれんらくがはりました。」 — the sentence does not parse: 連絡 does not combine with 貼る, and 「が」 cannot mark the agent here. Suggest 「ぜんじつに、かくにんの れんらくを おくりました。」 (jmdict: 送る/おくる, "to send, to dispatch"; 連絡/れんらく, "contacting").
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-027** [ja] 689. [lesson_plan d277] いためるぐざいをひにかけるまえによういします。
  - verdict (ja-029#689): fix: 「いためるぐざいをひにかけるまえによういします。」 — 「火にかける」 requires cookware as its subject; 具材/ぐざい (jmdict: 具材/ぐざい, "material, ingredient") cannot be 「火にかける」 before being prepared. Suggest 「なべを ひに かける まえに、いためる やさいを ようい します。」 Meaning/collocation defect, not a word-reading claim.
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-028** [ja] 697. [lesson_plan d277] こぜるやさいをしおでしたあじをつけました。
  - verdict (ja-030#697): fix: 「こぜるやさいをしおでしたあじをつけました。」 — the sentence does not parse: 「こぜる」 returns 0 jmdict entries (mix is 混ぜる/まぜる, knead is 捏ねる/こねる) and 「をしおで」 is a broken particle sequence. Suggest 「やさいに しおで あじを つけました。」
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-029** [ja] 698. [lesson_plan d277] こむぎことぎゅうにゅうをボウルでこぜます。
  - verdict (ja-030#698): fix: 「こむぎことぎゅうにゅうをボウルでこぜます。」 — 「こぜます」 returns 0 jmdict entries; intended 混ぜる (jmdict: 混ぜる/まぜる, "to mix, to stir, to blend") or 捏ねる (jmdict: 捏ねる/こねる, "to knead"). Suggest 「こむぎこと ぎゅうにゅうを ボウルで まぜます。」 (小麦粉/こむぎこ is correct as served).
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-030** [ja] 741. [lesson_plan d278] しちゃくしつ
  - verdict (ja-031#741): fix: 「しやくしつ」 returns 0 jmdict entries; in this clothing-vocabulary day (compare items 736/737/745) the word is 試着室 — jmdict: 試着室/しちゃくしつ, "dressing room, fitting room"; the same lane serves the correct form しちゃくしつ at item 902. Suggest 「しちゃくしつ」.
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-031** [ja] 886. [practice_plan d281] きょ
  - verdict (ja-037#886): fix: served "きょ" is a truncated non-word for a daily-life vocab item — jmdict "きょ" prints only obscure entries (距 "tubular nectary/spur" (bot), 虚 "unpreparedness"), nothing a day-281 learner would be served; almost certainly a clipped 今日 or 昨日. Suggested correction: 今日 — jmdict "今日" prints 今日 kana きょう/こんにち gloss "today, this day" (if 昨日 was intended: jmdict "昨日" prints 昨日 kana きのう/さくじつ gloss "yesterday").
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-032** [ja] 898. [lesson_plan d281] このみせはてんいんのかぞくがたいですね。
  - verdict (ja-038#898): fix: 「このみせはてんいんのかぞくがたいですね。」 — 「かぞくがたいですね」 is not grammatical Japanese (no adjectival predicate 「たい」 can follow 「かぞくが」); the sentence does not parse as served. Most plausible intended shop-greeting reading: 「このみせは、てんいんのかぞくで やっています。」 (jmdict: 家族/かぞく, "family"; 店/みせ, "store, shop"). Broken-sentence claim, not a word-reading claim.
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-033** [ja] 949. [lesson_plan d281] みせさきにあたいしたげのポスターがはってありました。
  - verdict (ja-040#949): fix: 「みせさきにあたいしたげのポスターがはってありました。」 — the reading あたいしたげ is not a word; the compound is 値下げ, read ねさげ. jmdict for served form "あたいしたげ": no entries; jmdict "値下げ": kanji [値下げ, 値下] kana [ねさげ] gloss "price reduction, price cut, markdown". Suggested: みせさきにねさげのポスターがはってありました。
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-034** [ja] 952. [lesson_plan d281] めだかしょうひんをかいにかいてんまえにならびました。
  - verdict (ja-040#952): fix: 「めだかしょうひんをかいにかいてんまえにならびました。」 — the compound intended is 目玉商品 (lining up at a store for sale/loss-leader goods), whose dictionary reading carries rendaku on the second element; served めだかしょうひん has no entry. jmdict for served form "めだかしょうひん": no entries; jmdict "めだましょうひん": kanji [目玉商品] kana [めだましょうひん] gloss "bargain goods, loss leader / eye-catching goods". Suggested: めだましょうひんをかいにかいてんまえにならびました。
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-035** [ja] 1368. [practice_task d295] 混ぜる______を塩で下味をつけました。
  - verdict (ja-057#1368): fix: 「混ぜる______を塩で下味をつけました。」 — the scaffold particle を cannot be completed grammatically: 下味をつける (jmdict: 下味/したあじ "seasoning of food") already governs 下味を and takes the seasoned target with に (Xに下味をつける), so 「混ぜる野菜を塩で下味をつけました」 is ungrammatical. Suggested: 混ぜる______に（には）塩で下味をつけました。
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-036** [ja] 1369. [practice_plan d295] 混ぜる野菜を塩で下味をつけました。
  - verdict (ja-058#1369): fix: 「混ぜる野菜を塩で下味をつけました。」 — wrong particle: 下味をつける governs the seasoned target with に (Xに下味をつける; jmdict 下味/したあじ "seasoning of food"), and the verb already takes 下味を, so the served 野菜を is ungrammatical. Suggested: 混ぜる野菜には塩で下味をつけました。
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-037** [ja] 1436. [lesson_plan d299] こうはん、てんをとりへんしてかちました。
  - verdict (ja-060#1436): fix: 「こうはん、てんをとりへんしてかちました。」 — 「とりへんして」 is no parseable verb form (no verb 取り変す); the context (come-back win in the second half) calls for 取り返す. jmdict "取り返す": kanji [取り返す, 取返す] kana [とりかえす] gloss "to get back, to regain, to recover"; jmdict for a form of 取り変す yields nothing. Suggested: こうはん、てんをとりかえしてかちました。
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-038** [ja] 1448. [lesson_plan d299] たんそううんどう
  - verdict (ja-061#1448): fix: 「たんそううんどう」 — not a Japanese exercise term; jmdict "たんそううんどう": no entries; jmdict "たんそう" hits only 単相 (single-phase alternating current) and 炭層 (coal seam). The standard d299-sports-level item is 有酸素運動 — jmdict "有酸素運動": kana [ゆうさんそうんどう] gloss "aerobic exercise, cardio exercise" (compare 無酸素運動, also attested). Suggested: ゆうさんそうんどう (有酸素運動).
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-039** [ja] 1452. [lesson_plan d299] はんそくをとられてとくてんをういました。
  - verdict (ja-061#1452): fix: 「はんそくをとられてとくてんをういました。」 — ungrammatical: 反則を取られて (foul against the speaker's team) leads to conceding, not gaining, a point, and no verb 「うう」 means to concede/score a point (jmdict "うう" yields only 植う "to plant"). jmdict "失点": kana [しってん] gloss "lost point (in a game), point given away, conceded goal". Suggested: はんそくをとられてしってんしました。
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)
- **M10-D-040** [ru] 176. [lesson_plan d271] е́щё
  - verdict (ru-008#176): fix: served "е́щё" carries two stress marks (combining acute on е AND the letter ё) and puts the acute on the wrong vowel; correct form is ещё (stress on ё). Lookup helper: stress "е́щё" → base ещё, claimed_placements [1], table_placements_for_base [] with note "base not in table — the table cannot corroborate; cite a dictionary (gramota/ru.wiktionary) quote instead"; used ru.wiktionary quote: syllabification "е·щё", МФА [ɪ̯ɪˈɕːɵ] — stress on the second syllable (ё), contradicting the served placement 1 on е.
  - disposition: FIX — pack lane (source: mostly `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` for the supply-batch rows; see C3)

## NON-rows (deduped against queued rows)

- [ja-007#159] 159. [lesson_plan,practice_plan d271] とうきょとどけ
  - NON-ROW: surface of M9-D-016 (queued).
- [ja-007#160] 160. [lesson_plan,practice_plan d271] とうきょとどけ を だします。
  - NON-ROW: surface of M9-D-017 (queued).
- [ru-029#677] 677. [lesson_plan d274] шире́
  - NON-ROW: шире́ = M3 comparative source-dispute class (queued; FIX-M3-CONTENT-RU-002 run-2 notes).

## Class sections

- **C1 (headline) — republish-window confirmation FAILED for FIX-M3 addendum-4.**
  Published ru 0.5.6 + ja 0.4.13 (sha-verified vs catalog pins) are byte-identical to
  HEAD across ALL 957/992 pack text files (head-vs-published proof in this evidence dir),
  so the walk exposure numbers ARE the published-archive proof. Bleeding in 0.5.6 (served
  counts from sim/exposure.json): Добро́ 10, тяжелее́ 14, трина́дцать 5, Хорошее утро 10, обе́д 13,
  в ку́хне 30, плате́ж 28, сче́т 28, прие́мная 4, врачи́ха 4, вы́берите 3, побе́да 2, а́кция 2,
  непри́вычно 4, при́вычно 4, крова́ть, де́длайн (file-live; sim counts per exposure.json),
  со́звон (M9-D-002) 2 — none is present in scripts/data/ru-stress-verified.jsonl or the
  (empty) allowlist. FIX-M3-CONTENT-RU-002 closed its allowlist program WITHOUT landing the
  addendum-4 row fixes; the owner-authorized republish shipped them. 7th exposure month.
- **C2 — M9-D JA rows rode the fresh 0.4.13 archives** (no fix lane shipped before the
  2026-12-01 publish): live in published + served — れいしゅうしょを 25d-hits(d281),
  とうきょとどけ 103, ぐちょう, がんこう, ほうもんしょ, いんかんしょう, がんかじょう,
  ちゅうおみまい (files live per published scan; sim per_day in exposure.json);
  ZERO (rotation-absent, still queued): ねんじのみまい, ゆびんきょくで, あんしょ, しょうかいじょ,
  よろんのぶんこう. Exposure = month 2, riding NEW published archives (worse than M9 posture:
  learners on fresh installs get them now). FIX-M7/M8/M5/M6-JA surfaces: ZERO confirmed
  (only provenance-note + word-embed substrings remain, never served surfaces).
- **C3 — supply-batch defect class.** 14 of the new JA rows (and the KL clusters) come from
  `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` (CONTENT-SUPPLY-JA-001 wave):
  reading corruption (えびました/ひききおとし/おりへんし/とりへんして/こうしんときき/あいだちがい,
  しょうこうな/こぜる/こぜます/とりきゅうぎひきっこ), broken grammar templates (かぞくがたい,
  たいのうするととくそく, こうねつひがおもう, もんしん〜いいました), cloze particle defect
  (1368/1369 下味 pair). Supply-batch QA never ran a pass-2-grade linguistic audit before bake/
  publish. Fix card must audit the WHOLE a2-supply file (185 lines), not just served rows.
- **C4 — ASR corroborates**: ru 1413/1413 ok (100.0%, best month ever); ja 1400/1486
  (94.2%; 68 ratio + 18 duration flags, stable band) — no new audio class.
