# ARCH-HOTSPOT-2026-12-03

Planner 4c hygiene pass (board card t_7efadad1). Fixed, not filed: the
UnitPathNode default-node fixture duplicated byte-identically in
path-view.test.tsx, path-view-tap.test.tsx and home.test.tsx was extracted
to apps/desktop/src/path-node-fixture.ts (pathNodeFixture). Code `2f0d7c4b`,
gates + scan ranking + residual findings: `state/evidence/ARCH-HOTSPOT-2026-12-03/gates.log`.
No follow-up card needed for the fix itself; residuals 1-3 in gates.log are
planner material only if churn recurs.
