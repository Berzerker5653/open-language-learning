# FIX-SUPPLY-JA-BATCH-AUDIT-001 — fix records (2026-12-03, board t_358a62b1)

Full-file pass-2 audit of languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl (185 rows).
Per-row reviewer evidence (verbatim quotes + jmdict lookups): `verdicts/a2-01..08.md`.
Machine screen pre/post: `screen.jsonl` / `screen-postfix.jsonl`. Adjudication data: `adjudication/`.

## 1. Language-surface fixes (23 rows — audio-affecting, re-baked + ASR-gated)

| line | id | field | served | fixed | reviewer source |
|---|---|---|---|---|---|
| 5 | ja.sent.a2sup.admin.05 | reading | `てつきはさんじのまえにおわります。` | `てつづきはさんじのまえにおわります。` | a2-01/item 5 |
| 17 | ja.sent.a2sup.admin.17 | text | `領収書は袋にとってあります。` | `領収書は袋に入れてあります。` | a2-01/item 17 |
| 17 | ja.sent.a2sup.admin.17 | reading | `りょうしゅうしょはふくろにとってあります。` | `りょうしゅうしょはふくろにいれてあります。` | a2-01/item 17 |
| 18 | ja.sent.a2sup.admin.18 | reading | `みつもりしょをさんつくらべてえらびました。` | `みつもりしょをみっつくらべてえらびました。` | a2-01/item 18 |
| 22 | ja.sent.a2sup.admin.22 | reading | `たいきょのたちかいいがひつようだとききました。` | `たいきょのたちあいがひつようだとききました。` | a2-01/item 22 |
| 30 | ja.sent.a2sup.city.05 | reading | `ひょうしきをみて、みぎにまががってください。` | `ひょうしきをみて、みぎにまがってください。` | a2-02/item 6 |
| 38 | ja.sent.a2sup.city.13 | text | `この部屋には家賃がはいっていません。` | `この部屋の家賃には光熱費がはいっていません。` | a2-02/item 14 |
| 38 | ja.sent.a2sup.city.13 | reading | `このへやにはやちんがはいっていません。` | `このへやのやちんにはこうねつひがはいっていません。` | a2-02/item 14 |
| 47 | ja.sent.a2sup.comm.09 | text | `電車が悪くて会社に遅刻しました。` | `電車が遅くて会社に遅刻しました。` | a2-02/item 23 |
| 47 | ja.sent.a2sup.comm.09 | reading | `でんしゃがわるくてかいしゃにちこくしました。` | `でんしゃがおそくてかいしゃにちこくしました。` | a2-02/item 23 |
| 47 | ja.sent.a2sup.comm.09 | cloze_targets | `['電車', '悪', '会社', '遅刻']` | `['電車', '遅', '会社', '遅刻']` | a2-02/item 23 |
| 50 | ja.sent.a2sup.comm.12 | reading | `とうじつははやめにかいじょうにくてください。` | `とうじつははやめにかいじょうにきてください。` | a2-03/item 2 |
| 72 | ja.sent.a2sup.fun.05 | reading | `おんがくかいではなまのえんそうががくしめました。` | `おんがくかいではなまのえんそうがたのしめました。` | a2-03/item 24 |
| 77 | ja.sent.a2sup.fun.10 | reading | `していせきなのにひとがすっていました。` | `していせきなのにひとがすわっていました。` | a2-04/item 5 |
| 89 | ja.sent.a2sup.health.04 | reading | `ちゅうしゃをみてこどもがなきでしました。` | `ちゅうしゃをみてこどもがなきだしました。` | a2-04/item 17 |
| 97 | ja.sent.a2sup.health.12 | reading | `きせいただしいせいかつでひろうがへりました。` | `きそくただしいせいかつでひろうがへりました。` | a2-05/item 1 |
| 103 | ja.sent.a2sup.rel.03 | reading | `えんりょしないでなにでもいってください。` | `えんりょしないでなんでもいってください。` | a2-05/item 7 |
| 122 | ja.sent.a2sup.rel.22 | reading | `おちこんでいるともだちをなぐめました。` | `おちこんでいるともだちをなぐさめました。` | a2-06/item 2 |
| 132 | ja.sent.a2sup.shop.07 | reading | `ねふだがぶんからないのでてんいんにききます。` | `ねふだがわからないのでてんいんにききます。` | a2-06/item 12 |
| 137 | ja.sent.a2sup.shop.12 | reading | `このみせではしちゃくをことっています。` | `このみせではしちゃくをことわっています。` | a2-06/item 17 |
| 152 | ja.sent.a2sup.sport.11 | reading | `マラソンのタイムがうえがってきました。` | `マラソンのタイムがあがってきました。` | a2-07/item 8 |
| 157 | ja.sent.a2sup.sport.16 | reading | `チームのしゅいがはれかわりました。` | `チームのしゅいがいれかわりました。` | a2-07/item 13 |
| 167 | ja.sent.a2sup.weather.03 | reading | `むししあつくてねむれませんでした。` | `むしあつくてねむれませんでした。` | a2-07/item 23 |
| 172 | ja.sent.a2sup.weather.08 | reading | `ふぶきでがいにでられないひがあります。` | `ふぶきでそとにでられないひがあります。` | a2-08/item 4 |
| 175 | ja.sent.a2sup.weather.11 | reading | `はれあいだがでたのでさんぽにでます。` | `はれまがでたのでさんぽにでます。` | a2-08/item 7 |
| 178 | ja.sent.a2sup.weather.14 | reading | `はつゆきのニュースにこどもがよろびました。` | `はつゆきのニュースにこどもがよろこびました。` | a2-08/item 10 |
| 184 | ja.sent.a2sup.weather.20 | reading | `もうしょのひがついてがいにでるのがこわい。` | `もうしょのひがつづいてそとにでるのがこわい。` | a2-08/item 16 |

Fleet-wide jmdict verification of every fix (served form + proposed form) is quoted in the reviewer
source file listed above; adjudication re-ran each lookup (helper m10_lookup.py jmdict).
Dismissed FP: line 149 ja.sent.a2sup.sport.08 — 一点点 (いってんいってん) is valid Japanese sports
register (jmdict compound-form miss class, the documented top-FP class); row unchanged.

## 2. Gloss retranslations (130 rows)

Mechanical stripped-hole detector found 54 overt holes; the independent claim lane flagged 126 rows;
union 128 rows retranslated by fresh-context revisers from text+reading (`adjudication/gloss-out-a/b.jsonl`,
inputs `gloss-batch-a/b`), then main-agent artifact scan (0 residual holes fleet-wide) and 24-row spot audit
(2 polish corrections: health.05 'prescribed medicine', weather.20 tense/猛暑). All other 55 rows kept
unchanged except the 2 language-fixed rows whose gloss the revisers already retranslated against the fixed text.

## 3. Romaji regeneration (173 rows rewritten, 12 already canonical)

romaji is a derived field; all 185 regenerated from the final `reading` surface with
`tools/romaji_gen.py` (canonical Hepburn: youon, geminates, long vowels, を=wo). The prior batch values
dropped youon y-glides (ちょう→'chiu') — the same bug existed in the pre-lane mechanical check, which is
why it flagged only 19/185 (see process-memo.md structural finding #2).

## 4. Cloze

Zero cloze containment defects pre-audit and post-audit (screen check A). Text changes on lines 38/47
re-aligned cloze_targets verbatim (悪 dropped from 47 after 悪→遅; line 38 targets 部屋/家賃 preserved).

## 5. Quarantine

None required — every defect repairable at source.
