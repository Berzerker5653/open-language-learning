# ja.lex.edu.kachou — disposition: ALLOW (fix must ride a re-bake)

Board card `t_3d0aa3b4` (FIX-JA-KANA-DRIFT-ALLROWS-001), decision D5. This is the
file the ALLOW entry in `scripts/check_ja_lexicon.py` points at.

## The row as it ships (languages/ja-JP/lexicon/edu.jsonl:20)

```
forms:    かいちょう (hiragana, primary), 快調 (kanji)
readings: かちょう (hiragana), kachou (modified-hepburn)
glosses:  "feeling fine"
```

V1 after generalization fires on it: hiragana form `かいちょう` != first hiragana
reading `かちょう`.

## Dictionary adjudication (repo's own build, not recall)

Source: `tmp/jmdict/jmdict-eng-3.6.2.json` — jmdict-simplified 3.6.2, dictDate
2026-11-02 (the same build the parent card's census used; query output banked in
`jmdict-kachou.txt`).

1. The row's OWN kanji form 快調 has exactly ONE reading: かいちょう
   (ent_seq 1200110, pos adj-na/adj-no/n, gloss "good (condition); going well;
   fine; smooth"). No かちょう reading exists for 快調.
2. かいちょう appears as a reading of exactly 2 headwords; the only one whose
   gloss matches this row's "feeling fine" is 快調 itself.
3. かちょう is a 9-headword homophone class: 課長 (1195840, "section manager"),
   花鳥, 蚊帳, 加重, 家長, 佳調, 可聴, 化調, 卦兆. None glosses "feeling fine",
   and none lists かいちょう as a variant reading.
   → the board body's premise ("課長 reads かちょう; かいちょう is a variant")
     is inverted: the word is 快調/かいちょう; かちょう is the foreign reading.
4. The pack's own review trail agrees:
   - `rev-2026-11-20-b1leg-255` (changes-requested): "No word かちょう meaning
     'satisfaction' … replace with かいちょう/快調 'feeling fine'";
   - `rev-2026-11-21-b1legfix1-068` (approved): "fix applied: forms かちょう →
     かいちょう / 快調; gloss 'satisfaction' → 'feeling fine'".
   The 2026-11-21 fix moved forms + gloss and LEFT readings + romaji behind. The
   media manifest note for the clip already records the audible residue:
   "spoken かちょう instead of written かいちょう".

So the drifted fields are the declared kana READING and romaji; forms and gloss
are dictionary-correct.

## Why not fix the reading in this lane

The reading is what the audio bake is fed (`generate-pack-audio.py` consumes
`readings(script)`), and K-65 binds the manifest `text` to the declared reading
while `scripts/check_ja_lexicon.py`'s audio counterpart and
`apps/desktop/src-tauri` K-65 checks bind the manifest to the audio bytes.
A reading-only edit would:

- red the audio consistency checks (manifest text かちょう ≠ new reading), or
- ship a clip that SAYS かいちょう against audio recorded from かちょう, or
- red K-65 (disk bytes vs manifest) after a re-record made in this lane's
  budget without the ASR verification loop.

Any correct fix is row-fix + re-take + ASR for exactly one clip — a pack-audio
lane on the BOSGAME runtime (never the 5090), which is its own card:
**FIX-JA-KACHOU-READING-REBAKE-001** (board child of `t_3d0aa3b4`). It carries
this file as its dictionary evidence, fixes reading+romaji
(かちょう/kachou → かいちょう/kaichou), re-bakes + ASRs the one clip, then
shrinks the ALLOW entry away (the row becomes V1-clean and the entry must be
removed in the same change).

## Why ALLOW instead of deleting the row or exempting the class

The row is real taught vocabulary (快調 "feeling fine") with correct surface,
gloss and audio intent; deleting it would lose content for a field-pair
mismatch. Exempting "form != first reading" for noun rows is exactly the hole
D4 refuses. ALLOW keeps the defect ENUMERATED in every gate run — a line in
every `check_ja_lexicon.py` output, pinned rule-scoped by
`AllRowsKanaDrift.test_allowlist_entries_fire_on_their_declared_rule_only` —
which is the state the card asked for: "the defect stays visible instead of
invisible as it was while the row was a noun" outside V1's verb scope.
