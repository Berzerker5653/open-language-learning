# UX-MYWORDS-METER-DAY0-001 — day-one My Words meter says "0 forms confirmed" and "1 forms confirmed"

Card-first contract, written by the worker BEFORE the first code commit.
Board: kanban `lts` t_2a3d7a65. Provenance: the 2026-12-21 adversarial UX sweep
(walk-verified at HEAD e578a08d; captures `state/evidence/ADVERSARIAL-UX-2026-12-21/{p1080,p768,pB}/`;
run report `~/.hermes/cron/output/172669da5894/2026-12-21_02-06-09.md`, finding #3).
Parent: UX-RUNON-NEXTGOAL-001 (board t_7c2ccd7f, closed) — this card was
parent-gated purely to serialize `home.tsx` + `home.test.tsx` ownership.
Base for this card: `fb4effcd`.

## Defect

The Today header status line's My Words meter announces an empty thing, badly,
to a brand-new learner: on day one it renders "0 forms confirmed" (zero is
pure noise — the learner has nothing and is told so), and at one it renders
"1 forms confirmed" (grammatically wrong plural). A day-one learner is told
about an empty thing, badly.

## MEASUREMENT-FIRST (card premise re-verified at base before deciding the fix)

The card warned the code "may already abstain in a sibling code path". It does
not. Probe (temporary vitest file rendering `Home` with `activePack` set and
`myWordsCount` 0/1/2, deleted after the run) at base `fb4effcd`:

```text
PROBE COUNT=0 METER=<span class="accumulation-meter" data-testid="meter-my-words"><small>My Words</small> 0 forms confirmed</span>
PROBE COUNT=1 METER=<span class="accumulation-meter" data-testid="meter-my-words"><small>My Words</small> 1 forms confirmed</span>
PROBE COUNT=2 METER=<span class="accumulation-meter" data-testid="meter-my-words"><small>My Words</small> 2 forms confirmed</span>
```

Premise CONFIRMED: zero renders, singular is wrong. The derivation
`const meterMyWords = metersVisible && p.myWordsCount != null ? p.myWordsCount : null;`
(loose `!= null`) admits 0; the JSX hardcodes the plural noun. A pre-existing
test pin asserts the defective singular — see Re-pins.

## Abstain shape — match the established pattern, do not invent one

`state/notes/ACCUMULATION-METERS-001.md` is the meter's design contract; the
repo already has two measured zero-is-noise precedents on this very surface,
both in `home.tsx`:

1. **WARM-MOMENTS-001 day-count clause** (the direct sibling clause on the same
   status line): `p.facts && p.facts.days_active > 0 ? ... : null` — "null
   abstains, and zero days renders no clause rather than a fake-zero one"
   (prop doc + code).
2. **TODAY-SLIM-001 Worlds meter removal**: "'0 of 7 unlocked' on day 1 is
   zero signal" — that meter left the surface entirely over zero-noise.

And this meter's own abstain rule (pending/unsettled): the whole `<span>`
abstains, per-clause not per-block. So the zero fix takes the same shape as
the day-count clause — gate the derivation at `> 0` so zero yields `null` and
the existing `null` render path hides the whole span, exactly the established
pattern. No new mechanism, no new prop, no CSS.

## Fix (mechanical copy/derivation, no design change)

`home.tsx`:

1. `meterMyWords` derivation: add `p.myWordsCount > 0` so a zero count maps to
   the same abstain path as the pending/null rule. Comment names the sibling
   precedents.
2. Grammar: build the meter's learner-visible text as one computed JS string
   (`meterMyWords === 1 ? "form" : "forms"`, the same noun-agreement ternary
   style as the `streakClause` day/days template) and render it as a single
   `{meterMyWordsText}` expression. Deliberately NOT an inline JSX ternary:
   the parent card's CLOSED note warns that JSX text whitespace is
   load-bearing-fragile on this file (a prettier reflow of an inline
   `{count} {ternary} confirmed` run could drop a space by the newline rule),
   and the computed-string shape is what the sibling clauses on this line
   already use.
3. The `myWordsCount` prop doc gains the zero-abstention sentence.

Vocabulary guard (acceptance 3): the ACCUMULATION-METERS-001 phrase "forms
confirmed" stays the plural form verbatim — this is grammar + abstention, not
a rename. Nothing in the My Words surface definition changes.

## Tests (home.test.tsx)

- **Re-pin (superseded assertion, required):** the existing pin "uses the
  honest count label, not an inflated one" asserts `"1 forms confirmed"` —
  the defect's own string. Re-pinned to the grammatical `"1 form confirmed"`.
  The test's purpose (honest count label) is unchanged.
- **New zero-abstention pin:** `myWordsCount={0}` renders no
  `meter-my-words` and no "forms confirmed" anywhere, while
  `today-status` still renders (abstention is per clause, mirroring the
  existing pending test's last assertion).
- **New singular pin:** at one, "1 form confirmed" present and
  "1 forms confirmed" absent; at two, "2 forms confirmed" present — guards
  both directions of the boundary and keeps the plural vocabulary pinned.
- The existing count-7 and pending-abstention tests stay untouched and green.

## Acceptance (mirrors the ROADMAP card)

1. the My Words meter abstains at count zero (whole span absent), matching the
   WARM-MOMENTS-001 zero-days precedent and this meter's own abstain-on-pending
   rule;
2. the count label is grammatically correct at one ("1 form confirmed");
3. the ACCUMULATION-METERS-001 vocabulary phrase "forms confirmed" is preserved
   untouched for counts above one — grammar and abstention only, no rename;
4. home.test.tsx re-pins + new zero-abstention pin + singular pin; lane-tier FE
   gates green at the code tree (tsc, vitest, eslint --max-warnings 0,
   prettier --check on touched files), logged to
   `state/evidence/UX-MYWORDS-METER-DAY0-001/gates.log`;
5. the ledger closes — task-state done entry naming the evidence, ROADMAP card
   + optional_tasks pairing, this contract, KANBAN row closed, code and ledger
   as separate commits.

## File-ownership serialization (inherited, honored)

`apps/desktop/src/home.tsx` and `home.test.tsx` were the shared surface with
parent UX-RUNON-NEXTGOAL-001 (closed). Its CLOSE note carries a warning for
this hand: the `{" "}` JSX whitespace expression (and its load-bearing
comment) at the next-goal paragraph must survive — this card does not touch
that paragraph or any sibling site.

## CLOSE (2026-12-21 worker run)

Shipped: card-first `793ff6d5`, ledger flip `c00725a9`, code `696229e4`
(base `fb4effcd`). MEASUREMENT-FIRST probe banked the before-strings
(zero DID render; no sibling path already abstained) and the after-strings
(zero ABSENT, "1 form confirmed", "2 forms confirmed") — the loose `!= null`
admitted 0 and the JSX hardcoded the plural. Fix matches the established
pattern: zero maps to the same null as the pending read (whole span hides,
per clause), the text is one computed JS string with noun agreement, the
plural "forms confirmed" vocabulary stays verbatim. Red proof: exactly the
3 touched pins redden against pre-fix `home.tsx` (3 failed / 40 passed
in-file), defect strings banked verbatim. Gates at the code tree: tsc 0,
vitest 88 files / 785 tests (HEAD 783 + the 2 new pins), eslint
--max-warnings 0 + prettier --check clean on both touched files,
audit_learner_copy 0 findings. No test/pin/gate weakened. The parent's
`{" "}` at the next-goal paragraph is untouched (diff hunks are prop doc,
meter derivation + text, meter render site — only). Evidence:
`state/evidence/UX-MYWORDS-METER-DAY0-001/gates.log`.
