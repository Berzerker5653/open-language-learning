/**
 * APP-SPLIT-003M: the placement wiring slice, moved out of App() without
 * behavior change. App.tsx still owns every hook and all placement state;
 * this module owns the K-15 placement diagnosis bodies - openPlacement (plan
 * + first task + the U05 coverage pass), answerPlacement (graded answer on
 * the shared session id) and nextPlacement (advance + next task fetch). The
 * deps object is built once per render in App() at the EARLIEST point where
 * every referenced binding is in scope (the 003C rule) and passed at each
 * wrapper call site, so reads keep the exact old timing. Thin App-side
 * wrappers keep every JSX and openMode call site unchanged. detectInvoke and
 * errorMessage are module imports, not deps; the bodies call detectInvoke()
 * themselves exactly as before. No dep is read only in a type position
 * EXCEPT placementItems in runOpenPlacement (the `as typeof placementItems`
 * cast) - that one is still destructured with the cast kept plain and an
 * eslint-disable riding INSIDE the destructure block above the specifier
 * (the recorded 003J trap). Same pattern as APP-SPLIT-003A..L.
 */
import type { PracticeTaskView } from "../practice";
import { detectInvoke, errorMessage } from "./primitives";

/** Mirrors App's inline placementItems useState type (App keeps its own). */
export type PlacementItem = {
  assessment_id: string;
  goal_id: string;
  content_id: string;
  modality: string;
};

/** Mirrors App's inline placementCoverage useState type (U05: planned rows
 *  plus honest abstentions with machine-readable reasons). */
export type PlacementCoverageRow = {
  assessment_id: string;
  goal_id: string;
  status: string;
  reason?: string;
};

/** Every dependency of the placement wiring slice: plain render values +
 *  setters + the App-owned session-id callback (no hooks). Mirrors exactly
 *  what the old inline closures in App() captured. */
export interface PlacementWiringDeps {
  activeSessionId: () => string;
  placementIdx: number;
  placementItems: PlacementItem[];
  profileId: string | null;
  setPlacementCorrect: (v: boolean) => void;
  setPlacementCorrectChoice: (v: string) => void;
  setPlacementCoverage: (v: PlacementCoverageRow[]) => void;
  setPlacementError: (v: string | null) => void;
  setPlacementFinished: (v: boolean) => void;
  setPlacementGraded: (v: boolean) => void;
  // updater form used by answerPlacement: setPlacementHits((c) => c + 1)
  setPlacementHits: {
    (v: number): void;
    (updater: (prev: number) => number): void;
  };
  setPlacementIdx: (v: number) => void;
  setPlacementItems: (v: PlacementItem[]) => void;
  setPlacementLoading: (v: boolean) => void;
  setPlacementTask: (v: PracticeTaskView | null) => void;
  setRoute: (v: "placement") => void;
}

export async function runOpenPlacement(deps: PlacementWiringDeps): Promise<void> {
  const {
    // eslint-disable-next-line @typescript-eslint/no-unused-vars
    placementItems,
    profileId,
    setPlacementCoverage,
    setPlacementError,
    setPlacementFinished,
    setPlacementGraded,
    setPlacementHits,
    setPlacementIdx,
    setPlacementItems,
    setPlacementLoading,
    setPlacementTask,
    setRoute,
  } = deps;
  setRoute("placement");
  setPlacementFinished(false);
  setPlacementGraded(false);
  setPlacementHits(0);
  setPlacementError(null);
  setPlacementCoverage([]);
  const inv = detectInvoke();
  if (!inv || !profileId) return;
  // FEEL-LOADING-001: plan + first task are two round trips; the Start
  // button disables while they run so a double tap cannot double-submit.
  setPlacementLoading(true);
  try {
    const planned = (await inv("placement_plan", { profileId })) as typeof placementItems;
    const seq = planned.flatMap((p) => [p, p]);
    setPlacementItems(seq);
    setPlacementIdx(0);
    const first = seq[0];
    if (first) {
      setPlacementTask(
        (await inv("practice_task", {
          profileId,
          contentId: first.content_id,
          modality: first.modality,
          revealReading: false,
        })) as PracticeTaskView,
      );
    } else {
      setPlacementTask(null);
      setPlacementFinished(true);
    }
  } catch (e) {
    setPlacementError(errorMessage(e));
  }
  // U05: the coverage pass is presentation, not the run — a failure here
  // leaves the questions alone and simply says nothing extra.
  try {
    setPlacementCoverage(
      (await inv("placement_coverage", { profileId })) as {
        assessment_id: string;
        goal_id: string;
        status: string;
        reason?: string;
      }[],
    );
  } catch {
    setPlacementCoverage([]);
  } finally {
    setPlacementLoading(false);
  }
}

export async function runAnswerPlacement(deps: PlacementWiringDeps, index: number): Promise<void> {
  const {
    activeSessionId,
    placementIdx,
    placementItems,
    profileId,
    setPlacementCorrect,
    setPlacementCorrectChoice,
    setPlacementError,
    setPlacementGraded,
    setPlacementHits,
  } = deps;
  const inv = detectInvoke();
  const item = placementItems[placementIdx];
  if (!inv || !profileId || !item) return;
  try {
    const g = (await inv("placement_submit", {
      profileId,
      assessmentId: item.assessment_id,
      contentId: item.content_id,
      modality: item.modality,
      choiceIndex: index,
      sessionId: activeSessionId(),
    })) as { correct: boolean; correct_choice: string };
    if (g.correct) setPlacementHits((c) => c + 1);
    setPlacementCorrect(g.correct);
    setPlacementCorrectChoice(g.correct_choice);
    setPlacementGraded(true);
  } catch (e) {
    setPlacementError(errorMessage(e));
  }
}

export async function runNextPlacement(deps: PlacementWiringDeps): Promise<void> {
  const {
    placementIdx,
    placementItems,
    profileId,
    setPlacementError,
    setPlacementFinished,
    setPlacementGraded,
    setPlacementIdx,
    setPlacementTask,
  } = deps;
  const inv = detectInvoke();
  const next = placementIdx + 1;
  setPlacementGraded(false);
  if (next >= placementItems.length) {
    setPlacementFinished(true);
    setPlacementTask(null);
    return;
  }
  const item = placementItems[next];
  if (!item) {
    setPlacementFinished(true);
    setPlacementTask(null);
    return;
  }
  setPlacementIdx(next);
  if (!inv || !profileId) return;
  try {
    setPlacementTask(
      (await inv("practice_task", {
        profileId,
        contentId: item.content_id,
        modality: item.modality,
        revealReading: false,
      })) as PracticeTaskView,
    );
  } catch (e) {
    setPlacementError(errorMessage(e));
  }
}
