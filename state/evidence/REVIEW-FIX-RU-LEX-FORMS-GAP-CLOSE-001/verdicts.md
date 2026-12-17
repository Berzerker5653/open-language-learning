# REVIEW-FIX-RU-LEX-FORMS-GAP-CLOSE-001 — two-axis verdict

- **Reviewed:** FIX-RU-LEX-FORMS-GAP-CLOSE-001 (board `t_6109697b`, closed 2026-12-16)
  — code `5051e846` (5 lexicon rows), ledger+evidence `684058c0`.
- **Review board:** `t_1963fb31`. **Reviewer:** hermes-default (ai-assisted), 2026-12-16.
- **Method:** independent two-axis Pocock review per lts-concurrent-lane-commits.
  Every claim re-measured by the reviewer (`verify.py`, 133 checks, exit 0); no claim
  taken from the lane's prose.

## VERDICT: approved-with-notes

Zero defects in the reviewed diff. Both axes PASS. The single note is an
**out-of-scope, pre-existing** `validate_handoff` red at current HEAD introduced by
a sibling lane's close (`b96dafdc`), already flagged on `t_868ecd22` by the supply
lane; a FIX card is filed for it (see §4). It does not touch the reviewed diff,
which passed the same gate green at its own commit (reviewer-proven in a detached
worktree).

---

## Axis (a) SPEC — the diff does exactly what the card asked: PASS

1. **Six surfaces covered, each by its own lexeme row's `forms[]`** (independent
   JSON parse at `5051e846` and at HEAD — rows unchanged since):
   - `пахла` + `пахло` → `ru.lex.stories202611.pahnut` (29→50 forms, +21 imperfective-lexeme surfaces)
   - `правду` → `ru.lex.messages.pravda` (1→10, +9 noun-lexeme surfaces)
   - `рабочую` → `ru.lex.study3.rabochiy` (8→17, +9 ADJF/ADJS surfaces)
   - `стоил` → `ru.lex.shopping.stoit` (3→21, +18 transitive-lexeme past series)
   - `чего` → `ru.lex.personal.chto` (2→5, +4 NPRO surfaces)
   All 61 added surfaces match the banked `adjudication-report.json` exactly
   (per-surface codepoints + dictionary tags), and every one occurs in actual pack
   learner text (`sentences/entries.jsonl`,
   `sentences/content-parity-2026-10-12.jsonl` stress-marked `па́хло`,
   `sentences/supply-2026-11-30.jsonl`, `sentences/supply-2026-12-03.jsonl`) —
   reviewer grep, acute-marked variants included.
2. **Per-skip-reason explanation banked** — `findings.md` (per-surface table §2:
   skip reason, parses, walked lexeme vs lived lexeme for all six),
   `skip-reasons-before.json` (covers all six surfaces, reviewer-verified),
   `lexeme-probe.txt`, `under-collection-census.json`, `adjudication-report.json`
   — all present under `state/evidence/FIX-RU-LEX-FORMS-GAP-CLOSE-001/`.
   Root-cause explanation (per-lexeme `Parse.lexeme` vs per-lemma; POS-guard
   refusal on `правду`) is measured, not asserted, and matches the generator's
   own docstring policy.
3. **The one REMOVAL (`што` from `ru.lex.personal.chto`)** — adjudicated per the
   card's policy and the FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001 foreign-POS
   precedent: reviewer-independent pymorphy3 probe shows `што`'s dictionary parses
   are `CONJ`-only with a `Dist` register grammeme and **no NPRO parse** (foreign
   to the adjudicated pronoun row); reviewer grep for `што` under `languages/` →
   **0 hits** (not-served proof reproduced); the row id itself stays taught
   (units 021/022 per write-up).
4. **The two POS relabels** — consistent with the precedent's doctrine ("declared
   POS, reading and forms list agree with each other and with a dictionary
   citation"; no reading change, so the forms-only zero-audio-impact branch
   applies):
   - `rabochiy` noun→adjective: gloss is "working (adj)", the pack sentence uses
     the adjective (`рабочую почту`); gender kept masculine — reviewer confirmed
     the cited precedent row `ru.lex.shopping.dorogoy` is indeed
     adjective/masculine (the same shape).
   - `chto` conjunction→pronoun: gloss "what", pack sentence `чего нет на карте`;
     added surfaces all parse NPRO. The conjunction sense is untaught by design;
     write-up §7 + KANBAN row both bind `t_9f375d13` not to relabel it back.
5. **No out-of-scope additions:** the diff is exactly 5 lexicon rows
   (`git show --stat 5051e846`): `forms` + `notes` (adjudication annotations
   signed with the card id) + 2 `part_of_speech` relabels. No generator change,
   no allowlist/table edit, no manifest/media/words change, no version bump, no
   publish. Register-held surfaces (`чё чо чаво шо`; the `пахший` Infr series)
   are absent from `forms[]` — reviewer-verified — and each held `chto` surface
   independently carries an Infr/Slng/Dist dictionary grammeme.
6. **Cross-word contamination boundary honored (reviewer-added probe):** the
   `stoit` transitive lexeme measures 42 unique members, ALL keyed
   `normal_form='стоить'`, and 15 of them are standing-verb surfaces (`стоят` +
   the whole `стоящ*` participle family) — the exact contamination class the
   findings named. The adjudication's past-only scope added only the 18
   cost-verb past series; reviewer stem-guard confirms **no standing-verb surface
   was imported**.

## Axis (b) STANDARDS — repo conventions + ledger hygiene: PASS

1. **Dictionary-attested doctrine (independent pymorphy3 re-derivation,
   pymorphy3 2.0.6 + pymorphy3-dicts-ru, DictionaryAnalyzer-only):** all 61 added
   surfaces have a dictionary parse whose POS sits inside `POS_CLASS_COMPAT` of
   the row's declared POS (and inside `LEXEME_SCOPE['adjective']` for the relabelled
   `rabochiy` row — maps imported from `scripts/derive-ru-forms.py`, not retyped),
   and whose `normal_form` is in the row lemma's dictionary normal-form set.
   61/61. Per-surface detail banked in `probe-summary.json` beside this verdict.
2. **Row invariants:** `status: draft` on all five touched rows (before AND
   after); `sources`, `readings`, `glosses`, `generation` blocks, and primary
   surfaces byte-identical to base — the zero-audio-impact claim holds (no
   re-bake owed; no manifest/words change in the diff); **no U+0301/U+0300 on any
   form** of any touched row (no per-form stress claims); readings keep their
   stress marks untouched.
3. **Ledger:** task-state done entry with existing evidence paths; KANBAN done
   section + CLOSED row; ROADMAP card entry with acceptance + `read_first` file
   paths; notes contract `state/notes/FIX-RU-LEX-FORMS-GAP-CLOSE-001.md` exists;
   run-1 and run-2 batteries both 10/10 exit 0 (`exits.tsv`, `run2-exits.tsv`,
   read directly). `validate_handoff` at the reviewed ledger commit `684058c0`:
   **exit 0** (reviewer re-run in a detached worktree — HANDOFF VALIDATION
   PASSED, 7682 files).
4. **Shared-tree discipline:** the sibling WIP carried at review start
   (`scripts/ux-live-walk.py`, `state/evidence/WORD-TIMING-001/*`,
   `state/evidence/ADVERSARIAL-UX-2026-12-15/`) is untouched and unstaged
   (identical `git status --short` at review start and close).

## Gate re-verification (independent re-runs at HEAD `e1c36551`)

| gate | result |
|---|---|
| `scripts/derive-ru-forms.py --check` | **exit 0** |
| `scripts/test_check_ru_stress_paradigm.py` | **exit 0** (0 new violations; table invariant 104239 surfaces OK) |
| `lts-langpack-cli validate languages/ru-RU` | **exit 0 — 0 error(s), 0 warning(s)** |
| `validate_handoff --require-explicit-ledger-records` | **red at HEAD — PRE-EXISTING, sibling-owned** (see §4) |

Raw output: `gates-rerun.log` beside this verdict.

## §4 — Out-of-scope observation (the note): sibling ledger red at HEAD

`validate_handoff` fails at current HEAD with
`FAIL task-state: FIX-M1-CANARY-P34-P36-001 has incomplete prerequisite FIX-M1-CONTENT-RU-001`.
Reviewer isolation (detached worktrees, direct exit codes):

| commit | validate_handoff |
|---|---|
| `684058c0` (reviewed ledger close) | **exit 0** |
| `b96dafdc` (sibling canary close) | **exit 1** (introducing commit) |
| `e1c36551` (current HEAD) | exit 1 (same single FAIL) |

The canary lane closed its card done on the owner's round-5 audio verdict while
its ROADMAP `dependencies` still list `FIX-M1-CONTENT-RU-001`, which has been
`blocked` since 2026-11-27 on an owner decision (engine-pacing target vs content
lane close). The dependency edge is a stale ordering artifact — the canary's
content-parity work is landed and owner-approved. The red poisons every lane's
gate battery until reconciled. Already flagged on `t_868ecd22` by
FIX-RU-CORE-LEXEME-SUPPLY-001 run 2 (comment 2026-12-16 16:50); that card is
done, so no worker owns the fix. **FIX card filed as part of this review**
(child of `t_1963fb31`): adjudicate the stale dependency edge (recommended:
drop it with a dated note — the owner-approved canary close supersedes the
planning edge; do NOT revert the owner verdicts, do NOT reopen
CONTENT-RU-001) and return the validator to green.

## Defects in the reviewed diff: NONE

No FIX cards against the reviewed lane. The filed FIX card targets the sibling
ledger record only.