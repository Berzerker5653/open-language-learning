# FIX-M7-CONTENT-JA-001 — fix records (1 served JA defect row, month 7)

Surface quoted from `state/evidence/LEARNER-REVIEW-M7-001/defect-ledger.md` (M7-D-002)
and `review/EXTERNAL-SPOTCHECK.md` (ja-034#807). Dictionary evidence:
jmdict-simplified 3.6.2 (controller adjudication, recorded in the spotcheck).
Fix lane only — publishing stays owner-gated; pack version bumped
0.4.11 → 0.4.12, no tag.

## Row

| row | pack source | before → after | evidence |
|---|---|---|---|
| M7-D-002 | `lexicon/body.jsonl` ja.lex.body.fukkyuu | primary form + reading かふく → かいふく; kanji form 回復 unchanged; romaji kaifuku unchanged | jmdict-simplified 3.6.2: 回復 = かいふく; かふく = 下腹 'lower abdomen'. The kana was the only wrong element — the Hepburn transliteration already read kaifuku, corroborating the intended lexeme. Prior band-review context: rev-2026-11-20-a2-092 (changes-requested, 2026-11-20). |

Superseded-provenance handling: the row's 2026-10-08 kanji-form check claimed
'復興 derived by exact reading match' — that derivation ran against the wrong
kana (復興 is ふっこう, a different word carried separately as
ja.lex.global.fukkyuu2). The note is historical provenance (kept verbatim, per
evidence-immutability) and is documented as superseded inside
`generation.notes`.

## Blast radius sweep

- かふく occurs in NO sentence, cloze frame, curriculum activity, or orthography
  row (line-level grep over all served jsonl/yaml, excl. reviews.jsonl prose).
- Curriculum unit 154-recovery.yaml references `ja.lex.body.fukkyuu` five times
  by id only — id-based refs flow the corrected text/audio with no edit.
- Sibling rows with `fukkyuu` in the id (society4 ふっきゅう/復旧, global
  ふっこう/復興, media さいがいふっきゅう/災害復旧) are correct per jmdict and
  untouched.
- Verification: `verify_m7ja.py` → `verify-grep.txt` — **zero served hits**,
  plus a positive-presence gate (form/reading/media text all かいふく).

## Audio impact + audit chain

The defect was surface-changing: the baked clip spoke かふく (old manifest row
`text: かふく`, generated 2026-11-20 in the JA-A2-002-FIX-001 re-bake).

1. `generate-pack-audio.py --force --only ja.lex.body.fukkyuu` (qwen3-tts
   ono_anna, `--dry-run` confirmed the engine feed came from the corrected
   `readings(script)` = かいふく). Dry-run probe first per lts-pack-audio-qa.
2. First production ASR gate run: **MISMATCH ratio 0.0**
   (said かいふく, heard 'バイト君!' — 0.96 s clip, single-word turbo
   hallucination zone per skill notes). Recorded in
   `asr-final.jsonl.stale-first-take.bak`.
3. `bake-bestof.py --k 8` ladder: **pass@1, ratio 1.0, heard 回復**
   (`bestof.jsonl`); winner auto-applied + manifest row resynced from disk
   bytes (wav sha verified against row: `96369c2c…`, 0.8 s).
4. Re-gate of the recorded row with production `qa-asr.py`:
   **checked=1 passed=1 MISMATCH=0** (`asr-final.jsonl`, ratio 1.0,
   heard 回復).
   - Gate-invocation pitfall documented: `--lang japanese` selects the
     non-ja fold branch in `verdict()` (`lang == "ja"` exact match) and scored
     the correct take 0.0 with heard 回復. Re-run with `--lang ja`
     (whisper-cli accepts the code) → PASS. This was an invocation error, not
     a gate change; `verdict()` was never modified (gate integrity).

## Karaoke sidecar

`media/words.jsonl` row for the id re-written to the new token at whole-clip
timing (FIX-M6-CONTENT-JA-001 / FIX-M8-CONTENT-JA-001 precedent):
`{"w": "かいふく", "s": 0.0, "e": 0.8}` (new take duration).

## Review record

`languages/ja-JP/reviews.jsonl`: `rev-2026-11-30-m7jafix-001`
(approved, ai-assisted agent reviewer, non-human per owner decision 2026-11-19).

## Publish posture

Fix lane only. Published-archive drift note for the republish window: the
ja archive pinned in `catalog/packs.json` predates this fix (and predates
FIX-M8-CONTENT-JA-001's 0.4.11 rows); a republish of 0.4.12 is the
owner-gated follow-up (JA-REPUBLISH card family). Until then CI
pack-audio-restore can drift for the changed clip sha — known mechanism,
see lts-pack-audio-qa pack-release-publication reference.
