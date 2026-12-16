# FIX-RU-LEX-FORMS-GAP-CLOSE-001 — write-up

Board `t_6109697b` (parent `t_ac13f253` FIX-RU-VOCAB-COVERAGE-001). Six learner
surfaces are inflected forms of lexemes the pack already teaches, yet sat in no
row's `forms[]`. The explanation is in `findings.md`; this file records the
adjudication, the gate numbers and the follow-ups.

## 1. The explanation, in one paragraph

`derive-ru-forms.py` credits only `top.lexeme` — pymorphy3's `Parse.lexeme` is
**per-lexeme, not per-lemma**. Five of the six surfaces live in a *sibling*
lexeme of their own lemma (aspect pair, transitivity variant, or POS homograph)
that the generator never walks, so `--check` is green because it faithfully
re-derives the one lexeme it chose. The sixth (`правду`) is refused outright by
the POS guard (`pos-mismatch:PRCL`: the noun `правда` tops-parses as the
particle in a 3-way 0.3333 tie). Measured per surface in
`skip-reasons-before.json`; the lexeme structure in `lexeme-probe.txt`.

| surface | row (declared POS at HEAD) | derive() at HEAD | what the surface actually belongs to |
|---|---|---|---|
| `пахла`, `пахло` | `stories202611.pahnut` (verb) | `no-new-forms` (29 perf surfaces all listed) | IMPERFECTIVE `пахнуть` lexeme (58 surfaces) |
| `правду` | `messages.pravda` (noun) | `pos-mismatch:PRCL` | NOUN `правда` lexeme (10 surfaces) |
| `рабочую` | `study3.rabochiy` (noun) | `no-new-forms` (8 NOUN surfaces all listed) | ADJF `рабочий` lexeme (17 surfaces) — the row glosses "working (adj)" |
| `стоил` | `shopping.stoit` (verb) | `no-new-forms` (3 impersonal surfaces all listed) | transitive `стоить` lexeme (42 surfaces) |
| `чего` | `personal.chto` (conjunction) | `no-new-forms` (CONJ lexeme {что, што} listed) | NPRO `что` lexeme (9 surfaces) |

## 2. Layer decision: per-row adjudication, not a generator change

The card offered "generator lexeme walk if it is systematically
under-collecting, else hand-adjudicated additions". Measured answer
(`under-collection-census.json`, 4652 rows at HEAD):

- the class IS systematic: **90 rows** have a primary surface whose dictionary
  parses span more than one same-lemma lexeme;
- but a blanket widening is unsafe: the same-lemma union would add **811
  surfaces over 52 rows**, **321 of them outside the row's own POS scope**, and
  the measured contamination cases import another word's paradigm
  (`честь`-noun → the `чёл/чти/чту/чтущий` verb surfaces; `стоит` → the standing
  verb `стоять` paradigm that `FIX-RU-STRESS-STOIT-COST-001` deliberately kept
  out of this row).

So this lane closes the six at the content layer (the precedent set by
`FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001`) and files the systematic question as its
own design card (§7).

## 3. What landed

Five rows, all still `status: draft`, `sources` and `readings` untouched:

| row | POS | forms | added | held for register | dropped |
|---|---|---|---|---|---|
| `ru.lex.stories202611.pahnut` | verb (unchanged) | 29 → 50 | 21 (imperfective finite + `пахнущий` participle family) | 17 unique (`пахший` family `Infr`; `пахнул/пахнула/пахнули/пахнуло` as IMPF members — already taught from the perfective lexeme) | none |
| `ru.lex.messages.pravda` | noun (unchanged) | 1 → 10 | 9 (`правд правдам правдами правдах правде правдой правдою правду правды`) | 0 | none |
| `ru.lex.study3.rabochiy` | **noun → adjective** | 8 → 17 | 9 (`рабоч рабоча рабочая рабоче рабочее рабочей рабочею рабочи рабочую`) | 0 | none |
| `ru.lex.shopping.stoit` | verb (unchanged) | 3 → 21 | 18 (transitive lexeme, past-tense series incl. `стоив*` participles) | 0 | none |
| `ru.lex.personal.chto` | **conjunction → pronoun** | 2 → 5 | 4 (`чего чем чему чём`) | 4 (`чё чо чаво шо`) | **1** (`што`) |

Adjudication rules applied to every added surface (asserted in code, not by eye):

1. **dictionary-attested only** — the surface comes out of a pymorphy3
   `DictionaryAnalyzer` lexeme member (the generator's own doctrine);
2. **POS inside `POS_CLASS_COMPAT` of the row's declared POS** — asserted per
   surface (`adjudication-report.json → gate_assertions`);
3. **register filter** (this card's adjudication policy): surfaces tagged
   `Infr`/`Slng`/`Dist` are not credited on a neutral card — every hold is banked
   with its tag, so the rule is auditable and reversible;
4. **no removal without proof** — the only removal is `што`, whose pinned
   dictionary parses are `CONJ Dist` only (no NPRO parse), which contradicts the
   row's adjudicated POS; it is the same foreign-POS class
   `FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001` retired. Post-change grep of
   `languages/` for `што` → **0 hits** (not-served proof); the row id itself is
   still taught by curriculum units 021/022;
5. **no stress claims invented** — added surfaces are unmarked (the generator
   does the same); readings and primary surfaces are byte-identical to HEAD, so
   **audio impact is zero** and no re-bake is owed (measured: primary +
   readings identical for all five rows; no `media/`, `manifest` or `words`
   change in the tree).

## 4. Gates (all 10 exit 0)

`gates.log` / `exits.tsv`, same invocation as the parent card's ru lane battery
(`gate-battery.sh` in this dir, copied from the parent):

```
validate_handoff 0 · ru_stress_gate 0 · ru_stress_tests 0 · derive_forms_check 0
langpack_validate 0 · langpack_lint 0 · langpack_test 0 · qa_stories 0
audit_content_tpl 0 · audit_learner_copy 0        → nonzero steps: 0
```

`derive-ru-forms.py --check` is green **after** the hand-additions, i.e. the
generator still wants nothing from these five rows (it is append-only, so the
hand surfaces survive a future `--write`).

## 5. Coverage proof (the parent's own scripts, re-run)

`vocab_coverage_census.py` + `vocab_coverage_classify.py` (copies banked in this
dir) against the tree with the fix:

| metric | before (`FIX-RU-VOCAB-COVERAGE-001/census-after.json`) | after |
|---|---|---|
| corrected tokenization, untaught types | 358 | **352** |
| corrected tokenization, untaught tokens | 968 | **962** |
| parent convention, untaught types | 782 | **777** |
| class `form-of-taught-lemma` | 6 types / 6 tokens | **0 (class empty)** |

The −6 is exactly the six surfaces (both tokenizations lose them; the
parent-tokenization count moves −5 because `пахло` was one of the acute-split
fragments the parent card documented). `classify-after-summary.json` no longer
contains a `form-of-taught-lemma` entry — the script writes a file per non-empty
class, so the empty class is the result, and its own assertion
(`classified == census untaught types`, 352 == 352) proves nothing was dropped.
Remaining classes are the siblings' scope: function-word 33 types/543 tokens
(`t_9f375d13`), untaught-lexeme 319/419 (`t_60469cdb`).

## 6. Shared-tree discipline

Worked in `/home/hunter/game-dev/LTS` per the card. The tree carried a sibling
lane's WIP at start (`scripts/ux-live-walk.py`,
`state/evidence/WORD-TIMING-001/*`, `state/evidence/ADVERSARIAL-UX-2026-12-15/`);
it was never staged or touched — this lane staged exactly its own 5 lexicon rows
plus its own evidence/ledger paths.

## 7. Follow-ups

- **Generator under-collection (design lane, card opened by this lane):** 90
  rows carry the same one-lexeme-per-walk gap; a widening rule needs the
  homograph adjudication the `честь`/`стоять` cases show is required. Numbers in
  `under-collection-census.json`.
- **`t_9f375d13` (function words):** the conjunction sense of `что` is now
  untaught by design (the row is adjudicated pronoun, `што` removed as
  foreign-POS). That lane must not relabel `ru.lex.personal.chto` back.
- **Republish:** five lexicon rows changed → the published pack archive lacks
  them. Joins the owner-gated `RU-REPUBLISH-057-001` (`t_55446456`) flag list.
  No pack version bump, no publish by this card.
