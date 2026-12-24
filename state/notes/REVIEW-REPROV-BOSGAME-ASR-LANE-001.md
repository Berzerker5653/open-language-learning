# REVIEW-REPROV-BOSGAME-ASR-LANE-001 — two-axis (Pocock) review contract

Review pairing of **REPROV-BOSGAME-ASR-LANE-001** (lane board `t_3c154775`;
ceremony `5dc1e902`, runbook `e55b92ab`, evidence `623d3b1e`, ledger close
`b18eba68`) — the BOSGAME `~/lts-qa` ASR-lane re-provision card whose premise
was falsified (the lane was NOT dead; merged sibling
`ASR-LANE-REPROVISION-BOSGAME-001` rebuilt it 2026-12-14) and whose durable
deliverable is `scripts/provision-asr-lane-bosgame.sh`. Board card
`t_46ad2506`, P1. Second item on the recorded review-debt queue (carried by
the REVIEW-SPLIT-REACT-SURFACES-001-D, REVIEW-UX-WIREID-PACK-BANNERS-001,
REVIEW-UX-RUNON-NEXTGOAL-001, REVIEW-UX-MYWORDS-METER-DAY0-001 and
REVIEW-UX-MYWORDS-ENTER-SUBMIT-001 close rows).

Review cards are non-product: the evidence commit is the record. Reviewer
fixes zero code and zero reviewed-lane ledger lines; found defects spawn FIX
cards (A2-lane pattern).

## Axis A (SPEC) — does the diff do exactly what the card asked?

1. The falsified premise is a deliverable only if PROVEN: re-derive the
   not-dead claim from the banked evidence — `bosgame-measure-2026-12-22.txt`
   must name the venv, whisper.cpp build, wrapper, model sha and lane-gate md5
   with values, pinned against repo HEAD; the sibling DONE note is the
   provenance for the rebuild.
2. The runbook read in full: name the code path where the MC safety gate
   refuses compute per arm (`--check`/`--provision`/`--smoke`); any path where
   a future lane could trigger remote compute on the TV worker with the gate
   unmet is a P1 defect against the repo safety rule.
3. `--check` requirement freshness: the list must match what the live
   `scripts/qa-asr.py` actually needs (pin re-verified at review HEAD).
4. Out-of-scope sweep of the three lane commits (pack data / app code /
   content riding the lane) and omission sweep (every claimed smoke/check log
   banked with values).
5. Ledger honesty: the falsified premise recorded in the task-state row, not
   only chat/notes prose.

## Axis B (STANDARDS) — conventions + ledger hygiene

- AGENTS.md / CODING_STANDARDS.md checklist; code vs ledger commit separation.
- Task-state evidence entries and ROADMAP `read_first` entries resolve as
  files at HEAD; `required_for_desktop_1_0: false` paired into
  `optional_tasks` by `yaml.safe_load`; zero foreign lines swallowed in the
  lane's ledger diffs.
- SIM hook: exactly one `~/.hermes/sim/lts.md` entry with the six fields.
- Script documentation: QUICKSTART/docs mention OR the script's own header.

## Proof discipline

- Reviewer re-runs the read-only arm (`bash scripts/provision-asr-lane-bosgame.sh --check`)
  at HEAD; full un-piped output banked to `verify.log` and reconciled
  line-for-line against `runbook-check.log`. No `--provision`, no
  worker-mutating, no worker-compute probe — the MC/worker safety rule
  outranks the review.
- Verdicts in `state/evidence/REVIEW-REPROV-BOSGAME-ASR-LANE-001/`:
  `verdicts.md` (both axes PASS/REJECT with reasons), `verify.log`,
  `review-record.jsonl`. Defects filed as FIX cards, never fixed here.
