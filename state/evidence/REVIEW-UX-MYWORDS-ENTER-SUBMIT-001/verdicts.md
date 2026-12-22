# REVIEW-UX-MYWORDS-ENTER-SUBMIT-001 — verdicts

Two-axis Pocock review of **UX-MYWORDS-ENTER-SUBMIT-001** (reviewed lane:
board `t_1989bab8`, closed 2026-12-21; card-first `5e4b9afa` 09:59,
code `94779b1a` 10:02, base `5f6eb92a`, close `be4a304f`).
Reviewer board `t_53850f14`; this card discharges the **oldest** recorded
review-debt item. Reviewer tree: product tip `5781d268` for the gate battery
(ledger commits after it touch zero product paths); the two reviewed files
are **byte-identical `94779b1a` → tip** (`git log 94779b1a..HEAD --
apps/desktop/src/words.tsx apps/desktop/src/mywords-add-hint.test.tsx` is
empty; worktree sha256 `3b9acdf9…1dcf8f` == HEAD blob).

## VERDICT: AXIS A (SPEC) — PASS. AXIS B (STANDARDS) — PASS.
0 blocking defects · 0 FIX cards · 2 non-blocking observations.

---

## Axis A — SPEC (exactly the card, nothing more, nothing less)

The card: Enter in the My Words add-a-word field with a valid word must run
the same save path as the Add button (it was a dead key), without regressing
IME/kana composition Enters and while keeping the blank-field hint behavior
unchanged.

**Save-path identity — PROVEN.** Shipped handler (`apps/desktop/src/words.tsx`
form `onKeyDown`) ends in `p.onAdd()` — the identical prop the
"Add to my words" button's `onClick` calls (`App.tsx:2353` wires
`onAdd={() => void addMine()}` for the panel). Enter and button are the same
function by construction; "exactly once" is pinned (tests 1–2 assert
`addCalls === 1`).

**Duplicate handling — inherited, zero new semantics (correct scope call).**
`runAddMine` (`apps/desktop/src/app/mine-wiring.ts`) keeps the original entry
on `was_new == false` with the learner notice "…is already in My words — kept
the original entry" (K-61). Because Enter calls the same callback, duplicates
behave exactly like a button click. The lane added no Enter-specific
duplicate logic — right call; duplicates were never the card's subject.

**Form reset/keep — unchanged, and load-bearing for the repeat guard.**
`runAddMine` clears all four draft fields after every add. That clearing is
precisely why `e.repeat` must guard: an auto-repeat Enter would land on the
blank branch and flash the hint under the fresh word — pinned by test 5.

**The three guards — each re-proven load-bearing by reviewer mutation
probes in a detached worktree (`5781d268`; live tree never mutated; restored
files sha256-verified byte-identical after every probe; clean control 10/10
green).** Pin sets match the lane's claim pin-for-pin:

| probe | mutation | red set (expected) | result |
|---|---|---|---|
| A | drop `e.repeat` | exactly `submits once under a held Enter and never insults the fresh word` | PASS 1/10 red, exactly that |
| B | drop `isComposing` | exactly the two composition pins (new `does not save on an Enter that only confirms an OS-IME composition` + pre-existing S-D1 `treats an IME-confirm Enter as not a submit attempt`) | PASS 2/10 red, exactly those |
| C | drop `!e.defaultPrevented` | exactly `keeps an in-app kana commit inside the field; the next Enter saves` | PASS 1/10 red, exactly that |
| D | **lane-UNRUN independent probe:** disable the blank-field branch | exactly the pre-existing Enter-hint pin `explains itself on an Enter keypress with the required field empty` | PASS 1/10 red — blank guard alive at tip |

**Blank-hint branch — behavior unchanged (AC3).** The branch itself is the
untouched `setMissingSurface(true)`. The only blank-path deltas from the new
early-return are provably unobservable: (i) repeat Enters no longer
re-invoke the already-latched hint (nothing clears it until typing);
(ii) composition Enters were already excluded at base. Probe D proves the
UX-ADDFORM-FEEDBACK-001 pins are still live guards, not wallpaper.

**The drive question — component test DRIVES Enter.**
`mywords-add-hint.test.tsx` dispatches real bubbling `keydown` KeyboardEvents
on `#mine-surface`/`#mine-source` — the exact DOM event path a physical Enter
takes into the form container's React `onKeyDown`. All 5 lane pins + all 5
pre-existing pins green at tip by name
(`targeted-pins-verbose.log`, 10/10 + kana-kbd journey 3/3).
See OBS-1 for the journey-level posture.

**Nothing more.** Code commit `94779b1a` touches exactly the two
lane-owned files (`git show --name-only`). No prop/export/engine/wiring
changes; the test `Host`'s `kana` option is test-fixture plumbing for pin 4.
Nothing less: all four behaviors (submit-once × 2 positions, three guards,
hint-unchanged) carry pins; the lane's own mutation story reproduces
independently.

## Axis B — STANDARDS (CODING_STANDARDS.md §A named, §B walked)

**Commit/ledger hygiene — PASS.**
- Card-first ordering measured from git: ceremony `5e4b9afa` 09:59 precedes
  code `94779b1a` 10:02; code and ledger separate — code commit carries only
  the 2 src files; close `be4a304f` carries only `gates.log` + task-state +
  KANBAN (zero product paths).
- ROADMAP entry exists with `required_for_desktop_1_0: false` **paired into
  `execution_scope.optional_tasks`** (`UX-MYWORDS-ENTER-SUBMIT-001` present
  once); KANBAN row closed; task-state `done` entry's `evidence` names two
  files that **exist** (`gates.log`, notes contract); notes contract matches
  the shipped shape (all three guards + rationale + precedent ids).
- Commit message asserts only verifications the lane actually ran; the gates
  it claims reproduce on the reviewer's own machine pass below.

**Reviewer machine pass at the tip (`5781d268`, full un-piped logs banked):**
- `npx tsc --noEmit` → exit 0 (`tsc.log`)
- `npx vitest run` (apps/desktop full) → **88 files / 785 tests passed**,
  exit 0 (`vitest-full.log`). Reconciliation: the lane measured 780 = 775 + 5
  at its own tree; tip is 785 — the +5 belong to the four later
  `apps/desktop/src` lanes (`0fe382a5`, `69b0f01c`, `696229e4`, `c22487a2`);
  file count unchanged 88, this lane's file carries its 10 tests (5+5) green
  at tip (`targeted-pins-verbose.log`).
- `npx eslint --max-warnings 0 src/words.tsx src/mywords-add-hint.test.tsx`
  → exit 0, zero output (`eslint.log`)
- `npx prettier --check` same files → "All matched files use Prettier code
  style!" exit 0 (`prettier.log`)
- `python3 tools/validate_handoff.py --require-explicit-ledger-records` →
  exit 0 PASSED with FAIL set **zero** — the standing 2-FAIL base was
  retired by FIX-REFACTOR-VALIDATE-EVIDENCE-001; this review card adds zero
  FAILs (`validate-ledger-open.log`, `validate-tip.log`).

**Test-tree hygiene — PASS, no superseded pins anywhere.** Whole-tree sweep
(`test-tree-sweep.log`): 8 test/journey files touch the add-form selectors
(`mine-add-form|mine-surface|mine-source|add-word-toggle`); only
`mywords-add-hint.test.tsx` and `journeys/kana-kbd.journey.tsx` carry
Enter-semantics pins on it, both current; no `.test.tsx` or journey pins the
old dead-key behavior (an old pin would have gone red in the lane's own
vitest run anyway — Enter-submit was additive). The hint text has exactly
one renderer (`words.tsx:341`) and its pins are in one file.

**§B judgement checklist:** tests assert learner-observable behavior (save
count, hint presence, field value) not handler internals; accessibility
semantics moved WITH the component (keyboard path is the card); no persisted
data, schema, privacy, offline, or provenance surfaces touched; commits
task-scoped; no history or immutable-evidence rewrites; no out-of-scope
additions.

## Observations (non-blocking, no FIX card)

- **OBS-1 — no JOURNEY drives Enter-submit.** `journeys/new-word-review`
  adds a word by clicking the Add button; `journeys/kana-kbd` drives Enter
  but pins the never-save direction. The save-on-Enter coverage therefore
  rests on the component test, which drives the identical physical-event
  path into the same React handler — this **meets** the card's stated bar
  ("journey **or** component test" drives it), and is recorded here per the
  "coverage honestly rests on proof" doctrine so a future sweep knows the
  journey seat is open, not overlooked.
- **OBS-2 — the hint branch is not gated on `defaultPrevented`**, so a
  kana-commit Enter against an empty draft can still latch the hint (the
  handler reads the draft value from the pre-commit render). This is
  **pre-existing at base `5f6eb92a`** (the base branch had no
  `defaultPrevented` check either) and behavior-unchanged by this lane —
  out of this card's scope by its own acceptance bullet ("the existing hint
  behavior unchanged"). Candidate for a future UX-polish card only.

## Reviewer fix ledger

Zero product code, zero reviewed-lane ledger lines touched. Probes ran in a
`--detach` worktree (removed after close); the live tree during review
carried only this card's ledger commits.
