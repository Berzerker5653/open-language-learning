# REVIEW-FIX-CI-LEG-RED-A35A50A1-001 — review contract (reviewer ledger-open)

Two-axis (Pocock) review pairing of **FIX-CI-LEG-RED-A35A50A1-001** — the red-CI-legs-at-a35a50a1
lane (lane board `t_12928386`, base `04884ffe`, closed 2026-12-23). Board card `t_cab5555a`.
This is the OLDEST standing review-debt item per the newest closed review rows in tasks/KANBAN.md.

## Reviewed artifact set (derived from git, not prose)

Lane commits in order (epochs 17:07:23 < 17:10:51 =17:10:51 =17:10:51 < 17:11:14 < 17:12:27 < 17:30:42):

| sha | epoch | role |
| --- | --- | --- |
| `1af2cfe5` | 2026-12-23 17:07:23 | ceremony (card-first: ROADMAP + optional_tasks + task-state + notes + KANBAN, also opened REPUBLISH-RU-058-001) |
| `64890502` | 17:10:51 | code 1 — ci.yml cache scope + key fix |
| `6abac4f6` | 17:10:51 | code 2 — packageManager pnpm 12.8.1 -> 12.30.1 + lock resync |
| `633a57b5` | 17:10:51 | code 3 — walkthrough Kanji re-pin (apps/desktop/src/app/walkthrough.tsx) |
| `27d5c4a9` | 17:11:14 | evidence — gates.log (82 lines at land) |
| `d04dcadd` | 17:12:27 | close ledger — task-state done + KANBAN row (arbiter run 51470771990 headSha here) |
| `3b0e01a9` | 17:30:42 | code 4 (post-close, in-card) — Cargo.lock-only `cargo update -p tao` 0.37.1 -> 0.37.3 (RUSTSEC-2026-0717), exposed by the arbiter's previously-SKIPPED Rust advisory audit step |

Lane evidence: `state/evidence/FIX-CI-LEG-RED-A35A50A1-001/gates.log` (later amended in place —
file is 111 lines now, 27d5c4a9 landed 82; the arbiter APPENDED section was committed by a later
lane pass; reviewer note: the section promises local `cargo audit` / `cargo check` output
"see below" and the file ENDS before them — dangling "see below", see verdicts OBS census).

## Reviewer decision on the card body's "NO ROADMAP entry" clause

The card body says the ceremony is "task-state record + notes + KANBAN row; NO ROADMAP entry".
This is **unsatisfiable together with the same card's STANDARDS requirement**
`validate_handoff.py --require-explicit-ledger-records` green at close: the validator fails any
task-state id absent from ROADMAP (`unknown task`), and an `in_progress` task-state entry must
equal `active_task`, which must identify "an in_progress ROADMAP task". Every precedent review
lane (REVIEW-FIX-SMOKE-KANJI-WALKTHROUGH-001 `45ed8546`, REVIEW-FIX-UX-KANJI-PHANTOM-READY-001
`3da6ebd1`) opened WITH a ROADMAP entry + optional_tasks pairing, and the card body itself says
"follow the precedent review lanes". Decision: include the ROADMAP entry + optional_tasks
pairing; deviation disclosed here and in the KANBAN row.

## AXIS A (SPEC) method — DIFFERENT from the lane's

The lane falsified by LOCAL reproduction (cargo test filtered run + local validate + byte-diff
against a35a50a1). Reviewer arms:

- **A1 CI step-tables (gh api, machine-fetched):** per-step conclusions + step-log extracts for
  the red run 51464440802 (headSha a35a50a1): phantom `media_asset_missing` inside the VALIDATE
  step while the RESTORE step PASSED (the cache lie — restore green yet validator blind), vs
  run 51470771990 @ d04dcadd: the same legs now die IN the restore step with the honest
  `the archive carries no <clip>.wav matching the manifest row` and no media_asset_missing
  anywhere. Cache-poison signature = restore green + validate red on the same tracked bytes.
- **A2 key-collision proof by pure git computation:** the old cache key hashes ONLY
  `catalog/packs.json`; prove `catalog/packs.json` byte-identical between the pre-batch era and
  a35a50a1 while `languages/ru-RU/media/manifest.jsonl` changed in 23020cef/f53a0903 — identical
  key, changed payload the cache overwrites => stale service is structurally forced, no cache
  event even needed. Then show the NEW path set contains only gitignored wav globs
  (`git check-ignore` per glob) and the NEW key hashes both tracked manifests.
- **A3 restore-gate honesty:** the restore step/`scripts/fetch-pack-audio.sh` must still verify
  every wav against the manifest (mismatch = refusal). Live witness: the arbiter's own honest
  176-row restore failure at d04dcadd + REPUBLISH-RU-058-001 closing GREEN with the same script
  after 0.5.8 (restore rows checked=6087 valid=6087 failing=0, run 51734416058) — the gate
  refused the stale archive and accepted the corrected one; posture unchanged.
- **A4 smoke re-pin both arms:** diff 633a57b5 — assert BOTH arms of the abstain-first contract
  (offered iff pack-yes; absent-with-throw otherwise) + hub-absent:Kanji marker; deleted-line set
  assertion-token census (re-pin must delete zero assertion coverage).
- **A5 pnpm advisory:** fetch GHSA-jg5c-8mvg-5wph fixed range from the GitHub advisory API
  (different source from the lane's local pnpm-audit reproduction); confirm 12.30.1 is inside
  the patched range and the pin moved to `packageManager` (the packageManagerDependencies path
  the advisory names), not an audit ignore.
- **A6 tao:** `git show --stat 3b0e01a9` = Cargo.lock only, zero source lines.

## AXIS B (STANDARDS) method

- Commit separation: 4 code commits + ceremony + evidence + close; each `git show --name-only`
  classified; foreign-ledger-line census per commit touching tasks/ or state/ ledger files.
- Evidence-path existence: every path in the lane's task-state `evidence` list exists by exact
  name (the last four entries are repo files, not evidence files — classified).
- Battery re-run claim-for-claim at the shipped tree `3b0e01a9` (FE bytes byte-identical to
  `633a57b5` — drift proven empty) in a detached worktree, full un-piped logs to
  `state/evidence/REVIEW-FIX-CI-LEG-RED-A35A50A1-001/battery-after.log`: pnpm install
  --frozen-lockfile, tsc, full vitest (lane claim 91 files/795 tests), eslint --max-warnings 0,
  prettier (lane's two-path claim + repo-wide superset), audit_learner_copy, pnpm audit
  --audit-level=high + bare, cargo audit. Base vitest re-run at `04884ffe`
  (battery-base-vitest.log) to independently verify the base->after identical-795 claim.
- validate_handoff --require-explicit-ledger-records green at close (repo venv).
- Limitation disclosed: reviewer does NOT re-run `cargo check -p lts-desktop --all-targets`
  (full tauri compile, outside lane-tier value); the tao claim reviewer verifies is lock-only +
  `cargo audit` exit 0 at the shipped tree + CI security step green at a descendant run.

## Resume recipe (if this run dies)

1. Battery: `bash ~/.hermes/cache/scratch/rev-cileg/battery.sh` (re-runnable; logs land in the
   evidence dir; worktrees under ~/.hermes/cache/scratch/rev-cileg/ — `worktree remove --force`
   before re-add).
2. gh arms: `gh api repos/Berzerker5653/open-language-learning/actions/runs/<id>/jobs` step
   tables (runs 51464440802, 51470771990, plus the run whose head_sha is 3b0e01a9 for security
   green, plus 51734416058 for the REPUBLISH live witness).
3. Verdicts -> state/evidence/REVIEW-FIX-CI-LEG-RED-A35A50A1-001/verdicts.md +
   review-record.jsonl; ledger close (task-state done w/ evidence paths, KANBAN row), validate,
   board complete.

## Rules

Reviewer fixes NOTHING in the lane; found defects spawn FIX cards. Verdicts: APPROVED /
CHANGES-REQUESTED per axis, each claim with the fetched artifact path that proves it.
