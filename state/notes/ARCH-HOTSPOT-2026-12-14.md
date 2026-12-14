# ARCH-HOTSPOT-2026-12-14 — planner 4c architecture hygiene pass

1. Rank churn over 14 days: `git log --name-only --since='14 days'` over product files
   under `apps/`, `packages/`, `data-server/` (their tests included); exclude `state/`,
   `docs/`, `languages/` data churn, `node_modules/`, `target/`, `dist/`. Record the
   ranking table in `state/evidence/ARCH-HOTSPOT-2026-12-14/gates.log`.
2. Ownership guard: `App.tsx` is owned by the APP-SPLIT-003 slice ladder
   (`APP-SPLIT-003I` is on the board) — skip it. `lib.rs` stays the known shared-tree
   giant; do not attempt a Rust split in this card.
3. Pick ONE duplication/entanglement hotspot with a small behavior-preserving diff —
   precedents: the byte-identical `UnitPathNode` fixture dedup (`2f0d7c4b`, this same
   4c lane on 2026-12-03) or the styles.css state-block duplicates carried as residuals
   from that pass (those require the pin-repin discipline from lts-concurrent-lane-commits:
   grep the test tree for the superseded selectors and re-pin in the SAME commit, never
   weaken a pin). If nothing fits a small diff, file it as a note with a concrete
   follow-up card suggestion instead — an honest note passes this card.
4. Lane gates for whatever is touched: FE tier (`npx tsc --noEmit`, `npx vitest run`);
   cargo gates only if a Rust file is touched (fmt + scoped clippy/test). If the diff
   cannot be made green in budget, hand the tree back uncommitted with the measured
   reason in the evidence log.
5. Ledger close (task-state flip + KANBAN row) and board complete naming the shas.
   No publish, no tag. Harness-adjacent edits only if the hotspot itself is harness.
