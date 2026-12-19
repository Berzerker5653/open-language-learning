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
