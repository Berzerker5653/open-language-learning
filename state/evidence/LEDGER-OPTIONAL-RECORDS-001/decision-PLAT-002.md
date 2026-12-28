# PLAT-002 — adjudication 2026-12-28 (LEDGER-OPTIONAL-RECORDS-001)

**Decision: blocked (dependency-blocked + unscoped post-1.0 intention). attempts 0.**

ROADMAP (`tasks/ROADMAP.yaml`, card `PLAT-002`, milestone M10, P1,
`required_for_desktop_1_0: false`): "Android/iOS feasibility and implementation
milestone". Its only dependency `PLAT-001` is itself `blocked` in
`state/task-state.json`: Windows/macOS desktop parity, parked in-house indefinitely by
the owner 2026-11-06 ("no Windows/macOS hardware in the lab; community-report driven"),
and itself no longer gates desktop 1.0 (ADR-0039).

Why not `ready`: `ready` is validator-legal only when all ROADMAP dependencies are
done, and PLAT-001 is not done — so `ready` would be an instant FAIL, independent of
honesty. Beyond the validator, mobile work has never been owner-scoped and the
acceptance's own escape hatch ("If release quality is not yet feasible, exact blockers
become follow-up tasks without blocking desktop 1.0") has never been exercised: nobody
has even run the feasibility pass.

True state: post-desktop-1.0 optional milestone, gated behind the desktop-platforms
milestone it inherits from. attempts 0 — never attempted.
