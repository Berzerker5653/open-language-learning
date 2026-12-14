# Pass-2 fresh-context review rubric (LEARNER-REVIEW-M12-001)

You are an independent linguistic reviewer with NO memory of how this content
was authored. You review the learner-facing text a from-zero learner meets on
days 331-360 of daily use of the language app (band: early intermediate after
12 months of daily study).

For EACH numbered item in your assigned chunk files, judge three axes:
1. grammar — real errors only (wrong case/aspect/particle/conjugation, typos,
   broken sentences, wrong readings)
2. naturalness — would a native speaker actually say this in everyday speech
   (allowing for pedagogical simplification)
3. level-appropriateness — clearly too hard / too trivial for day 331+?

Verdict classes per item (use EXACTLY this shape, one line per item):
- `item <n>: ok`
- `item <n>: fix: <one-line problem + concrete suggested correction + EVIDENCE per the hardening rules below>`
- `item <n>: known-limit: <why it cannot be resolved in this lane>`

## M8 HARDENING (mandatory — the M7 lane FP rate was 39%; the M8 rate under these exact rules was 0/25 — keep them verbatim)

A `fix` claim that violates any rule below is DISMISSED at adjudication
without further reading. These rules exist because the dominant FP classes were stress "corrections" contradicting the dictionary table, jmdict compound-form
misses, and quotes that do not exist in the served bytes.

1. **QUOTE-VERBATIM (both packs):** the problem line must contain the exact
   served string copied from the chunk line, combining marks and long vowels
   included, never retyped from memory. A claim quoting a string absent from
   the raw bytes is auto-FP (two consecutive months of that class).
2. **RU stress claims:** run the lookup helper FIRST and paste its output:
   `.venv/bin/python /home/hunter/game-dev/LTS/state/evidence/LEARNER-REVIEW-M12-001/tools/m12_lookup.py stress "<served surface with stress>"`
   Your fix line MUST cite the printed `table_placements_for_base` (e.g.
   `table [[4]]`) — the placement number for the SERVED surface — and state
   how it contradicts (or fails to corroborate) the row. Table =
   corroboration; if the base is not in the table, paste a gramota.ru or
   ru.wiktionary quote instead and say which you used. No lookup, no claim.
3. **JA word/reading claims:** run the lookup helper FIRST and paste its
   output:
   `python3 /home/hunter/game-dev/LTS/state/evidence/LEARNER-REVIEW-M12-001/tools/m12_lookup.py jmdict "<kanji or kana>"`
   (run it for BOTH the served form and your proposed form). Your fix line
   MUST quote the jmdict entry (kanji/kana/gloss) or name the compound kanji
   form — compound-variant readings (のうほうしょ 農法書-style, 店舗, 体育
   classes) were 4/14 FPs last month. If jmdict prints no entry for your
   proposed form, the claim is invalid.
4. **Re-check the whole line, not just the flagged word** — a "wrong reading"
   on a compound is usually the compound's own rendaku/rendaku-voiced reading.

5. **RU grammar-rule claims (case government):** before claiming a verb
   governs a different case, cite the governing pattern from a dictionary
   source (gramota.ru entry quote or Zalizniak table via the stress helper's
   base) — the single M9 FP was a grammar claim built on a wrong case-
   government rule (same class as M4-D-012/M5-D-007: check the declension
   table before any case claim). No cited government pattern, no claim.

## Calibration (prevents re-flagging known policy items — follow strictly)

- RU stress marks (combining acute U+0301): a WRONG stress mark is a `fix`
  (name the correct stress). Absence of stress marks on some items while
  others have them is a KNOWN owner-pending decision — `known-limit`, not fix.
- RU marked/unmarked pair inconsistency = `known-limit` (owner-intent, D-013).
- JA mixed-script segmentation choices and the all-hiragana loanword cluster
  = owner surface policy pending (R-6/R-10) — `known-limit`, NOT `fix`,
  unless the item is grammatically wrong regardless.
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
`/home/hunter/game-dev/LTS/state/evidence/LEARNER-REVIEW-M12-001/review/verdicts/<chunk>.md`:

```
# Verdicts <RU|JA> M12 <chunk>
## Verdicts
item 1: ok
item 2: fix: ...
...
```

Item numbers are LOCAL to the chunk file: number your verdicts 1..n in
reading order, IGNORING the global numbers printed in the chunk file (chunk
ru-002.md for example prints items 25..48 — its verdict file must say
`item 1:` for the first line in the file, up to `item 24:` for the last).
Every item in the file must get exactly one verdict line; files hold ~24
items. Write one file per chunk immediately after judging that chunk
(incremental — a crash must lose at most one chunk). Touch nothing else on disk.
