# ADV-001 — adjudication 2026-12-28 (LEDGER-OPTIONAL-RECORDS-001)

**Decision: blocked (owner-parked Japanese frontier + dependency-blocked). attempts 0.**

ROADMAP (`tasks/ROADMAP.yaml`, card `ADV-001`, milestone M11, P1,
`required_for_desktop_1_0: false`): "Plan and extend Japanese C1/C2-capable content
architecture". Its dependency `REL-001` is `blocked` in `state/task-state.json` (the
1.0 release-candidate gate).

Harder constraint: ADV-001 is **named by id inside the owner Japanese-PARK directive of
2026-12-15** — `tasks/KANBAN.md` owner-directive row: "Japanese pack PARKED; Russian
pack is the lock-in target ... Do NOT stock any JA card", and the suspended JA cadence
row: "do NOT stock `CONTENT-SUPPLY-JA-005` or any further JA card (supply, fixes,
**ADV-001 included**) until the owner explicitly resumes Japanese."

Why not `ready`: both would be a validator FAIL (REL-001 not done) and a directive
violation (the record would advertise dispatchable JA frontier work under an active
owner PARK).

True state: parked by owner directive 2026-12-15; un-park requires an explicit owner
resumption of Japanese, after which the REL-001 dependency still gates it. attempts 0.
