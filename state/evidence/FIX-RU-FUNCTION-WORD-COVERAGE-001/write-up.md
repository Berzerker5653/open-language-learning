# FIX-RU-FUNCTION-WORD-COVERAGE-001 — write-up

Card: 33 closed-class types = 543 of 968 untaught learner tokens (56%) at the
parent census — decide the teach-vs-exclude policy, record it, implement.
Board `t_9f375d13` (parent `t_ac13f253` FIX-RU-VOCAB-COVERAGE-001).

## Decision

**Option B — documented exclusion.** Closed-class tokens (the function-word
class as the parent classifier defines it: DictionaryAnalyzer-attested top
parse, POS in {PR, PREP, CONJ, PRCL, INTJ, ZNCN}, lemma taught by no row)
are **grammar glue, out of lexicon-coverage doctrine scope**: not taught as
lexicon rows, not folded into "taught", reported in a separate census lane.
Full decision record with measured rationale (media invariant, dictionary
basis, vocab-budget precedent, clitic pedagogy, metric integrity, JA
lookup-lane distinction): `state/notes/FIX-RU-FUNCTION-WORD-COVERAGE-001.md`.

## Shas (main)

- `9164d8cc` ledger open (ROADMAP card + optional_tasks pairing + task-state in_progress + policy decision record)
- `fca04c24` content: `tools/vocab_coverage_census.py` (permanent two-lane tool) + `docs/04_LANGUAGE_PACK_SPEC.md` lexicon doctrine bullet
- ledger close: the commit that lands this evidence dir + the KANBAN done row + the task-state flip (cannot name its own sha; the KANBAN done row is the canonical reference)

## Implementation

`tools/vocab_coverage_census.py` promotes the parent's evidence scripts
(`vocab_coverage_census.py` + `vocab_coverage_classify.py`) into one
permanent tool. Logic preserved verbatim where possible (both tokenizations,
taught-surface basis from every lexicon `forms[].text`, row-primary lemma
basis with the `POS_CLASS_COMPAT` guard, DictionaryAnalyzer-only parses, the
classification-loss assertion). New here: the two-lane partition
(closed_class = {function-word}; open_class = {form-of-taught-lemma,
untaught-lexeme, artifact}) with both partition invariants asserted in code,
the doctrine string in the JSON output, and the full per-lane surface lists
embedded for audit.

Not CI-wired: it is a measurement aid (posture of
`tools/measure_language_coverage.py`). Gating CI on open-class coverage
would be red at the current 319-type untaught-lexeme gap — the supply
pipeline (board `t_60469cdb`) owns that, not CI.

## Census at this HEAD (`census-head.json`)

Run with the repo venv: `env -u PYTHONPATH .venv-py312/bin/python
tools/vocab_coverage_census.py --out state/evidence/
FIX-RU-FUNCTION-WORD-COVERAGE-001/census-head.json`. Two consecutive runs
byte-identical (determinism check passed before banking).

| tokenization | learner types | untaught types | untaught tokens |
|---|---|---|---|
| parent (compat) | 2443 | 777 | 1691 |
| corrected (authoritative) | 2222 | 352 | 962 |

Two-lane split of the corrected untaught set:

| lane | types | tokens | classes |
|---|---|---|---|
| **closed_class** (out of coverage scope) | **33** | **543** | function-word |
| **open_class** (coverage scope) | **319** | **419** | untaught-lexeme 319/419, form-of-taught-lemma 0/0, artifact 0/0 |

Reconciliation against the parent card's recorded numbers:

- corrected untaught 358→352 types, 968→962 tokens: exactly the six
  forms-gap surfaces (пахла, пахло, правду, рабочую, стоил, чего) closed by
  FIX-RU-LEX-FORMS-GAP-CLOSE-001 (`5051e846`). None of the six is a
  function word; the closed_class lane is unmoved.
- form-of-taught-lemma 6/6 → 0/0: the sibling card closed the whole class.
- closed_class 33 types / 543 tokens **byte-identical** to the parent's
  banked `classify-after-function-word.jsonl` (token set and per-token counts
  verified programmatically). The PRTF lane (`t_c8a4fd7d`, done) stranded no
  new untaught surfaces in learner text.
- partition invariant: 33 + 319 = 352 types, 543 + 419 = 962 tokens.

## Constraints honored

- **Zero lexicon rows edited** (`git show --name-only` of the content commit:
  the tool + the doc, nothing under `languages/`). The sibling rule "must NOT
  relabel chto back to conjunction — the conjunction sense is untaught by
  design" is honored by construction.
- Nothing folded into "taught": the closed-class lane keeps counting and
  reporting these 543 tokens forever; the exclusion is loud.
- No media/manifest change (no rows added), no pack version bump, no publish,
  no republish-flag-list change.
- Sibling lane WIP in the shared tree (`scripts/ux-live-walk.py`,
  `state/evidence/WORD-TIMING-001/*`, `state/evidence/ADVERSARIAL-UX-2026-12-15/`)
  left untouched and unstaged.

## Gates

10-step ru lane battery at the final tree (`gates.log` + `exits.tsv`,
`gate-battery.sh` shape identical to the parent card's). Result recorded in
the ledger close row.

## Follow-ups

- Open-class supply gap (319 types / 419 tokens) stays owned by board
  `t_60469cdb`; the permanent tool's `open_class` lane is its working list.
- Any future homophone-hijack measurement for a specific RU function word →
  per-word lookup-lane card (JA precedent), not a doctrine change.