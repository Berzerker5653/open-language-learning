// ARCH-HOTSPOT-2026-12-03: the UnitPathNode fixture builder was duplicated
// byte-identically in path-view.test.tsx, path-view-tap.test.tsx and
// home.test.tsx (the churn hotspot from the 14-day duplication scan —
// UnitPathNode grew `kind`/`refs_*` fields and every copy had to be chased).
// One shared default node now lives here; tests spread their own overrides.
import type { UnitPathNode } from "./home";

export const pathNodeFixture = (over: Partial<UnitPathNode>): UnitPathNode => ({
  pack_id: "org.openlanguage.ru-ru.reference",
  // "unit-test-node" rather than a dotted pack-id shape: the learner-copy
  // audit scans this shared fixture builder (only *.test.* files are skipped)
  // and raw content tokens must never appear in non-skipped sources.
  unit_id: "unit-test-node",
  title: "Some unit",
  summary: "",
  band: "on-ramp",
  locked: false,
  done: false,
  current: false,
  review_due: false,
  due_count: 0,
  in_progress: false,
  refs_done: 0,
  refs_total: 4,
  unlock_hint: null,
  kind: "words",
  ...over,
});
