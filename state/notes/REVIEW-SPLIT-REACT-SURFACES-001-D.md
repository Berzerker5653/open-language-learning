# REVIEW-SPLIT-REACT-SURFACES-001-D — two-axis (Pocock) review contract

Review pairing of **SPLIT-REACT-SURFACES-001-D** (lane board `t_43be8b79`;
ledger-open `1a2f6c03`, code `c22487a2`, ledger close `fcd670a7`, base
`36b1cabe`) — the profile-restore slice extraction. Board card `t_d2348f32`,
P1. Oldest item on the recorded review-debt queue (carried by the
REVIEW-UX-WIREID-PACK-BANNERS-001, REVIEW-UX-RUNON-NEXTGOAL-001,
REVIEW-UX-MYWORDS-METER-DAY0-001 and REVIEW-SPLIT-REACT-SURFACES-001-C
close rows).

Review cards are non-product: the evidence commit is the record. Reviewer
fixes zero product code and zero reviewed-lane ledger lines; found defects
spawn FIX cards (A2-lane pattern).

## Axis A (SPEC) — do the two shipped halves say what they claim?

1. Ownership re-derived by measurement with a DIFFERENT method than the lane
   proof runner: own grep/brace-scan probe over `git show` blobs at the card
   base and the code commit — the trio's useState must be ZERO in App.tsx and
   exactly 1 each in the slice; App.tsx useState 138→135; settingsWiringDeps
   bundle 36→32; SettingsWiringDeps 22 own/36 total → 18 own/32 total;
   settings-wiring.tsx and App.tsx line totals re-wc'd raw.
2. The exhaustion half is SPEC, not a footnote: gates.log Section 2 must name
   the declined surface and its census must reproduce (read-sets 4/20/23 by
   own destructure+deps.X parse; every runProfileDelete dep owned by App
   state or settings-slice; settingsSwitchArmed App-owned; export/delete/
   switch still exported at tip; zero restore code left in settings-wiring;
   zero refs to the removed runner names in the code tree).
3. The lane proof runner re-run by the reviewer at the close-commit tree
   (apps tree proven byte-identical c22487a2→fcd670a7) at BOTH bases, exit 0
   with 22/22 matching the banked count; BOTH negative controls (body
   mutation, owned-state mutation) re-run and must exit 1 on the right check.
4. The reviewer's own byte-identity probe (line-multiset + behaviour-token
   census family — order-free, unlike the lane's transform+containment) plus
   its own non-vacuity control (tip=base ⇒ 4 FAILED).
5. The journey live-coverage claim checked by READING
   journeys/export-restore.journey.tsx at the code commit.
6. Out-of-scope sweep: git show --stat (exactly 3 code files), lane-range
   file set, zero test/journey/fixture/pack/engine touches, oracle set
   (journey/settings.tsx/settings.test.tsx/fixture) zero diff.

## Axis B (STANDARDS) — conventions + ledger hygiene

- AGENTS.md / CODING_STANDARDS.md checklist pass; card-first ordering from
  git author dates; code vs ledger commit separation.
- Foreign-line adjudication on both lane ledger diffs.
- optional_tasks pairing by yaml.safe_load; task-state evidence paths and
  ROADMAP read_first entries exist as files; validate_handoff
  --require-explicit-ledger-records at the close commit AND at HEAD.
- Gate integrity: no test weakened (zero test files in range; oracle set zero
  diff); reviewer re-runs the full FE battery at the code commit in a scratch
  worktree with a faithful pnpm install at the code commit's lockfile:
  tsc --noEmit, full vitest, eslint --max-warnings 0, prettier --check on the
  touched files, audit_learner_copy.

## Evidence set (this directory)

verdicts.md (AXIS A + AXIS B verdicts), verify.log (reviewer battery +
runner re-runs + negative controls, full output), the reviewer probes
(reviewer_r1_counts.py, reviewer_r2_identity.py), the probe logs, and
review-record.jsonl.

## Close record (2026-12-23, board t_d2348f32)

APPROVED both axes — SPEC PASS + STANDARDS PASS, 0 blocking defects, 0 FIX
cards, 4 OBS. Oldest carried review-debt item DISCHARGED. Verdict + full
proof in `state/evidence/REVIEW-SPLIT-REACT-SURFACES-001-D/` (verdicts.md,
verify.log, review-record.jsonl, reviewer probes + banked logs). Key
re-measurements: ownership 27/27 (own grep/brace-scan), byte-identity 8/8
(own line-multiset + behaviour-token-census family) with the reviewer probe's
non-vacuity control (tip=base ⇒ 4 FAILED exit 1), lane runner ALL CHECKS PASS
(22) exit 0 at both bases plus both banked negative controls failing
name-for-name on the right check, FE battery at c22487a2 under a faithful
pnpm install of the code commit's own lockfile (tsc 0, vitest 88 files/785
tests exact-match to the lane's totals, eslint --max-warnings 0 0, prettier 0,
audit_learner_copy 0), validate_handoff exit 0 at the lane close commit
fcd670a7 and at HEAD. The 4 OBS are prose-figure corrections recommended to
the planner (gates.log SS6 App.tsx line total 3071→3071 vs measured
3071→3068; task-state "239→200" vs measured 199; preview-side direct
invoke-args assertion seat; lane card's missing KANBAN row — window-consistent
with 001-C). Reviewer fixed nothing; live tree never mutated; all mutation
probes ran in --detach scratch worktrees.

Remaining review debt for future planner slots: REPROV-BOSGAME-ASR-LANE-001
(tooling, `e55b92ab`), ARCH-HOTSPOT-2026-12-23 (test code `41fe1970`),
FIX-WIREID-ENGINE-ERROR-PROSE-001 (`6f546de6`),
UX-WIREID-SPEECH-MODEL-PROSE-001 (`b66ccac6`), plus the 2026-12-23 closures
FIX-CI-LEG-RED-A35A50A1-001 (`64890502` + `6abac4f6` + `633a57b5`),
FIX-UX-KANJI-PHANTOM-READY-001 (`6d952535`),
FIX-UX-INSTALL-SELECT-DEADEND-001 (`c7387f18`).
