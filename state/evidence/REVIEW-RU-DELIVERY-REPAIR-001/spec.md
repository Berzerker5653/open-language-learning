# REVIEW-RU-DELIVERY-REPAIR-001 — AXIS (a) SPEC (2026-11-29)

Reviewed commits: `6bd4fa0d` (fix audio: 300 re-voiced RU word clips + tier
delivery budgets in the ASR gate) and `22281d9f` (ledger). Contract:
`state/notes/RU-DELIVERY-REPAIR-001.md` (frozen lane contract). Judged from git
objects + the live tree at HEAD; every acceptance figure re-measured
programmatically — no claim was taken on trust.

**Verdict: APPROVED WITH NOTES — every contract obligation measured MET, no
omissions, no out-of-scope product changes.**

## Contract items, measured

1. **All 300 ids repaired+gated+applied (or in residuals)** — MET.
   `applied-ids-all.txt` = 300 unique ids. The manifest diff at `6bd4fa0d`
   removes exactly 300 rows and adds exactly 300 rows, and the touched-id SET
   equals `applied-ids-all.txt` exactly (Python set-diff: zero missing, zero
   extra). Manifest line order preserved (5032 lines, id-sequence diff vs
   `6bd4fa0d^` empty). All 300 current rows carry a complete
   `synthesizer {runtime,model,voice}` block and the required `notes` provenance
   string ("delivery repair RU-DELIVERY-REPAIR-001, was qwen3 ono_anna X.XXs")
   — 0 rows missing either. Voice mix on applied rows: ruslan-medium 225,
   irina-medium 65, Denis-medium 2, silero baya 8.

2. **Hard tier cap on candidates** — MET as claimed: `piper-report.jsonl` 299
   rows, 291 `pass@voice`, 8 `result:null`; `silero-report.jsonl` 8/8
   `pass@baya` (durs 0.44–0.63 s vs caps 1.0–1.45 s). gates.log claim "cap
   rejected 0" is consistent with every applied row fitting budget (below).

3. **Residuals rule** — MET. `residuals.jsonl` is 0 bytes on disk; the claim
   "nothing left for owner audition" is true against the tree.

4. **Silero fallback stayed within the 8 piper-exhausted ids** — MET exactly.
   Four sets are equal by measurement: piper-report `null`-result ids =
   `residual-ids.txt` = `residual-applied-ids.txt` = `regate-silero.jsonl` ids
   (8 each). No silero take was applied outside the exhausted set; no exhausted
   id was left unrestored.

5. **Production re-gate green over every applied id** — MET.
   `regate.jsonl` 292/292 `ok` + `regate-silero.jsonl` 8/8 `ok` = 300/300, and
   the 292 regate ids = applied-minus-residual exactly. Independent re-check
   against the manifest `seconds` fields: 0 of 300 applied rows exceed the NEW
   tier budget (stronger check than the regate — the gate the clips will meet
   on re-audit).

6. **Gate hardening matches the stated thresholds** — MET.
   `duration_cap()` in `scripts/qa-asr.py`: word-only RU texts
   (`[а-яё]+` fullmatch on stress-stripped text) get 1 vowel → 1.0 s,
   2 vowels → 1.45 s, ≥3 vowels keep the flat `1.3 + 0.45*vowels`; multi-word
   and punctuated texts keep the flat cap (conservative direction). The `ja`
   mora branch is byte-preserved from before. Thresholds are exactly the
   card's "1v 1.0 s / 2v 1.45 s".

7. **Kot-class unit test exists and is CI-routed** — MET.
   `DurationTierBudgetTest` in `scripts/test_qa_asr.py` pins кот cap = 1.0,
   1.36 s FAILS, 0.96 s PASSES, stress-marked кот same tier, рука 1.45,
   молоко flat, "кот спит" flat, ja unchanged. `.github/workflows/ci.yml:389`
   runs the whole file. Re-run at HEAD by this review: `python3
   scripts/test_qa_asr.py` → **8/8 OK** in 4.8 s.

8. **Word clips only / never list honored** — MET. All 300 ids match
   `ru.lex.*` (294) or `ru.contrast.*` (6); zero ids contain
   sent/story/journey/cloze. Atempo was never applied — clip durations are
   renderer outputs (0.31–0.9 s class), and the manifest `seconds` match real
   wav headers (25-row random disk spot-check: sha256, bytes, and seconds all
   match disk, 0 problems — the "disk-truth hashes" claim holds).

9. **Commit hygiene per contract step 7** — MET. Code commit stages only
   manifest + 2 scripts + the card's evidence dir; no pack version or catalog
   change rides the fix commit; RU-REPUBLISH-054-001 card + task-state entry
   created in the same cycle as contracted, and the KNOWN COST (CI
   audio-restore vs published 0.5.3) is recorded in gates.log and the commit
   message. (Republish shipped later the same day: board t_ad5c0931, ru 0.5.4
   published @ 96680da7.)

## Notes (non-defects)

- **N1 — kot audition evidence is narrative, not a candidate report row.**
  The other 299 have per-id rows in `piper-report.jsonl`; the kot pilot
  candidate lives only as gates.log/notes prose (scratch path) + its
  `regate.jsonl` row + the applied manifest row (0.383 s, piper irina).
  Sufficient — the production gate row is the durable evidence — but the
  naming is mildly confusing: `cand-pilot/report.jsonl` covers three OTHER
  ids (zhsh-1, vkhod, gvozd), not kot. Not worth a card.
- **N2 — 309 candidate wavs (~7.4 MB) under `cand*/` are committed.** The
  contract did not ask for them, but committed candidate audio is established
  repo precedent (`PACK-AUDIO-VERIFICATION-001/audition|fixtures` wavs; 650
  wavs tracked under state/evidence before this lane, 959 at HEAD incl. this
  lane's 309 — the ladder reports already carry the audition data, so the
  wavs are evidence redundancy, not scope creep). One pure-redundancy subset:
  8 byte-identical duplicate pairs in `cand-silero/` (`X.wav` == `X-baya.wav`,
  md5-verified) — folded as an optional cleanup into the FIX card raised on
  the STANDARDS axis.
