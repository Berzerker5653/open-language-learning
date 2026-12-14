# REVIEW-FIX-QA-STORIES-CI-WIRING-001 — two-axis Pocock review (planner 4b pairing)

Subject lane: FIX-QA-STORIES-CI-WIRING-001 (board `t_2131a3e9`; code `f419bc7a`,
evidence `53dfacd5`). It added one discover line each to `scripts/ci.sh` and the
`.github/workflows/ci.yml` schemas job so `scripts/test_qa_stories.py` runs in CI.

## Axis A — SPEC (exactly the card asked, nothing more, nothing less)

- The diff is the two discover lines and nothing else: `tools/qa_stories.py`, the pin
  file, schemas and pack data byte-identical. Flag any out-of-scope addition.
- The step position mirrors the sibling `test_*.py` invocations in both files (ci.sh in
  the repo venv, ci.yml in the schemas job — same order semantics).
- Acceptance leg "the step executes in CI" is independently re-derived from the run
  STEP TABLE (`gh api repos/<owner>/<repo>/actions/runs/<id>/jobs --jq ...steps`), never
  from the job conclusion; and the WHOLE run job table is re-read — schemas-green run
  `49311460517` had rust-test x4 + rust-conformance + desktop-smoke + security red in
  the same run. The review record must not repeat a job-scoped "CI green" claim.

## Axis B — STANDARDS (repo conventions + ledger hygiene)

- ci.sh: venv usage matches sibling discover lines; exit codes propagate (no `| tail`
  masking — the PIPESTATUS pitfall is named in lts-concurrent-lane-commits).
- Commit split code / evidence / ledger per the card-first rule; gates.log numbers match
  the fetched job-log lines (the lane itself caught and corrected one timing drift —
  confirm the final text carries the measured value).
- Gates untouched: no step reordered past the red gate, no ALLOW entry, no relaxation.

## Acceptance

1. `verdicts.md` with axis A/B verdicts and file:line evidence per finding in
   `state/evidence/REVIEW-FIX-QA-STORIES-CI-WIRING-001/`, plus a reviewer-run
   `verify.log` and a schema-valid `review-record.jsonl`.
2. The reviewer re-runs `bash -n scripts/ci.sh` and both discover legs locally, and
   proves the added lines cannot silently no-op (a renamed/missing test module makes the
   leg exit nonzero — show the probe).
3. Defects, if any, enumerated in the review record and filed as follow-up FIX cards
   with their own notes contract. The reviewer fixes no code. No pack/cargo gates —
   harness-only lane; SIM entry applies.
