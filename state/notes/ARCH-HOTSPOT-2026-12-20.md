# ARCH-HOTSPOT-2026-12-20

Architecture hygiene scan (planner step 4c). Board card `t_a9a517eb`, lane
`lts`, worker profile `default`. Card-first ceremony owned by the worker
(the 2026-12-20 planner pass stocked only the `tasks/KANBAN.md` row).

## Churn scan at the worker base (7a197fcb)

`git log --name-only --since='14 days'` (state/ and docs/ excluded): top
product-code churn is `apps/desktop/src-tauri/src/lib.rs` (18) and
`apps/desktop/src/App.tsx` (16) — both belong to the CLOSED ladders
(SPLIT-RUST-LIBRS-001 at slice K; APP-SPLIT-003 at 003P measured exhaustion,
switchLearning do-NOT-force standing decision) and are skipped by lane
ownership, not re-litigated. The fresh actionable hotspot is the pair of
blocks banked by FIX-JOURNEYS-CONTINUESESSION-DEDUPE-001 (2026-12-20) as
planner material.

## Premise re-measurement (before any edit)

Re-runnable probe + raw diffs banked beside this contract:
`state/evidence/ARCH-HOTSPOT-2026-12-20/measure_dedupe.py` +
`measurement.md`. The journeys tree is byte-unchanged since the banked code
`b5d8b660` (`git log b5d8b660..HEAD -- apps/desktop/src/journeys/` is empty).

Measured verdicts:

1. **Guided-speaking card-shape block (14 lines/site): BYTE-IDENTICAL
   including comments.** The only raw delta is the sentence-identifier line
   (`RU_SENTENCE` vs `J1`) — the parametrization axis itself.
2. **Record-then-`dictation_check` block (15 vs 13 lines): code lines
   byte-identical** after sentence normalization; the only comment delta is
   one prose line of the sweep-finding-23 note (behavior-neutral). The shared
   copy keeps ru-modality's fuller wording, per the continueSession precedent
   ("prose and behavior-neutral").
3. **Third-site census** over all of `apps/desktop/src` (recorded in
   `measurement.md`): exactly the two named journey sites carry these blocks.
   `practice.tsx`/`hub.tsx`/`feedback.tsx` only render the labels;
   `journeys/no-speech-model.journey.tsx` is the JA dictation-panel flow
   (single `Stop and check` click, pack `JA`, its own inline WAV decode —
   routing it through these helpers would change what that journey measures:
   adjudicated out); `App.test.tsx` is a request-builder unit test.

Verdict: FOLD JUSTIFIED.

## The fold (design decisions, frozen)

- **Home: `apps/desktop/src/journeys/harness.tsx`**, appended after
  `expectSpeakingAbstention` (one exported helper per journey capability;
  both blocks sit directly below the stage they prove).
- **Names keep the journey vocabulary**: `expectGuidedSpeakingCard(app,
  speaking, sentence)` and `expectRecordedDictationCheck(app, engine,
  speaking, sentence)` (async).
- **Bodies move byte-for-byte** (indentation aside; prettier reflows one
  already-existing labels map line at the shallower indent — zero token
  change) **parametrized ONLY on the sentence string**, which is exactly the
  measured per-journey delta. The `pack_id` pin stays `RU` in the shared
  body — both journeys pin RU as measured; inventing a pack parameter would
  be decoration (continueSession precedent: nothing parametrized that does
  not need it).
- **Journey-side edits are consumption-only**: delete the local copies, add
  the two imports, drop the now-unused `wavFacts` import, replace each block
  with one call.

## Constraint audit

- Touched: `apps/desktop/src/journeys/harness.tsx`,
  `ru-modality.journey.tsx`, `upperband-sequence.journey.tsx` — all inside
  `apps/desktop/src/journeys/`. Zero product (app-runtime) code, zero
  config, zero gate scripts, zero Rust, zero pack data.
- Assertions move, they do not reduce: source `expect(` census
  ru-modality 35 -> 23, upperband-sequence 42 -> 30, harness 8 -> 20;
  journeys tree 549 -> 537 — the −12 IS the duplicated copy written once
  (12 per-file occurrences become one shared copy). The executed
  per-journey assertion list is invariant, proved by the mutation probes in
  `gates.log`: each shared pin reddens BOTH journeys, and the target-sentence
  mutants fail on each journey's OWN sentence (ru.sent.b2.j3 vs ru.sent.a2.j1),
  i.e. the parameter is honest, not a loosened shared string.

## Gates (FE lane tier, run at the code tree)

Battery `state/evidence/ARCH-HOTSPOT-2026-12-20/gates.sh`
(before / after2), recorded in `gates.log`: full `npx vitest run`
(88 files / 775 tests before AND after — no test file or case disappeared),
`npx tsc --noEmit`, `npx eslint --max-warnings 0` + `npx prettier --check`
on the three touched files, and the two capture-harness `vite build`s
(harness.tsx's non-vitest consumers). Mutation probes run in a detached
scratch worktree so the live tree and the sibling lane never saw a mutated
file.

## Close

Card-first artifacts commit `222ad83a` (no code; ROADMAP entry + this
contract + measurement probe); code commit `7fdfac10` (the 3 journeys
files); close record third. Gates battery green at the code tree
(`gates.sh` before/after2, `gates.log`): vitest 88 files / 775 tests
identical before AND after, tsc/eslint/prettier/both capture-harness
builds exit 0, validate_handoff PASSED. Negative controls 3/3 in a
detached scratch worktree: card-shape h2 pin, dictation target pin, and
no-Check absence pin each redden BOTH journeys, and the target-pin probe
fails on each journey's OWN sentence (ru.sent.b2.j3 vs ru.sent.a2.j1) —
the parameter is honest, not a loosened shared string. No FIX card was
needed (the fold IS the win). No new actionable residual this pass; see
the residuals section of `gates.log`.
