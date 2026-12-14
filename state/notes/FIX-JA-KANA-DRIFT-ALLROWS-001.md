# FIX-JA-KANA-DRIFT-ALLROWS-001 — notes contract

Board card `t_3d0aa3b4` (lts board), spawned by `FIX-JA-SURU-VS-POS-TAXONOMY-001`
(board `t_41101980`, closed) at `state/evidence/FIX-JA-SURU-VS-POS-TAXONOMY-001/decision.md` §7.1.
Lane opened 2026-12-14 from HEAD `97fe4ec5`, tree clean, no sibling WIP, no `~/gaming-active`.

## Why this card exists

`scripts/check_ja_lexicon.py` V1 (kana form == kana reading, plus "a declared kana
reading needs a kana surface") was scoped `pos.startswith("verb")`. The parent card
relabeled the 38 JMdict `vs` rows verb→noun, which silently moved them out of that
scope. The parent pinned them with `VsClassDisposition` as a stopgap and filed this
card to put the invariant back where it belongs: over every row, POS-blind.

## Measured at open (HEAD 97fe4ec5, all 4435 rows; scripts + raw output in this dir)

`census.py` → `census-HEAD.txt`, `probe.py` → `probe-HEAD.txt`, `rule-shape.py` →
`rule-shape-HEAD.txt`:

- 4435 lexicon rows; 4346 declare a hiragana reading.
- Drift arm at ALL POS, per kana script: **2** rows — `ja.lex.edu.kachou` (noun,
  form かいちょう vs reading かちょう) and `ja.lex.functionword.ha-topic`
  (particle, form は vs reading わ).
- Surface arm (declared kana reading, no kana form) at ALL POS: **9** rows under a
  hiragana-specific reading, **2** rows under an any-kana-script reading: the 7
  katakana loanwords (プレート/ぷれーと, エネルギー/えねるぎー, エコカー, ヘッドライン,
  アルバム, デバイス, ガイドツアー) have a katakana surface and a hiragana phonetic
  reading; only `ja.lex.greeting.konnichiwa` and `ja.expr.introduction.hajimemashite`
  are genuinely surface-less, and they are not — their kana forms carry **no `script`
  tag at all** (measured: exactly 2 form fields pack-wide without one), which is why
  every script-keyed check is blind to them.
- Rows declaring more than one kana reading in one script: **2**, both particles —
  `ja.lex.functionword.ha-topic` (readings わ, は — pronounced わ, spelled は) and
  `ja.lex.functionword.he` (readings へ, え — pronounced え, spelled へ).
- Verb rows carrying a kana form only in katakana: **0**.
- Old-rule vs new-rule flagged sets: verb-flagged set **identical** (empty both ways);
  new rule additionally sees the 3 non-verb rows above.

### Corrections to the parent card's premises (recorded, not silent)

1. The card body put `は`-topic in the *missing-kana-form* arm. Measured: the row
   carries a hiragana form (`は`, `script: "hiragana"`); it is caught by the
   **equality** arm.
2. The card body said `ja.lex.edu.kachou` "needs dictionary adjudication: 課長 reads
   かちょう; かいちょう is a variant reading". Measured against the repo's own
   jmdict-simplified 3.6.2 build (dictDate 2026-11-02), see `jmdict-kachou.txt`:
   快調 (the row's OWN kanji form) has exactly one reading, かいちょう
   (id 1200110, adj-na/adj-no/n, "good (condition); going well; fine; smooth") —
   which is also the only reading かいちょう has that matches the row's gloss
   "feeling fine". かちょう is a homophone class of 9 unrelated headwords (課長 1195840
   "section manager", 花鳥, 蚊帳, 加重, 家長, 佳調, 可聴, 化調, 卦兆); none glosses
   "feeling fine" and none lists かいちょう as a variant. So the word is 快調 and the
   **reading and romaji are the drifted fields**, not the form. The pack's own review
   trail says the same: `rev-2026-11-20-b1leg-255` (changes-requested: "No word かちょう
   meaning 'satisfaction' … replace with かいちょう/快調 'feeling fine'") and
   `rev-2026-11-21-b1legfix1-068` (approved: "fix applied: forms かちょう → かいちょう /
   快調; gloss 'satisfaction' → 'feeling fine'"). The 2026-11-21 fix moved forms+gloss and
   **left readings+romaji behind** — the audible residue is already recorded in the media
   manifest note for that clip: "spoken かちょう instead of written かいちょう".

## Decision (the exemption shape, which is what the card asks for)

**D1 — V1 drift arm: POS-blind, per kana script, comparison semantics UNCHANGED.**
Every form in script S must equal the row's first declared reading in script S, for
S ∈ {hiragana, katakana}. Only the scope moves (verb → all rows; hiragana-only →
both kana scripts). Non-weakening is measured, not asserted: the verb-flagged set is
identical old-vs-new, and 0 verb rows carry a katakana-only kana surface.

**D2 — V1 surface arm: POS-blind and script-aware.** A row that declares a kana
reading must carry at least one kana form in ANY kana script. This is what makes the
7 katakana loanwords pass honestly (their taught surface IS the katakana form; a
hiragana-specific surface arm would have needed 7 allow-list entries for a legitimate
shape) and it makes the 2 script-tag-less greeting rows visible as the data defect
they are.

**D3 — the greeting rows are fixed in data, not exempted.** Add the missing
`"script": "hiragana"` to `ja.lex.greeting.konnichiwa` and
`ja.expr.introduction.hajimemashite`. No `text` changes → nothing the audio bake is
fed changes (the bake reads `readings(script)`, and `pick_reading`'s chosen reading is
proved identical before/after in `rule-shape-HEAD.txt` M4) → **no re-bake, no ASR**;
the lane still banks disk sha == manifest sha for both clips.

**D4 — exactly one new allow-list entry: `ja.lex.functionword.ha-topic`.** The topic
particle is spelled は and pronounced わ; the row deliberately declares both kana
readings (JMdict ent_seq 2028920, "pronounced わ in modern Japanese"; the bake feeds
わ, the audio is correct). This is orthography, not drift. The rejected alternative —
loosening the arm to "form matches ANY declared same-script reading" — would pass both
particle rows with no allow-list (M1 sizes it: exactly 2 rows pack-wide), but it is
strictly weaker than the shipped comparison, because a lane could silence a drifted
row by declaring a second reading equal to the drifted form. The card forbids
weakening the arm, so the exception is named and stays in the ratchet.

**D5 — `ja.lex.edu.kachou`: ALLOW + reason + follow-up card, NOT fixed in this lane.**
The dictionary-correct fix is reading かちょう → かいちょう (and romaji kachou →
kaichou). The reading is exactly what the audio bake is fed, and K-65 requires the
manifest `text` to equal the declared reading: changing the reading without re-baking
that clip would red the audio gate and ship a pack whose audio says 課長 while its
surface says 快調. One clip of re-take + ASR is a pack-audio lane on the BOSGAME
runtime (never the 5090), budgeted as its own card. Meanwhile the generalized V1
enumerates the row every run as ALLOWED-with-reason, so the defect stays visible
instead of invisible as it was while the row was a noun.

## Acceptance (mirrors the board card)

1. `check_ja_lexicon.py` V1 covers every row with a kana reading and a kana form
   (form == reading), verb or not, with the kachou disposition evidence-backed.
2. `scripts/test_ja_lexicon_check.py` gains positive controls proving a drifted
   NOUN-row reading goes red — the class V1 could not see — plus the particle
   exemption and the script-tag surface class; suite green under both interpreters;
   what the generalization subsumes out of `VsClassDisposition` is recorded.
3. `validate_handoff --require-explicit-ledger-records` green; ledger closed.
   No publish, no tag, no version bump.

## Lane files (staged explicitly, never `git add -A`)

- `scripts/check_ja_lexicon.py` (gate change, named by this card)
- `scripts/test_ja_lexicon_check.py`
- `languages/ja-JP/lexicon/entries.jsonl` (2 missing `script` tags, D3)
- `state/notes/FIX-JA-KANA-DRIFT-ALLROWS-001.md`, `tasks/ROADMAP.yaml`,
  `state/task-state.json`, `state/evidence/FIX-JA-KANA-DRIFT-ALLROWS-001/*`

## Deferred / follow-up (created as board cards, not done here)

- `FIX-JA-KACHOU-READING-REBAKE-001`: reading+romaji かちょう/kachou →
  かいちょう/kaichou with the D5 dictionary evidence, then re-bake + ASR that one
  clip and shrink ALLOW back to its pre-card size.
- Observation banked for whoever owns function-word audio: `ja.lex.functionword.he`
  declares readings [へ, え] and its clip was fed へ (the spelling), while the row's
  own note says the particle is pronounced え in modern Japanese. V1 is form-vs-reading
  and cannot see that; it is a content/audio adjudication, not a gate defect.

## Resume recipe (if this lane dies mid-run)

1. `git log --oneline -5 && git status --short` — the tree may hold this card's WIP.
2. Re-run the measurements: `.venv/bin/python state/evidence/FIX-JA-KANA-DRIFT-ALLROWS-001/rule-shape.py`.
3. Gates: `.venv/bin/python scripts/check_ja_lexicon.py`; both interpreters for
   `-m unittest discover -s scripts -p 'test_ja_lexicon_check.py'`;
   `cargo run -q -p lts-langpack-cli -- lint languages/ja-JP`; `cargo test -p lts-langpack`;
   `.venv/bin/python tools/validate_handoff.py --require-explicit-ledger-records`.
4. Commit code, then evidence+ledger separately (board protocol), then
   `hermes kanban --board lts complete t_3d0aa3b4 --result "..."`.

## CLOSED (run 2, 2026-12-14)

Run 2 executed the resume recipe verbatim: reviewed run 1's uncommitted diff
field-by-field, re-ran the entire battery personally (code commit `ba4de8e9`),
closed the missing evidence files (`decision.md`, `kachou-disposition.md`,
`gates.log`), created the deferred follow-up as board child `t_1a634614`
(FIX-JA-KACHOU-READING-REBAKE-001), and flipped the ledger. Gate results:
`state/evidence/FIX-JA-KANA-DRIFT-ALLROWS-001/gates.log`.
