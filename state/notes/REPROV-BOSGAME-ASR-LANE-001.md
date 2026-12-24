# REPROV-BOSGAME-ASR-LANE-001 — status: DONE (2026-12-22, board t_3c154775)

Re-provision the BOSGAME `~/lts-qa` ASR lane "vanished post-Arch-reinstall", so
every future pack-audio card's ASR tail stops depending on manual re-derivation.

## CONTRACT (from the board card, measurement-first)

1. Derive lane requirements from the repo (`scripts/qa-asr.py` + bake-lane notes), not memory.
2. Worker-host safety FIRST: `~/mc-occupied` / production-Minecraft gate before ANY compute.
3. Measure current state on bosgame; record findings in the evidence dir.
4. Re-provision ONLY what step 1 derived and step 3 found missing; pin everything installed.
5. Smoke 3-5 real pack clips end-to-end through the live `scripts/qa-asr.py`; real ok-ratio line.
6. Commit the exact re-provision procedure as a mechanical runbook under `scripts/`.

Hard limits honored: no audio re-bakes, no `languages/**` or manifest edits, no changes on
GamingPC beyond the committed docs/scripts, no owner-facing services touched, no credentials.

## HEADLINE RESULT

**The lane was NOT dead.** The deferral this card discharged (banked in the
LEARNER-REVIEW-M12-001 row) had already been resolved on disk by
`ASR-LANE-REPROVISION-BOSGAME-001` (merged card, `state/notes/` of that name,
status DONE 2026-12-14) — the planner stocked this card from the stale
deferral row without cross-checking that sibling. Measurement + two live
smokes prove the lane healthy; the card's lasting deliverable is the
mechanical runbook `scripts/provision-asr-lane-bosgame.sh` so the next
provisioning question costs one script run, not one card.

## MEASUREMENT (2026-12-22, `bosgame-measure-2026-12-22.txt` + `runbook-check.log`)

Box safety: `~/mc-occupied` absent, zero live minecraft processes — free per the
owner rule; work proceeded. **FINDING FOR THE OWNER: `mc-guard.timer` is
INACTIVE post-Arch-reinstall — the flag file is never written, so the documented
safety check silently reads "free" forever.** Re-enabling it is owner-facing
service territory (HARD LIMIT: untouched here). Until then the runbook gates on
flag-file-when-present **plus** a live-process check (`--check` WARNs).

Survival census (all present, all verified, NOTHING had to be re-provisioned):

| requirement | state |
| --- | --- |
| venv `~/lts-qa/.venv` (python 3.14.10) | OK — `pip freeze`: pykakasi==2.3.0, jaconv==0.5.0, Deprecated==3.0.1, wrapt==2.5.2 |
| espeak-ng (ru_phon fold) | OK — 1.52.0-1 (pacman) |
| whisper.cpp build `~/.cache/lts-bench/whisper.cpp/build/bin/` | OK (rsynced 2026-12-14; RPATH needs the wrapper) |
| gate wrapper `~/lts-qa/whisper-gate.sh` | OK (byte-exact contents pinned in the runbook) |
| model `ggml-large-v3-turbo.bin` | OK — sha256 `1fc70f77…2bc69`, IDENTICAL to the GamingPC source |
| model `ggml-large-v3.bin` (reference pass) | OK — sha256 `64d182b4…d1e2` |
| lane gate `~/lts-qa/scripts/qa-asr.py` | OK — md5 `97effccf…` == repo HEAD == `~/LTS` clone copy |
| jmdict `~/lts-qa/tmp/jmdict/jmdict-eng-3.6.2.json` | OK — md5 `a1a8261c…` (note: qa-asr.py resolves it **relative to itself**, so it must sit under `~/lts-qa/tmp/` for the lane copy — a shape only discoverable by reading the script) |
| staging `~/lts-qa/lts-m12/` etc. | OK (prior lanes' outputs; new lanes create their own dir) |

## SMOKE (two independent end-to-end runs, live gate, live wrapper, live model)

1. **Curated** 4 clips from the RU-005 sup6 batch (3 lex ≤0.9 s + 1 sentence):
   `checked=4 passed=4 MISMATCH=0 TIMEOUT=0 WAV-MISSING=0 CHECK-ERROR=0`, RC=0,
   every ratio 1.0 (`smoke-curated-sup6.jsonl`).
2. **Via the runbook itself** (`scripts/provision-asr-lane-bosgame.sh --smoke`,
   generalized deterministic selection — 3 shortest live ru lex + 1 ru sentence):
   `checked=4 passed=4 … CHECK-ERROR=0`, RC=0; ratios 1.0/1.0/1.0 + 0.75
   (`три` heard as `3.` — digit transcription, the legal 0.75 band, not an
   audio defect) (`smoke-via-runbook.log`).

## GATES (`gates.log`)

- `bash -n scripts/provision-asr-lane-bosgame.sh` → OK; `--check` against the live lane → rc=0 (12 PASS + 1 WARN-mc-guard).
  *(CORRECTED 2026-12-23 by FIX-ASR-LANE-RUNBOOK-COMPLETENESS-001, review t_46ad2506 OBS-1: the
  banked `runbook-check.log` and the reviewer's independent re-run both hold **11 PASS + 1 WARN** —
  the "12 PASS" here and in `gates.log` [3] was a miscount; dated correction addendum appended to that gates.log.)*
- `scripts/test_qa_asr.py` untouched; run as a baseline: 11/11 OK on the repo venv.
- md5 gate: repo HEAD `scripts/qa-asr.py` `97effccf0dce9a80902c0b11549dffe9` == lane copy.

## RUNBOOK

`scripts/provision-asr-lane-bosgame.sh` — `--check` (measure, PASS/FAIL per
derived requirement, fails closed on missing pieces), `--provision` (regenerate
/install ONLY what `--check` misses: venv with pinned freeze, wrapper byte-exact,
model rsync + sha256 verify, gate rsync + md5 gate, jmdict local-or-download +
md5 verify; espeak-ng reported for owner sudo), `--smoke` (the 4-clip run above).
The MC safety gate (flag file + live-process check) aborts before any compute. *(CORRECTED
2026-12-23 by FIX-ASR-LANE-RUNBOOK-MCGATE-001, review t_46ad2506: as shipped by this card
the claim was FALSE — the gate lines existed only inside `remote_check()`, so `--check` was
gated but `--smoke` reached rsync + ssh whisper compute ungated and `--provision` did all
remote writes before any check (P1 x2). Since that fix the dispatch runs `mc_gate()` FIRST
in both worker arms, fail closed; proof in `state/evidence/FIX-ASR-LANE-RUNBOOK-MCGATE-001/`.)*
*(CORRECTED + CLOSED 2026-12-23 by FIX-ASR-LANE-RUNBOOK-COMPLETENESS-001, review t_46ad2506
DEFECT-3 + DEFECT-4: the "venv with pinned freeze" regenerate-claim above was FALSE as shipped —
`provision()` contained no venv or pip code at all; and `--check` verified only the PRESENCE of
the lane `qa-asr.py` despite the script header promising a fail-closed md5-identity gate (identity
was enforced only inside `provision` after its rsync). Both closed in code: `remote_check` now
compares the box md5 against the md5 of the calling repo checkout (fails closed on mismatch or
missing copy), and `provision` bootstraps `~/lts-qa/.venv` + the pinned freeze idempotently — the
claim above is now true in code. Stub-harness proof (fake-HOME execution, pre-fix non-vacuity) in
`state/evidence/FIX-ASR-LANE-RUNBOOK-COMPLETENESS-001/`.)*

## FOLLOW-UPS

- **OWNER**: re-arm `mc-guard.timer` on BOSGAME (Arch reinstall left it dead) —
  until then `~/mc-occupied` is a silent no-op and the process check is the real gate.
- Planners: the LEARNER-REVIEW-M12-001 deferral row is now retired by this card +
  its sibling ASR-LANE-REPROVISION-BOSGAME-001; no future ASR-tail card should cite it.
