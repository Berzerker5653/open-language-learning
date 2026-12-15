# REVIEW-FIX-SEC-AUDIT-SERDE-001 — two-axis review contract (Pocock pairing)

Reviewer lane. Read the diff, judge it, record verdicts. **The reviewer fixes no code** —
defects get enumerated in the review record and filed as follow-up FIX cards by the
planner/owner.

Target lane: `FIX-SEC-AUDIT-SERDE-001` (board `t_32232701`, closed 2026-12-14).
Commits to review: code `d6d6a291` (crate re-pin) + `e2ecb78f` (allow-list prune),
evidence `f139ccab`, ledger close `1f7a9db2`. Contract it worked to:
`state/notes/FIX-SEC-AUDIT-SERDE-001.md`; its gate log:
`state/evidence/FIX-SEC-AUDIT-SERDE-001/gates.log`.

This is a **security-gate** lane, so the bar is gate integrity, not prose. The lane's own
ledger admits the card's premise was false mid-flight (the six October allow-list ids do
NOT "no longer resolve" — they are load-bearing, and pruning them would have disarmed the
security gate while it still looked green). Verify that correction rather than trusting it.

## Axis A — SPEC (does the diff do exactly what the card asked?)

- Does the re-pin touch **only** `Cargo.lock` (the lane claims five crate entries and zero
  source files)? Verify with the commit stat, not the commit message:
  `git show --stat d6d6a291` and `git show d6d6a291 -- Cargo.toml`.
- Does `e2ecb78f` prune exactly one allow-list id, with the reasoning preserved as a dated
  comment, and change nothing else in `.cargo/audit.toml` (no reorder, no relaxation, no
  id added)?
- Any out-of-scope addition or omission vs the card's acceptance bullets — flag it.

## Axis B — STANDARDS (repo conventions + ledger hygiene)

- Evidence honesty: every timing/count/exit code quoted in `gates.log` and the task-state
  note must be traceable to a banked log in the evidence dir. Spot-check at least three
  numbers against the files (this repo has caught a guessed timing before).
- Ledger hygiene: task-state note vs the actual diff; the "push provenance, corrected at
  close" block — re-derive it yourself with `git merge-base --is-ancestor` per cited sha
  and say whether the correction is accurate.

## Required independent probes (the reviewer runs these; record in verify.log)

1. **Allow-list arming probe (the lane's central safety claim).** In a scratch worktree
   (`git worktree add <scratch> --detach HEAD` — never mutate the live `.cargo/audit.toml`
   in the shared tree), drop each remaining allow-list id one at a time and run
   `cargo audit --no-fetch --deny warnings`; record exit code + firing ids per drop.
   Independent re-run, do not read the lane's `audit-drop-*.log` before forming your own.
   The claim to confirm is that **every remaining id is load-bearing**.
2. **Scan green at HEAD:** `cargo audit --deny warnings` exit 0, and `cargo tree --workspace
   -i serde_json` shows the pinned version (no stale lock claim).
3. **Zero-behavior-delta probe:** confirm the lane's "zero API drift, zero source files
   touched" claim by diffing the touched path set, and that the full-suite claim is at least
   consistent with a scoped re-run (`cargo test -p lts-langpack`) — the reviewer is NOT
   required to re-run the whole workspace; state plainly what you did run.

## Output

- `state/evidence/REVIEW-FIX-SEC-AUDIT-SERDE-001/verdicts.md` — AXIS A and AXIS B verdicts
  with file:line / commit evidence per finding, plus an explicit outcome line
  (`approved` / `approved-with-notes` / `changes-requested`) and any OBS-n observations that
  are not defects.
- `state/evidence/REVIEW-FIX-SEC-AUDIT-SERDE-001/verify.log` — the reviewer's own command
  transcripts (probe 1-3, unfiltered exit codes; never `cmd | tail` then quote `$?`).
- `state/evidence/REVIEW-FIX-SEC-AUDIT-SERDE-001/review-record.jsonl` — one schema-valid
  record per `schemas/v0.2/review-record.schema.json` (mirror an existing
  `state/evidence/REVIEW-*/review-record.jsonl`).
- Defects, if any, enumerated in the record and left for follow-up FIX cards. Do not
  weaken, reorder or relax any gate to manufacture a green probe. No publish, no tag,
  no version bump, no push.
