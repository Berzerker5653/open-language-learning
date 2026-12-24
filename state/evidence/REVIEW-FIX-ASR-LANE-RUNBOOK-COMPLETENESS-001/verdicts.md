# REVIEW-FIX-ASR-LANE-RUNBOOK-COMPLETENESS-001 — two-axis verdicts

Reviewer run 2026-12-24 (board `t_3cb2d967`).
Reviewed lane: FIX-ASR-LANE-RUNBOOK-COMPLETENESS-001 (board `t_7b4dfc42`;
ceremony `9f013ce8`, code `9415ee24`, evidence `5e5c1220`, ledger close
`712e9553`; base `03133af5` post-sibling-MCGATE `25580269`).

Verdict: **AXIS A PASS (SPEC) / AXIS B PASS (STANDARDS)** — 0 defects,
0 FIX cards, 4 OBS. The review pairing for FIX-ASR-LANE-RUNBOOK-COMPLETENESS-001
is DISCHARGED. Reviewer fixed nothing; the live tree was not mutated outside
this review's own files; zero worker compute; the reviewer never touched the
live box (every executed runbook arm went to harness stub-bin only).

## AXIS A — SPEC: PASS

The code diff at `9415ee24` is exactly the card contract, nothing more
(recorded probe-by-probe in `review-record.jsonl` P01-P06; console evidence in
`verify.log` V3-V6):

- **DEFECT-3 closed as ordered.** `remote_check` computes the expected md5 of
  `scripts/qa-asr.py` from the *calling checkout*, fails closed locally when
  the file is missing or the md5 cannot be computed, passes the value as a
  positional into the single read-only `ssh` (the heredoc stays quoted), and
  the remote body fails closed on empty-expected, on a missing lane copy, and
  on mismatch **naming both hashes** (`box <md5> != repo <md5> (fail closed -
  run --provision)`). The presence-only line the review flagged is gone.
- **DEFECT-4 closed as ordered.** `provision()` gained the idempotent venv
  bootstrap behind a `test -x ~/lts-qa/.venv/bin/python` guard:
  `python3 -m venv ~/lts-qa/.venv` + `pip install pykakasi==2.3.0
  Deprecated==3.0.1 jaconv==0.5.0 wrapt==2.5.2` — the exact four pins the card
  names — under `set -eu`; a bootstrap failure aborts the arm (`return 1`), a
  present venv prints an explicit skip line. The notes/SIM claim is now true
  in code, and the header/SIM/notes prose was converged (with the false-as-
  shipped state disclosed, not erased).
- **MEASUREMENT RECIPE block** present in the header with the four read-only
  commands plus the stdin-pgrep-probe shape and the argv self-match lesson.
- **The four ordered ledger corrections** landed as dated, append-only
  addenda: the `REPROV` gates.log 12-PASS→11+1 CORRECTION (with the full
  provenance chain), the measure-file `CORRECTION_RECIPE` addendum, two dated
  annotations in the REPROV notes, and the SIM addendum + new entry.
- **Sibling domain untouched.** `mc_gate()` body byte-identical (32 lines) and
  every `mc_gate` reference line identical between `03133af5` and `9415ee24`;
  the `--smoke` body and the dispatch gate lines unchanged.
- **No out-of-scope additions** (evidence commit touches 0 files outside the
  card's evidence dir; the two deleted task-state lines are the card's own
  fields), **no omissions** against the six acceptance bullets.

## AXIS B — STANDARDS: PASS

Recorded in `verify.log` V1-V12 / `review-record.jsonl` P07-P18:

- **Card-first ordering** by timestamps: board card 21:55 → ceremony 23:44 →
  code 23:51 → evidence 23:59 → ledger 00:09. Code-vs-ledger separation clean
  at every commit.
- **Append-only immutability proven by byte-prefix**: REPROV gates.log 2502 B
  prefix preserved (+750 B), bosgame-measure 2863 B preserved (+1285 B), REPROV
  notes zero deletions.
- **Zero foreign lines** in shared-ledger diffs (deleted-line census: 2 lines,
  both the card's own task-state fields).
- **`validate_handoff --require-explicit-ledger-records` exit 0** at live HEAD
  before this review's commits (0 FAIL, 7 pre-existing WARN, none naming the
  card) and re-run green at the review lane's tree (FAIL before/after 0/0).
- **Evidence conformance**: task-state done, 5/5 evidence paths exist, ROADMAP
  acceptance mirrors the board contract, `optional_tasks` paired.
- **The harness proof holds under reviewer re-run** (the AXIS B load-bearing
  item): in a detached scratch worktree at `712e9553`,
  `harness/run-completeness-harness.sh` re-ran **RC=0, 14/14 CLAIM OK**, every
  claim line and run rc identical to the banked run (path strings only),
  against the artifact sha `a15d4cb7…` and the pinned control blob
  `32fc0605…` (byte-verified equal to `git show 03133af5:<script>`). The stub
  pair was read in full: never-networked by construction (stub-bin PATH
  identity guard enforced by the runner, non-stub target refused rc=8, pip
  heredocs logged-never-executed, jmdict curl refused rc=9) and genuinely
  non-vacuous — the pre-fix legs reproduced **in the reviewer's own run** the
  two shipped defects (stale copy held green; zero venv commands). The stub
  EXECUTES the real `remote_check` body in a seeded fake HOME (dynamic hashes
  appear in the FAIL/PASS lines — a canned stub could not produce them).
- **Sibling MCGATE harness regression re-run at the shipped artifact: RC=0 ALL
  CLAIMS HOLD** — claim lines byte-identical to the lane's banked regression
  log once the gitignored ru-RU media wavs are hardlinked in (`cp -al`, 6088
  files); without them the free-smoke leg self-SKIPs (environment, not
  artifact — see OBS-2).
- **Reviewer-authored probes beyond the lane harness**: the local-file-missing
  fail-closed branch (non-repo-root `--check` → rc=1 with **zero** ssh
  attempts, stub log never created) — a spec'd branch the lane harness never
  exercises; and the `mc_gate` byte-identity diff above.
- `bash -n` OK at the artifact; `shellcheck` absent on the review box
  (standing).

## OBS (non-blocking)

- **OBS-1** (inherited, lane-disclosed OBS-A): `--smoke` still runs whatever
  lane copy exists with **no md5 preflight** — the reviewed card's contract
  was `--check`-only, so this is a gap, not a regression. The failure mode it
  leaves open (stale gate silently runs during smoke) is exactly what DEFECT-3
  closed for `--check`. **Recommendation:** planner stocks a small FIX card
  giving `smoke()` the same one-line md5 preflight (or calling the gate first).
- **OBS-2** (reproducibility note for future reviewers of this file pair): the
  MCGATE harness free-smoke leg depends on gitignored `languages/ru-RU/media`
  wavs present in the run tree — in a fresh worktree it self-SKIPs and the
  leg's two claims don't execute; `cp -al` the media in to reproduce the
  lane's live-tree run byte-for-claim.
- **OBS-3** (environment, not artifact): the validator's data-file counter
  drifts with tree state (14758 at the lane's close vs 14759 at live HEAD);
  audit exit code + FAIL/WARN SET, never the count (standing skill note).
- **OBS-4** (standing): `shellcheck` absent on the review box — `bash -n` only.

## Statement of reviewer posture

Reviewer fixed nothing and filed no FIX cards (none warranted). All reviewer
execution was read-only against the repo plus stub-hosted runs in scratch
worktrees; the live BOSGAME box received zero reviewer traffic; `mc_gate`
safety semantics were verified but not modified.
