# Measurement — FIX-JOURNEYS-CONTINUESESSION-DEDUPE-001

BASE-TIME record. Re-run: `python3 state/evidence/FIX-JOURNEYS-CONTINUESESSION-DEDUPE-001/measure_dedupe.py`
at commit 460398fd or earlier reproduces this file; after the hoist the anchors
are gone by design.
All text read from disk (never transcribed), so the Cyrillic literals in the
diffs below are byte-exact.

## 1. Is the card's premise true at this base?

### continueSession helper (ru-modality:41 vs upperband:50)

```
--- ru-modality continueSession
+++ upperband continueSession
@@ -7 +6,0 @@
-  // The bridge is a transition, not a gate: the runner opens on its own.
```

Verdict: the two function BODIES are byte-identical. The only difference is one
comment line ru-modality carries inside the body ("The bridge is a transition,
not a gate: the runner opens on its own."), plus each file's own prose doc
comment above the function. No selector, no expected value, no failure shape
differs — the helper hoists verbatim, no parametrization needed.

### speak-formative abstention block (ru-modality:185 vs upperband:264)

```
(no differences — byte-identical blocks)
```

Verdict: byte-identical, comments included. Hoists verbatim.

## 2. Third-site scan of the journeys tree (card step 3)

Grep for the two selectors the hoisted code owns:

```
apps/desktop/src/journeys/ru-modality.journey.tsx:185:    const notice = speaking.querySelector('[data-testid="speak-check"]');
apps/desktop/src/journeys/upperband-sequence.journey.tsx:264:    const notice = speaking.querySelector('[data-testid="speak-check"]');
apps/desktop/src/practice.tsx:192:            <p data-testid="speak-check" className="notice">
```

```
apps/desktop/src/journeys/session.journey.tsx:88:    const bridge = document.querySelector('[data-testid="session-bridge"]');
apps/desktop/src/journeys/session.journey.tsx:95:    expect(document.querySelector('[data-testid="session-bridge"]')).toBeNull();
apps/desktop/src/journeys/ru-modality.journey.tsx:44:  const bridge = document.querySelector('[data-testid="session-bridge"]');
apps/desktop/src/journeys/ru-modality.journey.tsx:50:  expect(document.querySelector('[data-testid="session-bridge"]')).toBeNull();
apps/desktop/src/journeys/upperband-sequence.journey.tsx:53:  const bridge = document.querySelector('[data-testid="session-bridge"]');
apps/desktop/src/journeys/upperband-sequence.journey.tsx:58:  expect(document.querySelector('[data-testid="session-bridge"]')).toBeNull();
apps/desktop/src/motion-contract.test.ts:79:    for (const sel of [".notice", ".alert", ".verdict", ".session-bridge"]) {
apps/desktop/src/App.tsx:2890:          data-testid="session-bridge"
apps/desktop/src/App.tsx:2891:          className="session-bridge"
apps/desktop/src/App.tsx:2893:          <p role="status" aria-live="polite" className="session-bridge-label">
```

Third structural site measured: `apps/desktop/src/journeys/session.journey.tsx`
walks the same bridge inline (its own lines around the `Next:` assertion). It is
NOT the same block: it clicks `Continue to next activity` itself as a separate
step, asserts only `toContain("Next:")` with the verb deliberately UNPINNED, and
ends on `expect(app.section("Practice")).toBeTruthy()` instead of returning the
section. Folding it into the hoisted helper would pin an exact next-activity
verb that journey does not pin today — i.e. change what that journey measures —
which the card's behavior-equivalence clause forbids. Adjudicated: left as-is,
measurement banked here.

## 3. Near-verbatim neighbors measured, deliberately NOT folded (planner material)

The card names exactly two sites. Two more blocks in the same two files are
near-verbatim and parametrize only on the journey's own sentence constant; they
are recorded here, not folded, so this card stays inside its named scope.

### guided-speaking card shape (before the recording step)

```
--- ru-modality card-shape
+++ upperband card-shape
@@ -4 +4 @@
-    expect(speaking.textContent).toContain(RU_SENTENCE);
+    expect(speaking.textContent).toContain(J1);
```

### recording + dictation_check block

```
--- ru-modality recording
+++ upperband recording
@@ -8,5 +8,3 @@
-    expect(attempt.target_text).toBe(RU_SENTENCE);
-    // Sweep finding 23 (2026-10-26): this header claims the shipped
-    // capture path recorded, so the payload must decode as that
-    // recording — a real 48 kHz mono WAV of whole capture frames, not
-    // just a non-empty string.
+    expect(attempt.target_text).toBe(J1);
+    // Sweep finding 23 (2026-10-26): the header claims the shipped
+    // capture path recorded — the payload decodes as that recording.
@@ -13,0 +12,2 @@
+
+    // The card answers with the abstention, naming the missing capability —
```

Both differ only by the sentence constant (`RU_SENTENCE` vs `J1`) plus prose.
A follow-up card could fold them behind a `sentence: string` parameter; that is
a second card's decision, not this one's scope creep.

## 4. Assertion census (the hoist must MOVE assertions, never delete them)

`expect(` occurrences at base 460398fd:

    ru-modality.journey.tsx      43
    upperband-sequence.journey.tsx 50
    harness.tsx                  0
    journeys tree total          93

The two hoisted blocks carry 8 `expect(` calls plus two `throw new Error`
guards, once (not per call site), so the after-state must show: each journey
down by the 3+5 it no longer inlines, harness up by 8, tree total unchanged
(the hoisted block runs once and both journeys call it).

---

## CORRECTION (2026-12-20, same card, written at close — the paragraph above is
## kept verbatim as the record of what was asserted before measurement)

"tree total unchanged" is wrong, and the wrongness is the point of the card: a
dedupe that preserved the source occurrence total would have preserved the
duplication. Measured at the code tree (commit b5d8b660):

    ru-modality.journey.tsx      43 -> 35
    upperband-sequence.journey.tsx 50 -> 42
    harness.tsx                  0  -> 8
    journeys tree total          93 -> 85

The 8-line drop IS the removed second copy. The invariant that actually holds
is about EXECUTION, not source text: each journey still runs the same 8
assertions (3 continueSession + 5 abstention) at the same call sites with the
same expected values. That is proven directly in gates.log by two mutation
probes run in a scratch worktree (flip the shared `aligner-unavailable` pin,
flip the shared bridge-verb pin) — each mutant reddens BOTH journeys, and the
bridge-verb failures name each journey's own verb ("Next: Write it" vs
"Next: Listen"), so the shared helper pins per-journey values, not one
loosened string.
