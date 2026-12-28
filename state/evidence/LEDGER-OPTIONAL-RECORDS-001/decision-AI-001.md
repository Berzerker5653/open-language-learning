# AI-001 — adjudication 2026-12-28 (LEDGER-OPTIONAL-RECORDS-001)

**Decision: blocked (parked roadmap intention, never owner-scoped). attempts 0.**

ROADMAP (`tasks/ROADMAP.yaml`, card `AI-001`, milestone M8, P1,
`required_for_desktop_1_0: false`): "Optional constrained AI conversation/explanation
provider". Dependencies `JA-A2-002` (done) and `ARCH-001` (done), so nothing technical
gates it — it is simply unscoped.

Why not `ready`: the ROADMAP `selection_policy` line states optional work "needs
explicit owner scope"; no owner grant for an AI-provider feature exists anywhere in
`tasks/KANBAN.md` or the task-state notes, and no agent work has ever started
(attempts 0). A `ready` record would make docs/15 derivation report it eligible for
dispatch, which would be invented forward motion — the exact failure mode the
PLAT-001 record of 2026-10-15 documents ("previously ROADMAP-only, so docs/15
derivation reported it ready").

True state: post-1.0 optional capability, parked until the owner scopes it. If the
owner ever grants it, flip to ready and increment nothing — the acceptance bullets stay
valid as written.
