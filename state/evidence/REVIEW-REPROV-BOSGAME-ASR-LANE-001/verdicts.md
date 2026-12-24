# REVIEW-REPROV-BOSGAME-ASR-LANE-001 — two-axis verdicts

Reviewer run 2026-12-23 (board `t_46ad2506`, ceremony `26808566`).
Reviewed lane: REPROV-BOSGAME-ASR-LANE-001 (board `t_3c154775`; ceremony
`5dc1e902`, runbook `e55b92ab`, evidence `623d3b1e`, ledger close `b18eba68`).
Verdict: **AXIS A REJECT (2 x P1 + 2 x P2 defects), AXIS B PASS** —
2 FIX cards filed, 4 OBS recorded. Reviewer fixed nothing; the live tree was
never mutated (all file-reading probes were pure reads; the one executed
command was the sanctioned read-only `--check` arm).

## AXIS A — SPEC: REJECT

### A1. The falsified premise IS proven — PASS

The claim "the lane was NOT dead (rebuilt 2026-12-14 by merged sibling
ASR-LANE-REPROVISION-BOSGAME-001)" re-derives from the banked evidence:

- Provenance: `state/notes/ASR-LANE-REPROVISION-BOSGAME-001.md` exists at
  HEAD, header reads "status: DONE (chain complete + verified 2026-12-14
  ~05:20 MST)". Independent of the reviewed lane's prose.
- `bosgame-measure-2026-12-22.txt` names each artifact **with a value**, not
  a bare assertion: wrapper `===GATE===` section carries the full
  `whisper-gate.sh` body (lines 2–7); `===WBIN===` names the build
  (`whisper-cli` + `libwhisper.so.1.9.4` family, lines 8–42); `===VENV_CFG===`
  + `===PYKAKASI===` + `===PIP_FREEZE===` name the venv (python 3.14.10,
  pykakasi==2.3.0 jaconv==0.5.0 Deprecated==3.0.1 wrapt==2.5.2, lines 48–61);
  `===QA_ASR_MD5_ON_BOX===` carries lane-copy and clone-copy md5
  `97effccf0dce9a80902c0b11549dffe9` (lines 69–70); `===MC===` carries the
  box-safety state (lines 106–107).
- Reviewer re-verification at HEAD (local, no worker touch): repo
  `scripts/qa-asr.py` md5 = `97effccf0dce9a80902c0b11549dffe9` — the pinned
  value still equals repo HEAD; repo `tmp/jmdict/jmdict-eng-3.6.2.json` md5 =
  `a1a8261c29517738d39d71bdf9012d38` — matches the pin; GamingPC
  `~/.cache/lts-bench/ggml-large-v3-turbo.bin` sha256 =
  `1fc70f774d38eb169993ac391eea357ef47c88757ef72ee5943879b7e8e2bc69` — exact
  match to the value gates.log [6] claims for both boxes (source side proven;
  box side asserted only — independently re-hashing the worker file is
  forbidden by this review's no-worker rule; see OBS-2).
- Live state re-measured by the reviewer's own `--check` re-run (verify.log):
  venv, pykakasi, espeak-ng, whisper build, wrapper, lib resolution, model,
  lane gate, jmdict all present **right now**, RC=0.
- Ledger honesty: task-state notes carry the falsification on the record
  ("Lane NOT dead… card premise was the stale M12 deferral row") — recorded
  in the ledger row, not only chat/notes prose. PASS.

### A2. The MC safety gate does NOT gate every compute arm — DEFECT-1, DEFECT-2 (P1)

The card, the commit message and the lane notes all advertise "an MC
(Minecraft server) safety gate before any compute", and the notes assert "The
MC safety gate (flag file + live-process check) aborts before any compute"
(`state/notes/REPROV-BOSGAME-ASR-LANE-001.md:76`). The shipped code does not
implement that claim for two of the three arms:

- **DEFECT-1 (`--smoke`, P1).** `smoke()` (`scripts/provision-asr-lane-bosgame.sh:137-163`)
  contains NO safety check of any kind — no `mc-occupied` read, no `pgrep
  minecraft`. The dispatch `--smoke) smoke ;;` (`:169`) goes straight to
  `rsync` of the staging dir onto the worker (`:159`) and an `ssh … qa-asr.py`
  whisper run with `--workers 4` (`:160`) — real CPU inference on the TV box
  that hosts production Minecraft. gates.log [7] shows the safety check that
  authorized the lane's own smoke runs was run MANUALLY before invoking the
  script; the script itself would have run identically with Minecraft live.
- **DEFECT-2 (`--provision`, P1).** Dispatch
  `--provision) provision && remote_check ;;` (`:168`) runs `provision()`
  (`:87-135`) — which regenerates the wrapper, `rsync`s the whisper.cpp build
  (~GB), `rsync`s the 1.6 GB model, runs a remote `curl|unzip` download and
  `rsync`s the gate script — **before** `remote_check` ever executes. The MC
  gate lines exist only inside `remote_check()` (`:69-72`), so every remote
  write path in the script runs with the gate unmet. `provision &&
  remote_check` additionally means a failing post-check still leaves the box
  already written.

The card's own rule applies verbatim: "Flag any path where a future lane
could trigger remote compute with the gate unmet — that is a P1 defect
against this repo safety rule." Both arms qualify: a future lane reading the
notes ("The MC safety gate … aborts before any compute") is actively
misled. Filed as **FIX-ASR-LANE-RUNBOOK-MCGATE-001** (parent: this card).

### A3. Requirement derivation is a documented snapshot, and --check under-enforces its own header — DEFECT-3 (P2) + OBS-3

`--check` does not parse `scripts/qa-asr.py`; it hardcodes the
requirements list measured 2026-12-22 (header lines 13–14 disclose exactly
this and tell the operator to re-measure). Freshness holds at review time
because `scripts/qa-asr.py` md5 at HEAD still equals the measured
`97effccf…` (A1). The list covers every requirement the live gate needs:
venv+pykakasi, espeak-ng (the only external binary the gate invokes),
whisper-cli+wrapper+lib-resolution, the gate model, jmdict at the
`__file__`-relative path. Not a defect as a design; recorded as OBS-3.

But the header requirement 7 (`:40-42`) promises the gate script is
"md5-IDENTICAL to repo HEAD (md5 gate fails closed)", and `--check` only
tests PRESENCE (`:81` `[ -f "$HOME/lts-qa/scripts/qa-asr.py" ]`) — md5
identity is enforced only inside `provision()` (`:132-134`). Consequence: a
stale lane copy of `qa-asr.py` passes `--check` green, and `--smoke` then
runs the stale gate — the exact silent re-failure the header itself warns
about. **DEFECT-3 (P2)**, filed in **FIX-ASR-LANE-RUNBOOK-COMPLETENESS-001**.

### A4. --provision cannot do the one thing the notes promise — DEFECT-4 (P2)

Notes line 73–74: "`--provision` (regenerate/install ONLY what `--check`
misses: **venv with pinned freeze**, wrapper byte-exact, model rsync + sha256
verify, gate rsync + md5 gate, jmdict local-or-download + md5 verify;
espeak-ng reported for owner sudo)". There is **no venv-creation or
pip-install code anywhere in `provision()`** (`:87-135`) — the pinned freeze
(pykakasi==2.3.0 Deprecated==3.0.1 jaconv==0.5.0 wrapt==2.5.2) appears only
in header prose (`:20-23`). The script's stated purpose is "the next wipe
costs one run of this file instead of one investigation card" — on the venv,
the most likely wipe casualty (it is the first thing the Arch reinstall
killed in 2026-12), the runbook does nothing and `--check` will just FAIL
forever. The SIM entry repeats the same false claim ("pinned pykakasi
freeze" under `--provision`). **DEFECT-4 (P2)**, same FIX card.

### A5. Out-of-scope and omission sweeps — PASS

- `git log 5dc1e902~1..623d3b1e` = exactly the three lane commits; the code
  commit touches exactly `scripts/provision-asr-lane-bosgame.sh` (100755,
  chmod +x claim true); zero pack data, zero app code, zero test touches, no
  content riding the lane. Script unchanged since (`git log --` one commit).
- Every claimed log is banked with values: `gates.log`, `bosgame-measure`,
  `runbook-check.log`, `smoke-curated-sup6.jsonl` (4 rows, all `status: ok`,
  ratio 1.0 x4 — matches claim), `smoke-via-runbook.log` (`checked=4
  passed=4 MISMATCH=0 TIMEOUT=0 WAV-MISSING=0 CHECK-ERROR=0 SMOKE_RC=0`,
  ratios 1.0/1.0/1.0/0.75 — matches claim; the 0.75 `три`→`3.` digit case is
  honestly annotated). No claimed result lacks a log.
- Minor miscount (OBS-1): gates.log [3] and notes line 65 claim "12 PASS + 1
  WARN" from `--check`; the banked `runbook-check.log` contains 11 PASS + 1
  WARN (12 lines), and the reviewer's independent re-run reproduces 11+1
  byte-identically (verify.log). The claim overstates its own banked log by
  one. Correction addendum requested in the completeness FIX card — banked
  evidence lines are not rewritten by the reviewer.

## AXIS B — STANDARDS: PASS

- **Commit structure:** card-first ceremony `5dc1e902` (ledger only:
  task-state + ROADMAP + notes) before code `e55b92ab` (script only) before
  evidence `623d3b1e` (evidence only) before close `b18eba68`. Code vs
  ledger separation clean.
- **Foreign-line adjudication:** `git show 5dc1e902 -- state/task-state.json
  tasks/ROADMAP.yaml` — adds only the card's own record/entry + pairing and
  flips `active_task` to itself; zero foreign lines swallowed.
- **Ledger resolution at HEAD:** all 6 task-state evidence paths exist; the
  lane's ROADMAP `read_first` 3 entries exist; `required_for_desktop_1_0:
  false` + `optional_tasks` pairing verified by `yaml.safe_load` (this
  reviewer's own entry/pairing likewise validated post-ceremony).
- **SIM hook:** `~/.hermes/sim/lts.md` carries exactly one entry for the
  card (header line 369, all six fields). Content caveat: the entry repeats
  DEFECT-4's false venv/freeze claim and "MC safety gate first" without the
  per-arm caveat — correction is an append-only addendum, requested in the
  MCGATE FIX card. (OBS-2.)
- **Script documentation:** satisfies the repo's "documented where the repo
  documents its scripts" via the script's own header — a full WHAT-THE-LANE-IS
  + per-requirement derivation + USAGE block (lines 2–56). (docs/QUICKSTART
  has no script index; the header option is met.)
- **Lane gates:** `bash -n scripts/provision-asr-lane-bosgame.sh` → OK
  (reviewer re-run). `shellcheck` not installed on this box — recorded, not
  skipped silently. `scripts/test_qa_asr.py` exists and is untouched by the
  lane (zero test files in the lane range); lane's own baseline run (11/11
  OK) banked in gates.log [2] — reviewer did not re-run (lane-tier,
  untouched file).
- **mc-guard.timer owner finding:** legitimately raised in notes FOLLOW-UPS +
  KANBAN row + task-state notes — surfaced, not swallowed. PASS.

## Defect register (filed, NOT fixed here)

| id | sev | defect | card |
| --- | --- | --- | --- |
| DEFECT-1 | P1 | `--smoke` arm has zero MC safety gate before remote whisper compute (`smoke()` :137-163, dispatch :169) | FIX-ASR-LANE-RUNBOOK-MCGATE-001 |
| DEFECT-2 | P1 | `--provision` does every remote write/rsync (~1.6GB+) before any safety check (`provision()` :87-135, dispatch :168) | FIX-ASR-LANE-RUNBOOK-MCGATE-001 |
| DEFECT-3 | P2 | `--check` tests only presence of lane `qa-asr.py` (:81) though the header (:40-42) promises a fail-closed md5-identity gate | FIX-ASR-LANE-RUNBOOK-COMPLETENESS-001 |
| DEFECT-4 | P2 | `--provision` has no venv/pinned-freeze code though notes :73-74 and the SIM entry claim it | FIX-ASR-LANE-RUNBOOK-COMPLETENESS-001 |

## OBS register

- OBS-1: gates.log [3] / notes :65 "12 PASS + 1 WARN" vs measured 11 PASS +
  1 WARN (banked log + reviewer re-run). Dated-correction addendum
  recommended (in the completeness FIX card).
- OBS-2: the box-side model sha256, jmdict md5 and the pre-compute `pgrep`
  result are asserted with values only in gates.log [6]/[7]; the measure
  file carries the model section as `ls` sizes and no pgrep line. Reviewer
  proved the GamingPC side of the model sha and the repo side of both md5s;
  the box side stays un-reprovable under the no-worker-touch rule — pinning
  commands worth adding to the measure recipe are requested in the
  completeness FIX card.
- OBS-3: `--check`'s requirement list is a documented snapshot of the live
  gate (fresh at review time via the unchanged qa-asr.py md5), not a dynamic
  import scan — design seat, header discloses.
- OBS-4: `shellcheck` unavailable on the review box; `bash -n` only.

## Reviewer self-report

One reviewer-side artifact noted: the review box has no `shellcheck` binary
(recorded as OBS-4, gate downgraded to `bash -n`, not silently). No probes
mutated the live tree; no worker-mutating or worker-compute command was run
(only the sanctioned read-only `--check`, whose remote side is pgrep/ls/cat/
a 1-line python import).
