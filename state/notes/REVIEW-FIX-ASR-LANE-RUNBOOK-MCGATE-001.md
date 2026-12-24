# REVIEW-FIX-ASR-LANE-RUNBOOK-MCGATE-001 — review contract + battery snapshot

status: CLOSED (APPROVED both axes — SPEC PASS + STANDARDS PASS, 0 defects, 0 FIX cards, 6 OBS; verdicts `state/evidence/REVIEW-FIX-ASR-LANE-RUNBOOK-MCGATE-001/verdicts.md`) (2026-12-24, board t_7a40f4c1, reviewer run)

Two-axis (Pocock) review pairing for FIX-ASR-LANE-RUNBOOK-MCGATE-001
(board t_5baf14d6; ceremony 03433fe5, code 25580269, evidence 8d8da13b, ledger
close 85c0f69a, dated validator append 03133af5). Verdicts land in
`state/evidence/REVIEW-FIX-ASR-LANE-RUNBOOK-MCGATE-001/` (verdicts.md +
verify.log + review-record.jsonl + the reviewer battery scripts/logs).
Found defects spawn FIX cards; this review lane fixes zero product code.

Review scope per the board card: the MCGATE delta as shipped at 25580269
(artifact `scripts/provision-asr-lane-bosgame.sh` sha256
32fc0605607a4b6c419073c0ce88d3913cb385b43cca99ba09018d6285b87882), NOT the
current tip — the file moved again at 9415ee24 (sibling COMPLETENESS fix,
reviewed separately and closed APPROVED in t_3cb2d967).

## AXIS A (SPEC) — what the card contracts, mechanically

1. one `mc_gate()` (mc-occupied flag + live-minecraft pgrep + mc-guard.timer
   WARN) runs FIRST in the `--provision`/`--smoke` dispatch;
2. fail closed, including an unreachable box, before any write/compute ssh/rsync;
3. gate semantics preserved (flag present-and-nonzero FAILS, live process FAILS,
   timer inactive WARN only); `--check` keeps its inline gate;
4. stub-host negative control with pre-fix non-vacuity and free-state
   complements, zero real-worker compute;
5. dated overclaim corrections (REPROV notes gate line, script header, SIM
   addendum + entry);
6. lane-tier gates green: `bash -n`, shellcheck recorded absent, banked
   gate-semantics sync guard, `validate_handoff --require-explicit-ledger-records` exit 0.

## AXIS B (STANDARDS)

commit separation + card-first ordering, harness safety (stubs never network,
`ASR_LANE_BOX=stub.invalid`, PATH resolution guard), evidence + read_first paths
resolve, append-only evidence (validator section appended, not rewritten),
zero foreign lines in shared-ledger diffs, validator exit 0 with FAIL counts
attributed.

## Reviewer battery (executed 2026-12-24, strictly read-only)

Safety envelope: every arm ran inside `unshare -rn` (the process had no network
namespace at all) with `PATH` prefixed by the lane's committed `stub-bin` and
`ASR_LANE_BOX=stub.invalid`; the harness's own FATAL guard proves ssh/rsync
resolved to the stub pair. The reviewer NEVER touched the real box: the lane's
live `--check` regression was re-proven two ways without it — a static diff of
the `remote_check` heredoc (comment lines only) and a stub-host A/B of the
`--check` arm pre-fix vs fixed (byte-identical rc/stdout/stub ledger).
The live repo tree was never mutated; all re-runs used detached scratch
worktrees (removed after) at 03133af5 and 398e5f00.

1. Artifact identity: 25580269 blob == 32fc0605… == the blob the sibling card
   pinned as its pre-fix control; pre-fix blob `git show 25580269^` ==
   2396605870dc731c… matching gates.log [5].
2. Full read of the shipped script + dispatch-order static proof (no top-level
   ssh/rsync before the dispatch; `mc_gate` at offset 0 of both worker arms;
   `mc_gate` issues exactly one box command).
3. Reviewer re-run of the lane's COMMITTED harness at 03133af5: RC=0,
   23 CLAIM OK / 0 FAIL, claim-for-claim including both pre-fix non-vacuity
   arms (0 gate probes + 2/--smoke and 12/--provision work attempts logged).
4. Reviewer-authored probes beyond the lane harness (`reviewer-probes.sh`,
   `reviewer-probes2.sh`, log `reviewer-probes.log`): unreachable-box
   fail-closed arm, `--check` non-target A/B, dispatch-order static proof,
   independent 8-predicate sync-guard re-derivation, probe-tool-missing
   false-pass measurement, harness file modes.
5. Tip regression: the same harness at the CURRENT tip 398e5f00 with the pinned
   pre-fix blob → 23/23 (MCGATE invariants still hold after the sibling
   COMPLETENESS change; `mc_gate()` body sha identical across
   25580269 / 03133af5 / 398e5f00). Plus the reproducibility measurement
   without `PREFIX_SCRIPT` (see OBS-3).
6. `validate_handoff.py --require-explicit-ledger-records` exit 0 at 03133af5
   (worktree, 7826 files), at 398e5f00 (worktree, 7828), and in the live tree
   pre-ceremony (14760, six pre-existing WARNs, zero FAIL).
