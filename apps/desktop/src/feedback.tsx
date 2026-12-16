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
