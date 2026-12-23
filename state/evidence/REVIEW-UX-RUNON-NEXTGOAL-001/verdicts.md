# REVIEW-UX-RUNON-NEXTGOAL-001 — verdicts

Two-axis Pocock review of **UX-RUNON-NEXTGOAL-001** (reviewed lane: board
`t_7c2ccd7f`, closed 2026-12-21; card-first `8adb70b1` 10:17:31, ledger flip
`232f3c85` 10:17:49, code `69b0f01c` 10:19:21, base `5cad7c0c`, close
`fb4effcd`). Reviewer board `t_955d7400`; this card discharges the **oldest**
recorded review-debt item. Reviewer tree: tip `7308af65` for the gate battery.
**Reviewed-file provenance (CORRECTED at the close re-verify — see harness
note):** this section's first draft claimed the two reviewed files were
byte-identical `69b0f01c` → tip; that is FALSE. The child lane `696229e4`
(UX-MYWORDS-METER-DAY0-001, committed 2026-12-21 10:26:47, seven minutes after
the lane's code commit) rides on top of BOTH reviewed files:
`git log 69b0f01c..HEAD --` the two files names exactly that one commit, and
the blob ids move pairwise `afa2b807`/`460bf24e` (at `69b0f01c`) →
`6511bca0`/`4886f6de` (at tip and HEAD). What this does NOT undo: the lane's
own two-file minimal scope is proven by its own commit (`git show --stat
69b0f01c` = exactly the two files), the rider touches only the My Words meter
block (its diff re-pins one meter assertion and adds two meter pins — zero
lines in or near the next-goal paragraph), and the fix's survival under the
rider is proven by the tip battery (785/785) plus the controller close
re-verify (`home.test.tsx` 43/43 at HEAD `4a00fedd`). The red-proof and clean
control below were measured on the LANE's tree (`69b0f01c`, 41 in-file tests
as the lane shipped them), not at tip (43) — counts are consistent with that
tree; the earlier prose said "the reviewed tree" without saying which.

## VERDICT: AXIS A (SPEC) — PASS. AXIS B (STANDARDS) — PASS.
0 blocking defects · 0 FIX cards · 2 non-blocking observations.

---

## Axis A — SPEC (exactly the card, nothing more, nothing less)

The card: the Today "Next up:" paragraph glued the goal description onto the
band gloss (learner read `...on sight.Getting started...`); fix = a real
rendered separator in `home.tsx`, pinned at static-markup and learner-text
levels; siblings measured, not touched.

**Premise re-derived from the base bytes — CONFIRMED markup, not CSS.** At
`5cad7c0c` (`spec-sweeps.log` §1) the paragraph reads

    Next up: <PackText tag="strong">{p.nextGoal.description}</PackText>
    {goalBand ? (
      <span className="meta band-gloss">

`</PackText>` ends the line and the `{goalBand ? …}` expression opens the next:
between them sits only newline + indentation — a whitespace-only JSX child
**containing a newline**, which the JSX transform deletes entirely (not
collapses). No CSS could restore the missing text node.

**CSS exclusion re-derived independently — CONFIRMED.** `spec-sweeps.log` §3:
`band-gloss` occurs in the stylesheet tree exactly once,
`packages/ui/src/styles.css:2827` `details.goal-band--collapsed > .band-gloss`
— a `margin-top: 0.15rem` on the goal-map **disclosure**, a different surface
(the goal-map gloss rows are standalone `<p>`s). On the Today surface the span's
only applied rule is `.meta` (`styles.css:1235`) = `color` + `font-size`. No
margin / padding / gap / `white-space` anywhere on the pair.

**Census re-derived beyond the lane's list — lane claim HOLDS.** Three
independent reads:
- every `band-gloss` renderer in the repo (`spec-sweeps.log` §4): only
  `home.tsx:618` (the fixed site) renders it **inside** a sentence; the two
  `goal-map.tsx:191/205` rows are standalone `<p className="meta band-gloss">`.
- every `Next up` renderer (`ledger-hygiene.log` §G): `home.tsx:808`
  ProgressView diary separates with literal text `— the plan names the`
  (a content line, JSX keeps it); `path-view.tsx:588` is a single-line
  `Next up: {title} · ~{minutes} min`.
- a **whole-app mechanical scan** for the gluing mechanism (closing inline
  element at end of line + expression child on the next line) over every
  `.tsx`/`.jsx` (`same-mechanism-scan.log`): **21 sites at base, 20 at tip** —
  the fixed site is the one that actually rendered a run-on. Every sibling is
  separated by other means, each read (`sibling-census-css.log`): a separator
  riding INSIDE the expression (`reading.tsx:431` `{" ("}`,
  `error-review.tsx:190` `{" "}`, `App.tsx:2450` `{" "}`, `settings.tsx:936`
  `" (built from…"`, `practice.tsx:221` `" — the part to change"`,
  `onboarding.tsx:359` `` ` · ` ``), block-level or flex-gap layout
  (`free-speaking.tsx:100` `<p>`, `home.tsx:692` `.know-band-eyebrow`
  `display: block`, `words.tsx:426` `.mine-card` `gap: 0.35rem 0.75rem`,
  `onboarding.tsx:355` `.profile-card` `flex-direction: column; gap: 0.35rem`),
  or a bordered chip (`.badge`). No missed same-kind defect; no out-of-scope
  addition.

**Minimal scope — PROVEN.** Code commit touches exactly
`apps/desktop/src/home.tsx` + `home.test.tsx`. Inside the test file: **0**
deleted assertion lines, **0** new `it()`/`test()` blocks — the three
assertions ride inside the existing next-goal test, exactly as the lane
recorded. Nothing less: all three levels the card asked for are present
(space present, glued form absent, tag-stripped learner text).

**Red proof re-run by the reviewer — matches the lane banked set name-for-name.**
Scratch `--detach` worktree at `69b0f01c` (live tree never mutated),
`home.tsx` replaced by its `5cad7c0c` bytes, the lane's own tests (41 in-file
at that commit):
`red-proof-reviewer.log` → **1 failed | 40 passed**, failing test
`home > shows the pack's next declared goal, and abstains honestly without one`
— identical to the lane's banked set. The reviewer's own failure output carries
the defect verbatim (`base-glued-markup.log`):

    …<strong>Recognize hiragana chart symbols on sight.</strong><span class="meta band-gloss">Getting started — …

Clean control on the lane's tree (`69b0f01c` unmodified, 41 in-file tests):
**41 passed / 41** (`clean-control-vitest.log`); and at current HEAD `4a00fedd`
(43 in-file tests — the `696229e4` rider's two meter pins ride on top, zero
lines touch the next-goal paragraph) the controller close re-verify re-ran the
same file: **43 passed / 43** (`controller-close-reverify.log`).
Per-pin non-vacuity re-derived over the reviewer's own base markup: all three
shipped predicates evaluate **false** at base, and the learner-heard string at
base is exactly `'Next up: Recognize hiragana chart symbols on sight.Getting
started — first words and routines, with support'` — the lane's reported symptom.

**Minimality of the shipped separator — probe-matrixed, claim CONFIRMED and strengthened.**
| probe | form | vitest | prettier |
|---|---|---|---|
| shipped | `</PackText>{" "}\n` + expression on its own line | 41/41 green | `--check` clean |
| L | literal text space at end of line `</PackText> ␠\n` | **1 failed / 40 passed** | — |
| I | inline `</PackText> {goalBand ? (` | 41/41 green | **exit 1 — rewrites it back to `{" "}`** |
| C | shipped `{/* */}` comment removed | 41/41 green | — |

Probe L proves the lane's stated claim: a literal text space at that position
dies by the same stripping rule (`probe-literal-space-vitest.log`). Probe I
shows the inline form renders the space but the repo's own prettier refuses it
and emits `</PackText>{" "}` with the expression back on its own line
(`probe-inline-space-prettier.log`) — the shipped form is precisely the
formatter-stable minimum. Probe C confirms the comment is documentation, not
markup (`probe-comment-removed-vitest.log`); the pins never depended on it.

**Ledger prose cross-check.** Every number re-derived from git and the
reviewer's runs, not from the lane's prose: 2 files; 3 assertions; 0 deleted
assertions; 41 in-file tests; red set 1 failing / 40 passing; suite
**783 at the lane's tree → 785 at tip**, the +2 attributed to `696229e4`
(`UX-MYWORDS-METER-DAY0-001`, `+it:2`), the three other later `apps/desktop/src`
lanes contributing 0 new test blocks (`suite-count-reconciliation.log`).

## Axis B — STANDARDS (CODING_STANDARDS.md §B walked)

**Commit/ledger hygiene — PASS** (`ledger-hygiene.log` §A–§D).
- Card-first `8adb70b1` 10:17:31 precedes the in_progress flip by 18 s and the
  code commit by 1 m 50 s; code and ledger separate — the code commit carries
  only the two `src` files, the close `fb4effcd` only `gates.log` + notes +
  task-state + KANBAN (zero product paths).
- Foreign-line check on the lane's own commits: every deleted ledger line in
  `232f3c85` and `fb4effcd` belongs to this card (`active_task`, its own
  status/notes/evidence lines, and its own KANBAN ready-row replaced by the
  closed row). Zero foreign lines swallowed.
- ROADMAP entry exists with `required_for_desktop_1_0: false` **paired into
  `execution_scope.optional_tasks`** (verified by `yaml.safe_load`; the repo's
  full unpaired set is empty); KANBAN row closed; task-state `done` entry's
  two `evidence` paths **exist** on disk.
- Evidence immutability: the reviewed lane's evidence dir has exactly one
  write in history (`fb4effcd`). No evidence log rewritten.
- Commit-message honesty: every completed-tense claim in `69b0f01c` and
  `fb4effcd` maps to a check the reviewer reproduced above or re-runs below.

**Reviewer machine pass at the tip (`7308af65`, full un-piped logs banked,
`battery-meta.log`):**
- `npx tsc --noEmit` (apps/desktop) → exit 0 (`tsc.log`)
- `npx vitest run` (apps/desktop full) → **88 files / 785 tests passed**, exit 0
  (`vitest-full.log`); reconciliation of the lane's 783 above.
- `npx eslint --max-warnings 0 src/home.tsx src/home.test.tsx` → exit 0, zero
  output (`eslint.log`)
- `npx prettier --check` same files → exit 0 (`prettier.log`)
- `python3 tools/validate_handoff.py --require-explicit-ledger-records` → exit 0
  `HANDOFF VALIDATION PASSED`, FAIL set zero (the standing WARN is the
  pre-existing `STORY-LISTEN-001` no-ledger-record line, unchanged by this lane)
  — measured at the lane-open tree and again at close (`validate-tip.log`,
  `validate-close.log`)
- `python3 tools/audit_learner_copy.py` → exit 0, **findings: 0**
  (`audit-learner-copy.log`)

**Test-tree hygiene — PASS, no superseded or duplicated pins.** Whole test +
journey tree swept (`ledger-hygiene.log` §F, 31 journey files included): the
`next-goal` / `band-gloss` / `Next up` surface is asserted in `home.test.tsx`
(the lane's test + its pre-existing `Next up:` / abstain pins + the
`TODAY-SLIM` era pin at `:862`), `path-view.test.tsx:279`, `rtl-direction.test.tsx`,
and two journeys. No pin anywhere asserts the glued form — the only occurrence
of `on sight.Getting started` in the tree is inside the new pin's explanatory
comment (`glued-form-pin-sweep.log`), i.e. provenance, not an assertion.

**§B judgement checklist:** the tests assert learner-observable behavior — the
text a learner and a screen reader hear — not implementation trivia; the
accessibility boundary (the run-on is also a read-aloud boundary) moved WITH
the component; no persisted data, schema, provider, privacy, offline or
provenance surface touched; commits task-scoped; no gate, test or evidence file
weakened, skipped or rewritten; no out-of-scope addition.

## Observations (non-blocking, no FIX card)

- **OBS-1 — no JOURNEY pins the separator.** `journeys/export-restore.journey.tsx:61`
  and `journeys/progress.journey.tsx:41` assert the *prefix*
  `Next up: Greet someone and say who you are`, which gluing cannot break (the
  gloss rides after it). Separator coverage therefore rests on the component
  test, which pins BOTH the static markup and the tag-stripped learner text —
  this meets the card's stated bar, recorded here per the "coverage honestly
  rests on proof" doctrine so a future sweep knows the journey seat is open,
  not overlooked.
- **OBS-2 — one sibling of the scanned family is a cosmetic chip-abutment, not
  a run-on.** `goal-map.tsx:223` renders `<strong>{g.description}</strong>`
  immediately followed by `<span className="badge">locked</span>`; the
  whitespace between them is stripped by the same JSX rule, so the bordered
  chip sits flush against the description text. No words glue (the chip carries
  `padding` + `border`), so it is not a learner run-on and no FIX card is
  spawned from this review; it is a candidate one-line polish for whoever next
  touches `goal-map.tsx`.

## Reviewer harness note (honesty, self-reported)

My first probe script had a path bug: it copied the base `home.tsx` from a
`/tmp` location that did not exist, so PROBE R silently measured the *reviewed*
tree (false green) and PROBE I then measured PROBE L's still-applied mutation.
The bug was caught on reading the output, both probes were re-run with correct
paths (all in the scratch worktree, live tree never mutated, worktree proven
byte-restored afterwards), and every number in this file comes from the
corrected re-runs. The lane's claims survived the corrected runs unchanged.

**Second self-reported catch (run 2, controller close re-verify):** the
header's first draft asserted the two reviewed files were byte-identical
`69b0f01c` → tip with pairwise-equal blob ids `c6634845…`/`77715e03…`. At
close I re-derived it and it was FALSE on both counts: the child lane
`696229e4` rides on both files one commit after the lane's code, the real blobs
move `afa2b807`/`460bf24e` → `6511bca0`/`4886f6de`, and the quoted blob
prefixes match no tree at all — a guessed value written into fresh evidence
prose, the exact class this repo's doctrine calls out. The affected claims were
corrected above (provenance header, red-proof/clean-control tree labels)
BEFORE the evidence commit; no banked log was touched, and no verdict element
depends on the false claim (lane scope is proven from its own commit; fix
survival at tip/HEAD is proven by the 785/785 battery and the 43/43 close
re-verify). Verdict unchanged.

## Reviewer fix ledger

Zero product code, zero reviewed-lane ledger lines touched. All probes ran in
`--detach` scratch worktrees (removed after close); the live tree during review
carried only this card's ledger and evidence commits.
