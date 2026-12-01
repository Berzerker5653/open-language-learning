# UX-JARGON-SWEEP-001 — learner-invisible jargon in shipped UI copy

Adversarial-UX pass 2026-11-29 (nightly persona walk, live Xvfb + serve DOM dumps at
1920x1080 and 1366x768). `tools/audit_learner_copy.py` finds 0 because the glossary
tool does not know these words; a first-timer reads them as engine-speak.

## Defect rows (exact source locations as of main bcbf9676)

1. `apps/desktop/src/home.tsx` ~:908 — band gloss "this pack does not band these goals"
   ("band" used as a verb).
2. `apps/desktop/src/home.tsx` ~:739 — "...capability state stays the authority, and
   the gentle counts on this page are memory, not measurement."
3. `apps/desktop/src/memory-stats.tsx` :207 — "one learner's worth (n=1)" (stats jargon).
4. `apps/desktop/src/memory-stats.tsx` :223 — "How well your scheduled material is holding"
   and :231 "no scheduled material in this band yet" (SRS + CEFR jargon).
5. `apps/desktop/src/language.tsx` :415 — "they never change the install posture" and
   :427 "Review posture as the pack labels its own content." ("posture" appears 2x in
   visible settings copy).
6. `apps/desktop/src/words.tsx` :362 — "Nothing mined yet." ("mined" = corpus-mining jargon).

## Mechanical replacement (behavior-identical, copy-only)

- band-as-verb → "set a level for"; n=1 → drop the parenthetical; "scheduled material" →
  "what's up for review"; "band" (noun row label) → "level"; "install posture" →
  "what the app does with the pack"; "Review posture as the pack labels its own content."
  → "How reviewed the pack says its own content is."; "does not band these goals" →
  "does not set levels for these goals"; capability-state sentence → plain wording that
  practice, not counts, decides what you can do; "Nothing mined yet." → "Nothing here yet."
- Keep every honesty invariant intact (self-graded, on-device, never-mastery-evidence).

## Acceptance

- `npx tsc --noEmit` green; `npx vitest run` scoped files green (re-pin any string-pinned
  tests to the new copy in the same commit).
- No test weakened. `tools/audit_learner_copy.py` stays 0 findings.
- Evidence: this file + gates.log.
