/**
 * SPLIT-REACT-SURFACES-001-B (review §5 phase 2): the shared chrome of the
 * route views — the pieces the route ternary copy-pasted, folded into one
 * module. AudioNotice renders the status paragraph the three capture routes
 * shared (×3 copy-paste); PRACTICE_MODE_ROUTES is the route set behind the
 * Practice nav tab (folded from the 11-term `route === …` chain). Rendered
 * output stays pinned by the a11y/session-chrome tests and the journeys —
 * nothing here changes what the learner sees.
 *
 * ARCH-HOTSPOT-2026-12-19: AudioNotice is now a named re-export of the shared
 * feedback.tsx NoticeLine — the identical `<p role="status" className="notice">`
 * expression has one implementation; the audio-semantics name stays stable for
 * the capture-route call sites.
 */

/** The routes the Practice nav tab lights for. Same membership as the
 *  ternary chain it replaces, one named set. */
export const PRACTICE_MODE_ROUTES = new Set<string>([
  "hub",
  "pronunciation",
  "dictation",
  "free-speaking",
  "writing",
  "free-writing",
  "scenarios",
  "shadowing",
  "reading",
  "kanji",
  "placement",
]);

/** The audio status paragraph the capture routes shared: role=status +
 *  className="notice" pinned; a falsy message renders nothing — same output
 *  as the old inline `audioMsg &&` guard. One implementation lives in
 *  feedback.tsx (NoticeLine); this keeps the audio-semantics name. */
export { NoticeLine as AudioNotice } from "../feedback";
