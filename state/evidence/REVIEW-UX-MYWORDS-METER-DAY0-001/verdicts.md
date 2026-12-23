# REVIEW-UX-MYWORDS-METER-DAY0-001 — two-axis (Pocock) review verdicts

Reviewer: hermes-default (agent seat, AI-assisted). Date: 2026-12-23. Board: `lts` t_377a8655.

Reviewed lane: **UX-MYWORDS-METER-DAY0-001** (board t_2a3d7a65) — the Today
status-line My Words meter abstained at zero and said "1 form confirmed".
card-first `793ff6d5` (2026-12-21 10:23:46) · ledger flip `c00725a9` ·
code `696229e4` (2026-12-21 10:26:47) · close `a1d7a762` (10:30:20) · base `fb4effcd`.

## OUTCOME: APPROVED — SPEC PASS, STANDARDS PASS, 0 blocking defects, 0 FIX cards, 3 OBS

This card discharges the oldest item on the carried review-debt queue
(recorded in the REVIEW-UX-RUNON-NEXTGOAL-001 and REVIEW-UX-WIREID-PACK-BANNERS-001
close rows). The reviewer fixed nothing; the live tree was never mutated.

Method disclosure: where the lane proved things by printing rendered markup, the
reviewer re-derived them differently — symbolic evaluation of the derivation
expression extracted from `home.tsx` source, tag-stripped learner-visible text
asserted by EXACT equality, full-document byte equality for the same-path claim,
and a red-proof re-run in a `--detach` worktree. Environment and honesty notes:
`method-and-env.log` in this directory.

---

## AXIS A — SPEC: PASS

### A1. Premise re-derived from the base bytes (reviewer's own run, not lane prose)

Symbolic probe at `fb4effcd` (`probe-P-lines-base.log`, run `probe-base-mode.log`, 5/5):

```
P1 DERIVATION-EXPR="metersVisible && p.myWordsCount != null ? p.myWordsCount : null"
P1 COUNT=0 METER-VALUE=0        <- the loose `!= null` ADMITS zero (no render involved)
P1 COUNT=1 METER-VALUE=1   P1 COUNT=2 METER-VALUE=2
P1 COUNT=null METER-VALUE=null  P1 COUNT=undefined METER-VALUE=null
```

The JSX block extracted from the base source, verbatim — the plural is a hardcoded
literal and the block contains no `"form"` token and no `=== 1` agreement at all:

```
P2 BASE-JSX-BLOCK="<span className=\"accumulation-meter\" data-testid=\"meter-my-words\">\n
   <small>My Words</small> {meterMyWords} forms confirmed\n            </span>"
```

Learner-visible BEFORE strings (tags stripped, exact equality, my run):

```
P3 COUNT=0 "My Words 0 forms confirmed"
P3 COUNT=1 "My Words 1 forms confirmed"
P3 COUNT=2 "My Words 2 forms confirmed"
P4 LEN-0=657 LEN-NULL=547        <- at base, zero does NOT take the abstain path
```

Premise CONFIRMED independently of the lane: zero rendered, singular was wrong.

### A2. Exclusion claims re-proven

- **Zero maps to the same null the pending read returns.** At the reviewed tip the
  extracted derivation is `metersVisible && p.myWordsCount != null && p.myWordsCount > 0 ?
  p.myWordsCount : null` and evaluates `0 → null` (identical to `null`/`undefined`).
  Stronger than the value check: the **whole rendered document for `myWordsCount=0`
  is byte-identical to `myWordsCount=null`** (`P4 LEN-0=547 LEN-NULL=547`, asserted
  with `toBe`), so zero takes the exact same path, and the render-site guard
  (`home.tsx:468 meterMyWordsText !== null`) hides the entire span.
- **Abstention is per clause, not per block.** At zero with `facts={days_active:3,
  units_done:1}`: the WARM-MOMENTS-001 day clause still renders
  (`"3 days with learning so far"` present), `today-status` still renders, the meter
  span is `null`, and the learner text contains no `"forms confirmed"` and no `"0 form"`
  (`P5` lines, tip + base both probed).
- **WARM-MOMENTS-001 precedent says what the lane claims.** `home.tsx:397-400` (reviewed
  tree): `const streakClause = p.facts && p.facts.days_active > 0 ? \`${p.facts.days_active}
  ${p.facts.days_active === 1 ? "day" : "days"} with learning so far\` : null;` — a zero
  count maps to `null` and the clause hides, and the surrounding comment at 392-393 states
  the posture ("zero days renders no clause rather than a fake zero"). The prop doc at 316
  repeats it for the meter's sibling clause. The meter fix adopts both the gate shape and
  the noun-agreement ternary style of this precedent — claim accurate.
- **TODAY-SLIM-001 precedent says what the lane claims.** `home.tsx:312-313`: "the Worlds
  meter is gone from Today (`"0 of 7 unlocked"` on day 1 is zero signal — the bands ARE the
  progression meter)", restated at 393-395. The posture is pinned, not just prose:
  `home.test.tsx:1076-1086` (pre-existing) asserts `meter-worlds` absent and `"unlocked"`
  absent on the Today line. Claim accurate.
- **The meter's own abstain-on-pending rule** — prop doc `home.tsx:304-306` ("Null while that
  read is pending … the meter abstains, it never shows a stale count") and the pre-existing
  pending pin at `home.test.tsx:1088-1103` — is preserved untouched by the lane and now also
  covers zero (verified: the pending pin is not in the code commit's diff).

### A3. Re-pin proven; red proof reproduced name-for-name

From the code commit's **deleted-assertion set** (`ledger-hygiene.log`):

```
-    expect(html).toContain("1 forms confirmed");
```

Exactly ONE deleted line, in `it("uses the honest count label, not an inflated one")`
(`home.test.tsx:1108`), replaced in place by the grammatical label with the same render
call — a **RE-PIN, not a deletion**. `it()` blocks removed by the commit: **0**. And the
base tree carried **no zero coverage at all** (base describe block = 3 tests; no
`myWordsCount={0}` anywhere in the base file), so the deleted-assertion set shows nothing
real was removed — only the defect's own string left the file. The two new pins exist at
the tip: `home.test.tsx:1116` "abstains at a zero count — day one never announces an empty
thing" and `home.test.tsx:1127` "agrees with its noun: singular at one, the plural phrase
above it".

Reviewer's own red proof (`--detach` worktree at `696229e4` with `home.tsx` reverted to
base bytes, `red-proof-reviewer.log`):

```
× uses the honest count label, not an inflated one
× abstains at a zero count — day one never announces an empty thing
× agrees with its noun: singular at one, the plural phrase above it
Tests  3 failed | 40 passed (43)
```

Name-for-name identical to the lane's banked set (3 failed / 40 passed). Clean control at
the reviewed tree: the file runs inside the full 785/785 suite below (43/43).

### A4. Scope — nothing out of scope

Code commit `696229e4` touches exactly the two owned files (`home.tsx`, `home.test.tsx`).
The `home.tsx` additions are the prop-doc zero sentence, the derivation `> 0` gate +
computed-text block (comments included), and the render-site guard swap
`meterMyWords !== null` → `meterMyWordsText !== null`. No new prop, no CSS, no new
mechanism, no vocabulary rename (the ACCUMULATION-METERS-001 phrase "forms confirmed"
stays verbatim above one — asserted in `P2 COUNT=2/7` → `"2 forms confirmed"` /
`"7 forms confirmed"`). The parent UX-RUNON-NEXTGOAL-001's load-bearing `{" "}` at the
next-goal paragraph appears in no diff line (the commit's 4 deleted lines are the test
line, the old derivation, and the two render-site lines).

### OBS (non-blocking, no FIX cards)

- **OBS-1** In the shipped derivation `p.myWordsCount != null &&` is now redundant after
  `> 0` (JS `null > 0` and `undefined > 0` are both false — measured symbolically:
  `undefined → null`). Harmless; it keeps the pending rule legible next to the zero rule.
- **OBS-2** The computed-text expression alone would still produce `"0 forms confirmed"`
  if a future caller fed it 0 directly (`P2 COUNT=0 LEARNER-TEXT="0 forms confirmed"`).
  Unreachable today: the single derivation gates zero and the zero pin holds the render
  site. Defense-in-depth candidate for whoever touches this line next.
- **OBS-3** No journey drives the My Words meter (component tests pin the surface). Same
  journey-seat gap recorded by the previous two review lanes; not a lane defect.

---

## AXIS B — STANDARDS: PASS

- **Card-first ordering:** ceremony `793ff6d5` 10:23:46 < code `696229e4` 10:26:47 (3m01s).
  The ceremony commit carries zero code (notes + task-state + ROADMAP only).
- **Code/ledger separation:** in_progress flip `c00725a9` and close record `a1d7a762` are
  separate commits from the code.
- **`optional_tasks` pairing:** verified by `yaml.safe_load` — the card is
  `required_for_desktop_1_0: false` and the id is present in `execution_scope.optional_tasks`;
  `dependencies: []` present and legal.
- **KANBAN row:** present — stocked by planner `50829513` (2026-12-21 09:40) with the
  parent-serialization note, closed in `a1d7a762`.
- **Evidence paths exist by exact name:** `state/evidence/UX-MYWORDS-METER-DAY0-001/gates.log`,
  `state/notes/UX-MYWORDS-METER-DAY0-001.md`.
- **No foreign ledger lines swallowed:** `793ff6d5` = 137 insertions, 0 deletions;
  `c00725a9` = only this card's status/attempts/notes + the `active_task` flip from `null`;
  `a1d7a762` = minus-lines all belong to this card (its own task-state fields, its own
  KANBAN row, `active_task` → `null`). See `ledger-hygiene.log`.
- **Reviewer FE battery at the reviewed tip `696229e4`** (detached worktree, symlinked
  node_modules farm; `packages/` + `pnpm-lock.yaml` + package manifests proven
  drift-free `696229e4..HEAD`, so workspace resolution is byte-equivalent), full un-piped logs:

  | gate | result | log |
  |---|---|---|
  | `npx tsc --noEmit` | exit 0 | `tsc.log` |
  | `npx vitest run` (full desktop) | **88 files / 785 tests passed**, exit 0 — exactly the lane's counts | `vitest-full.log` |
  | `npx eslint --max-warnings 0 src/home.tsx src/home.test.tsx` | exit 0 | `eslint.log` |
  | `npx prettier --check src/home.tsx src/home.test.tsx` | exit 0 ("All matched files use Prettier code style!") | `prettier.log` |
  | `tools/audit_learner_copy.py` (repo venv) | 74 source files scanned, 91 test files skipped, 1869 pack files scanned, **0 findings** | `audit-learner-copy.log` |
  | `tools/validate_handoff.py --require-explicit-ledger-records` at the lane's close commit `a1d7a762` | PASSED (7748 data files) | `validate-at-close-commit.log` |
  | same validator at HEAD `38aaaa18` | PASSED (14726 data files); the lone `STORY-LISTEN-001` WARN is pre-existing at both trees | `validate-at-HEAD.log` |

- **Whole test/journey tree sweep:** `"forms confirmed"` occurs in only two files repo-wide
  (`home.tsx`, `home.test.tsx`); no live pin asserts `"1 forms confirmed"` or
  `"0 forms confirmed"` — every remaining hit is a provenance comment or the new negative
  pin `expect(one).not.toContain("1 forms confirmed")` (`ledger-hygiene.log`).
- **The reviewed bytes are what HEAD ships:** `git log 696229e4..HEAD -- apps/desktop/src/home.tsx
  apps/desktop/src/home.test.tsx` is empty; both files are byte-identical from the code
  commit to HEAD (the parent-lane byte-drift trap recorded by REVIEW-UX-RUNON-NEXTGOAL-001
  does not apply here).

## Reviewer-run honesty (self-reported)

- First probe revision used a whitespace-sensitive extraction pattern (`"= "`) and produced
  2 FALSE-RED probe tests at tip mode — a reviewer-harness bug, never attributed to the
  lane; the pattern was widened and both modes re-run green (logs are the valid runs).
- One intermediate run accidentally executed base mode against tip bytes: all 5 base-mode
  assertions reddened. Unintended, but it stands as a negative control that the probes are
  non-vacuous in both directions.
- `home.tsx` in the scratch worktree was restored byte-identical after the base-bytes legs
  (`cmp` clean); the probe harness lives only in the scratch worktree and was deleted
  before the full battery (never committed).
