# FIX-M11-CONTENT-JA-001 — fix records (month-11 JA ledger rows, non-supply scope)

Ledger: `state/evidence/LEARNER-REVIEW-M11-001/defect-ledger.md` (rows M11-D-001..023).
Card scope (per board body): rows whose disposition names FIX-M11-CONTENT-JA-001.
Rows M11-D-001/003/004/005/006/007/008/010/011/014/015 name FIX-SUPPLY-JA-BATCH-AUDIT-001
(a2-supply file) and were NOT touched here (`languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl`
untouched — its lane owns them; scope-extension survivors are handled there).

Dictionary: jmdict-simplified 3.6.2 (`tmp/jmdict/jmdict-eng-3.6.2.json`), lane lookup
helper `state/evidence/LEARNER-REVIEW-M11-001/tools/m11_lookup.py jmdict <surface>`.

Verdict classes below follow the M8/M10 precedent: FIX rows land at pack source with a
citation; claims refuted by the rubric's own mandated lookup are documented NO-CHANGE
(misadjudication class, M8-D-014 / FIX-M10-CONTENT-JA-001 precedent: 5/39 there).

## FIX rows (7 ledger rows → 6 pack rows)

### M11-D-012 — ja.lex.admin.hiharai (lexicon/admin.jsonl)
- Served label 「ひはらい」 gloss "expense"; claim: 0 jmdict entries (correct —
  helper prints `"entries": 0`).
- Adjudication suggested 日払い【ひばらい】 (jmdict "daily wages; payment by the day").
  REJECTED (reasoned pick recorded per M6-D-003 precedent): 日払い is the wage-PAYMENT-
  SCHEDULE term (how a worker is paid — income side); the entry gloss ("expense"), the
  hosting sentence gloss ("I pay expenses.") and the hosting unit `ja.unit.money-out`
  (spending) all establish the payment (expense) sense.
- Fix: form/reading しはらい + kanji form 支払い — jmdict: 支払い/支払【しはらい】n —
  "payment" (helper: `"entries": 1`). Gloss retargeted "expense" → "payment" (jmdict
  gloss). Id stable (`ja.lex.admin.hiharai`; ids never surface-rename).

### M11-D-013 — ja.sent.pay-expense (sentences/entries.jsonl)
- Same word defect in the sentence; text+reading 「ひはらいを します。」 →
  「しはらいを します。」; romaji `shiharai wo shimasu.`; cloze_targets
  ["ひはらい"] → ["しはらい"] (verbatim substring of new text, pack.rs contains-check).

### M11-D-016 — ja.sent.ceremony-speech + ja.lex.formal2.keijou
- Served sentence 「けいじょう の かき を かきました。」 (gloss "I wrote the celebratory
  note.") AND the lexicon label 「けいじょう」 gloss "celebratory letter" (the label was
  served on day 326 per `sim/raw/ja-day326.json` — same defect string as the sentence).
- jmdict: けいじょう → 7 entries (刑場/形状/計上/啓上/警乗/経常/京城); none combines with
  かき into a document word. Defect confirmed for both pack rows.
- Adjudication suggested かじょうがき (箇条書き, "itemized form"). REJECTED: the
  sentence's own gloss ("celebratory note") and hosting unit `ja.unit.ceremony-speech`
  establish celebratory-note intent; かじょうがきを かきました would orphan the gloss.
- Fix (attested components, phrase pattern follows sibling ja.lex.formal2.chuuomimai /
  暑中お見舞い): 手紙【てがみ】n — "letter; note"; お祝い【おいわい】n — "congratulation;
  celebration; festival". 祝い状/祝状 checked FIRST: jmdict prints 0 entries for
  おいわいじょう/しゅくじょう — not used.
  - sentence: 「おいわいの てがみ を かきました。」; romaji `oiwai no tegami wo
    kakimashita.`; cloze_targets ["けいじょう"] → ["てがみ"].
  - lexicon: forms おいわいのてがみ (hiragana primary) + お祝いの手紙; readings
    おいわいのてがみ / "oiwai no tegami"; gloss "celebratory letter" kept (now
    compositional over attested heads).

### M11-D-017 + M11-D-020 — ja.sent.take-prevention (sentence + its cloze pair)
- Served 「よげんのために たいくを します。」; cloze fragment 「______のために たいくを
  します。」 is the same row (cloze_targets blanking).
- jmdict confirms: 予言【よげん】 = "prediction; prophecy" (not something done "for the
  sake of" in a health cluster); 体操【たいそう】 = "gymnastics; physical exercises";
  予防【よぼう】 = "prevention; protection (against); precaution".
- Fix: 「よぼうのために たいそうを します。」; romaji `yobou no tame ni taisou wo
  shimasu.`; cloze_targets ["よぼう","たいそう"].
- Related lexicon `ja.lex.body.taiku` 「たいく」 体育 KEPT (adjacent-row check, not a
  ledger row): jmdict attests 体育【たいいく/たいく】 "physical education; PE; gym
  (class)" — たいく is an attested reading (the claim's 退屈/たいくつ parse was a
  misattribution class the M10 lane also documented); the sentence collocation
  (たいくをする) was the defect, now 体操をする.

### M11-D-018 + M11-D-019 — ja.sent.cured (sentence + its cloze fragment)
- Served 「もう ぜんぜん だいじょうぶ、なおりました。」 — ぜんぜん with an affirmative
  contradicts the taught negative-polarity pattern (jmdict: 全然【ぜんぜん】adv —
  "(not) at all"). Cloze fragment 「もう ぜんぜん だいじょうぶ、______。」 is the same
  row (target なおりました).
- Fix: もう すっかり だいじょうぶ、なおりました。 — jmdict: すっかり — "all; completely;
  totally; entirely; thoroughly" (adverb fully compatible with affirmative
  だいじょうぶ). Romaji updated; cloze_targets unchanged (なおりました still verbatim).
- Related lexicon `ja.lex.work.zenzen` 「ぜんぜん」 gloss "not at all" KEPT — it teaches
  the polarity correctly (served d323; consistent with jmdict).

## NO-CHANGE rows (2 — misadjudication class; FP tally for M12)

### M11-D-002 「にょ」 — NO-CHANGE, FP
- Sim evidence (`sim/raw/ja-day301.json`): the served item is
  `item_id: ja.orth.hira.nyo#orthography-recognition`, `modality: orthography-recognition`,
  `kind: review`, `reason: due-review`, `gloss: "nyo"` — a spaced-review drill of the
  taught kana combination ja.orth.hira.nyo (hiragana.jsonl, teaching_order 82, mnemonic
  "に plus a small よ"), NOT a vocabulary word.
- The claim ("a lone non-word fragment … likely a truncation — suggest にゅういん")
  misreads a kana-recognition drill surface as a truncated lexeme. Replacing it would
  punch a hole in the kana curriculum. The rubric itself scopes label-type items to
  label wording; the label here is exactly the taught symbol.

### M11-D-009 「エア」 — NO-CHANGE, FP
- Claim's evidence quote: "jmdict lookup of 「エア」 prints no entry". Refuted by
  re-running the rubric-mandated tool: `m11_lookup.py jmdict エア` → `"entries": 1` —
  エア/エアー/エヤー ["エア","エアー","エヤー"] — "air".
- Claim's intent premise ("the home-appliance target is air conditioner, use エアコン")
  is contradicted by the hosting unit: `ja.unit.weather-climate` allowed_vocab is
  気候/最低/エア/地球/空 (weather terms) and the served gloss is "air". Nothing in the
  pack hosts this entry as an appliance. The surface is dictionary-attested and
  gloss-consistent; unit-cluster style preference (空気 vs エア) is explicitly a
  no-flag per rubric calibration.

## FP-rate note for LEARNER-REVIEW-M12-001
Fixer-side re-check found 2 additional misadjudications in this lane's scope
(M11-D-002 drill-as-word class; M11-D-009 dictionary-quote-false class — the lane
verifier checked claim-quote PRESENCE in served bytes but did not re-run the jmdict
lookups themselves). Effective M11 claim tally: FP 3/34 if the board adopts the
fixer-side recheck (1 original + 2 here). Recommend the M12 verifier re-run
`m11_lookup.py jmdict` output for every JA claim, not just quote presence.

## Audio
6 ids re-baked on the pack narrator (qwen3-tts / ono_anna) after the content fix —
ja.lex.admin.hiharai, ja.lex.formal2.keijou, ja.sent.pay-expense,
ja.sent.take-prevention, ja.sent.cured, ja.sent.ceremony-speech. ASR round-trip gate
results in `asr-final.jsonl` (this dir); words.jsonl karaoke rows re-timed for the
re-timed ids (proportional scale per M10 method; token labels updated to the new
surfaces 1:1). ja.lex.env.air NOT re-baked (NO-CHANGE row).

### Bake summary (bake.log, this dir)
`generate-pack-audio.py --pack languages/ja-JP --force --only <6 ids>` on the
pack narrator. Result line: `pack=languages/ja-JP assets=5350 generated=6
reused=0 refused=0 bytes=426014372` (6/6 first-request ok=True).

### ASR round-trip table (qa-asr.py --lang ja, large-v3-turbo, whisper-gate.sh)
Summary: `checked=6 passed=6 MISMATCH=0 TIMEOUT=0 WAV-MISSING=0 CHECK-ERROR=0`.

| id | status | ratio | expected (gate side) | whisper heard |
|---|---|---|---|---|
| ja.lex.admin.hiharai | ok | 1.0 | しはらい | 支払い |
| ja.lex.formal2.keijou | ok | 1.0 | おいわいのてがみ | お祝いの手紙 |
| ja.sent.pay-expense | ok | 1.0 | しはらいを します。 | 支払いをします |
| ja.sent.take-prevention | ok | 1.0 | よぼうのために たいそうを します。 | 予防のために体操をします。 |
| ja.sent.cured | ok | 1.0 | もう すっかり だいじょうぶ、なおりました。 | もうすっかり大丈夫。治りました。 |
| ja.sent.ceremony-speech | ok | 1.0 | おいわいの てがみ を かきました。 | お祝いの手紙を書きました |

### Karaoke re-timing table (media/words.jsonl rows; end <= audio seconds)
| id | sidecar tokens (new surfaces 1:1) | sidecar end (s) | audio (s) |
|---|---|---|---|
| ja.lex.admin.hiharai | しはらい | 0.72 | 0.96 |
| ja.sent.pay-expense | しはらいを / します。 | 1.22 | 1.52 |
| ja.sent.cured | もう / すっかり / だいじょうぶ、なおりました。 | 4.06 | 4.08 |
| ja.sent.take-prevention | よぼうのために / たいそうを / します。 | 2.46 | 2.48 |
| ja.lex.formal2.keijou | (no sidecar row — like the ja.sent.after-meal precedent) | — | 1.68 |
| ja.sent.ceremony-speech | (no sidecar row — same precedent) | — | 3.04 |

Boundary checks (verify-grep.txt PASS rows): all four sidecar rows end inside the
clip duration; the two no-sidecar ids were never sidecar-covered.
