# FIX-RU-LEX-EST-SPLIT-001 — execute the measured ru.lex.family.est split

Card: `FIX-RU-LEX-EST-SPLIT-001` (board `t_24739c80`, parent `t_33eb4bcb` =
ADJUDIC-LEXEME-SIBLINGS-24-001, base `80b617dd`).
Contract source: the SPLIT verdict + recipe shipped by the parent in
`state/notes/ADJUDIC-LEXEME-SIBLINGS-24-001.md` §"ru.lex.family.est" and the
`est` entry of `state/evidence/ADJUDIC-LEXEME-SIBLINGS-24-001/verdicts.jsonl`
(57 non-primary eat surfaces). This file records only what the execution had to
decide; the verdict itself is not re-litigated here.

## Defect being closed

`ru.lex.family.est` (gloss "there is; have"; unit 036 teaches the possession
pattern у меня + есть + nominative) carries the 58-surface EAT-verb paradigm, so
writing ест/ем/ел credits the "have" card. Keeping the surfaces (false consumer
credit) and re-glossing the row (rewrite of taught content) both leave a defect;
the split moves the eat paradigm to a new EAT row and leaves the existential row
existential.

## Pre-flight measurements (this card, at base `80b617dd`)

1. **Why the row carries the paradigm at all** — `pymorphy3 2.0.6` parses
   `есть` with top parse `INFN,impf,tran` (the eat verb),
   `methods_stack[0][0].__name__ == DictionaryAnalyzer`, score 0.8929; the next
   parses are `INTJ` and two `VERB`-of-быть parses at 0.0357. The top lexeme has
   101 member entries / 58 unique surfaces = exactly the primary + the 57
   surfaces the verdict lists (set-equality proven both directions, no extras).
   The existential "есть" has no lexeme in the pinned table (parent measurement),
   so no morphological rule can tell the two meanings apart — this is the
   meaning-level homograph class `FIX-RU-LEX-GENERATOR-LEXEME-WALK-001` recorded
   as invisible to every guard stack.
2. **Derive probe** (`scripts/derive-ru-forms.py` imported and run per row, repo
   venv): the row AS COMMITTED → `derive()` adds 0; the row SHRUNK to its primary
   entry → `derive()` adds **57**; the NEW eat row (primary + the 57 surfaces) →
   `derive()` adds 0. Consequence: the split is structurally incompatible with an
   unmodified `derive()` (see D3).
3. **validate_handoff base FAIL set** = 2 lines, both `REFACTOR-VALIDATE-TESTS-001`
   lane records (reviewed defect 3, owed to that lane's FIX card):
   `state/evidence/FIX-RU-LEX-EST-SPLIT-001/vh-base-80b617dd.log`. This card adds
   zero FAIL lines.
4. **ASR lane** — `scripts/provision-asr-lane-bosgame.sh --check`: all 10 checks
   PASS (venv/pykakasi, espeak-ng, whisper build + wrapper, turbo model, lane
   gate md5 `97effccf…` == repo HEAD, jmdict), MC safety gate free (`~/mc-occupied`
   absent, zero live minecraft processes). WARN as shipped by the runbook card:
   `mc-guard.timer` is still inactive post-Arch, so the process check is the live
   gate.

## Decisions

**D1 — the new row.** `ru.lex.food.est` in shard `languages/ru-RU/lexicon/food.jsonl`
(the `food` set already exists there, `ru.lex.food.kushat`). `status: draft`,
`part_of_speech: verb`, `glosses.en-US: ["to eat"]`, `primary` = the primary form
object copied byte-identically off the existential row, `readings` copied from
the same row (unmarked — the word is monosyllabic, one vowel grapheme, so there
is no stress to mark and nothing to verify against the pinned table beyond that),
`sources: ["ru-original", "zalizniak-2010"]` (registry ids, same pair as every
sibling lexeme row), `generation` per lane convention (ai-assisted/hermes +
dated note naming the split), 58 `forms[]` = primary + the 57 surfaces in the
verdict's order, all read from disk (no Cyrillic literal typed into the tooling).

**D2 — the existential row.** Keeps id/units/readings/primary есть and its
possession-pattern content; `forms[]` shrinks to the primary entry; its `notes`
appends a dated split record naming this card and where the surfaces went.
`readings`, `glosses`, `sources`, `generation`, `part_of_speech` untouched.

**D3 — derive holdout (plan gap; gate stays strict).** Measurement 2 proves the
shrunk row is NOT a fixed point of `derive()`: an unmodified generator re-imports
the 57 eat surfaces on the next `--write`, and `--check` reports drift forever
(= a permanently red lane gate for every future card). Measurement 1 proves no
POS/scope/register/cohesion rule can prevent it — the dictionary tops-parses the
homograph as the eat verb. The precedent for surface removal is
`FIX-RU-SUP4-BRUISE-FORMS-001`, which changed the generator so its output matches
the adjudicated content; here the only encoding available is an explicit
per-row adjudication record, so `scripts/derive-ru-forms.py` gains a
data-driven holdout list `scripts/data/derive-ru-forms-holdouts.jsonl`:
`{id, card, reason, held[]}`. `derive()` skips a holdout row's `held` surfaces
(so `--write` can never re-import adjudicated content, which is the standing
doctrine: "an automatic walk must not be able to re-import surfaces adjudication
deliberately withheld"), and `process()` additionally flags a violation when a
row lists a held surface — so the gate is **stricter** than before: `--check` now
*pins the split* (re-adding ест to the existential row reddens the gate, which
today it would not). Only the listed row ids change behaviour; every other row is
bit-identical, proven by the `--check` before/after runs in `gates.log`.

**D4 — media.** Removal from the existential row touches NO manifest/words line
(media and the word-timing sidecar are keyed to the primary word; the existing
`ru.lex.family.est` clip and its `words.jsonl` line keep serving the existential
row, whose primary is unchanged). The new row needs exactly ONE clip: piper lex
ladder per the standing voice directive, run on the BOSGAME `~/lts-qa` lane
(ruslan → irina → dmitri → ruslan → irina, production `qa-asr` `verdict()` + the
duration cap in-line): **take 1 `ru_RU-ruslan-medium` PASSED** — 0.522 s against
the 1.00 s cap, whisper heard `Есть!`, ratio 1.00, no reasons, not rescued
(`state/evidence/FIX-RU-LEX-EST-SPLIT-001/lane-ladder-report.jsonl`). The clip is
re-gated with the production `qa-asr.py --ids` pass at card close.
`media/words.jsonl` gains NO line: the sidecar is an optional subset by contract
and the new row is not yet taught by any unit.

**D5 — ship order** (per the recipe): commit 1 card-first ceremony; commit 2 the
new row + its clip row (media invariant = exactly +1 manifest line, `words.jsonl`
untouched); commit 3 the surface removal + the D3 holdout + ledger close. The ru
lane battery (the 16-step RU-005 shape, incl. the desktop dev-pack install family
and the langpack build) runs green at commits 2 and 3.

**D6 — no version bump, no publish** (owner-gated republish / REL-001 carries it,
same posture as ADJUDIC and RU-005). Consequence to keep visible: the new manifest
row names an id the published archives do not carry, so `fetch-pack-audio.sh`
audio-restore stays red in CI until the next republish — that is the standing
mechanism the supply lane already filed, not a new defect.

**D7 — shared-tree hygiene.** `tasks/KANBAN.md` carries another lane's
uncommitted planner WIP at base (it reverts two CLOSED rows to "stocked ready").
This card lands its KANBAN row through git plumbing against the HEAD blob and
re-applies the same insertion to the dirty working copy; the foreign WIP stays
uncommitted and untouched.
