# ARCH-HOTSPOT-2026-12-20 — re-measurement of the two banked journey blocks

- base: 7a197fcb85e3c21fdad8e17abac7bbf3036051dc
- anchors: exact line-content markers; blocks read from disk byte-exact.

## block1 card-shape: 14 lines (ru-modality) vs 14 lines (upperband-sequence)

### raw unified diff

```diff
--- ru-modality.journey.tsx
+++ upperband-sequence.journey.tsx
@@ -3,3 +3,3 @@
     expect(speaking.querySelector("h2")?.textContent).toBe("Say the sentence aloud");
-    expect(speaking.textContent).toContain(RU_SENTENCE);
+    expect(speaking.textContent).toContain(J1);
     expect(app.button(speaking, "Play the sentence")).toBeTruthy();
```

### after normalizing only the sentence identifier (RU_SENTENCE|J1 -> <SENTENCE>)

```diff
```

VERDICT: BYTE-IDENTICAL including comments, delta is the sentence identifier alone

## block2 dictation: 15 lines (ru-modality) vs 13 lines (upperband-sequence)

### raw unified diff

```diff
--- ru-modality.journey.tsx
+++ upperband-sequence.journey.tsx
@@ -9,7 +9,5 @@
     expect(attempt.pack_id).toBe(RU);
-    expect(attempt.target_text).toBe(RU_SENTENCE);
-    // Sweep finding 23 (2026-10-26): this header claims the shipped
-    // capture path recorded, so the payload must decode as that
-    // recording — a real 48 kHz mono WAV of whole capture frames, not
-    // just a non-empty string.
+    expect(attempt.target_text).toBe(J1);
+    // Sweep finding 23 (2026-10-26): the header claims the shipped
+    // capture path recorded — the payload decodes as that recording.
     expect(wavFacts(attempt.wav_b64)).toEqual({ sampleRate: 48000, frames: 1 });
```

### after normalizing only the sentence identifier (RU_SENTENCE|J1 -> <SENTENCE>)

```diff
--- ru-modality.journey.tsx
+++ upperband-sequence.journey.tsx
@@ -10,6 +10,4 @@
     expect(attempt.target_text).toBe(<SENTENCE>);
-    // Sweep finding 23 (2026-10-26): this header claims the shipped
-    // capture path recorded, so the payload must decode as that
-    // recording — a real 48 kHz mono WAV of whole capture frames, not
-    // just a non-empty string.
+    // Sweep finding 23 (2026-10-26): the header claims the shipped
+    // capture path recorded — the payload decodes as that recording.
     expect(wavFacts(attempt.wav_b64)).toEqual({ sampleRate: 48000, frames: 1 });
```

VERDICT: code lines byte-identical after sentence-normalization: True; comment lines identical: False (prose-only delta, behavior-neutral)

## Third-site census (whole apps/desktop/src tree)

```
"Say the sentence aloud":
  apps/desktop/src/journeys/ru-modality.journey.tsx
  apps/desktop/src/journeys/upperband-sequence.journey.tsx
Record yourself:
  apps/desktop/src/feedback.tsx
  apps/desktop/src/journeys/ru-modality.journey.tsx
  apps/desktop/src/journeys/upperband-sequence.journey.tsx
  apps/desktop/src/practice.tsx
dictation_check:
  apps/desktop/src/App.test.tsx
  apps/desktop/src/app/capture-wiring.ts
  apps/desktop/src/journeys/harness.tsx
  apps/desktop/src/journeys/no-speech-model.journey.tsx
  apps/desktop/src/journeys/ru-modality.journey.tsx
  apps/desktop/src/journeys/upperband-sequence.journey.tsx
```

Adjudicated out: `practice.tsx`/`hub.tsx` render the labels (product components, not
assertion sites); `journeys/no-speech-model.journey.tsx` is the JA dictation-panel flow
(single `Stop and check` click, pack JA, its own inline WAV decode — not this block);
`journeys/free-speaking.journey.tsx` has neither anchor; `App.test.tsx` is a
request-builder unit test. Exactly the two named journey sites carry these blocks.
