/**
 * APP-SPLIT-003L: the progress+writing wiring slice, moved out of App()
 * without behavior change. App.tsx still owns every hook and all progress /
 * writing state; this module owns the bodies of the two hub surfaces —
 * openProgress (the capability-page read ladder with its per-fact
 * abstentions) and the WRITE-001 typed-writing trio (openWriting task fetch,
 * showWritingHint scaffold reveal, submitWriting graded submit). The deps
 * object is built once per render in App() at the EARLIEST point where every
 * referenced binding is in scope (the 003C rule) and passed at each wrapper
 * call site, so reads keep the exact old timing. Thin App-side wrappers keep
 * every JSX and openMode call site unchanged. Same pattern as
 * APP-SPLIT-003A..K.
 */
import { type GoalCard, type LearningFacts, type ProgressRow } from "../home";
import type { MemoryStats } from "../memory-stats";
import type { WritingMeters } from "../free-writing";
import type { WritingTaskView } from "../writing";
import type { FormErrorOfferView } from "../error-review";
import type { Invoke } from "./primitives";
import { errorMessage } from "./primitives";

/** The WRITE-001 hint scaffold: element type of App's writingScaffold state,
 *  mirrored structurally (App keeps its inline useState type). */
export type WritingScaffold = {
  reading?: string;
  romaji?: string;
};

/** Every dependency of the progress+writing wiring slice: plain render
 *  values + setters + App-owned callbacks (no hooks). Mirrors exactly what
 *  the old inline closures in App() captured. errorMessage is a module
 *  import, not a dep; no dep of this slice is read only in a type position —
 *  the 003J typeof-cast trap does not arise. */
export interface ProgressWritingWiringDeps {
  activeSessionId: () => string;
  inv: Invoke | null;
  profileId: string | null;
  setFwMeters: (v: WritingMeters | null) => void;
  setGoals: (v: GoalCard[]) => void;
  setLearningFacts: (v: LearningFacts | null) => void;
  setMemoryStats: (v: MemoryStats | null) => void;
  setProgress: (v: ProgressRow[]) => void;
  setProgressError: (v: string | null) => void;
  setProgressLoading: (v: boolean) => void;
  setRoute: (v: "progress" | "writing") => void;
  setWritingCorrect: (v: boolean) => void;
  setWritingDraft: (v: string) => void;
  setWritingError: (v: string | null) => void;
  setWritingExpected: (v: string) => void;
  setWritingGraded: (v: boolean) => void;
  setWritingHintKind: (v: "reading" | "romaji" | null) => void;
  setWritingLoaded: (v: boolean) => void;
  setWritingOffer: (v: FormErrorOfferView | null) => void;
  setWritingScaffold: (v: WritingScaffold) => void;
  // updater form used by showWritingHint: setWritingTask((prev) => ...)
  setWritingTask: {
    (v: WritingTaskView | null): void;
    (updater: (prev: WritingTaskView | null) => WritingTaskView | null): void;
  };
  setWritingUsedHint: (v: boolean) => void;
  writingDraft: string;
  writingHintKind: "reading" | "romaji" | null;
  writingScaffold: WritingScaffold;
  writingTask: WritingTaskView | null;
  writingUsedHint: boolean;
}

// APP-SPLIT-003B: the export/restore/delete/switch handler bodies live
// in ./app/settings-wiring (runProfileExport, runRestorePreview,
// runRestoreConfirm, runProfileDelete, runProfileSwitch) — pure move,
// zero behavior change; App() passes `settingsWiringDeps` at each
// call site below.
export async function runOpenProgress(deps: ProgressWritingWiringDeps): Promise<void> {
  const {
    inv,
    profileId,
    setFwMeters,
    setGoals,
    setLearningFacts,
    setMemoryStats,
    setProgress,
    setProgressError,
    setProgressLoading,
    setRoute,
  } = deps;

  setRoute("progress");
  setProgressError(null);
  if (inv && profileId) {
    setProgressLoading(true);
    try {
      setProgress((await inv("progress_summary", { profileId })) as ProgressRow[]);
      setGoals((await inv("goal_map", { profileId })) as GoalCard[]);
      try {
        setMemoryStats((await inv("memory_stats", { profileId })) as MemoryStats);
      } catch {
        setMemoryStats(null);
      }
      // WARM-MOMENTS-001: a gentle-facts read failure degrades ONLY the
      // gentle facts — the capability page itself stays honest and whole.
      try {
        setLearningFacts((await inv("learning_facts", { profileId })) as LearningFacts);
      } catch {
        setLearningFacts(null);
      }
      // WRITE-PRACTICE-001: the free-writing accumulation meters ride the
      // same read; a failed read keeps them null and the strip abstains.
      try {
        setFwMeters((await inv("writing_meters", { profileId })) as WritingMeters);
      } catch {
        setFwMeters(null);
      }
    } catch (e) {
      // An honest alert, never an empty "no progress yet" claim: the data
      // may exist; the read is what failed.
      setProgressError(errorMessage(e, "Progress could not be loaded"));
    } finally {
      setProgressLoading(false);
    }
  }
}

// WRITE-001: typed production-writing practice. Grading and evidence
// recording happen natively; hints are scaffolds recorded as support.
export async function runOpenWriting(deps: ProgressWritingWiringDeps): Promise<void> {
  const {
    inv,
    profileId,
    setRoute,
    setWritingDraft,
    setWritingError,
    setWritingExpected,
    setWritingGraded,
    setWritingHintKind,
    setWritingLoaded,
    setWritingOffer,
    setWritingScaffold,
    setWritingTask,
    setWritingUsedHint,
  } = deps;

  setRoute("writing");
  setWritingError(null);
  setWritingLoaded(false);
  setWritingDraft("");
  setWritingGraded(false);
  setWritingExpected("");
  setWritingOffer(null);
  setWritingScaffold({});
  setWritingUsedHint(false);
  setWritingHintKind(null);
  if (inv && profileId) {
    try {
      const t = (await inv("writing_task", { profileId })) as {
        item_id: string;
        prompt_text: string;
        answer_reading: string | null;
        answer_romaji: string | null;
      } | null;
      if (t) {
        setWritingTask({ item_id: t.item_id, prompt_text: t.prompt_text });
        setWritingScaffold({
          reading: t.answer_reading ?? undefined,
          romaji: t.answer_romaji ?? undefined,
        });
      } else {
        setWritingTask(null);
      }
      setWritingLoaded(true);
    } catch (e) {
      setWritingTask(null);
      setWritingError(errorMessage(e));
    }
  } else {
    setWritingTask(null);
  }
}

export function runShowWritingHint(
  deps: ProgressWritingWiringDeps,
  kind: "reading" | "romaji",
): void {
  const { setWritingHintKind, setWritingTask, setWritingUsedHint, writingScaffold } = deps;

  setWritingUsedHint(true);
  setWritingHintKind(kind);
  setWritingTask((prev) =>
    prev
      ? {
          ...prev,
          reading_hint: kind === "reading" ? writingScaffold.reading : prev.reading_hint,
          romaji_hint: kind === "romaji" ? writingScaffold.romaji : prev.romaji_hint,
        }
      : prev,
  );
}

export async function runSubmitWriting(deps: ProgressWritingWiringDeps): Promise<void> {
  const {
    activeSessionId,
    inv,
    profileId,
    setWritingCorrect,
    setWritingError,
    setWritingExpected,
    setWritingGraded,
    setWritingOffer,
    writingDraft,
    writingHintKind,
    writingTask,
    writingUsedHint,
  } = deps;

  if (!writingTask) return;
  setWritingError(null);
  if (inv && profileId) {
    try {
      const grade = (await inv("writing_submit", {
        profileId,
        itemId: writingTask.item_id,
        answer: writingDraft,
        usedHint: writingUsedHint,
        hintKind: writingHintKind,
        sessionId: activeSessionId(),
      })) as { correct: boolean; expected?: string; offer?: FormErrorOfferView };
      setWritingCorrect(grade.correct);
      setWritingExpected(grade.correct ? "" : (grade.expected ?? ""));
      // FIX-ERR-SRS-LOOP-001-2 (D3): the offer rides the verdict but
      // schedules nothing — it renders as an explicit choice the learner
      // can take or leave.
      setWritingOffer(grade.correct ? null : (grade.offer ?? null));
      setWritingGraded(true);
    } catch (e) {
      setWritingError(errorMessage(e));
    }
  }
}
