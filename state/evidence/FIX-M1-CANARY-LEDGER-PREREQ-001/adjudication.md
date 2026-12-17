# Adjudication note — FIX-M1-CANARY-LEDGER-PREREQ-001

Date: 2026-12-16 (run 1, board t_5894c4f6, child of t_1963fb31). Lane: ledger-only.

## Decision

DROP the stale dependency edge on FIX-M1-CANARY-P34-P36-001 (ROADMAP
`dependencies: [FIX-M1-CONTENT-RU-001]` → `[]`), with the dated note at the edit
site. This is the card's recommended default, applied verbatim; no deviation.

## Why the edge is stale (measurement, not recall)

1. Validator mechanism (tools/validate_handoff.py lines 399-402): every ROADMAP
   dependency of a done/ready/in_progress/review/retryable task must itself be
   done. The canary closed done on the owner's round-5 audio verdicts
   (state/evidence/FIX-M1-CANARY-P34-P36-001/verdicts.jsonl: p34-r5 GOOD
   no-comment @ 2026-12-16T16:05:10-0700; p36 GOOD banked round-4), while
   FIX-M1-CONTENT-RU-001 has been blocked since 2026-11-27 on an owner decision
   (accept the 123/150 sim as the content-lane close with the >=150 pacing target
   on the engine lane, or re-scope; its content work is at its proven ceiling per
   its gates.log CEILING CONCLUSION). The done card therefore carries a
   prerequisite that can never reach done without owner input — red-ing
   validate_handoff for every lane at HEAD.
2. The edge is a planning/ordering artifact: it predates the canary's independent
   close on owner verdicts. The canary's shipped content-parity rows do not depend
   on CONTENT-RU-001's remaining >=150-pacing owner decision.
3. Nothing downstream orphans: no other ROADMAP card lists FIX-M1-CANARY-P34-P36-001
   as a dependency (grep at this HEAD — the only other mentions are the canary's own
   read_first block, FIX-RU-CANARY-P34-PHRASE-005's read_first pointer to the
   canary's notes file, and the optional_tasks list); the canary is
   required_for_desktop_1_0: false, so REL-001 release-path gating is unaffected;
   dropping an edge cannot create a cycle.

## Guardrails honored

- Owner canary verdicts (verdicts.jsonl) untouched — git diff empty (proof in gates.log).
- FIX-M1-CONTENT-RU-001 NOT reopened, NOT restatused — its blocked status and owner
  decision stay open for the planner/owner (task-state entry byte-identical, proof
  in gates.log).
- No owner verdict reverted; no content, audio, manifest or code change anywhere.

## Alternative branch (not taken)

Reconciling CONTENT-RU-001's status requires owner input; the card forbids guessing
and required blocking needs_input IF the edge were load-bearing. The measurement
above shows it was not (the canary's close basis is the owner verdicts, and nothing
depends on the canary's completion), so the default drop applies without owner input.