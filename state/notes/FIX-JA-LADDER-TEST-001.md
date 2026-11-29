# FIX-JA-LADDER-TEST-001 — re-pin the b1 listening-ladder test to the post-re-anchor JA contract

Board: t_a1bcca2f (created by t_b2abc273 / FIX-M3-REVIEW-QUEUE-001).

## Defect (pre-existing red, attributed at clean HEAD)

`cargo test -p lts-desktop simulated_word_listening_practice_unlocks_the_hard_comprehension_rungs`
failed at the final assertion for `org.openlanguage.ja-jp.reference`:
unsatisfied `[ja.goal.b1.repair-clarification, ja.goal.b1.health-wellness, ja.goal.b1.work-professional]`.
Proven pre-existing by a stash-run at clean be50dc21 during the REVIEW-QUEUE lane
(full run there: 268 passed / this 1 failed).

RCA: be50dc21 (FIX-M4-SUPPLY-JA-001) intentionally re-anchored 27 low-band JA
hard-edge TARGET goals to the 4 shared everyday words. The test still drilled the
OLD per-domain anchors (`ja.lex.health2.kenkou2/seikatsu2`, `ja.lex.ling2.hyougen/imi2`,
`ja.lex.work2.gijiroku/keiyaku`); the re-anchored b1 goals' `required_concepts` no
longer name those words, and `goal_derived_state` settles a goal edge as MIN over
`required_concepts` — so the drill set satisfied zero of the three edges. The RU
half always passed.

## Fix (re-pin, never weaken)

JA `gate_words` in the test re-pinned to the NEW contract named verbatim by
`languages/ja-JP/curriculum/goals.yaml` `required_concepts` of all three hard-edge
target goals (all three goals share the same four concepts):

- `ja.lex.time.ashita`
- `ja.lex.objects.basu`
- `ja.lex.greetings.ohayou-gozaimasu`
- `ja.lex.greetings.konbanwa`

Preserved unchanged: hard-edge count assertions (44 RU / 3 JA), the
two-prompt-family per-direction drill path (listen-to-meaning + listen-to-word
via `lex_drill_reverse` day rotation), the no-visible-transcript assertions, and
the derive->Independent assertions. The pack was NOT reverted.

## Gates (lane tier)

- `cargo fmt --all --check` — PASS
- scoped test `simulated_word_listening_practice_unlocks_the_hard_comprehension_rungs` — PASS (1 passed, 162s)
- `cargo clippy -p lts-desktop --all-targets -- -D warnings` — see gates.log
- FULL `cargo test -p lts-desktop` — expected and measured 0 failures; logged in gates.log
- `scripts/check-goal-ladder-reachability.py` (repo venv python) — exit 0, silent-green

Evidence: `state/evidence/FIX-JA-LADDER-TEST-001/`.
