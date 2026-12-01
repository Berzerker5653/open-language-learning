# ARCH-HOTSPOT-002 — duplicate-selector audit, packages/ui/src/styles.css

Run: 2026-11-30. Method: comment-stripped brace-walk parse (media-query nesting
aware, keyframe selectors excluded). "Duplicate" = the exact same selector
string declared by 2+ rule bodies.

## Measured correction to the card premise

The card's named hotspots (.stepper 11x, .path-node 7x, .btn 7x, .seg-btn 5x,
.path-jump-to-pin 5x) are **variant selectors**, not duplicates: e.g. `.btn`
appears once bare and the rest are `.btn:disabled`, `.btn:hover:not(:disabled)`,
`.btn.choice--correct`, `.drill-choices .btn`, etc. That is normal component
CSS. The true exact-duplicate census is **10 groups** (414 rules total).

## Shipped this pass

- **`.field > label` (511/519) — (c) accidental duplication → CONSOLIDATED.**
  Two bare rules with disjoint properties (margin-top vs display/font block),
  no lane comment on either, no test pin. Merged into one rule; the
  `:first-of-type` override between them has higher specificity (0,2,1 vs
  0,1,1) so the merge is cascade-neutral. 742/742 vitest green after.

## Keep verdicts (9 remaining groups — all intentional, none dead)

1. **h1 / h2 / h3** (130 grouped base + per-level rules) — (a) intentional
   typography layering: grouped rule sets family/leading/margin, per-level
   rules set size/weight. Disjoint properties; standard pattern. Keep.
2. **`.stepper li`** (987 layout + 1021 `position: relative`) — (a) later lane
   (FEEL-ONBOARD-001) added the positioning anchor for the done-check/connector
   pseudo-elements; the lane comment sits above it. Keep.
3. **`.memory-cal-cell:focus-visible`** (2051 + hover-group) — (a) **pinned
   order**: the in-file comment states the standalone rule is declared BEFORE
   the combined hover/scale rule so progress-feel.test.tsx's rule-body pin
   reads the standalone body. Do NOT merge or reorder. Keep.
4. **`.path-node`** (2304 layout + 2971 entrance animation) — (a) motion-lane
   addition kept beside its keyframes block; disjoint properties. Keep +
   one-line comment added naming the complement.
5. **`.path-node--done .path-node-marker`** (2472 color + 2981 pop animation)
   — (a) same motion-lane pattern. Keep + comment added.
6. **`.tab`** (media 44rem + media 24rem) — (a) two breakpoints, deliberate
   responsive cascade. Keep.
7. **`.input-mode-bubble__button`** (media 44rem + prefers-color-scheme:dark)
   — (a) phone touch-target sizing vs dark shadow; different media features.
   Keep.

## For a future pass

Nothing left is provably dead. If the file ever grows a linter (stylelint
`no-duplicate-selectors`), groups 1-7 above need `/* stylelint-disable */`
allow-listing or config exceptions; groups 4-5 are the only ones a naive
consolidator would be tempted to merge, and merging them would separate the
animations from their keyframes sections.

## Gate evidence

state/evidence/ARCH-HOTSPOT-002/gates.log — line counts 3405→3406 (merge −4,
keep-comments +4, net +1... actual: −3 merge +4 comments = +1), census 10→9
groups / 414→413 rules, `npx tsc --noEmit` exit 0 (apps/desktop + packages/ui),
`npx vitest run` 86 files / 742 tests passed. No style-lint script exists in
apps/desktop/package.json or packages/ui/package.json.
