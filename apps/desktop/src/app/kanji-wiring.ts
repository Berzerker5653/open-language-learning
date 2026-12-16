/**
 * APP-SPLIT-003N: the kanji wiring slice, moved out of App() without
 * behavior change. App.tsx still owns every hook and all kanji state;
 * this module owns the K-16 kanji drill bodies - openKanji (route + clear
 * + card-list fetch), startKanji (meaning task), chooseKanji (graded
 * answer on the shared session id) and nextKanji (stage advance + reading
 * task + list refresh). The deps object is built once per render in App()
 * at the EARLIEST point where every referenced binding is in scope (the
 * 003C rule) and passed at each wrapper call site, so reads keep the exact
 * old timing. Thin App-side wrappers keep every JSX and openMode call site
 * unchanged. detectInvoke and errorMessage are module imports, not deps;
 * the bodies call detectInvoke() themselves exactly as before. No dep is
 * read only in a type position EXCEPT kanjiCards in runOpenKanji and
 * runNextKanji (the `as typeof kanjiCards` casts) - both are still
 * destructured with the cast kept plain and an eslint-disable riding
 * INSIDE the destructure block above the specifier (the recorded 003J
 * trap). Same pattern as APP-SPLIT-003A..M.
 */
import type { PracticeTaskView } from "../practice";
import { detectInvoke, errorMessage } from "./primitives";

/** Mirrors App's inline kanjiCards useState type (App keeps its own). */
export type KanjiCardItem = {
  id: string;
  character: string;
  radicals: string[];
  mnemonic: string | null;
  status: string;
  meaning_due: string | null;
  reading_due: string | null;
};

/** Every dependency of the kanji wiring slice: plain render values +
 *  setters + the App-owned session-id callback (no hooks). Mirrors exactly
 *  what the old inline closures in App() captured. */
export interface KanjiWiringDeps {
  activeSessionId: () => string;
  kanjiActive: KanjiCardItem | null;
  kanjiCards: KanjiCardItem[];
  kanjiStage: "meaning" | "reading" | null;
  profileId: string | null;
  setKanjiActive: (v: KanjiCardItem | null) => void;
  setKanjiCards: (v: KanjiCardItem[]) => void;
  setKanjiCorrect: (v: boolean) => void;
  setKanjiCorrectChoice: (v: string) => void;
  setKanjiError: (v: string | null) => void;
  setKanjiGraded: (v: boolean) => void;
  setKanjiStage: (v: "meaning" | "reading" | null) => void;
  setKanjiTask: (v: PracticeTaskView | null) => void;
  setRoute: (v: "kanji") => void;
}

export async function runOpenKanji(deps: KanjiWiringDeps): Promise<void> {
  const {
    // eslint-disable-next-line @typescript-eslint/no-unused-vars
    kanjiCards,
    profileId,
    setKanjiActive,
    setKanjiCards,
    setKanjiError,
    setKanjiStage,
    setKanjiTask,
    setRoute,
  } = deps;
  setRoute("kanji");
  setKanjiActive(null);
  setKanjiStage(null);
  setKanjiTask(null);
  setKanjiError(null);
  const inv = detectInvoke();
  if (!inv || !profileId) return;
  try {
    setKanjiCards((await inv("kanji_list", { profileId })) as typeof kanjiCards);
  } catch (e) {
    setKanjiError(errorMessage(e));
  }
}

export async function runStartKanji(deps: KanjiWiringDeps, card: KanjiCardItem): Promise<void> {
  const { profileId, setKanjiActive, setKanjiError, setKanjiGraded, setKanjiStage, setKanjiTask } =
    deps;
  const inv = detectInvoke();
  if (!inv || !profileId) return;
  setKanjiActive(card);
  setKanjiStage("meaning");
  setKanjiGraded(false);
  setKanjiError(null);
  try {
    setKanjiTask(
      (await inv("practice_task", {
        profileId,
        contentId: card.id,
        modality: "recall-meaning",
        revealReading: false,
      })) as PracticeTaskView,
    );
  } catch (e) {
    setKanjiTask(null);
    setKanjiError(errorMessage(e));
  }
}

export async function runChooseKanji(deps: KanjiWiringDeps, index: number): Promise<void> {
  const {
    activeSessionId,
    kanjiActive,
    kanjiStage,
    profileId,
    setKanjiCorrect,
    setKanjiCorrectChoice,
    setKanjiError,
    setKanjiGraded,
  } = deps;
  const inv = detectInvoke();
  if (!inv || !profileId || !kanjiActive || !kanjiStage) return;
  try {
    const g = (await inv("practice_submit", {
      profileId,
      contentId: kanjiActive.id,
      modality: kanjiStage === "meaning" ? "recall-meaning" : "orthography-recognition",
      choiceIndex: index,
      revealReading: false,
      sessionId: activeSessionId(),
    })) as { correct: boolean; correct_choice: string };
    setKanjiCorrect(g.correct);
    setKanjiCorrectChoice(g.correct_choice);
    setKanjiGraded(true);
  } catch (e) {
    setKanjiError(errorMessage(e));
  }
}

export async function runNextKanji(deps: KanjiWiringDeps): Promise<void> {
  const {
    kanjiActive,
    // eslint-disable-next-line @typescript-eslint/no-unused-vars
    kanjiCards,
    kanjiStage,
    profileId,
    setKanjiActive,
    setKanjiCards,
    setKanjiError,
    setKanjiGraded,
    setKanjiStage,
    setKanjiTask,
  } = deps;
  const inv = detectInvoke();
  if (!inv || !profileId || !kanjiActive) return;
  setKanjiGraded(false);
  if (kanjiStage === "meaning") {
    setKanjiStage("reading");
    try {
      setKanjiTask(
        (await inv("practice_task", {
          profileId,
          contentId: kanjiActive.id,
          modality: "orthography-recognition",
          revealReading: false,
        })) as PracticeTaskView,
      );
    } catch (e) {
      setKanjiTask(null);
      setKanjiError(errorMessage(e));
    }
    return;
  }
  setKanjiActive(null);
  setKanjiStage(null);
  setKanjiTask(null);
  try {
    setKanjiCards((await inv("kanji_list", { profileId })) as typeof kanjiCards);
  } catch (e) {
    setKanjiError(errorMessage(e));
  }
}
