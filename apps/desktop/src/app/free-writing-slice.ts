/**
 * SPLIT-REACT-SURFACES-001-C (review §5 phase 3): the free-writing slice —
 * a slice hook that OWNS its state, the ladder's end-state change. The 10
 * fw* useStates moved here verbatim from App()'s declarations; the 6
 * free-writing handler bodies moved here verbatim from capture-wiring.ts,
 * where they were pass-throughs over App-owned state. Measured at the move:
 * every handler calls detectInvoke() locally, so the module's external deps
 * reduce to profileId/selectedPack/setRoute.
 *
 * NAME TRAP (measured): `newFreePrompt`/`fetchFreePrompt` are FREE-SPEAKING's
 * next-prompt pair and stay in capture-wiring — only the writing functions
 * live here.
 */
import { useState } from "react";
import type {
  WritingCheckResult,
  WritingJournalEntry,
  WritingMeters,
  WritingPrompt,
} from "../free-writing";
import { detectInvoke, errorMessage, packAttemptRequest, packRequest } from "./primitives";

/** Everything the free-writing slice does NOT own: App-level inputs. */
export interface FreeWritingSliceDeps {
  profileId: string | null;
  selectedPack: string | null;
  setRoute: (v: "dictation" | "free-speaking" | "free-writing") => void;
}

export function useFreeWritingSlice(deps: FreeWritingSliceDeps) {
  const { profileId, selectedPack, setRoute } = deps;

  // WRITE-PRACTICE-001: free-writing — prompt from the encounter-gated
  // lexicon pool, the feedback is mechanical/offline, and the journal is
  // the learner's own (device-local, deleted with the profile).
  const [fwPrompt, setFwPrompt] = useState<WritingPrompt | null>(null);
  const [fwPromptError, setFwPromptError] = useState<string | null>(null);
  const [fwOffset, setFwOffset] = useState(0);
  const [fwText, setFwText] = useState("");
  const [fwResult, setFwResult] = useState<WritingCheckResult | null>(null);
  const [fwSubmitting, setFwSubmitting] = useState(false);
  const [fwJournal, setFwJournal] = useState<WritingJournalEntry[]>([]);
  const [fwCheckError, setFwCheckError] = useState<string | null>(null);
  const [fwJournalError, setFwJournalError] = useState<string | null>(null);
  // ACCUMULATION pattern: null until the read lands — the Progress meters
  // strip abstains on a pending read, never invents a zero.
  const [fwMeters, setFwMeters] = useState<WritingMeters | null>(null);

  // WRITE-PRACTICE-001: free writing. The prompt comes from the encounter-
  // gated lexicon pool (same gate as dictation), the check is purely
  // mechanical/offline, and the journal + meters are accumulation surfaces
  // re-read after each attempt. This route performs NO mastery/scheduler
  // write: the Rust contract test pins the store, the journey denylist pins
  // the wire — the private journal rows are the only write.
  function openFreeWriting() {
    setRoute("free-writing");
    setFwOffset(0);
    setFwResult(null);
    setFwCheckError(null);
    void fetchWritingPrompt(0);
    void fetchWritingJournal();
  }

  function newWritingPrompt() {
    const next = fwOffset + 1;
    setFwOffset(next);
    setFwResult(null);
    void fetchWritingPrompt(next);
  }

  async function fetchWritingPrompt(offset: number) {
    const inv = detectInvoke();
    if (!inv || !profileId) return;
    try {
      const req = await packRequest<WritingPrompt>(inv, selectedPack, "writing_prompt", {
        profileId,
        offset,
      });
      if (!req.ok) {
        setFwPrompt(null);
        setFwPromptError(req.error);
        return;
      }
      setFwPrompt(req.value);
      setFwPromptError(null);
    } catch (e) {
      setFwPrompt(null);
      setFwPromptError(errorMessage(e));
    }
  }

  async function fetchWritingJournal() {
    const inv = detectInvoke();
    if (!inv || !profileId) return;
    try {
      const rows = await inv("writing_journal", { profileId, limit: 20 });
      setFwJournal(rows as WritingJournalEntry[]);
      setFwJournalError(null);
    } catch (e) {
      // A failed read is an error, never the empty-state story (K-76/K-78).
      setFwJournal([]);
      setFwJournalError(errorMessage(e, "The writing journal could not be loaded"));
    }
  }

  async function fetchWritingMeters() {
    const inv = detectInvoke();
    if (!inv || !profileId) return;
    try {
      setFwMeters((await inv("writing_meters", { profileId })) as WritingMeters);
    } catch {
      // The Progress strip abstains on a failed read; it never invents a zero.
      setFwMeters(null);
    }
  }

  async function submitFreeWriting() {
    const inv = detectInvoke();
    if (!inv || !profileId || fwSubmitting) return;
    setFwSubmitting(true);
    setFwCheckError(null);
    try {
      const req = await packAttemptRequest<WritingCheckResult>(inv, selectedPack, "writing_check", {
        profile_id: profileId,
        targets: (fwPrompt?.targets ?? []).map((t) => t.item_id),
        text: fwText,
      });
      if (!req.ok) {
        setFwCheckError(req.error);
        return;
      }
      setFwResult(req.value);
      // Journal and meters are accumulation surfaces: refresh once the check
      // lands so the screen never replays a pre-attempt snapshot.
      await fetchWritingJournal();
      await fetchWritingMeters();
    } catch (e) {
      setFwCheckError(errorMessage(e));
    } finally {
      setFwSubmitting(false);
    }
  }

  return {
    fwPrompt,
    fwPromptError,
    fwText,
    fwResult,
    fwSubmitting,
    fwCheckError,
    fwJournal,
    fwJournalError,
    fwMeters,
    setFwText,
    setFwMeters,
    openFreeWriting,
    newWritingPrompt,
    submitFreeWriting,
  };
}
