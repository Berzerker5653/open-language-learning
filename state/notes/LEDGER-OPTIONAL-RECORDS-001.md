# LEDGER-OPTIONAL-RECORDS-001 — contract

Card-first ledger-hygiene card, planner-stocked 2026-12-28 01:15 (board `t_bac376bd`,
priority 4, working base `37ec2110`). Docs/ledger only — no code, no pack data, no CI,
no publish.

## Why

`python3 tools/validate_handoff.py --require-explicit-ledger-records` (the invocation
CI runs, ADR-0033) prints seven WARNs at every lane and reviewer pass. Five are ledger
debt: ROADMAP tasks `AI-001`, `PLAT-002`, `ADV-001`, `WEB-001`, `STORY-LISTEN-001` have
no explicit `state/task-state.json` record. Two are structural and stay out of scope:
the `examples/minimal-language-pack` manifest-only fixture notice and the standing
handoff-scope notice. The validator rule is NOT weakened; the ledger is completed.

## Decisions (recorded 2026-12-28; per-id evidence in state/evidence/LEDGER-OPTIONAL-RECORDS-001/)

All five are recorded `blocked` — none is started work, and per the ROADMAP
`selection_policy` optional work needs explicit owner scope that was never granted.
A `ready` record would let docs/15 derivation report them eligible, inventing forward
motion the owner did not grant (this is exactly the PLAT-001 precedent of 2026-10-15:
"previously ROADMAP-only, so docs/15 derivation reported it ready").

| id | status | blocker (one line) | decision doc |
|---|---|---|---|
| AI-001 | blocked | parked roadmap intention; optional, never owner-scoped; deps done | `decision-AI-001.md` |
| PLAT-002 | blocked | depends PLAT-001 (blocked, owner indefinitely parked 2026-11-06); mobile post-1.0 unscoped | `decision-PLAT-002.md` |
| ADV-001 | blocked | depends REL-001 (blocked) AND explicitly named in owner Japanese-PARK directive 2026-12-15 | `decision-ADV-001.md` |
| WEB-001 | blocked | depends REL-001 (blocked); optional post-1.0 unscoped | `decision-WEB-001.md` |
| STORY-LISTEN-001 | blocked | parked under owner Japanese-PARK directive 2026-12-15; never ready despite deps done | `decision-STORY-LISTEN-001.md` |

## Shape mirror

Records copy the blocked-entry shape of `PLAT-001` (task_id, status, attempts, title,
activity, summary, notes, dependencies, evidence, updated, blocker). `attempts: 0` is
the honest count — none of the five has ever been attempted (0 is validator-legal:
int >= 0). `updated` bare ISO dates only. `active_task` stays null; no `in_progress`.

## Gates (lane tier for this card)

- `python3 tools/validate_handoff.py --require-explicit-ledger-records` with the repo
  venv `.venv/bin/python`, unpiped, banked before/after in this card's evidence dir.
- `python3 -m unittest discover -s tools -p 'test_validate_handoff.py'` (the pin that
  covers the validator, `scripts/ci.sh` line 154).
- ROADMAP touched by surgical text patches only (no yaml round-trip); `git diff`
  confirms only this card's hunks.
- `state/task-state.json` json.load -> insert -> `json.dumps(indent=2,
  ensure_ascii=False)` round-trip, green only after `grep -c '\u'` returned 0; deleted-
  line census `git diff state/task-state.json | grep -c '^-[^-]'` must print 0 at each
  commit.

## Deviations disclosed

- The `tasks/KANBAN.md` row was pre-stocked by the planner (2026-12-28 01:15) already
  carrying board id `t_bac376bd`; the ceremony therefore updates the planner's row at
  close instead of creating one.
- No other deviations: ROADMAP entry + `execution_scope.optional_tasks` pairing +
  task-state record + notes contract all ship (precedent a4da8ba7).

## Resume recipe (only if a run dies mid-card)

1. `git log --oneline -3` — if the `chore(ledger)` ceremony commit exists, skip step 2.
2. Ceremony: ROADMAP entry (append before `execution_scope:`), `optional_tasks` insert,
   task-state record (status ready), this file, KANBAN row already stocked.
3. Add the five blocked records via the json round-trip + decision docs (content above).
4. Re-run validator + pin with `.venv/bin/python`, bank logs, close per the board body.
