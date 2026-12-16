# FIX-RU-LEX-FORMS-GAP-CLOSE-001 — findings: per-skip-reason

Card `t_6109697b`. The card asked for the explanation FIRST: why
`scripts/derive-ru-forms.py --check` is GREEN while six learner surfaces are
forms of already-taught lexemes yet sit in no row's `forms[]`.

Files here:

| file | what it proves |
|---|---|
| `skip-reasons-before.json` (+ `.py`) | the shipped `derive()`'s own skip reason per surface, read from lexicon rows in `git show HEAD:` (never the working tree) |
| `lexeme-probe.txt` (+ `.py`) | the pymorphy3 lexeme structure behind each skip: the lexeme the generator walks vs the one the learner surface actually lives in |
| `under-collection-census.json` (+ `.py`) | repo-wide: how many rows this class affects, and what a blanket widening of the generator would import |
| `adjudication-report.json` (+ `repair_rows.py`) | every added surface with its dictionary tag, codepoints, the register-held surfaces, the dropped surface and the POS relabels |
| `census-after.json`, `classify-after-summary.json` | coverage proof: the six left the untaught census; the `form-of-taught-lemma` class emptied |
| `gates.log`, `exits.tsv` | the 10-step ru lane battery, all exit 0 |

## 1. The four skip reasons the shipped generator can emit

`derive()` (scripts/derive-ru-forms.py) returns one of these per row; `--check`
only reports DRIFT, never a coverage gap, so every one of them leaves the file
green.

| reason | when | repo-wide count at HEAD (`under-collection-census.json`) | among the six |
|---|---|---|---|
| `no-new-forms` | every member of the walked lexeme is already listed | 4611 | **4** (пахла, пахло, стоил, чего) + `рабочую`'s NOUN-lexeme exhaustion |
| `pos-mismatch:<POS>` | the TOP parse's POS contradicts `POS_CLASS_COMPAT` of the row (the bruiseguard of FIX-RU-SUP4-BRUISE-FORMS-001) → the whole row is refused, its correct lexeme never walked | 7 | **1** (`правду`: `pos-mismatch:PRCL`) |
| `phrase-or-unparsed` | primary surface is not a single Cyrillic token | 24 | 0 |
| `predictive-only` | no DictionaryAnalyzer parse at all (pymorphy's suffix model would be needed) | 10 | 0 |

## 2. The root cause behind the `no-new-forms` four: one lexeme per walk

`Parse.lexeme` is **per-lexeme, not per-lemma**. Russian surfaces share a
`normal_form` across several dictionary lexemes — aspect pairs, transitivity
variants, POS homographs, register variants. `derive()` parses the row's primary
surface and credits **only `top.lexeme`**, so any surface in a sibling lexeme is
invisible, and `--check` stays green because the generator faithfully re-derives
the one lexeme it chose.

Measured per surface (`lexeme-probe.txt` §2):

| surface | row (declared POS) | parses of the primary surface | lexeme the generator walks | lexeme the surface lives in |
|---|---|---|---|---|
| `пахла`, `пахло` | `stories202611.pahnut` (verb) | `INFN,perf,intr` 0.5 **and** `INFN,impf,intr` 0.5 (tie) | PERFECTIVE — 29 surfaces, all already listed | IMPERFECTIVE — 58 surfaces, incl. `пах`/`пахла`/`пахли`/`пахло`… (the row's gloss is "to smell", both pack sentences are imperfective) |
| `рабочую` | `study3.rabochiy` (noun) | `NOUN,anim,masc` 0.444 > `ADJF` 0.333 | NOUN ("worker") — 8 surfaces, all already listed | ADJF — 17 surfaces, incl. `рабочую` (the row glosses "working (adj)"; the sentence is `рабочую почту`) |
| `стоил` | `shopping.stoit` (verb) | 3-way 0.333 tie: `стоить` Impe / `стоить` tran / `стоять` | impersonal `стоить` — {`стоит`,`стоило`,`стоить`} | transitive `стоить` — 42 surfaces, incl. `стоил` (sentence: `билет стоил недорого`) |
| `чего` | `personal.chto` (conjunction) | `CONJ` 0.922 dominant | CONJ — {`что`,`што`} | NPRO — 9 surfaces, incl. `чего` (sentence: `чего нет на карте`) |

`правду` is the other class: `правда` is a 3-way 0.3333 tie
(`PRCL` / `NOUN,inan,femn nomn` / `CONJ,Prnt`), the particle wins the tie-break,
and the POS guard refuses the row outright (`pos-mismatch:PRCL`) — so the
dictionary noun lexeme (10 surfaces, incl. `правду`) was never reached.

Both classes are **generator-policy gaps, not data errors**: the six surfaces are
all dictionary-attested and all sit in a legitimate lexeme of the row's lemma.

## 3. Why the fix is per-row and not a generator change

`under-collection-census.json` (HEAD, 4652 rows):

- **90 rows** have a primary surface whose dictionary parses span **more than one
  same-lemma lexeme** — the class is latent pack-wide, not limited to these six.
- A blanket widening (union of `lexeme` over every same-lemma dictionary parse)
  would touch **52 rows / +811 surfaces**, of which **26 rows / +321 surfaces land
  outside the row's own POS scope** — it would import cross-word paradigms.
- Two measured contamination cases:
  - parsing the NOUN `честь` ("honor") also yields a dictionary parse
    `INFN,impf,tran` with **`normal_form == "честь"`** (pymorphy3 2.0.6; the
    dictionary also carries a separate `чтить` lemma — measured both ways), and
    that INFN parse's 41-surface lexeme contains the verb paradigm
    (`чёл`,`чти`,`чту`,`чтущий`…). A same-lemma walk therefore imports them into
    the noun row `ru.lex.future2.chest` — surfaces of a different word.
  - the cost row's surface tops-parses across `стоить`(Impe) / `стоить`(tran) /
    `стоять`, so a POS-compatible-parse walk would import the standing verb's
    paradigm into a "costs, is worth" row — the lexeme line
    `FIX-RU-STRESS-STOIT-COST-001` already drew for this very row.
- The generator's own docstring already ruled this layer out: *"Choosing a
  POS-compatible parse instead (and so deriving the \*right\* paradigm for these
  rows) is deliberately out of scope — it changes pack content row by row and
  belongs with the per-row adjudication."*

So: the right layer for this card is **per-row adjudication** (the precedent set
by `FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001`), and the systematic question is a
separate design lane (follow-up card opened, see `write-up.md` §7).

## 4. Register filter (new, hand-adjudication only)

Surfaces whose OpenCorpora grammemes carry **Infr / Slng / Dist** are not credited
on a neutral learner card. Withheld and banked per surface with tags in
`adjudication-report.json`:

- `ru.lex.stories202611.pahnut`: the `пахший` past-participle series (13 surfaces,
  all `PRTF,…,Infr`) and the `пахнул/пахнула/пахнули/пахнуло` series **as
  imperfective** members (`Infr` in the IMPF lexeme; they stay taught — they are
  listed from the perfective lexeme).
- `ru.lex.personal.chto`: `чё`, `чо`, `чаво`, `шо` (`Infr`/`Dist`/`Slng`).

The generator has no such filter; this rule is an adjudication decision for the
hand-added surfaces only and is recorded as such rather than silently widened.
