# REVIEW-FIX-UX-KANJI-PHANTOM-READY-001 — review contract (reviewer ledger-open)

Two-axis (Pocock) review pairing of **FIX-UX-KANJI-PHANTOM-READY-001** — the Kanji
phantom-advertisement lane. Board `t_f2ff83da` (reviewer) / `t_47f12dd5` (lane).
Reviewed artifacts, all derived from commits, not from prose:

| artifact | sha | when |
| --- | --- | --- |
| base (pre-fix tree) | `d95c618f` | 2026-12-23 15:46:33 |
| lane ceremony (card + banked census) | `b2a580cc` | 2026-12-23 15:57:28 |
| lane code | `6d952535` | 2026-12-23 16:30:20 |
| lane evidence | `98dad5a3` | 2026-12-23 16:31:25 |
| lane ledger close | `a35a50a1` | 2026-12-23 16:32:59 |

Reviewer rules: **fix nothing**; verdicts and full un-piped logs to
`state/evidence/REVIEW-FIX-UX-KANJI-PHANTOM-READY-001/`; any found defect becomes a
FIX card on the board, never an edit to the lane.

## Lane scope as shipped (from the close record + `state/notes/FIX-UX-KANJI-PHANTOM-READY-001.md`)

Kanji was advertised before the capability read answered: optimistic
`kanjiAvailable` (`App.tsx:573` `useState(true)`) plus a probe effect that re-armed
`true` per profile/pack pass with a `catch` mapping a FAILED probe to `true` too
(`App.tsx:1258-1271`), and `hub.tsx` prop default `true` (`:122`) plus the filter
reading unknown as offered (`:159`). Shipped abstain-first: the flag becomes
`boolean | null` re-arming unknown each pass and landing `false` on refusal; the hub
offers Kanji only on an explicit `=== true`; the phonology contrast read waits until
the selected pack appears in the engine's installed records (kills the doomed 422).
The raw-422-reaching-the-notice half of the premise was recorded FALSIFIED at the
rendered level with a `before-census.log` measurement. One superseded badge-count
pin re-pinned in the code commit; `hub.test.tsx` pins the unknown render badged per
offered card. Claimed gates: tsc 0, vitest 90 files / 793 tests (base 90 / 792 with
3 failed red arms), eslint/prettier/audit_learner_copy 0; `journeys/idle-stability`
and `journeys/language-switch` byte-identical.

## AXIS A — SPEC

1. The diff at `6d952535` does exactly the contract: abstain-first at BOTH App.tsx
   sites and BOTH hub.tsx sites, plus the contrast-read gate — nothing more, nothing
   less. Out-of-scope additions get flagged; in particular the lane recorded the
   Pronunciation empty-state inaccuracy as OUT OF SCOPE — verify it was NOT touched.
   Nothing-less means: `unknown` really renders not-offered in the hub, and the probe
   effect no longer maps failure to `true`.
2. **Re-derive the phantom premise at base `d95c618f` with methods DIFFERENT from the
   lane's tests.** The lane measured a full-App happy-dom journey probe with the
   repo's own `LearnerEngine` fake plus the lane's own new journey file. The reviewer's
   arms: (P1) SYMBOLIC — extract the shipped hub prop-default token and filter
   predicate from the `.tsx` bytes and evaluate them over the input domain
   `{undefined, null, false, true}` with no rendering; (P2) EXECUTED SOURCE
   STATE-MACHINE — extract the shipped probe-effect text from `App.tsx` at base and at
   the code commit and EXECUTE it against stubs (captured `useState`, immediate
   `useEffect`, scripted `inv` answers: never-answers / resolves `false` / resolves
   `true` / rejects), reporting the flag trajectory at pre-effect, in-flight,
   after-refusal and after-yes; (P3) COMPOSITION — feed the P2-measured mid-flight and
   refusal values into the P1-measured predicate and into a DIRECT
   `renderToStaticMarkup(<PracticeHub/>)` render probe of the shipped component at
   both trees, asserting the Kanji card and tag-stripped learner text.
3. **Verify the falsification claim honestly**: `before-census.log` must exist and its
   numbers must match the cited shape (`kanji_available=1`, `pronunciation_demo=0`),
   and the falsification half must be independently re-derived by a method the lane
   did not use (P4 — direct unit-level exercise of `packRequest`'s guard at base: does
   a pack-scoped `pronunciation_demo` read even reach the bridge when the pack is not
   on the device, and what does the caller do with the rejection).
4. **Verify the re-pinned badge-count pin asserts the SAME invariant** (re-pinned, not
   weakened) and that zero `it()`/assertion coverage was deleted beyond it (P5 —
   deleted-line classification of the code commit + measured badge counts at base
   default, tip explicit-yes, tip unknown).

## AXIS B — STANDARDS

1. Card-first epochs: ceremony `b2a580cc` < code `6d952535` < evidence `98dad5a3`
   (measured from commit metadata, author dates).
2. Commit separation: ceremony = ledger+notes+census only; code = product+tests only;
   evidence = logs only; close = ledger only.
3. Every evidence path referenced by the task-state record EXISTS on disk by its exact
   name.
4. Zero foreign ledger lines in the lane commits: `git show` the ceremony and close
   commits, only this card's lines changed in `tasks/ROADMAP.yaml` + `state/task-state.json`.
5. `optional_tasks` pairing present for a `required_for_desktop_1_0: false` card.
6. `validate_handoff --require-explicit-ledger-records` green at close.
7. Battery claims re-run claim-for-claim in a detached worktree at the shipped tree,
   full un-piped logs to this card's evidence dir: `npx tsc --noEmit`, full
   `npx vitest run` (reconciled against the 90 files / 793 tests claim),
   `npx eslint . --max-warnings 0`, `npx prettier --check` on the lane's touched
   files, `python3 tools/audit_learner_copy.py`.

## Method and harness record

Reviewer worktrees (never the live tree): `wt-base` @ `d95c618f`, `wt-lane` @
`a35a50a1` (the close tree = the shipped tree incl. code + evidence), under
`~/.hermes/cache/scratch/rev-kanji-phantom/`, each with the repo-root and
`apps/desktop` `node_modules` symlink farm; `packages/` + `pnpm-lock.yaml` drift
`d95c618f..a35a50a1` proven EMPTY before trusting the symlinked resolutions.
