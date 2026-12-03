# LEARNER-REVIEW-M11-001 — defect ledger (month 11, days 301-330)

Pass-2: 161 chunks (ru 2063 / ja 1777 items), 161/161 fresh-context verdict files, 34 fix claims → **23 new rows** (20 JA + 3 RU), **10 NON-rows deduped** (9 exact M9-D exposed rows = queue gap, 1 addendum-4 Хорошее утро calque already on M9/M10 ledgers), **1 FP** (ja-071 item 14 quoted surface "さいぞい" absent from served bytes — rule-1 auto-FP). FP 1/34 under M8 rubric + M4-D-012/M5-D-007 (unchanged).

Controller verification: quote-verbatim programmatic pass (m11_verify, local numbering — 113 lane verdict files auto-renumbered global→local in normalization, content untouched); citation presence checked; ja-009/011/013/016/045 quote-regex artifacts (problem string in 「」corner-brackets or 2-char label — served string grep-verified in chunk), ja-041 claim misquoted by one mora (served "げんきんで**は**らうかき…"; defect line real, quote repaired in-place per M10 precedent).

| row | pack | day | served (truncated) | defect (lane claim, abbreviated) | class | disposition |
|-----|------|-----|--------------------|-------------------------------|-------|-------------|
| M11-D-001 | ja | 301 | ちゅうしゃをみてこどもがなきでしました。 | 「ちゅうしゃをみてこどもがなきでしました。」 — 「なきでしました」 is not a valid form; the verb is なきだす (jmdict: 泣き出す/なきだす, "to begin to cry"… | word-form/reading | FIX-SUPPLY-JA-BATCH-AUDIT-001 (a2sup (already repaired in audit WIP), commit pending) |
| M11-D-002 | ja | 301 | にょ | 「にょ」 — a lone non-word fragment; the only jmdict entry for にょ is 如/にょ, "tathata (the ultimate nature of all th… | word-form/reading | FIX-M11-CONTENT-JA-001 (board card at close) |
| M11-D-003 | ja | 301 | まぜるやさいにはしおでしたあじをつけました。 | 「まぜるやさいにはしおでしたあじをつけました。」 — 「しおでし」 is not a valid sequence: jmdict でし = 弟子 "pupil, disciple" only (n/adj-no), w… | word-form/reading | FIX-SUPPLY-JA-BATCH-AUDIT-001 scope-extension (a2sup.food.02 defect SURVIVES audited WIP) |
| M11-D-004 | ja | 301 | ゴミはこがこのちかくにあります。 | 「ゴミはこがこのちかくにあります。」 — 「ゴミはこ」 is not a word; intended 「ゴミ箱」 (jmdict: ゴミ箱/ごみ箱/塵箱, kana ごみばこ, "trash can, garbage … | word-form/reading | FIX-SUPPLY-JA-BATCH-AUDIT-001 scope-extension (a2sup.city.04 defect SURVIVES audited WIP) |
| M11-D-005 | ja | 306 | あめがやむのをおくないでまちました。 | "あめがやむのをおくないでまちました。" — おくないで is not a valid conjugation; jmdict for "おくない" prints only 屋内【おくない】"indoors" (n/ad… | word-form/reading | FIX-SUPPLY-JA-BATCH-AUDIT-001 scope-extension (a2sup.weather.06 defect SURVIVES audited WIP) |
| M11-D-006 | ja | 306 | はつゆきのニュースにこどもがよろびました。 | "はつゆきのニュースにこどもがよろびました。" — よろびました parses to no verb: jmdict "よろぶ" prints no entry, and the only nearby entry よろ… | word-form/reading | FIX-SUPPLY-JA-BATCH-AUDIT-001 (a2sup (already repaired in audit WIP), commit pending) |
| M11-D-007 | ja | 308 | 電車が悪くて会社に遅刻しました。 | "電車が悪くて会社に遅刻しました。" — 電車は悪いです is not a Japanese collocation: jmdict 悪い【わるい】adj-i glosses are "bad, poor, undesi… | word-form/reading | FIX-SUPPLY-JA-BATCH-AUDIT-001 (a2sup (already repaired in audit WIP), commit pending) |
| M11-D-008 | ja | 311 | げんきんではらうかきかれました。 | "げんきんでをはらうかきかれました。" — the tail かきかれました does not parse with げんきんでをはらう: jmdict lookup of "げんきんでをはらうかき" prints no… | word-form/reading | FIX-SUPPLY-JA-BATCH-AUDIT-001 scope-extension (a2sup.admin.15 defect SURVIVES audited WIP) |
| M11-D-009 | ja | 312 | エア | lesson_plan label "エア" in home_state vocab — jmdict lookup of "エア" prints no entry (no standalone Japanese wor… | word-form/reading | FIX-M11-CONTENT-JA-001 (board card at close) |
| M11-D-010 | ja | 313 | このみせではしちゃくをことっています。 | "このみせではしちゃくをことっています。" — ことっています does not parse: there is no verb yielding て-form ことって with an "accept" sense (… | word-form/reading | FIX-SUPPLY-JA-BATCH-AUDIT-001 (a2sup (already repaired in audit WIP), commit pending) |
| M11-D-011 | ja | 313 | ねあげのまえにまとめかいをしました。 | "ねあげのまえにまとめかいをしました。" — まとめかい parses to no word (jmdict lookup of "まとめかい" prints no entry), so the sentence's o… | word-form/reading | FIX-SUPPLY-JA-BATCH-AUDIT-001 scope-extension (a2sup.shop.03 defect SURVIVES audited WIP) |
| M11-D-012 | ja | 316 | ひはらい | label "ひはらい" prints no jmdict entry (lookup "ひはらい": entries 0); the household-context payment term with this s… | word-form/reading | FIX-M11-CONTENT-JA-001 (board card at close) |
| M11-D-013 | ja | 316 | ひはらいを します。 | "ひはらいを します。" — jmdict lookup of "ひはらい" prints no entry, so the object of the sentence is not a word; the inten… | word-form/reading | FIX-M11-CONTENT-JA-001 (board card at close) |
| M11-D-014 | ja | 324 | 接戦の末、一点点で______けました。 | "接戦の末、一点点で______けました。" — 一点点 is a duplicated 点 typo with no attested headword (jmdict lookup "一点点" prints 0 en… | cloze/answer | FIX-SUPPLY-JA-BATCH-AUDIT-001 scope-extension (a2sup.sport.08 defect SURVIVES audited WIP) |
| M11-D-015 | ja | 324 | 接戦の末、一点点で負けました。 | "接戦の末、一点点で負けました。" — same duplicated-点 typo as the cloze pair (jmdict "一点点" prints 0 entries; jmdict: 一点/１点【いって… | cloze/answer | FIX-SUPPLY-JA-BATCH-AUDIT-001 scope-extension (a2sup.sport.08 defect SURVIVES audited WIP) |
| M11-D-016 | ja | 326 | けいじょう の かき を かきました。 | "けいじょう の かき を かきました。" — the object けいじょう の かき parses to nothing: no けいじょう headword (jmdict prints 計上/形状/啓上 etc… | word-form/reading | FIX-M11-CONTENT-JA-001 (board card at close) |
| M11-D-017 | ja | 328 | よげんのために たいくを します。 | "よげんのために たいくを します。" — the sentence is nonsense as served: jmdict: 予言【よげん】n — "prediction, prophecy" (prophecie… | word-form/reading | FIX-M11-CONTENT-JA-001 (board card at close) |
| M11-D-018 | ja | 329 | もう ぜんぜん だいじょうぶ、______。 | "もう ぜんぜん だいじょうぶ、______。" — the served fragment uses ぜんぜん with an affirmative, contradicting the taught negativ… | cloze/answer | FIX-M11-CONTENT-JA-001 (board card at close) |
| M11-D-019 | ja | 329 | もう ぜんぜん だいじょうぶ、なおりました。 | "もう ぜんぜん だいじょうぶ、なおりました。" — same affirmative ぜんぜん defect in the full sentence (jmdict: 全然/全っ然【ぜんぜん】adv — "(not)… | word-form/reading | FIX-M11-CONTENT-JA-001 (board card at close) |
| M11-D-020 | ja | 330 | ______のために たいくを します。 | "______のために たいくを します。" — the served fragment cannot be completed into a grammatical sentence because たいく を します… | cloze/answer | FIX-M11-CONTENT-JA-001 (board card at close) |
| M11-D-021 | ru | 301 | а́ккуратно | stress mark wrong — served "а́ккуратно" puts stress on the first а; correct is "аккуратно" (stress on -ра́т-).… | stress-mark | FIX-M11-CONTENT-RU-001 (board card at close) |
| M11-D-022 | ru | 303 | выхо́дные | stress mark wrong — served "выхо́дные" puts stress on о; the dictionary norm is "выходны́е" (same as served it… | stress-mark | FIX-M11-CONTENT-RU-001 (board card at close) |
| M11-D-023 | ru | 330 | Посылку пришли курьером, упако́вка была́ цел | served line "Посылку пришли курьером, упаковка была целая." is a broken sentence — the perfective of "come" (п… | stress-mark | FIX-M11-CONTENT-RU-001 (board card at close) |

## NON-rows (deduped, not counted as new)

- ja-064 item 3 (ねんじ の みまい を しました。): NON-dedup(M9-D exposed row M9-D-006, never fixed — queue gap) — "ねんじ の みまい を しました。" — 年次の見舞い is not a thing (jmdict: 見舞い/見舞【みまい】n — "visit (to s…
- ja-066 item 11 (あんしょ を だしました。): NON-dedup(M9-D exposed row M9-D-008, never fixed — queue gap) — "あんしょ を だしました。" — the only jmdict headword read あんしょ is 暗所【あんしょ】n — "dark place,…
- ja-066 item 23 (ほうもんしょ): NON-dedup(M9-D exposed row M9-D-009/010, never fixed — queue gap) — "ほうもんしょ" — jmdict prints no entry for the served reading (nor for the presumed c…
- ja-067 item 12 (いあんしょ): NON-dedup(M9-D exposed row M9-D-008, never fixed — queue gap) — "いあんしょ" — jmdict prints no entry for the served reading (0 entries), so this voc…
- ja-067 item 18 (がんかじょう): NON-dedup(M9-D exposed row M9-D-012, never fixed — queue gap) — "がんかじょう" — jmdict prints no entry for the served reading (0 entries) nor for the…
- ja-068 item 11 (ちゅうおみまい): NON-dedup(M9-D exposed row M9-D-013, never fixed — queue gap) — "ちゅうおみまい" — jmdict prints no entry for the served reading (0 entries; the mid-se…
- ja-068 item 23 (ほうもんしょ を おくりました。): NON-dedup(M9-D exposed row M9-D-009/010, never fixed — queue gap) — "ほうもんしょ を おくりました。" — jmdict prints no entry for ほうもんしょ (nor for 訪問状/訪問書/訪問所 — sa…
- ja-072 item 4 (ゆびんきょくで てがみを だします。): NON-dedup(M9-D exposed row M9-D-007, never fixed — queue gap) — "ゆびんきょくで てがみを だします。" — the served form is missing the second long vowel of the w…
- ja-074 item 12 (しょうかいじょ を かきました。): NON-dedup(M9-D exposed row M9-D-014, never fixed — queue gap) — "しょうかいじょ を かきました。" — the only jmdict headword read しょうかいじょ is an office, not a w…
- ru-041 item 14 (Хорошее утро, наша кошка.): NON-dedup(addendum-4 Хорошее утро calque exposure, already on M9/M10 ledgers) — "Хорошее утро, наша кошка." — "Хорошее утро" is not the idiomatic morning greeti…
- ja-071 item 14: **FP** — quoted surface absent from served bytes (rule 1); re-check this surface in M12.

## Carried exposure (already-ledgered, re-counted M11 — see sim/exposure.json)

- RU addendum-4 stress rows (M3 addendum-4 + M9-D-001/002 со́звон): STILL LIVE, exposure month 8 — Добро́ 7/5d, тяжелее́ 16/8d, Хорошее утро 20/14d, обе́д 10/5d, в ку́хне 29/18d, плате́ж 68/10d, сче́т 74/12d, прие́мная 10/2d, со́звон 2/1d. Cause: FIX-M10-CONTENT-RU-002 (t_23acbf84) not landed; published 0.5.6 == HEAD bytes (both carry the rows).
- M9-D-003..014/016..018 JA rows: STILL LIVE month 3 (10 exact strings surfaced) — **queue gap: no fix lane existed**; FIX card created at M11 close.
- M10-D-001..039 (34 fixed-at-source): ZERO live surfaces in 301-330 walk — repo-side fix CONFIRMED riding HEAD (published 0.4.13 still carries them until republish). M10-D-040 е́щё 8/4d (unlanded RU-002 scope). Documented NO-CHANGE rows 016 (25/9d) 030 (49/14d) stay by ruling; 014/031 short-substring artifacts noted.

## Headline re-proof result (contract bullet: republish-window re-proof)

- RU published 0.5.6 byte-identical to HEAD (957/957 text lines): addendum-4 + RU-002-scope rows remain in BOTH → exposure continues (fix-card gate, not republish gate).
- JA published 0.4.13 vs HEAD 0.4.14: 33/39 M10-D strings gone from HEAD (fixed), 5 documented NO-CHANGE rows stay, M9-D JA rows present in BOTH (queue gap, now carded). Republish (0.4.14/0.4.15) still owner-gated and will clear the M10-D published exposure; supply-audit (0.4.15 WIP) must land before republish or its defects ride first.
