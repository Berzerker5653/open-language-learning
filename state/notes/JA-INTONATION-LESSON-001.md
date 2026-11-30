# JA-INTONATION-LESSON-001 — restore intonation teaching to unit 166-sounds

Origin: FIX-M5-CONTENT-JA-001 (M5-D-005 row 7, the intonation loanword row
ja.lex.communication.intoneeshon, hiragana surface in romaji intoneeshon).

## What happened
The M5 claim asserted the surface "matches no standard word" and prescribed
surface インターナ... (international). Re-adjudication found the claim rests
on misreading the entry: its gloss was "intonation", and the hiragana
surface (intoneeshon) is the regular all-hiragana rendering of the standard
loanword for INTONATION — month-5 ASR heard the katakana loanword at ratio
1.0 (the stored clip pronounces the word correctly). The prescribed surface
conflicts with the lesson's phonetics theme, so FIX-M5-CONTENT-JA-001 honored
the contract at the surface level (katakana standard spelling, gloss
international) but the change leaves a teaching gap.

## The gap this card owns
Unit 166-sounds is a sound-property cluster. After FIX-M5-CONTENT-JA-001 it
teaches the international loanword among sound words — off-theme — and the
pack lost its only intonation vocab row. Options (pick one):
1. Add a proper intonation row (take the surface VERBATIM from the
   jmdict-simplified 3.6.2 headword `intonation` — romaji intoneeshon; never
   hand-copy kana into notes or code) into unit 166-sounds, re-point the
   lesson refs, bake its audio.
2. Recast the 166-sounds lesson around the remaining sound rows and move the
   international row to a contact/travel unit where it fits.

## Contract
- Data-lane card (lexicon + unit yaml + one media bake).
- Verify with `cargo test -p lts-langpack` + pack validate + the vocab-budget
  story gate (`tools/qa_stories.py`) green.
