# FIX-RU-LEX-MOCH-001 — adjudicate the мочь verb/noun homograph deferral (board t_f0bb070e)

Parent: FIX-RU-CORE-LEXEME-SUPPLY-001 (board t_60469cdb, closed 2026-12-16), section
"мочь DEFERRED (root cause measured)". This card adjudicates that deferral.

## Measured premise (re-measured at this tree, repo .venv, pymorphy3 2.0.6 + dicts 2.4.417150.4580142)

- `parse("мочь")`: 3-way DICTIONARY tie at score 0.333333 —
  `NOUN,inan,femn sing,nomn` / `NOUN,inan,femn sing,accs` / `INFN,impf,intr`;
  the NOUN homograph wins the tie-break. Parent premise CONFIRMED: a verb row keyed
  on the headword мочь is REFUSED by the FIX-RU-SUP4-BRUISE-FORMS-001 POS guard
  (`pos-mismatch:NOUN`) — by design, that guard is the contamination class.
- `parse("смочь")`: single DictionaryAnalyzer parse `INFN,perf,intr` score 1.0.
- `parse("смог")`: `VERB,perf,intr masc,sing,past` 0.975 (plus two minor NOUN
  "смог" parses ~0.012 — not top).
- `parse("мог")`: single DictionaryAnalyzer parse `VERB,impf,intr masc,sing,past` 1.0 —
  zero homograph ambiguity.
- `Parse.lexeme("мог")`: 40 unique surfaces, member POS {INFN, VERB, PRTF, GRND} —
  all inside `POS_CLASS_COMPAT["verb"]`, and "verb" is absent from `LEXEME_SCOPE` so
  the whole-lexeme policy applies. The lexeme CONTAINS the infinitive мочь itself and
  contains NO perfective смочь surface (the perfective family is a separate lexeme).

## smog precedent (studied FIRST, as the parent close demanded)

`ru.lex.sci.smog` (languages/ru-RU/lexicon/sci3.jsonl): a VERB row teaching the
мочь/смочь preterit family. Its PRIMARY FORM IS `смог` — not the infinitive headword
— and its notes record the paradigm as "appended 2026-11-28 by scripts/derive-ru-forms.py".
So the precedent landed its verb paradigm through the UNCHANGED generator: derive()
keys on the primary SURFACE, смог tops-parses VERB, the POS guard passes, the full
dictionary paradigm regenerates. It never needed a POS pin and never hand-wrote forms.

## DECISION — doctrine (b): surface-keyed adjudicated row content; generator unchanged

(a) VERB-KEYED DERIVATION (a headword->POS pin in derive-ru-forms.py) — REJECTED:

- the generator's own module docstring declines exactly this: "Choosing a
  POS-compatible parse instead (and so deriving the *right* paradigm for these rows)
  is deliberately out of scope" — the per-row-adjudication posture established by
  FIX-RU-SUP4-BRUISE-FORMS-001 and reaffirmed as doctrine by
  FIX-RU-LEX-GENERATOR-LEXEME-WALK-001 (cef94f7e);
- a pin is a new persisted per-row override that changes --write/--check semantics for
  the whole lexicon and hands a future lane an automatic rule for homographs — the
  class the walk card proved no automatic rule can bound;
- it buys nothing: the same paradigm is ALREADY derivable through the sanctioned path
  by choosing a disambiguating key.

(b) SURFACE-KEYED (SHIP) — consistent with the smog precedent and with the newest
precedent on the same generator (ru.lex.food.est, keyed by есть): the row is keyed by
a verb-unambiguous dictionary member of the TAUGHT lexeme; the generator's top-parse
POS guard passes because the key's top parse is right, and derive --write/--check
stay byte-stable for this row forever.

Distinguishing bruis-forms (the rejected-content class): there the top parse was WRONG
for the row and content was repaired (surfaces removed). Here nothing is removed; the
headword's top parse is wrong for the intended lexeme, so the row is keyed on a member
whose top parse is RIGHT. Same doctrine, opposite direction, and it is the doctrine
ru.lex.sci.smog has shipped under since 2026-11-28.

## Shipped row

`ru.lex.sup5.moch` appended to `languages/ru-RU/lexicon/supply-2026-12-16-ru5.jsonl`
(мочь was batch 1's banked deferral; it closes into its own batch's shard).
status draft; part_of_speech verb; gloss en-US "to be able, can".
- primary form `мог` (is_primary; single parse 1.0 VERB,impf) — the derive key;
- reading `мо́чь` (acute at position 2 — the only vowel of a monosyllable; the
  Zalizniak headword carries no acute), table-supported
  (scripts/data/ru-stress-paradigm.json.gz: surface мочь, positions [[2]], head мочь);
- Zalizniak placement cited by LINE NUMBER only: dictionary line
  `Глаголы/Ь.txt:19586` (the verb impf entry) from the pinned gramdict/zalizniak-2010
  checkout c39322c; the noun homograph sits at `Нарицательные/Ь.txt:5480` — recorded
  only to show the two dictionary entries are distinguished; no dictionary text
  reproduced in pack content (line data source: the parent's banked
  zalizniak-lines-candidates.json);
- forms = primary + 39 generator-appended surfaces (derive-ru-forms.py --write,
  the 2026-11-28 PROVENANCE note auto-appended): the impf мочь lexeme — мочь(INFN),
  могу/можешь/может/можем/можете/могут, моги/могите, мог/могла/могло/могли,
  могущ-*/могш* participial series, gerund;
- MEASURED overlap with ru.lex.sci.smog's surface set = 0 (perfective taught there,
  imperfective here — no duplication, no cross-row import).

## Guardrail posture

- derive-ru-forms.py UNTOUCHED; scripts/data/derive-ru-forms-holdouts.jsonl UNTOUCHED
  (no row here needs an exclusion record);
- `derive-ru-forms.py --check` GREEN (entries 4784, touched 0, drift none);
- the lexeme walk used is the DEFAULT single-top-parse-lexeme path — the REJECTED
  same-lemma widening (LEXEME-WALK-001) is not re-opened, no sibling lexeme touched.

## Drill clip (exactly +1 media row)

piper bestof doctrine per the standing RU drill-word ladder (render <1s CPU on
GamingPC; ASR certification on the BOSGAME ~/lts-qa lane after
scripts/provision-asr-lane-bosgame.sh --check 10 PASS + mc safety: ~/mc-occupied
absent AND zero live java/minecraft processes — mc-guard.timer WARN stands):
feed readings text `мо́чь`; ladder ruslan -> irina:
- `ru_RU-ruslan-medium` 0.313 s MISMATCH ratio 0.73 (whisper heard «Очень.») — the
  known final-soft-sign single-word class;
- `ru_RU-irina-medium` 0.569 s PASS ratio 1.00 (whisper heard «Мочь.»), under the
  short-word tier cap — SHIPPED (ladder first-pass rule).
Lane verdicts banked `state/evidence/FIX-RU-LEX-MOCH-001/asr-lane-verdicts.jsonl`
(+ lane-ladder-report.jsonl). wav sha256 3c127ad43e9371eba0905289512595567f5357aef348be8a998fb0e73c9b442d.

## Census attribution (tools/vocab_coverage_census.py)

before (state/evidence/FIX-RU-LEX-MOCH-001/census-before.json): open_class untaught
295 types / 348 tokens; the мочь impf family present in the open-class lane exactly as
`мог` x3 + `может` x1 (both `lemma=мочь pos=VERB`).
after (census-after.json): 293 types / 344 tokens — delta -2 types / -4 tokens ==
exactly those two entries leaving untaught-lexeme; the untaught_lexeme sets diff to
exactly that pair (attribution proof in gates.log).

## Ship order (est-split D5 shape)

1. chore(ledger) card-first ceremony (this file + ROADMAP + task-state + KANBAN row);
2. feat(ru-lexicon) row + derive paradigms + media/manifest +1 row (wav on disk, gitignored);
3. evidence(<CARD>) ru lane battery (16-step RU-005 shape) + census pair + close; ledger close.
No version bump, no publish (rows ride the owner-gated RU-REPUBLISH flag).
