# FIX-TOUCH-HOVER-LATCH-001 — hover-latch fix + dead CSS + icon theming batch (review §6)

Board card: t_9a9955b3. Contract: state/notes/PROGRAM-REVIEW-2026-12-15.md §6
("UI polish batch", Wave A subset). CSS-only batch in `packages/ui/src/styles.css`;
no component tsx changes, no pack content, no harness.tsx / journeys.

## What shipped (all six items)

(a) **Hover guard.** All 11 hover rules (the review's "12 :hover lines" includes
one prose mention inside the FEEL-GLOBAL-001 comment, which was reworded) now
live in ONE `@media (hover: hover)` block placed at the site of the former
first hover rule (the header-nav rule, sheet ~line 289). Placement rationale:
every tie-sensitive non-hover rule — all 17 `:active` rules, `.tab[aria-current]`,
`.seg-btn[aria-pressed]`, `.input-mode-bubble__button[aria-pressed]` — sits
AFTER the guard, so every same-specificity source-order tie resolves exactly as
before (measured pair-by-pair; the guard placement is behavior-preserving by
construction). `.memory-cal-cell:hover` + `:focus-visible` combo rule was
SPLIT: the hover half moved into the guard; a second unguarded
`:focus-visible { transform: scale(1.15) }` stays where the combo lived so the
keyboard scale survives and the ring rule at the original site remains the
FIRST `:focus-visible` match (the rule-body pin convention documented there).

(b) **Tap-highlight reset.** `-webkit-tap-highlight-color: transparent` on
`.btn, .tab, .seg-btn, .contents-chip` + the `:active`-drawing `path-*`
controls (`.path-section-toggle, .path-next-up, .path-later-units,
.path-jump-to-pin, .path-node, .path-node-start, .path-node-capstone-start`).
NOT expanded beyond the card's list: `.card:active` and `.profile-card:active`
also draw pressed states — deferred to planner judgment (see gates.log note).

(c) **Dead rules deleted** (verified zero live references repo-wide over
apps/packages/tools/scripts, excluding build artifacts): `.badge--mono`
(+ its UI-HYGIENE-001 comment), `.pack-posture-badge`, `.notice-line`,
`.plan-due-budget` (+ its U6 comment). `.progress-zero-ring` left untouched —
test-only with a self-acknowledged comment; re-pointing the progress-feel pin
is a separate judgment call NOT taken here.

(d) **`.session-summary` / `.session-panel` merged** into one selector list
(byte-identical blocks; the sheet's ARCH-HOTSPOT convention).

(e) **Chevron theming.**
- `details.prose-note > summary::before` (disclosure): mask-image +
  background-color: currentColor (with `-webkit-mask-*` twins for webkitgtk).
  Exactly the review's recipe; theme- and forced-colors-safe.
- `select` (557): **documented deviation** — the mask recipe is not
  implementable on a `<select>`: `mask-image` masks the element's ENTIRE
  rendered result (text + border included), selects cannot host
  `::before/::after`, and a `label:has(> select)::after` hook cannot track the
  select's box because desktop selects shrink to intrinsic width. (A wrapper
  element WOULD make it possible but requires a tsx change, which the card
  forbids.) Implemented instead: the same 12×8 chevron drawn as two 45°
  `currentColor` linear-gradient bands on the select's own background — the
  only currentColor recipe that survives on a content element. Visually
  verified by real headless-Chrome renders before/after
  (state/evidence/FIX-TOUCH-HOVER-LATCH-001/chevron-{before,after}.png): the
  OLD data-URI actually rendered as a giant teal arrow filling the select's
  height (an SVG with only a viewBox auto-sizes to the background area), so
  the new chevron is also a strict visual improvement. Disabled selects no
  longer show a hardcoded teal stroke.

(f) **Orphan dark-theme rule deleted** (the `@media (prefers-color-scheme:
dark)` box-shadow override on `.input-mode-bubble__button` — the palette is
light-only by owner convention).

## Test-pin bookkeeping (same commit; mandated by the CSS changes, not weakening)

- `button-affordance.test.ts` `ruleBody`: column-0-only anchor → `^\s*`
  (media-indented) — the repo's own documented convention
  (motion-contract.test.ts); all its assertions unchanged.
- `drill-feel.test.ts`: the two-per-selector session pins → one pin reading
  the merged selector.
- `settings-feel.test.tsx`: the two `background-image: url(data:...)` chevron
  pins → the new contracts (gradient + currentColor on select; mask-image +
  background-color: currentColor on the disclosure), rotation pin untouched.

## Gates (see state/evidence/FIX-TOUCH-HOVER-LATCH-001/)

- `hover_guard_check.py` (kept in the evidence dir): 0 unguarded `:hover`
  lines, 0 hex-stroke data-URIs — exit 0.
- prettier --check (all touched files) green; `tsc --noEmit` exit 0;
  full vitest suite 87 files / 746 tests green.
- `path-motion-capture` re-run: result lines BYTE-IDENTICAL to a pristine-HEAD
  baseline built in the same session (stash cycle) — 10 PASS / 1 FAIL + nav
  error in BOTH. The 2 reds are pre-existing harness/seed drift at main
  (harness last green 2026-11-23; not wired into CI), attributed honestly and
  filed as follow-up board card **t_0ed59bcb**
  (FIX-PATH-MOTION-CAPTURE-REPIN-001). No gate was weakened or edited here.
