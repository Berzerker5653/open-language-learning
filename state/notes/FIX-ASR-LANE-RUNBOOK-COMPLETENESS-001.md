# FIX-ASR-LANE-RUNBOOK-COMPLETENESS-001 — status: CLOSED (2026-12-23, board t_7b4dfc42)

P2 follow-up of REVIEW-REPROV-BOSGAME-ASR-LANE-001 (board t_46ad2506, AXIS A REJECT;
evidence `state/evidence/REVIEW-REPROV-BOSGAME-ASR-LANE-001/verdicts.md` +
`review-record.jsonl` probes P08, P09, P06). Fixes DEFECT-3 + DEFECT-4 of that
review and banks the two ledger corrections the review ordered (OBS-1, OBS-2).
Sibling FIX-ASR-LANE-RUNBOOK-MCGATE-001 (t_5baf14d6, P1, same file) LANDED FIRST
(code 25580269); this card re-bases on it — `mc_gate()` and its keep-in-sync
gate lines are untouched here.

## DEFECTS (measured 2026-12-23 against scripts/provision-asr-lane-bosgame.sh @ HEAD, post-sibling blob)

- **DEFECT-3**: header requirement 7 promises the lane copy of `qa-asr.py` is
  "md5-IDENTICAL to repo HEAD (md5 gate fails closed)", but `remote_check()`
  tests PRESENCE ONLY (`[ -f "$HOME/lts-qa/scripts/qa-asr.py" ]`); md5 identity
  is enforced only inside `provision()` after its rsync. A stale lane copy
  passes `--check` green and `--smoke` then silently runs the stale gate — the
  exact failure mode the header warns about ("a stale campaign copy silently
  re-fails good audio").
- **DEFECT-4**: `state/notes/REPROV-BOSGAME-ASR-LANE-001.md:73-74` and the SIM
  entry claim `--provision` regenerates the "venv with pinned freeze", but
  `provision()` contained NO venv creation and NO pip install; the freeze
  existed only in header prose. On a venv wipe (the first casualty of the
  2026-12 Arch reinstall) the runbook could not restore the lane and `--check`
  would fail forever — defeating the script's stated purpose ("the next wipe
  costs one run of this file").

## FIX CONTRACT (decisions frozen here for the implementation run)

1. **DEFECT-3 → code**: `remote_check()` replaces the presence line with an
   md5-identity gate: compute the md5 of the LOCAL repo `scripts/qa-asr.py`
   before the ssh, pass it into the single read-only ssh as a positional
   (`bash -s -- "$md5"`, stdin stays the quoted heredoc so nothing else
   interpolates), compare against the box `md5sum` output there. FAIL CLOSED on
   mismatch (stale), on missing lane file, and on missing/empty local file or
   missing expected-md5 argument. PASS line names the md5.
2. **DEFECT-4 → code option** (card grants the lane the choice; convergence
   chosen toward the stronger outcome): `provision()` gains a venv bootstrap
   guarded by `test -x ~/lts-qa/.venv/bin/python` (idempotent):
   `python3 -m venv ~/lts-qa/.venv` + `pip install` of the pinned freeze
   `pykakasi==2.3.0 Deprecated==3.0.1 jaconv==0.5.0 wrapt==2.5.2`, `set -eu`
   remote, provision fails (return 1) if bootstrap fails. Prose then becomes
   true; dated addenda record that the claim preceded the code.
3. Header prose: requirement 2 + 7 get dated notes on what enforces where
   since this card; a MEASUREMENT RECIPE header block names the exact
   sha256sum/md5sum/pgrep commands a future `bosgame-measure-*.txt` must bank
   (OBS-2: the 2026-12-22 file banked ls-sizes only, no pgrep line).
4. **Ledger corrections (dated addenda; banked evidence lines never rewritten)**:
   - append a dated CORRECTION to `state/evidence/REPROV-BOSGAME-ASR-LANE-001/gates.log`
     ([3] "12 PASS + 1 WARN" → banked log and reviewer re-run both hold 11 PASS + 1 WARN);
   - dated correction annotation at `state/notes/REPROV-BOSGAME-ASR-LANE-001.md`
     for the :65 tally line and the :73-74 venv claim (now true in code);
   - append a dated CORRECTION + future-recipe section to
     `state/evidence/REPROV-BOSGAME-ASR-LANE-001/bosgame-measure-2026-12-22.txt`;
   - append-only dated addendum on the SIM entry + one new SIM entry for this card.
5. Proof = committed negative-control harness (same doctrine as the sibling
   card): never-networked stub `ssh`/`rsync` on PATH, `ASR_LANE_BOX=stub.invalid`.
   The stub executes `remote_check` bodies for real inside a SANDBOXED fake
   `$HOME` (fake lane tree with configurable qa-asr.py bytes) so the real
   comparison logic runs — a canned-output stub would prove nothing. Claims:
   fixed `--check` rc=0 + PASS md5 line on a matching box copy; rc=1 + FAIL
   naming both hashes on a STALE box copy (the pre-fix failure mode); rc=1 on
   missing lane file; `--provision` venv-absent state emits the venv create +
   all four pins; venv-present state emits NO venv create (idempotent);
   PRE-FIX blob non-vacuity controls: stale copy passes green under the old
   presence gate, and old provision logs no venv/pin command.
6. Regression: re-run the sibling's committed MCGATE harness against the fixed
   artifact (gate arms must stay green). Live box touched by the sanctioned
   read-only `--check` run ONLY — no `--provision`, no `--smoke`, no worker
   compute, no BOSGAME service touches (MC/worker safety rule outranks this card).
7. Lane-tier gates: `bash -n`; shellcheck recorded absent (re-measure);
   `tools/validate_handoff.py --require-explicit-ledger-records` exit 0.

OUT OF SCOPE (honored): mc_gate()/its gate lines and the sibling's harness
(semantics unchanged — sync-guarded); the OBS-3 disclosure (live snapshot) and
OBS-4 (shellcheck absence) need no code; `--smoke` gate identity is NOT widened
(the card's DEFECT-3 fix names `--check`; any smoke-side md5 preflight would be
scope creep — filed as an observation below if worth a future card).

## OBSERVATIONS (this card, non-blocking)

- OBS-A: after this fix `--check` catches a stale lane gate, but `--smoke`
  still runs whatever lane copy exists without an md5 preflight. The card's
  fix contract is `--check`-only; a smoke-side preflight (reuse of
  remote_check or a one-line md5 ssh) is a candidate future card, not folded
  in here.

## EVIDENCE (banked under state/evidence/FIX-ASR-LANE-RUNBOOK-COMPLETENESS-001/)

- `gates.log` — bash -n, shellcheck availability, harness summary, sibling
  MCGATE harness regression, live read-only `--check` re-run (new md5 gate
  against the real lane), validate_handoff tail.
- `harness/` — committed runner + stub-bin (never networked) + pre-fix blob
  copy (sha-banked) so non-vacuity stays re-runnable after merge.
- `traces/` — per-run `bash -x` traces + stub ledgers + fake-home state.
- `live-check-2026-12-23.log` — the sanctioned read-only `--check` against bosgame.
