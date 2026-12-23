# REVIEW-UX-MYWORDS-METER-DAY0-001 — two-axis (Pocock) review of the My Words meter day-zero lane

Card-first contract, written by the reviewer BEFORE the evidence commit.
Board: kanban `lts` t_377a8655. Reviewer seat: read-only — this card fixes zero
product code and zero reviewed-lane ledger lines; found defects spawn FIX cards.

Reviewed lane: UX-MYWORDS-METER-DAY0-001 (board t_2a3d7a65; card-first `793ff6d5`,
ledger flip `c00725a9`, code `696229e4`, close `a1d7a762`, base `fb4effcd`),
contract `state/notes/UX-MYWORDS-METER-DAY0-001.md`, lane evidence
`state/evidence/UX-MYWORDS-METER-DAY0-001/gates.log`. This card discharges the
oldest item on the carried review-debt queue (recorded in the
REVIEW-UX-RUNON-NEXTGOAL-001 close row).

## Method (deliberately a DIFFERENT family from the lane's proofs)

The lane banked its premise by printing the rendered markup of the meter span
before and after. The reviewer re-derives the same claims without markup prints:

1. SYMBOLIC — the `meterMyWords` derivation expression is extracted verbatim from
   `home.tsx` source bytes and evaluated over the count domain (0/1/2/null/
   undefined) inside a `new Function`. No rendering is involved, so the claim
   "the loose `!= null` admits 0" is adjudicated against the shipped source, not
   against a screenshot or a printout.
2. LEARNER-VISIBLE TEXT — the rendered meter is asserted as tag-stripped visible
   text with EXACT equality ("My Words 1 form confirmed"), never `toContain` on
   markup, so a whitespace glue defect cannot slip.
3. SAME-NULL EQUIVALENCE — the whole rendered document for `myWordsCount=0` is
   byte-compared against `myWordsCount=null`: equality proves zero takes the
   exact abstain path the pending read already takes, not a lookalike branch.
4. PER-CLAUSE — at zero with `facts` set, the sibling WARM-MOMENTS-001 day clause
   still renders while the meter span is absent (abstention is per clause).
   Redoing the lane's red proof is done by the seat's standard method: the
   reviewer's detached worktree at `696229e4` with `home.tsx` reverted to base
   bytes, `vitest run src/home.test.tsx`, failing set compared name-for-name.

All probes run in a `--detach` scratch worktree (node_modules symlink farm;
`packages/` + `pnpm-lock.yaml` + package manifests proven drift-free
`696229e4..HEAD`, so the resolution is byte-equivalent); the live tree is never
mutated.

## Acceptance

1. AXIS A: the premise re-derived from the base bytes by the reviewer's symbolic
   and learner-visible-text methods (zero DID render; the plural WAS hardcoded),
   the exclusion claims re-proven (zero maps to the same null as the pending read,
   whole span hides per clause; the WARM-MOMENTS-001 and TODAY-SLIM-001 precedents
   read and cited by line), the re-pin proven from the code commit's
   deleted-assertion set, and the lane's red proof reproduced name-for-name; any
   out-of-scope addition in the code commit is a finding
2. AXIS B: card-first ordering and code/ledger separation measured from git,
   `optional_tasks` pairing, KANBAN row, ledger evidence paths existing by exact
   name, lane diffs adjudicated line by line so no foreign card line was swallowed
3. the FE battery re-run by the reviewer AT THE REVIEWED TIP with full un-piped
   logs banked — tsc --noEmit, full vitest, eslint --max-warnings 0 and
   prettier --check on the touched files, audit_learner_copy — plus
   validate_handoff at the lane's close commit and at HEAD
4. the whole test and journey tree swept for superseded pins on the meter surface,
   sweep recorded
5. verdicts land in `state/evidence/REVIEW-UX-MYWORDS-METER-DAY0-001/` as
   verdicts.md + review-record.jsonl + raw logs; outcome APPROVED /
   APPROVED-WITH-NOTES / CHANGES-REQUESTED; defects spawn FIX cards, never fixes here
