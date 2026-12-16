# FIX-RU-LEX-FORMS-GAP-CLOSE-001 — implementation contract

Board `t_6109697b` (parent `t_ac13f253` FIX-RU-VOCAB-COVERAGE-001).
Six learner surfaces are inflected forms of already-taught lexemes yet were
absent from every row's `forms[]`:

| surface | lexeme | row |
|---|---|---|
| `пахла`, `пахло` | `пахнуть` | `ru.lex.stories202611.pahnut` |
| `правду` | `правда` | `ru.lex.messages.pravda` |
| `рабочую` | `рабочий` | `ru.lex.study3.rabochiy` |
| `стоил` | `стоить` | `ru.lex.shopping.stoit` |
| `чего` | `что` | `ru.lex.personal.chto` |

## Why the generator did not do it

`scripts/derive-ru-forms.py` credits only `Parse.lexeme` of the row primary
surface's TOP parse. pymorphy3 lexemes are per-lexeme, not per-lemma: one
`normal_form` can own several lexemes (aspect, transitivity, POS homograph,
register). The six surfaces live in lexemes the generator never walks, so
`--check` stays green. `правду` is the second class: the row is refused
outright by the POS guard (`pos-mismatch:PRCL`).

## Decisions taken

1. **Per-row adjudication, not a generator change.** Measured
   (`under-collection-census.json`): 90 rows carry the same one-lexeme gap, and
   a same-lemma widening would import 321 surfaces outside their row's own POS
   scope — the `честь`-noun → `чёл/чти/чту/чтущий` case and the `стоит` →
   `стоять` case are the proof. The generator's own docstring already puts
   POS-parse selection out of scope for per-row adjudication.
2. **Dictionary-attested only** (the doctrine): every added surface is a
   pymorphy3 `DictionaryAnalyzer` lexeme member of the row's lemma, and its POS
   is inside `POS_CLASS_COMPAT` of the row's declared POS (asserted in code).
3. **Register filter** (this card's adjudication policy): surfaces tagged
   `Infr`/`Slng`/`Dist` are not credited on a neutral card; every hold is banked
   with its tag.
4. **POS labels adjudicated where the row contradicted its own gloss**:
   `рабочий` noun → adjective, `что` conjunction → pronoun (both pymorphy
   top-parse artifacts; precedent `FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001`).
   `gender` on `рабочий` stays masculine (citation form, `dorogoy` precedent).
5. **One removal, proven**: `што` in `ru.lex.personal.chto` — the pinned
   dictionary parses it `CONJ Dist` only, i.e. foreign-POS to the adjudicated
   row; 0 occurrences anywhere in `languages/` after the change; the row id stays
   taught by units 021/022.
6. **No stress claims, no audio**: readings and primary surfaces byte-identical
   to HEAD → zero audio impact, no re-bake, no manifest/words change.
7. Status stays `draft` on every touched row; `sources` untouched.

## Follow-ups

- Generator under-collection design lane (90 rows; numbers banked) — opened as
  a board child by this card.
- `t_9f375d13` (function words): the conjunction sense of `что` is now untaught
  by design; do not relabel `ru.lex.personal.chto` back.
- Republish flag: five lexicon rows changed → published ru archive lacks them
  (owner-gated `RU-REPUBLISH-057-001`, `t_55446456`).
