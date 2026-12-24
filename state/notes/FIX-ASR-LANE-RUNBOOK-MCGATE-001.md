# FIX-ASR-LANE-RUNBOOK-MCGATE-001 — status: CLOSED (2026-12-23, board t_5baf14d6)

P1 follow-up of REVIEW-REPROV-BOSGAME-ASR-LANE-001 (board t_46ad2506, AXIS A REJECT;
evidence `state/evidence/REVIEW-REPROV-BOSGAME-ASR-LANE-001/verdicts.md` +
`review-record.jsonl` probe P07). Fixes DEFECT-1 + DEFECT-2 of that review.

## DEFECT (measured 2026-12-23 against scripts/provision-asr-lane-bosgame.sh @ HEAD,
## blob d12ed83c — unchanged since e55b92ab)

The header (lines 15-19 "HARD GATE before ANY compute") and
`state/notes/REPROV-BOSGAME-ASR-LANE-001.md:76` ("aborts before any compute")
are overclaims: the gate lines (`:69-72`) exist ONLY inside `remote_check()`.

- DEFECT-1: `smoke()` (`:137-163`) has zero safety checks; dispatch
  `--smoke) smoke ;;` (`:169`) goes straight to `rsync` onto the box (`:159`)
  and `ssh` whisper inference `--workers 4` (`:160`). The lane's own smoke
  runs were authorized by a MANUAL check outside the script (gates.log [7]).
- DEFECT-2: dispatch `--provision) provision && remote_check ;;` (`:168`) runs
  `provision()` (`:87-135`) — wrapper regeneration, ~GB whisper.cpp build rsync,
  1.6 GB model rsync, a remote curl|unzip download, qa-asr.py rsync — ALL
  before `remote_check` ever runs.

BOSGAME shares production Minecraft (owner rule `~/mc-occupied`; the flag file
is a silent no-op until the owner re-arms `mc-guard.timer` post-Arch, so the
live-process check is the real gate — the header says so). Any future lane
trusting the notes can trigger unattended remote compute/writes on the box.

## FIX CONTRACT (from the card — behavior, not trivia)

1. One gate function (`mc_gate()`) checked FIRST in every arm that touches the
   worker (`--provision`, `--smoke`); `--check`'s own inline gate stays.
   Gate-unmet (or box unreachable — fail closed) => non-zero exit BEFORE any
   write/compute ssh or rsync. Preserve gate semantics: `mc-occupied`
   present-and-nonzero FAILS; live minecraft process FAILS; inactive
   `mc-guard.timer` stays WARN (process check is the live gate).
2. Negative-control proof via `ASR_LANE_BOX` (`:59`): with the box pointed at a
   stub host that CANNOT reach bosgame (stub `ssh`/`rsync` on PATH that log and
   refuse; the stub never opens a network connection) and simulated occupied
   states, `--smoke` and `--provision` must exit non-zero with ZERO work
   ssh/rsync attempts logged. Non-vacuity control: the same harness against the
   PRE-FIX script must FAIL to hold (log WORK attempts), proving the harness
   detects the defect. Free-state complements prove the gate is not a permanent
   deny. NO real-worker compute — the MC/worker safety rule outranks this card.
3. Correct the overclaims: `state/notes/REPROV-BOSGAME-ASR-LANE-001.md:76`
   (dated annotation) + any header wording, and an append-only dated addendum
   on the SIM entry `## 2026-12-22 — lts — REPROV-BOSGAME-ASR-LANE-001...`
   in `~/.hermes/sim/lts.md` noting the gate was `--check`-only until this fix.
4. Card-first ceremony (this commit + ROADMAP entry + optional_tasks pairing +
   task-state), separate code vs ledger commits, lane-tier gates only
   (`bash -n`; shellcheck absent on the 2026-12-23 box — recorded),
   `tools/validate_handoff.py --require-explicit-ledger-records` green,
   evidence banked under `state/evidence/FIX-ASR-LANE-RUNBOOK-MCGATE-001/`.

OUT OF SCOPE (honored): no BOSGAME service changes (mc-guard.timer re-arm stays
the owner's standing finding), no worker compute beyond the read-only `--check`
regression run, no pack data, no app code. DEFECT-3/DEFECT-4 (P2, same review)
belong to FIX-ASR-LANE-RUNBOOK-COMPLETENESS-001 (t_7b4dfc42) — untouched here,
including the gates.log OBS-1 "12 PASS" tally correction ordered in that card.

## FIX DESIGN (shipped)

- `mc_gate()`: one strictly read-only probe of `$BOX` (flag read + timer query
  + pgrep), echo text identical to the `remote_check` gate lines, fail-closed on
  ssh transport failure (no gate evidence => no compute). Called FIRST in the
  dispatch for `--provision` and `--smoke` (`mc_gate && <arm> ...`), so the
  whole write/compute body is short-circuited before its first worker step.
- `remote_check()` untouched (its gate lines run inside its own single
  read-only ssh, which is the arm's only action); a keep-in-sync comment marks
  both sites and `gates.log` banks a mechanical sync guard comparing the gate
  predicates present in both function bodies.
- Header requirement 1 amended to state which arms enforce and where.
- TOCTOU note: the gate runs seconds before the first worker step; the race
  window (Minecraft starting between probe and first rsync) is unchanged from
  the pre-fix manual-check practice and out of the card's contract.

## EVIDENCE (banked under state/evidence/FIX-ASR-LANE-RUNBOOK-MCGATE-001/)

- `gates.log` — bash -n, shellcheck availability, real-box read-only `--check`
  regression, gate-logic sync guard, validate_handoff tail.
- `negative-control.log` — harness verdict summary (pre-fix non-vacuity +
  occupied/process blocks + free-state complements, stub-call ledgers).
- `traces/` — per-run `bash -x` traces + stub logs.
- `harness/` — the committed reproducible runner + stub-bin (never networked).
