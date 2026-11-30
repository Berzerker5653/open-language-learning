# LEARNER-REVIEW-M9-001 defect ledger (days 241-270, RU + JA)

Adjudication per M4-D-012/M5-D-007 + M8 rubric (quote-verbatim; RU stress
claims cite Zalizniak-table placement; JA claims quote jmdict; absent-string
claims auto-FP). 133 chunks / 3184 items / 133 verdict files. Lane fix claims
28 → controller-adjudicated below.

## New rows

- **M9-D-001** [ru] item 1251 "Вечеро́м мы пи́ем чай с пи́рогом." — stress.
  Сerved surface `Вечеро́м` claims placement 6; `m9_lookup.py stress` on the
  exact served bytes → base вечером, table_placements_for_base **[[2]]**
  (ве́чером), in_heads true; corroborated by ru.wiktionary
  {{transcription-ru|ве́чером}}. Sentence-template marking wrong (same class
  as M8-D-004/005 — lexicon row not implicated).
- **M9-D-002** [ru] item 1424 "со́звон" — stress. Base созвон not in
  Zalizniak heads (table_placements_for_base [], verified controller-side);
  ru.wiktionary {{сущ-ru|созво́н|м 1a}} → созво́н. Dictionary fallback path.
- **M9-D-003** [ja] item 574 `ぐちょう` — wrong-reading (voicing).
  jmdict ぐちょう 0 entries (lane-pasted); くちょう attested: 口調 「tone
  (of voice), manner of talking」 / 区長 「head of a ward」
  (controller spot-verified).
- **M9-D-004** [ja] item 600 `れいしゅうしょを とっておきます。` —
  non-word. jmdict れいしゅうしょ 0 entries; 領収書 = りょうしゅうしょ
  「formal receipt (of payment)」.
- **M9-D-005** [ja] item 684 `がんこう` — wrong-reading (voicing). Only
  literary 眼光/雁行 match; everyday 観光 = かんこう 「sightseeing,
  tourism」 (everyday-vocab siblings in unit).
- **M9-D-006** [ja] item 699 `ねんじ の みまい を しました。` —
  collocation. jmdict 年次 「annual, yearly」 × 見舞い 「visit (to someone
  affected by illness or misfortune)」 — a 見舞い is not an annual event;
  template auto-fill error (cf. item 698).
- **M9-D-007** [ja] item 711 `ゆびんきょくで てがみを だします。` —
  long-vowel drop. jmdict ゆびんきょく 0 entries; 郵便局 = ゆうびんきょく
  (served correctly two items earlier, 709 — internal inconsistency).
- **M9-D-008** [ja] item 780 `あんしょ を だしました。` — collocation/
  non-word combo. jmdict 暗所 「dark place」 — 暗所を出す is meaningless;
  intended 提案 (ていあん) per template series.
- **M9-D-009** [ja] item 806 `ほうもんしょ` — non-word. jmdict 0 entries;
  letter-type series (紹介状 793, 見舞い状 809, 請求書 798) suggests
  質問状 しつもんじょう 「written question」.
- **M9-D-010** [ja] item 861 `ほうもんしょ を おくりました。` — non-word,
  second surface (send-a-letter frame; 案内状 あんないじょう 「letter of
  invitation」 per lane — pack lane may prefer 見舞い状 given unit).
- **M9-D-011** [ja] item 830 `いんかんしょう` — truncated non-word.
  jmdict 0 entries; municipal-documents unit → 印鑑証明書 いんかんしょうめいしょ.
- **M9-D-012** [ja] item 834 `がんかじょう` — non-word (inserted か).
  jmdict 0 entries; same unit → 願書 がんしょ 「(written) application」.
- **M9-D-013** [ja] item 853 `ちゅうおみまい` — truncated non-word.
  jmdict 0 entries; season-letter unit → 暑中お見舞い しょちゅうおみまい.
- **M9-D-014** [ja] item 906 `しょうかいじょ を かきました。` — collocation.
  CONTROLLER-REAUTHORED claim: lane quoted `しょうかいしょ` (absent from
  served bytes — auto-FP as written), but the SERVED surface
  `しょうかいじょ` IS jmdict 紹介所 「agency」 (controller lookup) — a
  referral agency cannot be かきました ('written'); letter-writing series
  (cf. 889 びじゅつ の てがみ を かきました) → 紹介状 しょうかいじょう
  「letter of introduction」. Row upheld on re-authored evidence.
- **M9-D-015** [ja] items 839, 842, 849, 854, 870, 891, 892 — generator
  defect class: sentence-final 。 missing on 7 basic-sentence surfaces
  (e.g. `この ほんは たかいです`, `よる、ねます`; same words appear with
  。 elsewhere — 843 is the punctuated twin of 842). Verbatim-checked
  controller-side. One lane = punctuation completion in the source rows.
- **M9-D-016** [ja] item 1013 card `とうきょとどけ` — non-word.
  jmdict とうきょ 0 entries (controller-verified); 転居届 = てんきょとどけ
  「notification of one's change of address」 (theme match: ひっこしの
  とどけ items 1362/1443).
- **M9-D-017** [ja] item 1014 `とうきょとどけ を だします。` — second
  surface of M9-D-016 (届を出す collocation confirmed via jmdict 届).
- **M9-D-018** [ja] item 1034 `よろん の ぶんこう を べんきょう しました。`
  — wrong word. jmdict ぶんこう = 分光/分校/文匣/聞香 only (controller-
  verified, all incompatible with 世論…を勉強する); 文献 ぶんけん
  「literature, documents」.

## Dismissed / NON-rows (queue dups first, per RUN-2 recipe)

- item 951 `слаще́` (ru-040) — **NON-ROW, queue dup**: слаще́ is an existing
  FIX-M3-CONTENT-RU-002 addendum row (this month's exposure re-count 28 hits/
  8 days, itemized in sim/exposure.json). Claim itself table-valid [[3]] —
  the row is real and already queued. NOTE: FIX-M3 shipped repo-side on
  2026-11-30 (9be22007, allowlist program complete 156→0); exposure here is
  the pre-fix sim chain state; cleared at republish window.
- item 1693 `Мы завтрака́ем в ку́хне.` (ru-071) — **NON-ROW, queue dup**:
  в ку́хне is an existing FIX-M3 queue row (exposure 25 hits/13 days).
  Additionally the lane's rule ("завтракать requires на") overstates: в+ Prep
  location is grammatical, register-preference territory — no standalone row.
- item 485 `ともだち に さげん を はなしました。` (ja-021) — **NON-ROW,
  queue dup**: same defect/surface as shipped **M8-D-021** (FIX-M8-CONTENT-
  JA-001 shipped 2026-11-30, repo fixed e4997dd7/95026717, pending
  republish). M9 exposure of the stale string: 59 hits/4 days (sim chain
  predates the fix — expected).
- item 818 `Потом мы долго писали об этом письма.` (ru-035) — **DISMISSED
  (1 FP, 1/28 = 3.6%)**: the invoked rule is wrong — об этом attaches to
  писать ('write about this'), it does not government-letter the noun;
  письма as acc-pl ("писали письма") is formally valid, so the cited
  declension cell does not establish an error. Kept as a naturalness note
  (word order is literary-stiff); no fix lane on a contested rule.
- All 389 `known-limit` lane verdicts = D-013 marked/unmarked pair policy,
  R-6/R-10 all-hiragana loanword policy, duplicates, bare-mora drill tiles
  — policy classes, no rows.

## Audio (ASR chain omarchy CPU lane, md5-gate 9b02b51c…==HEAD, CUDA='' verified; pilot-20 20/20 landed before full stages)

- **M9-D-019** [ru] served-audio subset (**1183**): **1182 ok / 1 flagged
  (0.08%)** — M8 0.2%, M7 0.5%: fourth-improvement trend. Double-audit done:
  live `qa-asr.verdict()` re-score of the stored pair (есть vs «Есть
  тюрьмы.» → MISMATCH 0.556, no rescue) + deterministic duration recompute
  (0.50s ≤ 1.00s cap). Single flag = `ru.lex.family.est` = the
  ALREADY-DISPOSITIONED gate blind-spot class (RU-ASR-REPAIR-001 rung 2,
  M8-D-025 recurrence; clip stays on original silero-baya take, native «Есть
  ✓»). **No stable garbles this month, no new lane.**
- **M9-D-020** [ja] served-clip subset (**1684**): **1556 ok / 128 flagged
  (7.6%)** — M8 7.3%, M7 7.2%: stable band, no escalation. Class split:
  105 phonetic-mismatch (dominant known turbo-unfit classes: kanji-converted
  heard vs kana expected ほけんじょう→「保健所。」 ratio 0.73,
  long-vowel/geminate mis-hears きょうふきん→「キャーフキン」,
  でんき→「ねんき」), 23 duration-suspect (deterministic cap, no transcription
  recorded); 0 jmdict-rescued this month (live-verdict re-score). Note:
  several flags (ほけんじょう/とうか/きょうふきん surfaces) are audio of the
  FIX-M8 wrong-reading rows — ASR corroborates the TTS spoke the WRONG
  reading as written; repo fix e4997dd7/95026717 + re-bake takes land at the
  republish window. Owner policy: ja audio accepted on trust — recorded,
  NO ja repair lane.

## Exposure cross-check summary (sim/exposure.json, RUN 1, pre-fix chain)

FIX-M3-RU 6th month: хо́лодное 68/30d, короче́ 31/7d + слаще́ 28/8d BACK
(were ZERO in M8 — R-7 rotation), тяжелее́ 30/7d, еще́ 28/9d, в ку́хне
25/13d, хорошее утро 11/7d; addendum-4 bleeding 3/6 (выхо́дные 4/2,
обяза́нности 8/2, де́длайн 8/2; крова́ть/Се́годня/Это___да ZERO).
FIX-M5/M6-JA ZERO re-confirmed with orth-tile attribution proof.
FIX-M7-JA かふく 43/2d (2nd month; shipped repo-side 2026-11-30 e4997dd7).
FIX-M8-JA: のうほうしょ 404/8d, とうか 270/7d, ほけんじょう 116/5d,
きょうふきん 92/3d, さげん 59/4d, ちゅ 42/11d (attributed legit orth tile),
きお-trunc 29/2d; zero this month: とらいおん/コーヒー-template/気を中止/
ぱてん/ますーじ. All FIX-M7/M8 repo-side fixed 2026-11-30; exposure is
pre-republish.
