/**
 * APP-SPLIT-003O: the shadowing wiring slice, moved out of App() without
 * behavior change. App.tsx still owns every hook and all shadowing state;
 * this module owns the K-11 / WORD-TIMING-001 shadowing bodies -
 * openShadowing (route + release + target-list fetch), shadowClipUrl (the
 * retained model clip per item), playShadowModel (whole-clip playback with
 * the karaoke clock), playShadowWord (seek-to-span playback) and
 * releaseShadowClip (retained-clip revoke + clock reset). The deps object
 * is built once per render in App() at the EARLIEST point where every
 * referenced binding is in scope (the 003C rule: playBlobUrl only arrives
 * from useCaptureWiring) and passed at each wrapper call site, so reads
 * keep the exact old timing. Thin App-side wrappers keep every JSX and
 * openMode call site unchanged. detectInvoke, errorMessage,
 * audioFailureMessage, NO_ACTIVE_PACK and packRequest are module imports,
 * not deps; the bodies call them exactly as before. No dep is read only
 * in a type position this slice (no `as typeof` casts in the moved bodies
 * - the 003J trap does not fire here). The three intra-cluster calls are
 * rewritten mechanically once the siblings moved: releaseShadowClip() ->
 * runReleaseShadowClip(deps) in runOpenShadowing and shadowClipUrl(item)
 * -> runShadowClipUrl(deps, item) in runPlayShadowModel and
 * runPlayShadowWord. Same pattern as APP-SPLIT-003A..N.
 */
import type { ShadowTarget } from "../shadowing";
import type { WordSpan } from "../word-timing";
import { audioFailureMessage } from "../speech-readiness";
import { detectInvoke, errorMessage, NO_ACTIVE_PACK, packRequest } from "./primitives";

/** Every dependency of the shadowing wiring slice: plain render values +
 *  setters + the App-owned clip ref (no hooks). Mirrors exactly what the
 *  old inline closures in App() captured. */
export interface ShadowWiringDeps {
  playBlobUrl: (
    url: string,
    retained?: boolean,
    opts?: { startAt?: number; stopAt?: number; onTime?: (t: number | null) => void },
  ) => void;
  profileId: string | null;
  selectedPack: string | null;
  setAudioMsg: (v: string | null) => void;
  // Narrow setter over App's route union (mirrors kanji-wiring's shape).
  setRoute: (v: "shadowing") => void;
  setShadowError: (v: string | null) => void;
  setShadowIdx: (v: number) => void;
  setShadowItems: (v: ShadowTarget[]) => void;
  setShadowTime: (v: number | null) => void;
  shadowClipRef: { current: { contentId: string; url: string } | null };
  shadowIdx: number;
  shadowItems: ShadowTarget[] | null;
}

export function runReleaseShadowClip(deps: ShadowWiringDeps): void {
  const { shadowClipRef, setShadowTime } = deps;
  if (shadowClipRef.current) URL.revokeObjectURL(shadowClipRef.current.url);
  shadowClipRef.current = null;
  setShadowTime(null);
}

export async function runOpenShadowing(deps: ShadowWiringDeps): Promise<void> {
  const { profileId, setRoute, setShadowError, setShadowIdx, setShadowItems } = deps;
  setRoute("shadowing");
  runReleaseShadowClip(deps);
  const inv = detectInvoke();
  if (!inv || !profileId) return;
  try {
    setShadowItems((await inv("shadowing_items", { profileId })) as ShadowTarget[]);
    setShadowIdx(0);
    setShadowError(null);
  } catch (e) {
    setShadowError(errorMessage(e));
  }
}

/// WORD-TIMING-001: the model clip as a retained object URL, cached per
/// shadowing item. The first fetch is the same `speech_audio` path as
/// before; click-to-hear-word then seeks this same clip instead of
/// refetching (R14 keeps ownership of the URL explicit: one retained clip
/// for the current screen, revoked on item/screen change).
export async function runShadowClipUrl(
  deps: ShadowWiringDeps,
  item: ShadowTarget,
): Promise<string> {
  const { selectedPack, shadowClipRef } = deps;
  const cached = shadowClipRef.current;
  if (cached && cached.contentId === item.content_id) return cached.url;
  const inv = detectInvoke();
  if (!inv) throw new Error(NO_ACTIVE_PACK);
  const req = await packRequest<{ wav_b64: string; source: string }>(
    inv,
    selectedPack,
    "speech_audio",
    // K-65b: the native side resolves the speakable string from the pack
    // record. Sending the written form here is what played noise for
    // kanji-primary entries.
    { contentId: item.content_id },
  );
  if (!req.ok) throw new Error(req.error);
  const a = req.value;
  const bytes = Uint8Array.from(atob(a.wav_b64), (c) => c.charCodeAt(0));
  if (cached) URL.revokeObjectURL(cached.url);
  const url = URL.createObjectURL(new Blob([bytes], { type: "audio/wav" }));
  shadowClipRef.current = { contentId: item.content_id, url };
  return url;
}

export async function runPlayShadowModel(deps: ShadowWiringDeps): Promise<void> {
  const { playBlobUrl, setAudioMsg, setShadowTime, shadowIdx, shadowItems } = deps;
  const item = shadowItems?.[shadowIdx];
  if (!item) return;
  try {
    const url = await runShadowClipUrl(deps, item);
    setAudioMsg(null);
    playBlobUrl(url, true, { onTime: setShadowTime });
  } catch (e) {
    setAudioMsg(audioFailureMessage(errorMessage(e)));
  }
}

export async function runPlayShadowWord(deps: ShadowWiringDeps, span: WordSpan): Promise<void> {
  const { playBlobUrl, setAudioMsg, setShadowTime, shadowIdx, shadowItems } = deps;
  const item = shadowItems?.[shadowIdx];
  if (!item) return;
  try {
    const url = await runShadowClipUrl(deps, item);
    setAudioMsg(null);
    playBlobUrl(url, true, { startAt: span.s, stopAt: span.e, onTime: setShadowTime });
  } catch (e) {
    setAudioMsg(audioFailureMessage(errorMessage(e)));
  }
}
