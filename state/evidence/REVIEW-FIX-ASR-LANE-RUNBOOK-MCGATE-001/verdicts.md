# REVIEW-FIX-ASR-LANE-RUNBOOK-MCGATE-001 — two-axis verdicts

REVIEWED LANE: FIX-ASR-LANE-RUNBOOK-MCGATE-001 (board `t_5baf14d6`, base
`c3c05d52`, ceremony `03433fe5`, code `25580269`, evidence `8d8da13b`, ledger
close `85c0f69a`, validator append `03133af5`). Parent review that filed the
defects: `t_46ad2506` (REVIEW-REPROV-BOSGAME-ASR-LANE-001, AXIS A REJECT).
REVIEWER: fresh-context two-axis review run (this card), 2026-12-24.
Artifact under review: `scripts/provision-asr-lane-bosgame.sh` sha256
`32fc0605607a4b6c419073c0ce88d3913cb385b43cca99ba09018d6285b87882` as shipped
at `25580269` (verified = committed blob at `25580269` = the blob the sibling
card pinned as its own pre-fix control = the sha the harness recorded in
`negative-control.log:3`). The current tip is NOT the reviewed artifact (the
file moved at `9415ee24` under the sibling COMPLETENESS card); the MCGATE delta
was reviewed as `03133af5`-vs-`c3c05d52` and the shipped blob specifically.

## VERDICT

- **AXIS A (SPEC): PASS**
- **AXIS B (STANDARDS): PASS**
- **Blocking defects: 0. FIX cards spawned: 0. OBS: 6.**
- **Review pairing for `t_5baf14d6` is DISCHARGED.**

The card's load-bearing claim — that the runbook's MC safety gate now short-
circuits the whole worker arm before the first write/compute step, fail closed —
is proven by a different proof family than the lane's own: reviewer re-run of
the committed harness, plus three reviewer-authored probes the lane harness
never covers (transport-failure arm, `--check` A/B non-target control, probe
failure-mode probe). The reviewer fixed nothing and touched zero worker compute.

## AXIS A — SPEC

A1 **Exact diff scope = card contract.** `git show 25580269`: one file
`scripts/provision-asr-lane-bosgame.sh`, +45/-2, in exactly three regions: the
header ENFORCEMENT paragraph (requirement 1), `mc_gate()` (new function), the
dispatch rewrite (`--provision) mc_gate && provision && remote_check`,
`--smoke) mc_gate && smoke`) plus two keep-in-sync comment lines inside
`remote_check`'s heredoc. Nothing outside the contract; `provision()`/`smoke()`
bodies and `--check`'s remote body are byte-untouched.

A2 **One gate function, run FIRST in every worker-touching arm.** Static
structure proof (`reviewer-probes.sh` P4/P4b): function line-ranges
`{mc_gate: 70-101, remote_check: 103-126, provision: 128-176, smoke: 178-205}`;
ZERO top-level `ssh`/`rsync` statements before the dispatch (the whole script
only executes worker commands from inside function bodies); both dispatch arms
begin with `mc_gate` at body offset 0 and only then reach the work token;
`mc_gate()` issues exactly ONE box command, and it is the stdin-heredoc probe.
No pre-dispatch path can reach the box before the gate.

A3 **Fail closed, including an unreachable box.** `ssh` transport failure exits
non-zero → the `if`'s else branch → `return 1`. Reviewer probe P1 extends the
lane's harness (which never simulates this): a reviewer stub variant that makes
the gate probe return 255 with empty stdout, exactly an unreachable/down box.
`--smoke` and `--provision` both rc=1, gate=1, **ZERO work attempts**, and the
runbook prints its fail-closed abort line. Non-vacuity control in the same
run: with the box simulated free, `--smoke` logs 2 and `--provision` 12 work
attempts (the P1 arm is not vacuous).

A4 **Semantics preserved (flag FAILS, live process FAILS, timer WARN).**
Independent re-derivation (`reviewer-probes.sh` P5, different algorithm from
the lane's awk+`grep -cF`: python function-body slice + regex count after
normalizing the `f()`/`p()` echo-helper shape into inline echoes) — all
**8/8 SYNC-OK** on both sites: flag read, present-and-nonzero test, timer
query, `pgrep -f 'minecraft'`, and the four message texts. The card's
"two sanctioned gate sites, kept in sync" is true, mechanically.

A5 **The gate probe does not self-match.** The probe travels as stdin
(`bash -s`) with the pattern only in the heredoc body, so the remote
`pgrep -f minecraft` cannot see it in any argv. The lane measured the argv
self-match pitfall on the real box (gates.log [2]) and shipped the corrected
shape; P4b confirms the shipped `mc_gate()` contains no argv-form box command
at all — the pitfall cannot regress within `mc_gate()` without a new ssh call.

A6 **Stub-host negative control reproduced claim-for-claim.** Reviewer re-ran
the COMMITTED harness (`harness/run-negative-control.sh`) at the shipped tree
`03133af5` in a detached worktree, `ASR_LANE_BOX=stub.invalid`, with the
lane's stub-bin pair first on PATH (the runner FATALs otherwise) and the pinned
pre-fix blob `2396605870dc731c…` extracted from git: **RC=0, 23 CLAIM OK / 0
CLAIM FAIL**, each claim text byte-identical to the banked
`negative-control.log` (only paths differ). Both pre-fix non-vacuity arms
reproduced (pre-fix blob: 0 gate probes, 2 `--smoke` / 12 `--provision` work
ssh/rsync attempts logged), all four fixed block arms rc=1 with ZERO work
attempts, and both free-state complements reach work (12 and 2) proving not-a-
permanent-deny. Repro environment note: this worktree run needed the four
manifest-picked ru-RU clips hardlinked in (`cp -al`) — in a bare worktree the
`--smoke` legs die in local clip staging first (OBS-4); the lane's own run had
that asset implicitly because it ran in the live tree. Full log:
`harness-reviewer-rerun.log`.

A7 **Non-target path unchanged (`--check`).** The card kept `--check`'s inline
gate; "unchanged" is a behavior claim, so it was gated differentially rather
than by inspection (P2): the same `--check` arm run against the pre-fix blob
and the fixed artifact under identical stub conditions → identical rc=9,
identical local stdout, identical stub ledger (gate=0, work=1 — `--check`
correctly does NOT call `mc_gate`), and a structural check that the
`remote_check` body differs from pre-fix ONLY by comment lines.

A8 **`--check` live regression reconciled.** The lane's live read-only `--check`
(11 PASS + 1 WARN, byte-identical to the banked `runbook-check.log`) was
audited by structure and stub A/B, not re-run: this review's own rule is zero
worker touches, so the reviewer did not execute the sanctioned live arm. The
`mc_gate` addition is provably not on the `--check` code path (A2 + A7).

A9 **Overclaims corrected, dated, and in the right places.** Header requirement
1 gained the ENFORCEMENT paragraph naming enforcement per arm;
`state/notes/REPROV-BOSGAME-ASR-LANE-001.md:76` carries the dated annotation
(`*(CORRECTED 2026-12-23 by FIX-ASR-LANE-RUNBOOK-MCGATE-001, review t_46ad2506:
as shipped by this card the claim was FALSE …)*`); `~/.hermes/sim/lts.md:376`
is the dated ADDENDUM on the 2026-12-22 REPROV entry and `:420` the new SIM
entry. The corrected text says what the code now does and dates what it used to
say — the correction is an addition, not a rewrite of history.

A10 **At-tip health (the card's delta did not rot).** The shipped `mc_gate()`
body is byte-identical across `25580269`, `03133af5` and the current tip
`398e5f00` (sha256 of the extracted function body `a3a3332a6b04f52d…` in all
three), and the MCGATE harness still runs **ALL CLAIMS HOLD (23/23)** at the
tip (`tip-harness-reviewer-rerun.log`) — the sibling COMPLETENESS change on top
did not disturb the gate. Two environment measurements on the same harness
(OBS-3, OBS-4): without `PREFIX_SCRIPT` it self-SKIPs the non-vacuity leg and
reports 21 OK; from a bare worktree without the gitignored ru-RU clips it
reports 20 OK / 1 CLAIM FAIL / 1 SKIP (local clip staging dies before any
stub call, which reads as a red verdict but is an environment artifact, not a
gate regression).

## AXIS B — STANDARDS

B1 **Card-first, then ceremony, then code.** Board `t_5baf14d6` created
2026-12-23 21:55:13 MST; ceremony `03433fe5` 22:28:04; code `25580269`
22:58:19; evidence `8d8da13b` 23:01:23; ledger close `85c0f69a` 23:15:06;
validator append `03133af5` 23:18:22. Roadmap card + `optional_tasks` pairing +
`task-state` ready entry + notes contract all precede the code commit.

B2 **Commit separation clean.** `25580269` (fix) = the script, one file;
`03433fe5` (chore/ledger) = notes + task-state + ROADMAP; `8d8da13b` (evidence)
= the evidence dir only; `85c0f69a` (ledger close) = notes/task-state/KANBAN;
`03133af5` (evidence append) = one dated append to `gates.log`. No fix code in
ledger commits, no ledger churn in the fix commit.

B3 **Append-only evidence discipline.** `gates.log`'s validator section was a
numbered placeholder `[6] (placeholder - filled after ledger close)` at
`8d8da13b` and was filled by a dated APPEND commit `03133af5`, not by rewriting
sections [1]-[5] — the correct immutability protocol, verified by reading both
versions.

B4 **Lane footprint = 36 files**, all explainable: 1 script + 3 ceremony + 31
evidence (harness, stubs, per-arm traces/verdicts/stub ledgers, 2 logs) + the
ledger files. Zero pack data, zero app code, zero other-lane files.

B5 **Harness safety is real, not claimed.** `ASR_LANE_BOX=stub.invalid`
(a non-resolving host), committed stub `ssh`/`rsync` that only log-and-refuse
(never invoke the real binaries), a runner FATAL guard on PATH resolution, and
an artifact-identity guard that refuses to run the block arms against anything
that is not the fixed artifact. Reviewer independently hardened the envelope:
the entire re-run battery (harness at two revisions + P1/P2 probes) executed
inside `unshare -rn` — a user+network namespace with zero connectivity — and
still reproduced the lane's banked numbers, so the proof needs no network and a
real-box touch is structurally excluded, not merely absent from the logs.
Zero worker/box touches by this review (the reviewer did not even run the
sanctioned read-only `--check`).

B6 **Ledger validator green, with FAIL counts attributed.** Reviewer runs:
`--require-explicit-ledger-records` exit 0 at the pre-ceremony HEAD `398e5f00`
(14760 data files, six WARNs: minimal-language-pack fixture +
AI-001/PLAT-002/ADV-001/WEB-001/STORY-LISTEN-001 optional tasks without
explicit records + scope note — the identical set the lane and parent review
recorded), exit 0 in a detached worktree at the shipped tree `03133af5` (7826
files, same six WARNs), exit 0 in a worktree at the review tree `398e5f00`
(7828), and exit 0 again in the live tree immediately before this review's own
ceremony (14760). Zero FAIL before or after; this review adds none.

B7 **Evidence + read_first paths resolve.** All four `task-state` evidence
paths (`gates.log`, `negative-control.log`, `harness/run-negative-control.sh`,
`notes/…`) and all three `read_first` paths exist at the shipped tree; the
ROADMAP card parses and its five acceptance items match the board contract.

B8 **Honest negative reporting in the lane's own log.** `gates.log` [5] records
the first (failing) harness invocation and root-causes it as a runner bug, and
says explicitly the buggy run was not banked; `task-state` records attempts=2
with run 1's crash named. Nothing was hidden or quietly re-run.

## OBSERVATIONS (non-blocking, no FIX card spawned)

- **OBS-1 — the gate's process check fails OPEN when its probe tool is missing
  (measured, P3).** With `pgrep` unavailable on the far side, the shipped probe
  prints `PASS: no minecraft process` and exits 0 — `pgrep … 2>&1` failure is
  indistinguishable from "no process". This is the standard fail-open shape of
  a probe-tool-absent check, not a regression introduced here (the pre-existing
  `remote_check` gate line is identical), and the far side is Arch with
  procps/pgrep installed, so the live box is unaffected. A hardening that would
  close it for both sites: gate on the tool's presence, e.g. `command -v pgrep
  >/dev/null || { echo "FAIL: cannot verify process state - pgrep missing"; S=1; }`.
  The card's contract ("live process FAILS") is satisfied for a box whose probe
  tooling is present, so this is a quality observation, not a defect.
- **OBS-2 — the lane harness has no transport-failure arm, even though the card
  explicitly contracts fail-closed-on-unreachable.** The banked proof covers
  flag-busy and live-process states; the unreachable-box half was carried by
  inspection only. Reviewer P1 closes the gap with a reviewer-side stub variant
  (gate rc 255, empty stdout) → both arms rc=1 with ZERO work attempts, and
  keeps a free-state non-vacuity control in the same run. Recommend the next
  ASR-lane touch add `unreachable` to the committed stub's state machine so the
  claim is machine-proven by the banked harness, not by a reviewer side-script.
- **OBS-3 — the committed harness cannot reproduce the *full* 23-claim run at
  any post-merge tree without an operator hand-off.** `PREFIX_SCRIPT` defaults
  to `git show HEAD:<script>`, which after merge contains `mc_gate`, so the
  pre-fix non-vacuity leg self-SKIPs (21 OK + SKIP, measured twice). Feeding
  the pinned defect blob restores 23/23, but the blob is banked only in the
  SIBLING card's evidence dir, not in this card's. Cheap fix: copy the pinned
  defect blob (sha `2396605870dc731c…`) into this card's own `harness/` dir and
  default `PREFIX_SCRIPT` to it (or `git show 25580269^:…`), so the card's
  committed proof is one-command reproducible forever.
- **OBS-4 — the committed runner is environment-dependent and goes RED, not
  green, on a clean checkout (measured).** In a bare worktree at `03133af5`
  (gitignored ru-RU clips absent) with `PREFIX_SCRIPT` supplied, the harness
  exits **RC=1: 20 CLAIM OK / 1 CLAIM FAIL / 1 SKIP** — the pre-fix `--smoke`
  non-vacuity leg fails as "harness blind: pre-fix run logged gate=0 work=0"
  because `smoke()`'s local clip staging aborts the arm before any stub call.
  Nothing about the gate regressed; the runner just assumes a live-tree asset it
  never declares. Cheap fix for the next ASR-lane touch: vendor two tiny fixture
  clips + a mini manifest under the card's `harness/` dir (or synthesize them)
  so `RC=0 23/23` reproduces from a bare worktree.
- **OBS-5 — board handoff metadata misdates the ceremony commit.** The
  `t_5baf14d6` completion metadata cites "ceremony 03433fe5 committed before
  code 25580269 (22:47 < 22:58)"; git says `03433fe5` = 22:28:04 and
  `25580269` = 22:58:19 (author == committer for both). The card-first ORDER
  claim is true and independently verified (board card 21:55:13 < ceremony
  22:28:04 < code 22:58:19); only the cited minute is wrong, and it lives in
  the kanban metadata, not in the repo evidence. Noted so nobody re-derives a
  phantom discrepancy later.
- **OBS-6 — `shellcheck` is still absent on this box (carried, not new).** The
  lane recorded "absent, not faked" exactly as the parent review's OBS-4 did;
  the reviewer confirms `command -v shellcheck` is still empty today, so the
  lane-tier gate remains `bash -n` only. Installing shellcheck would let the
  next ASR-lane card lint the gate script properly (the `pgrep` fail-open in
  OBS-1 is exactly the class a lint would surface).

## SAFETY / SCOPE STATEMENT

Reviewer fixed nothing in product code; touched zero worker compute and zero
live-box state (the reviewer did not run even the read-only `--check` arm);
every arm of the review battery ran against a never-networked stub under
`unshare -rn`. The `mc-guard.timer` re-arm remains the owner's standing finding
and is untouched by this lane and this review. Worktrees at `03133af5` and
`398e5f00` were created under scratch for the re-runs and removed at close;
`git worktree prune` was run immediately after and is the expected empty result
for these two paths.
