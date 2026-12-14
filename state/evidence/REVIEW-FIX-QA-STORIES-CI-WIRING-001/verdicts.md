# REVIEW-FIX-QA-STORIES-CI-WIRING-001 — two-axis verdicts (Pocock pairing, planner 4b)

Subject lane: FIX-QA-STORIES-CI-WIRING-001 — code `f419bc7a`, evidence `53dfacd5`,
block ledger `cbcecda0`, run-3 evidence `cc593345`, close ledger `d1148f35`,
post-close confirmation `ce69e21a`. Review contract:
`state/notes/REVIEW-FIX-QA-STORIES-CI-WIRING-001.md`. Reviewer: hermes-default
(ai-assisted). All CI numbers below were fetched by this review (gh api /
gh run view --job --log), never recalled. Companion machine-readable artifacts:
`verify.log` (every command result) and `review-record.jsonl` in this dir.

## VERDICT: approved — AXIS A PASS, AXIS B PASS, zero defects

No follow-up FIX card is required. Two non-blocking observations (OBS-1, OBS-2)
are recorded in the review record; neither invalidates the lane's acceptance.

---

## Axis A — SPEC: PASS

### A1. The diff is exactly the two discover lines, nothing else
- `git show --stat f419bc7a`: 2 files, 6 insertions, 0 deletions —
  `.github/workflows/ci.yml` +4 (comment `.github/workflows/ci.yml:402-404` +
  discover line `ci.yml:405`), `scripts/ci.sh` +2 (comment
  `scripts/ci.sh:131` + discover line `scripts/ci.sh:132`). The comments match
  the sibling style (every neighboring step in both files is comment-annotated).
- Prohibited paths zero-touch across the WHOLE lane range:
  `git log --stat f419bc7a~1..ce69e21a -- tools/qa_stories.py
  scripts/test_qa_stories.py schemas/ languages/` → empty (verified incl. the
  interleaved sibling FIX-JA-LEXICON-V1-CI-RED-001 commits).

### A2. Position mirrors the sibling test_*.py invocations
- ci.yml: new step 405 sits between `test_ja_lexicon_check.py` (ci.yml:401)
  and `audit_content_templates.py` (ci.yml:409) — matches the fetched CI step
  tables everywhere (15 → 16 → 17 adjacency in runs 49307758291, 49311460517,
  49316082328).
- ci.sh: line 132 sits after the ja-lexicon pair (scripts/ci.sh:129-130) and
  before `test_build_aux_lexicon.py` (scripts/ci.sh:135) — same relative order
  as ci.yml at HEAD. At commit time the insertion landed after
  `test_voice_guard.py` (ci.sh:125); the FIX-CI-SH-JA-LEXICON-MIRROR-001 pair
  later merged between them — HEAD's merged position is the mirror-correct one.

### A3. "The step executes in CI" — independently re-derived from step tables
(never from job conclusions; step fields below are GitHub's own `status`/
`conclusion`):
- run `49307758291` (head `8d01295a` ✓): schemas job 151716725032 — step 16
  `completed/success :: Run python -m unittest discover -s scripts -p
  'test_qa_stories.py'`; job-log step output `Ran 5 tests in 0.830s` / OK.
- run `49311460517` (head `482e78b7` ✓): schemas 151729844185 — step 16
  completed/success; log `Ran 5 tests in 0.912s` / OK.
- run `49316082328` (head `d1148f35`, the close commit ✓): schemas 151746356736
  — step 16 completed/success; log `Ran 5 tests in 0.819s` / OK.
- Runner interpreter in all three: `Successfully set up CPython (3.12.16)`.
- Pre-lane control: run `49293928506` (head `2c56e3cb`) schemas job
  151668423808 has NO step matching `qa_stories` — the lane's premise that the
  pins "ran in neither CI enumeration" before f419bc7a is confirmed.
- First-run honesty re-derived: run `49298169193` (head `f419bc7a`) step 14
  completed/failure (`check_ja_lexicon.py`) and step 16 completed/SKIPPED —
  exactly what gates.log:49-63 claims (enumerated but never executed behind the
  pre-existing red; the lane blocked instead of reordering — see B5).

### A4. Whole-run job tables re-read — no job-scoped green claim repeated
All three cited runs conclude **failure at the run level**. In every one:
desktop-smoke FAIL, rust-conformance FAIL, security FAIL, rust-test (1..4)
FAIL; only web, rust-static, platform-compile (macos/windows) and schemas are
green; platform-bundles skipped. The lane's wording is consistently
job-scoped ("schemas job ... conclusion success", gates.log:47,116,119,177)
and nowhere claims CI green at run level. The review record repeats this
restriction explicitly. The run-level reds are pre-existing harness conditions
(audio-archive restore / serde advisories since fixed at `d6d6a291`) — outside
this lane, correctly never attributed to it.

## Axis B — STANDARDS: PASS

### B1. ci.sh venv + exit-code propagation
- ci.sh:132 uses the identical `.venv/bin/python -m unittest discover -s
  scripts -p '<pattern>'` form as siblings ci.sh:123, 124, 125, 130, 135, all
  inside the `== schemas/handoff ==` block that creates the venv and installs
  `tools/requirements.txt` (scripts/ci.sh:114-119).
- `scripts/ci.sh:3` is `set -euo pipefail`; the new line carries no pipes and
  no `||` masking; `grep -n '|| true' scripts/ci.sh` → none.
- ci.yml side: the step ran under `shell: /usr/bin/bash -e {0}` (job logs,
  verify.log §1); `grep -n 'continue-on-error' .github/workflows/ci.yml` →
  none anywhere in the workflow.

### B2. Commit split code / evidence / ledger
`f419bc7a` code → `53dfacd5` evidence → `cbcecda0` ledger (block + the
red-gate FIX card it discovered) → `cc593345` evidence → `d1148f35` ledger
close → `ce69e21a` post-close evidence. Card-first respected (the card and its
notes contract predate the code); each commit stages only its own kind.

### B3. gates.log numbers vs fetched job logs
All three CI timings in gates.log match the job logs verbatim: 0.830s
(gates.log:144), **0.912s (gates.log:149 — the drift the lane caught: no
0.963s exists in ANY committed revision of gates.log, `git log -p | grep -c
0.963` = 0, so the correction happened pre-commit and the final text carries
the measured value)**, 0.819s (gates.log:183). Step numbers, job ids, run ids
and head shas all match GitHub.

### B4. No gate reordered, relaxed, or ALLOWed
0 deletions in the lane diff; steps 13-20 contiguous and in unchanged order in
all four fetched step tables; no allow-list / continue-on-error / exit-code
masking anywhere touched; when its own step was skipped behind the red gate,
the lane blocked the card on the dependency (`cbcecda0` + FIX card
FIX-JA-LEXICON-V1-CI-RED-001) instead of reordering past it or relaxing the
red gate — gate-integrity doctrine honored exactly.

## Acceptance item 2 — the lines cannot silently no-op (reviewer probes)

Probe mechanics in `verify.log` §1-3 (scratch `git worktree` at HEAD, removed
after; the live tree never touched):
- **PROBE A (pin file renamed away, pattern matches zero files):** discover
  prints `NO TESTS RAN` and exits **5** — on repo venv 3.14.10, system 3.14.9,
  AND on a uv-fetched **3.12.13** (the CI runner is 3.12.16, same minor), so
  the guard covers the CI interpreter line too. A future lane deleting or
  renaming the pin file fails both legs loudly.
- **PROBE B (pin file present but import-time broken):** `FAILED (errors=1)`
  exit **1** — content regressions gate.
- `bash -n scripts/ci.sh` exit 0; venv leg green `Ran 5 tests ... OK` exit 0
  (reviewer's own run, 0.668s — fourth independent local confirmation).

## Observations (non-blocking, no FIX card warranted)

- **OBS-1 (wording):** gates.log:148 calls the schemas job a "pull/merge-gating
  job". `ci.yml:6` does declare a `pull_request` trigger, but the workflow has
  **zero pull_request-event runs** (`gh run list --workflow ci.yml --event
  pull_request --limit 1` → empty); enforcement is real via `push: branches:
  [main]` (ci.yml:4-5) and the operational claim "a future lane that breaks the
  pins fails CI" is true and probe-proven. Nuance only.
- **OBS-2 (repro trap):** running the ci.yml leg string verbatim on this box's
  system python 3.14.9 gives `FAILED (failures=5)` exit 1 — pymorphy3 lives in
  `tools/requirements.txt`/venv only (CI installs it in step 4, success in all
  fetched job logs; the pin docstring scripts/test_qa_stories.py:16-18 names
  this). Reproducing the ci.yml leg locally requires the venv python; bare
  system python fails by design, not as a gate defect.
