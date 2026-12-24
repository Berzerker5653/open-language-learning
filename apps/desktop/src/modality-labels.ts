/**
 * The modality label closure: which modalities have typed practice runners
 * and what the learner calls them, plus the human-label lookup every
 * learner-facing surface renders. Pure move out of home.tsx by
 * ARCH-HOTSPOT-2026-12-24 (import-cycle disentangle of
 * goal-map/home/path-view; the banked 12-23 move-into-goal-map recipe
 * measured infeasible - RUNNABLE_MODALITIES is an App-level verb contract
 * with external consumers) - the moved bodies are byte-identical (proof
 * runner + negative control in state/evidence/ARCH-HOTSPOT-2026-12-24/);
 * home.tsx re-exports RUNNABLE_MODALITIES so every existing `./home`
 * import site stays unchanged.
 */

/**
 * D2: every modality the engine has a typed practice runner for must be
 * startable from the plan list, or the training the plan schedules is
 * unreachable. Keep in step with the `matches!` guard in `practice_build`
 * (apps/desktop/src-tauri/src/lib.rs); the verb is what the learner will
 * actually do, so the button says so instead of a generic "Start".
 */
export const RUNNABLE_MODALITIES: Record<string, string> = {
  "recall-meaning": "Recall",
  "comprehension-listening": "Listen",
  "phonological-discrimination": "Hear the difference",
  "orthography-recognition": "Recognize the script",
  "production-writing": "Write it",
  "orthographic-encoding": "Type what you hear",
  // RU-MODALITY-PRACTICE-001: mirrors the gate's speaking pass — the
  // guided-speaking runner is startable, but formative only: its card
  // offers speak-along, never a score, submit, or mastery.
  "production-speaking": "Say it aloud",
};

/**
 * UI-HYGIENE-001 (market audit U2): engine dimension names are
 * implementation vocabulary; every learner-facing surface shows a human
 * label. An unrecognised dimension is still readable — the kebab is
 * spaced out rather than shown as a token, so a pack can never put raw
 * jargon on screen by naming a modality we have not met.
 */
const MODALITY_LABELS: Record<string, string> = {
  ...RUNNABLE_MODALITIES,
  "comprehension-reading": "Reading",
  "recall-form": "Recall the form",
  listening: "Listening",
  speaking: "Speaking",
  reading: "Reading",
  writing: "Writing",
  interaction: "Interaction",
};

export function modalityLabel(modality: string): string {
  return MODALITY_LABELS[modality.trim().toLowerCase()] ?? modality.replace(/[-_]/g, " ");
}
