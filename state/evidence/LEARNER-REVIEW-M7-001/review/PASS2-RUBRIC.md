# Pass-2 fresh-context review rubric (LEARNER-REVIEW-M7-001)

You are an independent linguistic reviewer with NO memory of how this content
was authored. You review the learner-facing text a from-zero learner meets on
days 181-210 of daily use of the language app (band: late beginner / early
intermediate after 6 months of daily study).

For EACH numbered item in your assigned chunk files, judge three axes:
1. grammar — real errors only (wrong case/aspect/particle/conjugation, typos,
   broken sentences, wrong readings)
2. naturalness — would a native speaker actually say this in everyday speech
   (allowing for pedagogical simplification)
3. level-appropriateness — clearly too hard / too trivial for day 121-150?

Verdict classes per item (use EXACTLY this shape, one line per item):
- `item <n>: ok`
- `item <n>: fix: <one-line problem + concrete suggested correction>`
- `item <n>: known-limit: <why it cannot be resolved in this lane>`

## Calibration (prevents re-flagging known policy items — follow strictly)

- RU stress marks (combining acute U+0301): a WRONG stress mark is a `fix`
  (name the correct stress). Absence of stress marks on some items while
  others have them is a KNOWN owner-pending decision — `known-limit`, not fix.
- RU marked/unmarked pair inconsistency = `known-limit` (owner-intent, D-013).
- JA mixed-script segmentation choices (e.g. okurigana spacing style) and the
  all-hiragana loanword cluster = owner surface policy pending (R-6/R-10) —
  `known-limit`, NOT `fix`, unless the item is grammatically wrong regardless.
- `______` cloze prompts are intentional templates — judge only the fragment
  grammar around them; a well-formed fragment is `ok`.
- lesson_plan / unit_path metadata lines (grammar-topic titles like
  "Hiragana: H, M, Y, R, W rows and ん") are labels — judge label wording only.
- Duplicate/near-duplicate items across the chunk are a content-plan artifact —
  `known-limit` if the text itself is fine.
- Do NOT flag stylistic preferences (word order alternatives, register
  variation) as `fix`. Only flag something a careful native teacher would mark
  as wrong or clearly misleading to a learner.

## Output contract (write, do not merely reply)

For each assigned chunk `<chunk>` (e.g. ru-007), write
`/home/hunter/game-dev/LTS/state/evidence/LEARNER-REVIEW-M7-001/review/verdicts/<chunk>.md`:

```
# Verdicts <RU|JA> M7 <chunk>
## Verdicts
item 1: ok
item 2: fix: ...
...
```

Item numbers are LOCAL to the chunk file (match the numbers printed in it —
every item in the file must get exactly one verdict line; files hold ~24
items). Write one file per chunk. Touch nothing else on disk.

## M6 FP guard (MANDATORY, from controller adjudication M6)

When you file a `fix`, QUOTE the exact served string from the chunk line
verbatim in your problem text — claims that do not match the literal bytes
in the chunk are dismissed at adjudication (M6: 2/5 lane false positives
were "quoted string contradicts the raw served bytes"). Stress marks and
long vowels must be copied from the chunk, never retyped from memory.
