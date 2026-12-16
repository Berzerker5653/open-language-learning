/**
 * APP-SPLIT-003J: the story/reader wiring slice, moved out of App() without
 * behavior change. App.tsx still owns every hook and all reader state; this
 * module owns the bodies of the reader family — K-13 graded reading with the
 * READER-FLOW-001 word card and WORDCARD-OFFSCREEN-001 focus contract. The
 * deps object is built once per render in App() at the EARLIEST point where
 * every referenced binding is in scope (playBlobUrl only arrives from
 * ./app/capture-wiring), and the thin wrappers App keeps are hoisted
 * `function` declarations called only from JSX event handlers, openMode and
 * switchLearning — no boot effect reads this bundle, so there is no TDZ race
 * (the 003C rule). Same pattern as APP-SPLIT-003A..I.
 *
 * `playSentenceClip` stays the ONE story_audio playback path (ARCH-HOTSPOT):
 * the My-words drill calls it through the App-side wrapper in its own deps,
 * so the shared path is still shared after the move.
 */
import type { Dispatch, SetStateAction } from "react";
import type { Story, StorySummary, WordCardView } from "../reading";
import { audioFailureMessage } from "../speech-readiness";
import { detectInvoke, errorMessage } from "./primitives";

/** READER-FLOW-001: the open word card — which sentence, which raw token,
 *  the `word_card` answer (`card` null while loading) and the word-audio
 *  blob URL. App's useState literal infers exactly this shape. */
export interface StoryWordCardState {
  sentenceId: string;
  token: string;
  card: WordCardView | null;
  audioUrl: string | null;
}

/** Every dependency of the story/reader wiring slice: plain render values +
 *  setters + App-owned refs and callbacks (no hooks). Mirrors exactly what
 *  the old inline closures in App() captured. `storyList` and `storyActive`
 *  are read only inside the moved bodies' `as typeof …` casts — destructured
 *  plainly, because @typescript-eslint/no-unused-vars counts a type-position
 *  reference as a use (checked against the repo's eslint.config.js), so the
 *  casts keep the original `typeof X` bytes and the pure move is exact. */
export interface StoryWiringDeps {
  profileId: string | null;
  storyList: StorySummary[];
  storyActive: Story | null;
  storyWord: StoryWordCardState | null;
  storyWordGenRef: { current: { sentenceId: string; token: string } | null };
  storyWordAudioRef: { current: string | null };
  storyWordAnchorRef: { current: { el: HTMLElement | null; closing: boolean } };
  refreshMine: () => Promise<void>;
  playBlobUrl: (url: string, keepAlive?: boolean) => void;
  // Narrow setter over App's route union (mirrors scenario-wiring's shape).
  setRoute: (v: "reading") => void;
  setStoryList: (v: StorySummary[]) => void;
  setStoryActive: Dispatch<SetStateAction<Story | null>>;
  setStoryWord: Dispatch<SetStateAction<StoryWordCardState | null>>;
  setStoryError: (v: string | null) => void;
}

// K-13: graded reading — formative input practice. No scoring, no
// evidence; scaffolds fade by mastery natively, audio is media-first.
export async function runOpenReading(deps: StoryWiringDeps): Promise<void> {
  // storyList is read only in the `as typeof storyList` cast below — a
  // type-position read that typescript-eslint v8's no-unused-vars still
  // flags (it reports per-specifier on the multi-line destructure). The
  // directive rides inside the destructure block, entirely within the
  // proof carve's drop region, so no moved body line is affected.
  const {
    profileId,
    // eslint-disable-next-line @typescript-eslint/no-unused-vars -- read as typeof storyList below
    storyList,
    refreshMine,
    setRoute,
    setStoryList,
    setStoryActive,
    setStoryError,
  } = deps;

  setRoute("reading");
  setStoryActive(null);
  // Navigation drop, not a learner Close: never arms return-focus.
  runCloseStoryWordCard(deps, false);
  // WORD-STATE-COLORING-001: refresh the kept-words list so the in-text
  // word states (learning = mined) are honest at the moment the reader opens.
  void refreshMine();
  const inv = detectInvoke();
  if (!inv || !profileId) return;
  try {
    setStoryList((await inv("story_list", { profileId })) as typeof storyList);
    setStoryError(null);
  } catch (e) {
    setStoryError(errorMessage(e));
  }
}

export async function runOpenStory(deps: StoryWiringDeps, id: string): Promise<void> {
  // storyActive: type-position read only (the `as typeof storyActive` cast).
  // eslint-disable-next-line @typescript-eslint/no-unused-vars
  const { profileId, storyActive, setStoryActive, setStoryError } = deps;

  const inv = detectInvoke();
  if (!inv || !profileId) return;
  try {
    setStoryActive((await inv("story_view", { profileId, storyId: id })) as typeof storyActive);
    runCloseStoryWordCard(deps, false);
    setStoryError(null);
  } catch (e) {
    setStoryError(errorMessage(e));
  }
}

// ARCH-HOTSPOT-2026-11-27: ONE story_audio playback path. The reader
// (playStoryAudio) and the My-words drill (playMineContext) used to carry
// byte-identical copies of the fetch/decode/play block; only where the
// failure message lands differed, so that is all each caller supplies now.
export async function runPlaySentenceClip(
  deps: StoryWiringDeps,
  sentenceId: string,
  onError: (message: string) => void,
): Promise<void> {
  const { profileId, playBlobUrl } = deps;

  const inv = detectInvoke();
  if (!inv || !profileId) return;
  try {
    const a = (await inv("story_audio", { profileId, sentenceId })) as {
      wav_b64: string;
      source: string;
    };
    const bytes = Uint8Array.from(atob(a.wav_b64), (c) => c.charCodeAt(0));
    playBlobUrl(URL.createObjectURL(new Blob([bytes], { type: "audio/wav" })));
  } catch (e) {
    onError(audioFailureMessage(errorMessage(e)));
  }
}

export async function runPlayStoryAudio(deps: StoryWiringDeps, sentenceId: string): Promise<void> {
  const { setStoryError } = deps;

  await runPlaySentenceClip(deps, sentenceId, setStoryError);
}

// READER-FLOW-001: the word tap opens the card at that exact token.
// `word_card` carries the lookup (and the honest off-pack answer);
// `story_word_audio` answers whether the engine can slice that exact word
// form out of the sentence clip — when it misses, the card simply has no
// Play button, the app never guesses word audio.
export async function runOpenStoryWordCard(
  deps: StoryWiringDeps,
  sentenceId: string,
  token: string,
): Promise<void> {
  const {
    profileId,
    storyActive,
    storyWordGenRef,
    storyWordAudioRef,
    setStoryWord,
    setStoryError,
  } = deps;

  const inv = detectInvoke();
  // VOCAB-BUILDER-001: the tap records WHICH STORY it happened in —
  // no active story, no lookup call (the reader is the truth of the
  // story; the engine only shape-checks the id).
  const storyId = storyActive?.id;
  if (!inv || !profileId || !storyId) return;
  // The internal close supersedes an old card — deliberately NOT an
  // explicit close, so it never arms the return-focus (the anchor the
  // tap just captured belongs to the NEW card).
  runCloseStoryWordCard(deps, false);
  storyWordGenRef.current = { sentenceId, token };
  setStoryWord({ sentenceId, token, card: null, audioUrl: null });
  const current = () => {
    const gen = storyWordGenRef.current;
    return gen !== null && gen.sentenceId === sentenceId && gen.token === token;
  };
  try {
    const card = (await inv("word_card", {
      profileId,
      sentenceId,
      storyId,
      token,
    })) as WordCardView;
    if (current()) {
      setStoryWord((prev) => (prev ? { ...prev, card } : prev));
    }
  } catch (e) {
    if (current()) setStoryError(errorMessage(e));
  }
  try {
    const a = (await inv("story_word_audio", { profileId, sentenceId, token })) as {
      wav_b64: string;
      source: string;
    };
    const bytes = Uint8Array.from(atob(a.wav_b64), (c) => c.charCodeAt(0));
    const url = URL.createObjectURL(new Blob([bytes], { type: "audio/wav" }));
    if (current()) {
      storyWordAudioRef.current = url;
      setStoryWord((prev) => (prev ? { ...prev, audioUrl: url } : prev));
    } else {
      URL.revokeObjectURL(url);
    }
  } catch {
    // No audio for this word form: the card renders no Play button.
  }
}

export function runPlayStoryWordAudio(
  deps: StoryWiringDeps,
  sentenceId: string,
  token: string,
): void {
  const { storyWord, playBlobUrl } = deps;

  const wc = storyWord;
  if (wc && wc.sentenceId === sentenceId && wc.token === token && wc.audioUrl) {
    // Retained: the clip belongs to the open card, not to one playback;
    // `closeStoryWordCard` releases the URL (R14 one-shot rules do not
    // own a URL this screen keeps for replays).
    playBlobUrl(wc.audioUrl, true);
  }
}

export function runCloseStoryWordCard(deps: StoryWiringDeps, explicit = true): void {
  const { storyWordGenRef, storyWordAudioRef, storyWordAnchorRef, setStoryWord } = deps;

  if (storyWordAudioRef.current) {
    URL.revokeObjectURL(storyWordAudioRef.current);
    storyWordAudioRef.current = null;
  }
  // WORDCARD-OFFSCREEN-001: only an EXPLICIT close (the Close button or
  // Escape) arms return-focus; navigation supersedes (tab switch, story
  // change) drop the card without stealing focus.
  if (explicit && storyWordAnchorRef.current.el) {
    storyWordAnchorRef.current.closing = true;
  }
  storyWordGenRef.current = null;
  setStoryWord(null);
}
