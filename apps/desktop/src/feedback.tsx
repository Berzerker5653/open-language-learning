// ARCH-HOTSPOT-2026-12-15: the learner-facing alert block was hand-rolled at
// 22 JSX sites across 11 screens. ErrorAlert is the single expression of that
// block. The rendered markup is identical to the inline versions (role="alert",
// className="alert", optional data-testid), so tests that query by role or
// data-testid see no difference. A falsy message renders nothing, matching the
// `{msg && <p>…</p>}` and `{msg ? <p>…</p> : null}` guards it replaced.
// Sites with a nested Retry button stay inline deliberately (they compose a
// child, not a message); promoting this to @openlang/ui is the follow-up if a
// second consumer appears.
export function ErrorAlert({
  message,
  testId,
}: {
  message: string | null | undefined;
  testId?: string;
}) {
  if (!message) return null;
  return (
    <p role="alert" className="alert" {...(testId ? { "data-testid": testId } : {})}>
      {message}
    </p>
  );
}

// ARCH-HOTSPOT-2026-12-19: the learner status/notice paragraph
// (`<p role="status" className="notice">`) was hand-rolled at the remaining
// inline sites after the 12-15 ErrorAlert pass; route-chrome.tsx's AudioNotice
// already rendered the identical markup for the capture routes. NoticeLine is
// the single generic expression of that block (re-exported as AudioNotice for
// the audio-semantics call sites). Byte-identical rendered markup, falsy
// message renders nothing — the `{msg && <p>…</p>}` guards it replaced behaved
// the same for string | null | undefined.
export function NoticeLine({ message }: { message: string | null | undefined }) {
  if (!message) return null;
  return (
    <p role="status" className="notice">
      {message}
    </p>
  );
}

// FIX-DICT-PRON-BTNROW-DEDUPE-001: the recording button-row was hand-rolled
// near-identically in dictation.tsx (184-202), pronunciation.tsx (164-174) and
// free-speaking.tsx (113-130) at the base (the measured third site). The
// per-site audit lives in state/notes/FIX-DICT-PRON-BTNROW-DEDUPE-001.md:
// every per-site fact — the stop/record label copy and the optional extra
// quiet play-attempt button with its disabled condition — is an explicit prop;
// the component contains exactly two conditionals, the recording-state branch
// (identical at every call site) and the render-if-present optional play
// button. practice.tsx renders the same group shape but differs on every
// label axis (measured: Stop / Record yourself / Hear your recording) and
// deliberately does not consume this. Rendered markup is identical to the
// inline rows it replaced (same wrapper, same buttons, same attributes, same
// order, same trimmed text), so the tests pinning the row text pass unedited.
export interface RecordButtonRowProps {
  recording: boolean;
  /** Label of the primary button while idle. */
  recordLabel: string;
  /** Label of the primary button while recording. */
  stopLabel: string;
  onRecord: () => void;
  onStop: () => void;
  /** When present, the quiet play-attempt button renders after the primary
   *  button; `disabled` is passed through exactly as the call site computes
   *  it (the screens' `!hasAttempt` rule is call-site state, not component
   *  behavior). */
  playAttempt?: { label: string; onPlay: () => void; disabled: boolean };
}

export function RecordButtonRow({
  recording,
  recordLabel,
  stopLabel,
  onRecord,
  onStop,
  playAttempt,
}: RecordButtonRowProps) {
  return (
    <div role="group" aria-label="Recording" className="btn-row">
      {recording ? (
        <button type="button" className="btn btn--primary" onClick={() => onStop()}>
          {stopLabel}
        </button>
      ) : (
        <button type="button" className="btn btn--primary" onClick={() => onRecord()}>
          {recordLabel}
        </button>
      )}
      {playAttempt && (
        <button
          type="button"
          className="btn btn--quiet"
          onClick={() => playAttempt.onPlay()}
          disabled={playAttempt.disabled}
        >
          {playAttempt.label}
        </button>
      )}
    </div>
  );
}
