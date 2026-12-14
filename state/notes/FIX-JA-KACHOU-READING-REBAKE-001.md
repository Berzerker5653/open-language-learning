# FIX-JA-KACHOU-READING-REBAKE-001 — notes contract

Board card `t_1a634614` (lts board), child of `FIX-JA-KANA-DRIFT-ALLROWS-001`
(`t_3d0aa3b4`), executing that card's decision D5 second half.

## Frozen contract (from the board body)

Row `ja.lex.edu.kachou` is 快調 "feeling fine"; forms+gloss are
dictionary-correct, the drifted fields are the declared kana READING かちょう
and romaji kachou (residue of JA-B1-003-FIX-001, which moved forms+gloss and
left readings+romaji behind). The dictionary adjudication is
`state/evidence/FIX-JA-KANA-DRIFT-ALLROWS-001/kachou-disposition.md`
(jmdict-simplified 3.6.2: 快調 = ent_seq 1200110, sole reading かいちょう).

Fix, one row, all fields, one clip:

- readings かちょう → かいちょう, romaji kachou → kaichou, dated notes
  annotation citing the disposition file;
- exactly this one clip re-baked + ASR-verified on the BOSGAME runtime
  (CPU-only qwen-TTS, never the 5090); K-65: new manifest text == new reading,
  new disk wav sha recorded in the row;
- the ALLOW entry `ja.lex.edu.kachou` removed from `scripts/check_ja_lexicon.py`
  in the same change (row becomes V1-clean; ALLOW 6 → 5, other entries
  untouched);
- id-keyed sweep of all lexicon shards: the row lives in exactly one shard
  (`lexicon/edu.jsonl`, measured 1 occurrence pack-wide before the edit).

## What shipped

- `languages/ja-JP/lexicon/edu.jsonl:20` — readings[0].text かいちょう,
  readings[1].text kaichou, notes += dated supersession annotation. One line
  changed (add/del 1/1), 50 shard rows re-parse.
- `scripts/check_ja_lexicon.py` — the kachou ALLOW entry deleted, exemption
  comment rewritten to the single-entry state with the ratchet provenance.
- `scripts/test_ja_lexicon_check.py` — `AllRowsKanaDrift.ALLOW_RULE` shrunk to
  5 entries with a comment naming why kachou left; the
  `PackRatchet.test_allowlist_is_exactly_the_known_set` pin follows the
  check's ALLOW set automatically (it asserts `seen == set(chk.ALLOW)`).
- One clip re-baked on BOSGAME (ssh bosgame, ~/LTS staging clone,
  ~/venvs/qwen-tts, model ~/pinned-models/qwen3-tts-customvoice; scripts
  md5-identical to the repo before the run): fed かいちょう (dry-run proved
  the input decision), new wav sha256
  739e92601f072291b2d56e72dfbe11bd1edf5dbf46ef28fb87af765b4c6f42ff,
  73004 bytes, 1.52 s, ASR `ok` ratio 1.0 (heard カイチョウ! with `--lang ja`
  — the exact gate code, per lts-pack-audio-qa). The row was copied back and
  spliced: exactly one manifest line changed vs HEAD.
- `languages/ja-JP/media/manifest.jsonl:965` — the re-bound row: text かいちょう,
  sha/bytes/seconds from the new disk wav. `synthesizer.model` reads
  `qwen3-tts-customvoice` (the BOSGAME model-dir name; 330 other rows already
  ship that string) and `model_sha256` is byte-identical to the old row
  (a0829281…), i.e. same weights — the field was NOT hand-edited to the
  GamingPC path spelling.

## Acceptance evidence

`state/evidence/FIX-JA-KACHOU-READING-REBAKE-001/gates.log` (full battery,
both interpreters), `bake.log`, `asr.log` + `asr.jsonl`,
`audio-invariance.py` + `audio-invariance.txt` (5539 clips: 0 disk-sha,
0 size, 0 text-vs-reading mismatches; exactly one rebound row).

## Explicitly not done

No publish, no tag, no version bump. Republishing the repacked audio stays a
separate owner-gated decision (the published archive keeps the old bytes until
then — CI audio-restore semantics unchanged, this lane added no rows).
