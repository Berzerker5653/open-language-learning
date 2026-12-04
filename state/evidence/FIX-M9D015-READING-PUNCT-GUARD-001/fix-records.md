# FIX-M9D015-READING-PUNCT-GUARD-001 — fix records

Class (screen `scripts/check-ja-reading-punct.py`, rule RP1): ja sentence rows
whose `text` ends with a sentence-final mark (。！？, after folding closers
」』）) but whose `reading` ends without one. Serving prefers `reading`, so the
learner saw an unpunctuated surface (M9-D-015 class; this card generalizes the
row-level FIX-M9-CONTENT-JA-001 fix into a supply-battery screen + full sweep).

## Sweep result (HEAD 5fe3ef68, 2026-12-03)

- Prefix run: 61 flags, ALL in `languages/ja-JP/sentences/entries.jsonl`
  (`screen-prefix.jsonl`; exit 1). Every other ja sentence shard: 0 flags.
- Class = the 7 rows M9-D-015 fixed in the sibling FIX-M9-CONTENT-JA-001 lane
  (greet-morning … see-you-tomorrow; their reading 。-fix + fed-with-。 re-bake
  ride that lane's commit) + 54 further generator/authoring rows. All 61 marks
  are 。 (0 ？/！).
- Postfix run over the staged tree: 0 flags (`screen-postfix.jsonl`; exit 0).

## Row fixes (all 61; reading-only patches, ids stable)

Every fixed reading = old reading.rstrip() + the text's end-mark, applied by
json round-trip; only the `reading` field touched (asserted per row).

| id | text | reading (before) | reading (after) |
|---|---|---|---|
| ja.sent.after-meal | ごちそうさまでした。 | ごちそうさまでした | ごちそうさまでした。 |
| ja.sent.again-please | もういちど おねがいします。 | もういちど おねがいします | もういちど おねがいします。 |
| ja.sent.book-expensive | この ほんは たかいです。 | この ほんは たかいです | この ほんは たかいです。 |
| ja.sent.buy-bread | パンを かいます。 | パンを かいます | パンを かいます。 |
| ja.sent.can-speak | にほんごが すこし はなせます。 | にほんごが すこし はなせます | にほんごが すこし はなせます。 |
| ja.sent.can-understand | にほんごが すこし わかります。 | にほんごが すこし わかります | にほんごが すこし わかります。 |
| ja.sent.cold-tomorrow | あしたは さむいです。 | あしたは さむいです | あしたは さむいです。 |
| ja.sent.come-home | うちへ かえります。 | うちへ かえります | うちへ かえります。 |
| ja.sent.dislike-coffee | コーヒーが きらいです。 | コーヒーが きらいです | コーヒーが きらいです。 |
| ja.sent.dont-understand | すみません、わかりません。 | すみません、わかりません | すみません、わかりません。 |
| ja.sent.drink-coffee | コーヒーを のみます。 | コーヒーを のみます | コーヒーを のみます。 |
| ja.sent.eat-before-words | いただきます。 | いただきます | いただきます。 |
| ja.sent.eat-breakfast | あさ、ごはんを たべます。 | あさ、ごはんを たべます | あさ、ごはんを たべます。 |
| ja.sent.excuse-me | すみません。 | すみません | すみません。 |
| ja.sent.family-four | かぞくは よにんいます。 | かぞくは よにんいます | かぞくは よにんいます。 |
| ja.sent.friend-student | ともだちは がくせいです。 | ともだちは がくせいです | ともだちは がくせいです。 |
| ja.sent.go-school | がっこうへ いきます。 | がっこうへ いきます | がっこうへ いきます。 |
| ja.sent.go-station | えきへ いきます。 | えきへ いきます | えきへ いきます。 |
| ja.sent.greet-day | こんにちは。 | こんにちは | こんにちは。 |
| ja.sent.greet-evening | こんばんは。 | こんばんは | こんばんは。 |
| ja.sent.greet-morning | おはようございます。 | おはようございます | おはようございます。 |
| ja.sent.greet-night | おやすみなさい。 | おやすみなさい | おやすみなさい。 |
| ja.sent.greet-teacher | せんせい、こんにちは。 | せんせい、こんにちは | せんせい、こんにちは。 |
| ja.sent.half-past | さんじはんです。 | さんじはんです | さんじはんです。 |
| ja.sent.here-it-is | ここです。 | ここです | ここです。 |
| ja.sent.how-much | いくらですか。 | いくらですか | いくらですか。 |
| ja.sent.hundred-yen | ひゃくえんです。 | ひゃくえんです | ひゃくえんです。 |
| ja.sent.i-drink-water | わたしは みずを のみます。 | わたしは みずを のみます | わたしは みずを のみます。 |
| ja.sent.i-eat-rice | わたしは ごはんを たべます。 | わたしは ごはんを たべます | わたしは ごはんを たべます。 |
| ja.sent.like-tea | わたしは おちゃが すきです。 | わたしは おちゃが すきです | わたしは おちゃが すきです。 |
| ja.sent.my-father-teacher | ちちは せんせい です。 | ちちは せんせいです | ちちは せんせいです。 |
| ja.sent.my-name-wa | わたしの なまえは タナカです。 | わたしの なまえは たなかです | わたしの なまえは たなかです。 |
| ja.sent.name-desu | タナカです。 | たなかです | たなかです。 |
| ja.sent.nice-meet | はじめまして。 | はじめまして | はじめまして。 |
| ja.sent.nice-to-meet | どうぞ よろしく おねがいします。 | どうぞ よろしく おねがいします | どうぞ よろしく おねがいします。 |
| ja.sent.rain-today | きょうは あめです。 | きょうは あめです | きょうは あめです。 |
| ja.sent.read-book | ほんを よみます。 | ほんを よみます | ほんを よみます。 |
| ja.sent.rice-delicious | ごはんは おいしいです。 | ごはんは おいしいです | ごはんは おいしいです。 |
| ja.sent.see-you-tomorrow | またあした。 | またあした | またあした。 |
| ja.sent.sleep-night | よる、ねます。 | よる、ねます | よる、ねます。 |
| ja.sent.slowly-please | ゆっくり はなしてください。 | ゆっくり はなしてください | ゆっくり はなしてください。 |
| ja.sent.study-japanese | にほんごを べんきょうします。 | にほんごを べんきょうします | にほんごを べんきょうします。 |
| ja.sent.thanks-polite | ありがとうございます。 | ありがとうございます | ありがとうございます。 |
| ja.sent.that-is-pen | それは ペンです。 | それは ペンです | それは ペンです。 |
| ja.sent.there-is-bag | つくえの 上に かばんが あります。 | つくえの うえに かばんが あります | つくえの うえに かばんが あります。 |
| ja.sent.there-is-cat | ねこが います。 | ねこが います | ねこが います。 |
| ja.sent.this-is-book | これは ほんです。 | これは ほんです | これは ほんです。 |
| ja.sent.three-books | ほんを さんさつ かいます。 | ほんを さんさつ かいます | ほんを さんさつ かいます。 |
| ja.sent.three-oclock | いま さんじです。 | いま さんじです | いま さんじです。 |
| ja.sent.today-monday | きょうは げつようびです。 | きょうは げつようびです | きょうは げつようびです。 |
| ja.sent.tomorrow-tuesday | あしたは かようびです。 | あしたは かようびです | あしたは かようびです。 |
| ja.sent.two-people | ふたり います。 | ふたり います | ふたり います。 |
| ja.sent.umbrella-big | その かさは おおきいです。 | その かさは おおきいです | その かさは おおきいです。 |
| ja.sent.understand | わかります。 | わかります | わかります。 |
| ja.sent.wake-up | まいにち じゅうじにおきます。 | まいにち じゅうじにおきます | まいにち じゅうじにおきます。 |
| ja.sent.walk-park | こうえんを あるきます。 | こうえんを あるきます | こうえんを あるきます。 |
| ja.sent.watch-tv | テレビを みます。 | テレビを みます | テレビを みます。 |
| ja.sent.weather-good | きょうは てんきが いいです。 | きょうは てんきが いいです | きょうは てんきが いいです。 |
| ja.sent.what-is-this | これは なんですか。 | これは なんですか | これは なんですか。 |
| ja.sent.what-time | いま なんじですか。 | いま なんじですか | いま なんじですか。 |
| ja.sent.where-station | えきは どこですか。 | えきは どこですか | えきは どこですか。 |
## Audio (K-65 invariant: media row text must equal a declared reading)

Adding 。 to a reading makes the existing audio row fail
`media_text_not_declared_reading` (crates/langpack/src/audit.rs), so:

- 54 rows re-baked 2026-12-03 on the pack narrator ono_anna (qwen3-tts) via
  `scripts/generate-pack-audio.py --tts qwen3 --speaker ono_anna --language
  japanese --force --only <54 ids>`; 54/54 ok, 0 failed
  (`bake.log`, unit lts-m9d015-bake1, marker `BAKE-EXIT 0`).
- The sibling lane had already re-baked its 7 rows fed-with-。 (wavs 18:57–18:59
  local); their manifest rows are in this commit's staged set.
- ja audio accepted on trust per owner audio-QA policy (no ASR round required
  for ja); the bake is mandatory for the invariant, not for review.

## Karaoke sidecar (media/words.jsonl)

58/59 class ids with an existing sidecar row were proportionally re-timed
(s/e scaled by new_seconds/old_seconds, M10 proportional method; surfaces
unchanged). `ja.sent.after-meal` has no karaoke row (none existed at HEAD;
bake does not create sidecar rows) — no-op, recorded honestly.

## Screen behavior (frozen contract)

- Exit 1 on violations; `--out flags.jsonl` records ids for adjudication.
- No `--fix`: fixes are lane work (row patch + re-bake), never a flag here.
- unittest ratchet (`scripts/test_check_ja_reading_punct.py`, 6 tests incl.
  test_shipped_pack_is_clean) keeps the ja pack free of the class going
  forward.
