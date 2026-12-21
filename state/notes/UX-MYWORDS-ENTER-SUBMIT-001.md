# UX-MYWORDS-ENTER-SUBMIT-001 — Enter in the add-a-word field must save

Learner-facing input defect from the 2026-12-21 adversarial UX sweep (board
t_1989bab8, persona: impatient abuser). Pure product code:
`apps/desktop/src/words.tsx` + `apps/desktop/src/mywords-add-hint.test.tsx`.

## Defect

In the My Words add-a-word form, pressing Enter in the required Word-or-phrase
field while holding a valid non-blank value is a dead key — nothing saves and
nothing reacts. The "Add to my words" button works, and an Enter with a BLANK
required field already shows the correct inline hint (UX-ADDFORM-FEEDBACK-001),
so the valid press reads to a learner as a broken app.

Cause surface (measured at HEAD 5f6eb92a): the `#mine-add-form` container's
`onKeyDown` in `words.tsx` only handles the blank-field hint branch
(`p.draft.surface.trim() === "" -> setMissingSurface(true)`). There is no
submit branch at all — the form is a `div`, so a native implicit submit cannot
fire either. The button is the sole save path (`onClick={p.onAdd}`).

## Fix shape

Extend the SAME container-level `onKeyDown` with the submit branch:

- Enter (from any field of the form, matching where the hint already lives)
  with a non-blank required value calls `p.onAdd` — the exact same prop the
  button's onClick calls, so the save path is identical by construction.
- Guard 1, OS-IME: `e.nativeEvent.isComposing` Enters are never submit
  attempts (the existing S-D1 pin precedent from FIX-UX-ADDFORM-IMEPIN-001;
  an Enter-COMMIT from a system composition editor must not save half-typed
  words).
- Guard 2, in-app kana layer: `useKanaIME` consumes an Enter that commits a
  pending romaji syllable into the field and calls `e.preventDefault()`
  (kana-ime.tsx). The submit branch additionally requires `!e.defaultPrevented`
  so that Enter stays inside the field. `journeys/kana-kbd.journey.tsx` already
  pins "Enter completes the word, grading untouched" and must stay green.
- Guard 3, key repeat: `e.repeat` Enters are ignored. The first Enter saves and
  the wiring clears the draft (`runAddMine` sets every field empty), so held-key
  repeats would otherwise flash the missing-field hint under a fresh add. The
  first visible behavior is unchanged for the blank case (the first keydown of
  a held key is never a repeat).
- The blank-required-field branch stays exactly as it is (hint shown; the
  existing UX-ADDFORM-FEEDBACK-001 pins are the contract).

## Acceptance (board card)

1. Enter (not during an IME composition) in the required field with a
   non-blank value runs the same save path as the button;
2. Enter with a blank value keeps the existing inline missing-field hint
   behavior unchanged;
3. a words test drives Enter-submit and asserts the save ran exactly once (no
   double-submit with the button) — new pins in `mywords-add-hint.test.tsx`,
   which is where the Enter contract (hint + composition guard) already lives;
   the existing IME pin tests are kept, not removed;
4. lane-tier FE gates green at the code tree (tsc, vitest, eslint
   --max-warnings 0, prettier --check on the touched files);
5. ledger closes — task-state done entry naming the evidence, ROADMAP card +
   optional_tasks pairing, notes contract, KANBAN row closed, code and ledger
   as separate commits.

## Hard constraint (repo history)

The app supports in-app IME input for CJK scripts (IME-TOGGLE-UX-001,
FIX-UX-ADDFORM-IMEPIN-001). A naive form submit on Enter would fire on
Enter-COMMIT from a composition editor and save half-typed words. Composition
state is guarded (`isComposing`) and the in-app kana layer's consumed Enter is
guarded (`defaultPrevented`); the composition case is pinned in the test.

## Scope / ownership

words.tsx + mywords-add-hint.test.tsx only. No other live card owns these
files. No test, pin, or gate script is deleted or weakened; the kana-kbd
journey is a regression guard consumed as-is.
