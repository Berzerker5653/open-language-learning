# FIX-JOURNEYS-CONTINUESESSION-DEDUPE-001

Test-code hygiene lane: hoist the duplicated journeys helper. Board card
`t_1519ebdd`, lane `lts`, worker profile `default`. Card-first ceremony owned
by the worker (the 2026-12-20 planner pass stocked only the `tasks/KANBAN.md`
row, commit `460398fd`).

## Origin

`state/notes/ARCH-HOTSPOT-2026-12-19.md` residual #2 (itself the 12-15 residual
#3, re-confirmed present on HEAD at card-stocking): the `continueSession`
helper and the speak-formative abstention assertion block are near-verbatim in
`apps/desktop/src/journeys/ru-modality.journey.tsx` and
`apps/desktop/src/journeys/upperband-sequence.journey.tsx`.

## Premise measurement at the worker base (before any edit)

Worker base `460398fd` (baseline source state `82753609`; the only delta
between them is `tasks/KANBAN.md` — no code file moved, so the baseline gate
numbers below apply to both).

The re-runnable probe and its output are banked beside this contract:
`state/evidence/FIX-JOURNEYS-CONTINUESESSION-DEDUPE-001/measure_dedupe.py`
(anchors the PRE-hoist journey files, so it reproduces `measurement.md` at the
base or earlier) and
`state/evidence/FIX-JOURNEYS-CONTINUESESSION-DEDUPE-001/measurement.md` (the
raw unified diffs, which carry the Cyrillic literals byte-exact because every
string is read from disk, never transcribed).

Measured verdicts:

1. **`continueSession` — hoists verbatim.** The two function bodies are
   byte-identical. The only textual difference is one comment line ru-modality
   carries inside its body ("The bridge is a transition, not a gate: the runner
   opens on its own."), plus each file's own prose doc comment. Same selector
   (`[data-testid="session-bridge"]`), same expected bridge copy
   (`Next: <verb>`), same two post-bridge absence assertions, same
   `throw new Error("the session advanced without showing a bridge")` guard,
   same 1500 ms bridge settle, same returned `Practice` section. No
   parametrization is needed — inventing a parameter would be decoration.
2. **The abstention block — byte-identical**, comments included. Hoists
   verbatim.
3. **No semantic divergence anywhere**, so nothing had to be adjudicated out
   and no assertion had to bend to fit the dedupe.

## The hoist (design decisions, frozen for the worker)

- **Home: `apps/desktop/src/journeys/harness.tsx`**, appended after
  `wavFacts` — the file's existing convention is one exported helper per
  journey capability, each with a doc comment that says what it proves and
  which sweep finding it answers (`trackAudioPlayback`, `wavFacts` precedents).
- **Names keep the journey vocabulary**: `continueSession(app, nextVerb)`
  unchanged (both files already called it that), and the abstention block
  becomes `expectSpeakingAbstention(speaking)`.
- **Bodies move byte-for-byte** (modulo the doc comments each function gains in
  its new home, and the shared copy keeping ru-modality's extra in-body comment
  line, which is prose and behavior-neutral). No selector, expected value,
  error message or timing changes.
- **`harness.tsx` gains `import { expect } from "vitest"`.** Measured impact:
  `harness.tsx` has two non-vitest consumers, `src/history-screens.tsx` and
  `src/mobile-screens.tsx`, which the `vite.history-harness.config.ts` /
  `vite.mobile-harness.config.ts` capture bundles build for a real browser.
  Both builds are therefore part of this card's gate battery, before and after,
  so the "test-only dependency in a shared module" risk is measured rather than
  assumed.
- **Journey-side edits are consumption-only**: delete the local copies, add the
  two imports, replace the inline block with one call. Both journeys KEEP the
  `type Mounted` import — each still declares `let app: Mounted` for the
  describe-scoped handle; only the hoisted helper's signature needed it too.

## Third-site scan (card step 3) — measured, one third site, NOT folded

`session.journey.tsx` walks the same session bridge inline. It is a related
site, not the same block: it clicks `Continue to next activity` as its own
visible step, asserts only `toContain("Next:")` with the verb deliberately
unpinned, and ends on `expect(app.section("Practice")).toBeTruthy()` rather
than returning the section. Routing it through the hoisted helper would pin an
exact next-activity verb that journey does not pin today — that changes what
the journey measures, which this card forbids. Adjudicated out with its
measurement banked. The `speak-check` selector has exactly the two named sites
(grep recorded in `measurement.md`).

## Near-verbatim neighbors measured, deliberately out of scope (planner material)

Two more blocks in the same two journey files are near-verbatim and would
parametrize only on each journey's own sentence constant (`RU_SENTENCE` vs
`J1`): the guided-speaking card-shape block (h2 text, declared sentence, "Play
the sentence", choices absent, no `Check` label, no `.verdict`, empty
`aria-live`, no "Correct", no score pattern) and the
record-then-`dictation_check` block (labels, `attempt.pack_id`,
`attempt.target_text`, `wavFacts` shape). Both diffs are banked in
`measurement.md`. They are NOT folded here: the card names two sites, and a
`sentence: string` parameter is a second card's decision, not scope creep in
this one. Next ARCH-HOTSPOT pass can stock it.

## Constraint audit

- Touched: `apps/desktop/src/journeys/harness.tsx`,
  `apps/desktop/src/journeys/ru-modality.journey.tsx`,
  `apps/desktop/src/journeys/upperband-sequence.journey.tsx` — all inside
  `apps/desktop/src/journeys/`. Zero product code, zero config, zero gate
  scripts, zero Rust.
- Assertions: this card moves assertions, it does not reduce them. The two
  hoisted blocks carry 8 `expect(` calls + 2 `throw new Error` guards, written
  once instead of twice. Source census (`expect(` occurrences at code tree
  `b5d8b660`): ru-modality 43 -> 35, upperband-sequence 50 -> 42, harness
  0 -> 8, journeys tree 93 -> 85 — the 8-line drop IS the duplicated copy being
  removed, so what must not change is the EXECUTED per-journey assertion list,
  and the mutation probes in `gates.log` prove exactly that: flipping either
  shared pin reddens BOTH journeys, and the bridge-verb mutants fail on each
  journey's own verb ("Next: Write it" vs "Next: Listen"), i.e. the shared
  helper pins per-journey values instead of one loosened string. Same selectors,
  same expected strings, same failure shapes. (The card's first wording of this
  invariant — "tree total unchanged" — was wrong; corrected in the
  `measurement.md` CORRECTION block, original paragraph left visible.)
- Never `git add -A`: the shared tree carried a sibling's untracked
  `state/evidence/ADVERSARIAL-UX-2026-12-19/` dir for the whole run; only this
  card's explicit paths were staged.

## Gates (FE lane tier, run at the code tree)

Recorded at close in `state/evidence/FIX-JOURNEYS-CONTINUESESSION-DEDUPE-001/gates.log`:
`npx vitest run` (apps/desktop, full), `npx tsc --noEmit` (apps/desktop),
`npx eslint --max-warnings 0` on the touched files, `npx prettier --check` on
the touched files, and the two capture-harness `vite build`s named above.
`python3 tools/validate_handoff.py --require-explicit-ledger-records` before the
ledger commit. No Rust, no harness config, no pack data → the cargo/CI sweeps
stay out of scope per the lane-tier rule.
