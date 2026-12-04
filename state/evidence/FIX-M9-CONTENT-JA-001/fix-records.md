# FIX-M9-CONTENT-JA-001 — per-row fix records

Source of truth: `state/evidence/LEARNER-REVIEW-M9-001/defect-ledger.md` rows
M9-D-003..018 (16 JA rows; RU rows 001/002 belong to the RU lane). Citations
below are fresh quote-verbatim jmdict-simplified 3.6.2 lookups run in this lane
against `tmp/jmdict/jmdict-eng-3.6.2.json` (2026-12-03; the cached file is
kana-reading-sparse, so kana-absent claims also lean on the M9 ledger's
lane/controller jmdict quotes, which are marked as such). Lexicon id slugs stay
stable — unit claims pin ids, not surfaces (M10 precedent).

## Sentence rows changed (15 ids)

| ledger | id | old served surface | new served surface | other change | jmdict cite (verbatim) |
|---|---|---|---|---|---|
| 004 | ja.sent.keep-receipt | れいしゅうしょを とっておきます。 | りょうしゅうしょを とっておきます。 | text→領収書を とっておきます。; cloze れいしゅうしょ→りょうしゅうしょ; romaji | 領収書 「formal receipt (of payment; oft. hand-written)」; れいしゅうしょ 0 entries (M9 lane quote) |
| 006 | ja.sent.invitation-formal | ねんじ の みまい を しました。 | あけまして の みまい を しました。 | text 年次→新年; gloss "I sent New Year's greetings." | 年次 「annual, yearly」/「year (e.g. of graduation…)」 × 見舞い 「visit (to someone affected by illness or misfortune)…letter of sympathy」 — an annual-year adjective cannot modify a sympathy visit (collocation upheld) |
| 007 | ja.sent.send-letter | ゆびんきょくで てがみを だします。 | ゆうびんきょくで てがみを だします。 | cloze ゆびんきょく→ゆうびんきょく; romaji | ゆうびんきょく(郵便局) 「post office」; served correctly at item 709 per ledger (internal inconsistency); ゆびんきょく 0 entries (M9 lane quote) |
| 008 | ja.sent.legal-correspondence | あんしょ を だしました。 | ていあん を だしました。 | text あんしょ→提案; cloze あんしょ→ていあん; gloss "I made a proposal." | 暗所 「dark place / unlit spot / darkness」 — 暗所を出す meaningless; 提案 「proposal, proposition, suggestion」 (ledger intended word) |
| 010 | ja.sent.diplomatic-style | ほうもんしょ を おくりました。 | しつもんじょう を おくりました。 | text→質問状; cloze→しつもんじょう; gloss "I sent the written question." | 質問状 「written question, questionnaire」; 案内状 「letter of invitation」 also attested — ledger pick 質問状 kept (hosting unit already claims ja.lex.formal2.mimaijo 「get-well letter」, and the lane note disfavored 見舞い状 duplication) |
| 014 | ja.sent.correspondence-portfolio | しょうかいじょ を かきました。 | しょうかいじょう を かきました。 | text→紹介状; cloze→しょうかいじょう | 紹介所 「agency」 (served kana IS a real word but an agency cannot be かきました 'written'); 紹介状 「letter of introduction」; matches existing lexicon ja.lex.formal2.shoukaijo (audio already speaks しょうかいじょう → row NOT re-baked) |
| 015 | ja.sent.book-expensive / umbrella-big / rice-delicious / there-is-bag / eat-breakfast / wake-up / sleep-night | reading lacks sentence-final 。 | reading gets 。 (text unchanged — already punctuated) | cloze untouched | class fix per ledger ("punctuation completion in the source rows"); serving prefers the reading field. NOTE: media/manifest.jsonl row texts carry the same unpunctuated reading — the 7 clips are re-baked from the fixed reading for bytes-consistency; audio content is effectively identical (no audible 。), ASR-gated regardless |
| 017 | ja.sent.address-registration | とうきょとどけ を だします。 | てんきょとどけ を だします。 | text→転居届 を だします。; cloze→てんきょとどけ | 届 「report, notification, registration」 + 転居 「moving, changing residence, change of address」; とうきょ 0 entries (controller-verified per ledger) |
| 018 | ja.sent.public-debate | よろん の ぶんこう を べんきょう しました。 | よろん の ぶんけん を べんきょう しました。 | text→世論 の 文献; cloze よろん→ぶんけん; gloss "I studied the literature on public opinion." | 文献 「literature, books (reference), document」; ぶんこう quotes only 分光/分校/文匣/聞香 (controller-verified per ledger) — none fits 世論…を勉強する; cloze moved off よろん (世論 「public opinion…」 stays correct) |

## Lexicon rows changed (8 ids)

| ledger | id | old forms | new forms | readings/gloss | jmdict cite (verbatim) |
|---|---|---|---|---|---|
| 003 | ja.lex.formal.guchou | ぐちょう | くちょう + 口調 | くちょう/kuchou; gloss "greeting words" → "tone (of voice), manner of talking" | ぐちょう 0 entries (lane + this lane re-check); 口調 「tone (of voice), manner of talking」 (ledger/controller quote; 区長 「head of a ward」 also くちょう). The "greeting words" gloss was unsourced framework copy — retargeted with the word. Id slug `.guchou` kept (unit claim) |
| 005 | ja.lex.formal.gankou | がんこう | ねんがじょう + 年賀状 | ねんがじょう/nengajou; gloss "year-end" kept (「New Year's card」) | 年賀状 「New Year's card」. REASONED PICK over the ledger's かんこう/観光 「sightseeing, tourism」: the ledger fix satisfies the raw-kana reading but BREAKS the row gloss ("year-end") and the hosting 170-seasons unit (season-letter series; M9 lane itself overrode the mechanical pick for 見舞い状 at 009). 年賀状 is the everyday season-card word the series needs (cf. 見舞い状 「get-well letter」 暑中お見舞い 「summer greeting card」 siblings) |
| 009 | ja.lex.formal2.houmonsho | ほうもんしょ | しつもんじょう + 質問状 | しつもんじょう/shitsumonjou; gloss "letter of visit request" → "written question, questionnaire" | 質問状 「written question, questionnaire」 (ledger pick; letter-type series 紹介状/見舞い状/請求書); 案内状 「letter of invitation」 rejected to avoid duplicating the unit's get-well/invitation semantics — rationale in the 010 row |
| 011 | ja.lex.admin.inkan-shou | いんかんしょう (kana-only) | いんかんしょうめいしょ + 印鑑証明書 | いんかんしょうめいしょ; romaji kept inkan-shou→inkan-shoumeisho; gloss "seal certificate" kept | 印鑑証明書 「registered seal certificate, seal-registration certificate」; corroborated by pre-existing review rev-2026-11-20-a2-020 ("P3: いんかんしょう is clipped; formal 印鑑証明書") |
| 012 | ja.lex.formal2.gankajou | がんかじょう (kana-only) | がんしょ + 願書 | がんしょ/gansho; gloss "year-end greeting letter" → "(written) application" | 願書 「(written) application, written request, petition」 (ledger/unit pick: 市役所の書類 series with 印鑑証明書). Gloss re-target: the year-end-card sense is now carried by gankou→年賀状, so no duplicate survives |
| 013 | ja.lex.formal2.chuuomimai | ちゅうおみまい (kana-only) | しょちゅうおみまい + 暑中お見舞い | しょちゅうおみまい/shochuuomimai; gloss "midsummer greeting" kept | 暑中お見舞い 「summer greeting card, inquiry after someone's health in the hot season」 |
| 016 | ja.lex.admin.jushou-todoke | とうきょとどけ + 転居届 | 転居届 + てんきょとどけ | てんきょとどけ/tenkyo-todoke; gloss "change-of-address notice" kept | 転居 「moving, changing residence, change of address」 + 届 「report, notification, registration」; とうきょ 0 entries (controller-verified per ledger) |
| 018 | ja.lex.politics2.bunkou | ぶんこう + 分校 | ぶんけん + 文献 | ぶんけん/bunken; gloss "division" → "literature, documents" | 文献 「literature, books (reference), document」; 分校 reading for ぶんこう incompatible with the hosting unit (政治/世論 series) |

## Media

- 22 ids re-baked on narrator ono_anna (pack voice) — list = every row whose
  served kana surface changed (8 lex + 14 sentence incl. the M9-D-015 seven;
  ja.lex.formal2.shoukaijo and ja.sent.correspondence-portfolio excluded where
  noted). bake.log + ASR jsonl in this dir.
- words.jsonl karaoke sidecar rows for re-baked ids re-timed (proportional
  scale over changed durations, M10 method).

## Follow-up guard (M9-D-015 class, recorded not implemented)

Mechanical screen proposed: sentence rows where `text` ends in 。 but `reading`
lacks sentence-final punctuation (serving prefers `reading`). Belongs in the
supply mechanical screen (tools/ or scripts/ audit battery), NOT in this lane's
budget. Recorded here + in gates.log per card contract, and filed as board
follow-up card t_c13ae182 (FIX-M9D015-READING-PUNCT-GUARD-001, 2026-12-03).
