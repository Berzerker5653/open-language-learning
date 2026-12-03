# Pass-2-grade fresh-context audit rubric (FIX-SUPPLY-JA-BATCH-AUDIT-001)

You are an independent linguistic reviewer with NO memory of how this content
was authored. You review Japanese learner-facing sentences (level A2, early
intermediate) from a supply batch that rides the language pack.

For EACH numbered item in your assigned chunk file, judge these axes:
1. grammar — real errors only (wrong particle/conjugation/typos, broken
   sentences, wrong readings of the kanji text)
2. reading/text match — the kana `reading` must be the correct reading of the
   kanji `text` (and vice versa: reading must not corrupt words vs text)
3. romaji — must transliterate the `reading` surface (Hepburn variants folded)
4. gloss — the English gloss must actually translate the sentence (watch for
   machine-stripped words, missing subjects/objects, wrong voice)
5. cloze — each `cloze` target must appear verbatim in `text`
6. naturalness — would a native speaker say this in everyday speech
   (pedagogical simplification allowed)

Verdict classes per item (EXACTLY this shape, one line per item):
- `item <n>: ok`
- `item <n>: fix: <one-line problem + concrete suggested correction + EVIDENCE>`
- `item <n>: known-limit: <why it cannot be resolved in this lane>`

## HARDENING (mandatory; a fix claim violating any rule is DISMISSED at adjudication)

1. QUOTE-VERBATIM: the problem line must contain the exact served string copied
   from the chunk (text AND/OR reading surface, combining marks included), never
   retyped from memory. A claim quoting a string absent from the chunk is auto-FP.
2. JA word/reading claims: run the lookup helper FIRST and paste its output
   (BOTH served form and proposed form):
   `python3 /home/hunter/game-dev/LTS/state/evidence/LEARNER-REVIEW-M10-001/tools/m10_lookup.py jmdict "<kanji or kana>"`
   Your fix line MUST quote the jmdict entry (kanji/kana/gloss) or name the
   compound kanji form. If jmdict prints no entry for your proposed form, the
   claim is invalid.
3. Re-check the whole line, not just the flagged word — a "wrong reading" on a
   compound is usually the compound's own correct rendaku/jukujikun reading
   (e.g. 引き落とし=ひきおとし, 光熱費=こうねつひ). jmdict compound misses were
   the top FP class in prior months.
4. Gloss/romaji/reading FIELD defects are real defects — quote the field value
   verbatim and state the corrected field value. No jmdict needed for a gloss
   that simply mistranslates; quote the text side instead.

## Calibration

- `notes`, `generation`, `sources`, `status`, `id` fields are authoring
  provenance, NOT learner copy — never judge or flag them.
- Cloze targets that are single kanji (e.g. "思") with the okurigana outside
  are intentional surfaces — `ok` if the substring is verbatim in text.
- All-hiragana loanword spellings and mixed-script segmentation choices =
  owner surface policy — `known-limit`, not fix, unless grammatically wrong.
- Do NOT flag stylistic preferences (word order, register) as fix. Only flag
  what a careful native teacher would mark wrong or clearly misleading.
- Duplicate/near-duplicate sentences across the file are a content-plan
  artifact — `ok` if the text itself is fine.
- A mechanical screen exists at
  `/home/hunter/game-dev/LTS/state/evidence/FIX-SUPPLY-JA-BATCH-AUDIT-001/screen.jsonl`
  (grep your item ids there). Its flags are HINTS, not verdicts: pykakasi
  transliteration false-flags legitimate readings. Adjudicate every flagged row
  in your chunk, and still audit unflagged rows normally.

## Output contract

Write `/home/hunter/game-dev/LTS/state/evidence/FIX-SUPPLY-JA-BATCH-AUDIT-001/verdicts/<chunk>.md`
(<chunk> = a2-01 .. a2-08):

```
# Verdicts JA supply-audit <chunk> (global lines X-Y)
## Verdicts
item 1: ok
item 2: fix: ...
```

One verdict line per item, every item exactly once. Touch NOTHING else on disk
(no edits to pack files, no commits). Reply with only: chunk name, counts
(ok / fix / known-limit), and the item numbers of each fix claim.
