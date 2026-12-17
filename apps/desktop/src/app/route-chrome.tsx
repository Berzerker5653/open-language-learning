/**
 * SPLIT-REACT-SURFACES-001-B (review §5 phase 2): the shared chrome of the
 * route views — the pieces the route ternary copy-pasted, folded into one
 * module. AudioNotice renders the status paragraph the three capture routes
 * shared (×3 copy-paste); PRACTICE_MODE_ROUTES is the route set behind the
 * Practice nav tab (folded from the 11-term `route === …` chain). Rendered
 * output stays pinned by the a11y/session-chrome tests and the journeys —
 * nothing here changes what the learner sees.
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
 *  className="notice" pinned; a falsy message renders nothing — the old
 *  `audioMsg &&` guard becomes this check, same output. */
export function AudioNotice({ message }: { message: string | null }) {
  return message ? (
    <p role="status" className="notice">
      {message}
    </p>
  ) : null;
}
