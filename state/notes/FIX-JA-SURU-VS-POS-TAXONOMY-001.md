# FIX-JA-SURU-VS-POS-TAXONOMY-001 — disposition of JMdict suru-verb (`vs`) rows: POS value and surface policy

## Why this card exists

Surfaced while adjudicating FIX-JA-LEXICON-V1-CI-RED-001 (board `t_60c9a32f`, closed 2026-12-14).
Its gates.log §2e recorded, but deliberately did not answer, the open taxonomy question: JMdict
`vs` (suru) headwords land in the pack as `part_of_speech: "verb"` — 37 supply rows from
`supply-2026-12-03-ja2.jsonl` plus curated candidates — with surfaces that never contain する.
The lexicon-v1 card shipped all rows untouched and left the decision to this card.

## Contract (frozen)

Decide, WITH dictionary evidence, and record in `state/evidence/FIX-JA-SURU-VS-POS-TAXONOMY-001/`:

1. POS vocabulary for suru-verbs: a new value vs `verb` vs `verb`+note.
2. Surface-form policy for kanji-primary verb rows (does する belong in the surface?).
3. Per-row disposition for the enumerated ~43 candidate rows (the card body estimate; the
   census proved the true class is 38: 37 supply + 1 curated, the other 5 rows the parent §2e
   cited being godan verbs, not `vs` — corrected in decision.md §3 D3).

If the decision changes learner-facing audio input (forms/readings), rows move across ALL
shards by id-keyed enumeration (FIX-M12-CONTENT-RU-001 precedent) and audio re-bakes with ASR
per lts-pack-audio-qa / local-audio-transcription (BOSGAME lane, `~/mc-occupied` guard first).
Gates stay green (check_ja_lexicon + suite, validate_handoff). No publish, no tag, no version
bump.

## Outcome

Decision **D1/D2/D3 in `state/evidence/FIX-JA-SURU-VS-POS-TAXONOMY-001/decision.md`** (full
dictionary evidence, sources with URLs/license/access date, rejected alternatives with costs):

- `vs` = JMdict tag "noun or participle which takes the aux. verb suru" — the class label is
  **noun**, no new POS value, no `verb`+note. Measured pack convention: 1083 of 4435 rows match
  a `vs` headword, **1027 already noun**, the 38 verb-labeled ones the only outliers.
- Surface policy: noun stem WITHOUT する stays the taught surface; する is taught in sentences
  (corpus evidence in decision.md §2); pack invariant 0/4435 surfaces carry する, now pinned by
  a test.
- Disposition: the 38 rows relabel verb→noun (37 supply, POS-only; `ja.lex.rel.yori-modosu` also
  gloss "to reconcile" → "reconciliation; making up, being friends again", composed from its own
  JMdict glosses, + signed notes). Forms/readings/romaji/audio untouched for all 38 — manifest
  `text` == reading held for 38/38 clips (disk sha == manifest sha), so **no re-bake, no ASR**.
- Test gain: `scripts/test_ja_lexicon_check.py::VsClassDisposition` (2 tests, suite 13→15) pins
  the noun labels, the kana form==reading invariant V1 no longer scopes for these rows, and the
  no-する surface policy pack-wide.

Per-row table: `disposition-38.md`; machine artifacts: `vs-class.json`, `vs-census-summary.json`;
producers: `suru-census.py`, `apply_retag.py`. Gate battery + audio proof: `gates.log`.

Follow-up filed at close: generalize the kana form==reading check beyond verb rows (exactly
1 non-verb offender measured: `ja.lex.edu.kachou`; the missing-kana-form arm needs exemptions
for ~10 katakana/greeting rows — a gate change that must land with its own allow-list rationale).
