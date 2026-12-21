# UX-RUNON-NEXTGOAL-001 — Today's next-goal line glues the goal description onto the band gloss (run-on sentence)

Card-first contract, written by the worker BEFORE the first code commit.
Board: kanban `lts` t_7c2ccd7f. Provenance: the 2026-12-21 adversarial UX sweep
(walk-verified at HEAD e578a08d; captures `state/evidence/ADVERSARIAL-UX-2026-12-21/{p1080,p768,pB}/`;
run report `~/.hermes/cron/output/172669da5894/2026-12-21_02-06-09.md`).
Base for this card: `5cad7c0c`.

## Defect

The Today "Next up:" line renders the next-goal description directly against
the band gloss with no separator, so a beginner reads a run-on sentence —
e.g. "...stress mark.Getting started...". The two runs are separate elements
(the strong description and the faint gloss span) but nothing between them is
a space, and a screen reader hears the same glued text.

## MEASUREMENT-FIRST (the card premise re-verified at base before choosing the fix)

The premise was "JSX adjacency, not a CSS whitespace collapse". Both sides
measured at base `5cad7c0c`:

1. **Markup side — CONFIRMED.** The next-goal paragraph in
   `apps/desktop/src/home.tsx` (Today view, ~L612) reads verbatim:

   ```tsx
   <p className="meta next-goal" data-goal={p.nextGoal.goal_id}>
     Next up: <PackText tag="strong">{p.nextGoal.description}</PackText>
     {goalBand ? (
       <span className="meta band-gloss">
         {goalBand.label} — {goalBand.gloss}
       </span>
     ) : null}
   </p>
   ```

   The only thing between `</PackText>` and the `{goalBand ? ...}` expression
   is a newline + indentation — a whitespace-only JSX child containing a
   newline, which the JSX whitespace rules DELETE (not collapse): the rendered
   DOM gets no text node there at all, so the strong's period touches the
   gloss's first letter. This is a real markup defect, not a rendering
   artifact.

2. **CSS side — excluded.** `grep -rn 'band-gloss' --include='*.css'` finds
   exactly one rule mentioning the class,
   `packages/ui/src/styles.css` L2827 `details.goal-band--collapsed > .band-gloss`
   (a margin on the goal-map band disclosure, a different surface). The shared
   `.meta` rule (styles.css L1235) sets only color + font-size. Nothing in the
   cascade could separate the two runs with space — nor does anything collapse
   one that exists.

3. **Sibling "Next up" census (same defect class, measured, left alone):**
   - `home.tsx` ~L783 (ProgressView diary paragraph): `...</PackText> — the plan names the`
     — the separator is literal text on a content line, so JSX keeps it;
     renders fine. No change.
   - `path-view.tsx` L588: `Next up: {nextOffer.title} · ~{minutes} min` —
     middot separator, fine.
   - `goal-map.tsx` L191/L205: `.band-gloss` is a standalone `<p>`, no
     adjacency. Fine.

   The glued paragraph is the only site.

## Fix (mechanical copy/markup, no design change)

Put a real rendered space between the closing strong and the gloss
expression: the JSX expression `{" "}` after `</PackText>` (a literal space
typed in JSX text position at that spot would be stripped by the same rule
that caused the defect, which is why the fix is an expression, not typing a
space). A load-bearing comment rides at the paragraph so a future editor
cannot "tidy" the `{" "}` away.

`home.test.tsx` gains the separator pin inside the existing test
"shows the pack's next declared goal, and abstains honestly without one":
a static-markup assertion (`</strong> <span class="meta band-gloss">` present,
`</strong><span` absent) and a rendered-text assertion
(`on sight. Getting started`) so the pin sees both the byte-level glue and
the learner-visible sentence. Red proof: the new pins fail against the
pre-fix paragraph, logged in `state/evidence/UX-RUNON-NEXTGOAL-001/gates.log`.

## Acceptance (mirrors the ROADMAP card)

1. the next-goal paragraph separates the strong description from the band
   gloss with a real space, visible in the static markup between the closing
   strong tag and the gloss span;
2. a home.test.tsx pin asserts the separator so a future edit cannot re-glue
   the two nodes;
3. lane-tier FE gates green at the code tree (tsc, vitest, eslint, prettier
   on touched files), logged to `state/evidence/UX-RUNON-NEXTGOAL-001/gates.log`;
4. ledger closes — task-state done entry naming the evidence, ROADMAP card +
   optional_tasks pairing, this contract, KANBAN row closed, code and ledger
   as separate commits.

## File-ownership serialization (measured, deliberate)

`apps/desktop/src/home.tsx` and `apps/desktop/src/home.test.tsx` are also the
surface of UX-MYWORDS-METER-DAY0-001 (board t_2a3d7a65), linked as this
card's CHILD. The child waits on this card precisely so the two never touch
the same files at once. Do not parallelize them by hand.

## CLOSE (2026-12-21 worker run)

Shipped: card-first `8adb70b1`, ledger flip `232f3c85`, code `69b0f01c`
(base `5cad7c0c`). The fix is the `{" "}` JSX whitespace expression after
the strong plus the load-bearing comment; the three pins live in the existing
next-goal test in `home.test.tsx`. Red proof (the glued DOM rendered
verbatim, exactly 1/41 in-file fails pre-fix) and the per-pin load-bearing
probe (`[false,false,false]` → `[true,true,true]`) plus the full lane battery
(vitest 88 files / 783 tests, tsc 0, eslint 0, prettier clean,
audit_learner_copy 0) are banked in
`state/evidence/UX-RUNON-NEXTGOAL-001/gates.log`.
For the next hand on these files (child UX-MYWORDS-METER-DAY0-001): the
`{" "}` and its comment at the next-goal paragraph are load-bearing —
a future edit that reformats the paragraph must keep the space as a JSX
expression, not JSX text.
