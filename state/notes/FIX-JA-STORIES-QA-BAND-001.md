# FIX-JA-STORIES-QA-BAND-001 — qa_stories cannot band ja stories

## Origin
tools/qa_stories.py derived every story's grading band from the third
dot-segment of the story id (RU convention `ru.story.<band>.<slug>`). JA
story ids are `ja.story.<slug>` (no band segment) -> band "???" ->
`unknown_band` ERROR. Measured pre-fix at HEAD a54f792f (and again at
HEAD c9c6726a): `qa_stories.py --pack languages/ja-JP` exit 1, 3 FAIL /
3 stories. Pre-existing since 134d77de (2026-12-03), ruled "needs its own
follow-up card, do not weaken" in FIX-SUPPLY-JA-BATCH-AUDIT-001; it was
the reason CONTENT-SUPPLY-JA-002's qa_stories acceptance closed on the ru
gate only.

## Frozen decisions (board card t_cfd94e72)
1. Optional explicit `band:` key in the story schema; the tool uses
   `story["band"]` when present, else the id third segment (ru behavior
   byte-identical, ru run stays 20/0).
2. Band VALUES derived, not guessed: sentences -> hosting unit(s) ->
   goal_id -> goals.yaml band (the pool_census.py ja-chain mapping);
   stories spanning bands take the highest (frontier-most). Record:
   state/evidence/FIX-JA-STORIES-QA-BAND-001/band-derivation.md (+
   sim/ja-band-derivation.json). Result: at-the-shop a2, first-day a1,
   my-day a1.
3. The vocab/new-lemma + stress sections are pymorphy3/Cyrillic-shaped
   RU morphology and cannot see ja text (measured 0/1090 ja sentence rows
   contain Cyrillic). They are gated off per pack script (no-Cyrillic-in-
   pack predicate) with a named `sections_skipped` NOTE — never silent.
   A real ja vocab/stress gate needs a kana/kanji-aware design of its own
   (future card, not scope of this one).

## Landed
- tools/qa_stories.py: band-key resolution + pack-script gate + NOTE.
- schemas/v0.2/story.schema.json: optional `band` (enum a1/a2/b1/b2/cp,
  engine-ignored; additionalProperties stays FALSE — the schema still
  rejects unknown keys).
- languages/ja-JP/stories/{at-the-shop,first-day,my-day}.yaml: derived
  band keys.
- scripts/test_qa_stories.py: 5 pins (new; did not exist at HEAD).
- docs/PACK_AUTHORING_CONTRACT.md: story row documents the optional key.

## Verification (state/evidence/FIX-JA-STORIES-QA-BAND-001/gates.log)
ja exit 0 with per-story bands shown; ru exit 0 20/0 byte-identical to
the HEAD baseline; 5/5 unit pins green (repo venv); cargo fmt/clippy/test
-p lts-langpack green (162/0 — validates both real packs + the schema
change end to end).

## Follow-ups visible from this lane (NOT in scope)
- ja.sent.greet-day is UNHOSTED (no unit content_refs; census UNREACHABLE
  shape) and sits in both at-the-shop and first-day. Cosmetic for this
  card (unhosted sentences contribute no band), worth a supply-lane note.
- A kana/kanji-aware ja vocab + reading-accuracy gate (the honest
  replacement for the gated-off RU sections on ja packs).
