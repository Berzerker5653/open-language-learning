# AUDIT-RU-STRESS-TABLE-001 — contract + measured state

Board: `t_cc30c6e3` (lts). Filed by the `LEARNER-REVIEW-M12-001` takeover close
(`t_7aaaea39`, `state/evidence/LEARNER-REVIEW-M12-001/defect-ledger.md`
"Table-audit defect", `sim/claim-adjudication.json`, evidence `c413311e` /
ledger `351bc72c`).

## Why this card exists

`scripts/check-ru-stress-paradigm.py` prints `table_placements_for_base [[3]]`
for the base `стоит`, and the pass-2 rubric told lanes to cite that print as a
dictionary verdict. Two lanes did, and two of the 16 month-12 fix claims were
manufactured by the table rather than found in the content. The ledger also
recorded "`полка` printed `[[2]]` against ru.wiktionary по́лка" as a second
mismatch. A pass-2 lane cannot distinguish "pack row wrong" from "table wrong"
for these bases, which wastes review budget and, worse, schedules work that
would "fix" correct content.

## Measured reality at HEAD (2026-12-14, `356abbf3` + this worktree)

Full sweep of the surfaces the gate walks — 5,687 stress-marked tokens:
**agree 5,046 / silent 614 / noisy 27**, the 27 collapsing to **8 distinct
bases** (`state/evidence/AUDIT-RU-STRESS-TABLE-001/sweep.jsonl`, reproducible
with `sweep.py`). Per-base adjudication against ru.wiktionary inflection
paradigms (accessed 2026-12-14; gramota.ru 429 all session) is in
`mismatch-table.md`. Headlines:

* **No table entry is wrong.** Every printed placement traces to real text in
  the pinned Zalizniak-2010 source (`placement_heads` provenance). The table is
  a *string* index; the lanes read it as a *lexeme-and-form* index. That is the
  whole defect. Consequently the table was **not** edited — "correcting"
  `сахара` (printed by the proper noun Са́хара) or `хлеба` (printed by `кроха`)
  to the served norm would make the table lie about its source and silently
  disarm the gate's real VIOLATION class.
* **The `полка` premise is refuted.** By the documented convention (1-based
  *character* index in the accent-stripped base, п1 о2 л3 к4 а5) `[[2]]` **is**
  по́лка — the close's "[[2]] vs по́лка" was a miscount, and the close's own
  card text ("по́лка = [3]") contradicts its own worked example for `стоит`.
* **The `стоит` case runs both ways.** Standing `стои́т` [4] (ru.sent.cp.p14)
  is correct and the table simply cannot see verb personal forms — but the
  **cost** verb is stem-stressed (ru.wiktionary `стоить`: сто́ю, сто́ишь,
  **сто́ит**, сто́ят), so `ru.lex.shopping.stoit` (gloss "costs, is worth") and
  `ru.sent.cp.p34` ("Ско́лько стои́т бато́н хлеба́?") are genuine wrong-stress
  pack rows the gate classifies UNVERIFIED by design. New defect → FIX card.
* **The ledger now contradicts the repo's own cited sidecar.** `M12-D-002`
  (хлеба́ → хле́ба) and `M12-D-003` (шире́ → ши́ре) collide with
  `scripts/data/ru-stress-verified.jsonl` rows that license the served
  placements with gramota citations. Re-adjudicate before any FIX lane runs.

## Decisions (card scope 2)

1. Convention documented in the script docstring: metric, accent-carrier set,
   bare-`ё` rule (claims no placement), grave is never a placement, and the
   three collision classes with worked examples.
2. `--explain TOKEN [--lemma LEXEME]` added: the old fields plus the gate's own
   verdict class and `usable_as_correction_evidence`, so "content wrong / table
   blind / already cited" is a printed field. `unverifiable_verb` hoisted to
   module level so gate and explain cannot drift.
3. No pack-content edits in this lane (card rule). Both real content defects
   are filed as `FIX-RU-STRESS-STOIT-COST-001`.

## Acceptance — measured

`python3 -m unittest scripts/test_check_ru_stress_paradigm.py -v` under the repo
venv: **Ran 3 tests … OK** (added `audit_units` + a TestCase entry point).
Full battery incl. the `--check` gate: **PASS, 0 new violations** (tokens 5,687,
`{'SUPPORTED': 4977, 'UNVERIFIED': 623, 'SUSPECT': 45, 'VERIFIED': 42}`).
System python fails only on the pre-existing `import pymorphy3` (env artifact).
Full outputs: `state/evidence/AUDIT-RU-STRESS-TABLE-001/gates.log`.

## REMAINING (for the successor / planner, none blocking this card)

1. Land `FIX-RU-STRESS-STOIT-COST-001` (cost-sense `стои́т` → `сто́ит`:
   `lexicon/shopping.jsonl:42`, `sentences/content-parity-2026-10-12.jsonl:34`,
   media mirrors, re-bake; plus the `у́став` SOURCE DISPUTE as an owner
   native-pick).
2. M13 rubric + `m13_lookup.py stress`: cite the `--explain` print and a
   dictionary quote; never a raw placement.
3. Re-adjudicate M12-D-002 / M12-D-003 against the sidecar.
4. Optional hardening if review keeps tripping here: record the printing head's
   POS in `placement_heads` so `--explain` can name the colliding lexeme
   ("printed by the proper noun Са́хара") instead of only its surface.
