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

## Decision recorded 2026-11-29 (lane executed): OPTION 1

Added a proper intonation row `ja.lex.communication.intonation` to
lexicon/communication.jsonl — surface VERBATIM from jmdict-simplified 3.6.2
headword entry id 1023810 (kana-only common loanword イントネーション, noun,
gloss "intonation"; never hand-copied). Unit 166-sounds: all five content refs
(allowed_vocab + 4 activities) re-pointed from the international row to the new
intonation row; the unit summary already names intonation, so it needed no edit.
The international row `ja.lex.communication.intoneeshon` stays in the lexicon
(FIX-M5-CONTENT-JA-001 ships it; not reverted) with a supersession note, now
unreferenced by any unit — moving it into a contact/travel unit remains an
optional future lane. Media: one bake (`generate-pack-audio.py`, qwen3-tts
ono_anna, take 1, 1.20 s), karaoke row in media/words.jsonl spanning
[0.0, 1.2]; verification = reference large-v3 transcription (TV-box :8763,
gated by ~/mc-occupied=0) heard イントネーション exactly. Pack version bumped
0.4.8 -> 0.4.9; publishing stays owner-gated.

## Contract
- Data-lane card (lexicon + unit yaml + one media bake).
- Verify with `cargo test -p lts-langpack` + pack validate + the vocab-budget
  story gate (`tools/qa_stories.py`) green.
