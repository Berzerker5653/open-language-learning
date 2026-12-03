# Process memo — supply batches get a pass-2-grade audit gate before bake/publish

CARD: FIX-SUPPLY-JA-BATCH-AUDIT-001 (board t_358a62b1) · Class C3 / R-19 of
LEARNER-REVIEW-M10-001 · 2026-12-03

## What happened (measured, this file)

`languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` (185 rows, supply wave
CONTENT-SUPPLY-JA-001) was baked (audio manifest rows, ids ja.sent.a2sup.*) and
served after ONE frontier generation pass and narrow mechanical validation
(cloze containment only). It carried:

| defect class | rows | note |
|---|---|---|
| reading (kana) corruption | 20 | てつき/さんつくらべて/たちかい/がくしめました/すっていました/なきで/きせい/なぐめて/ぶんからない/ことっています/うえがって/はれかわる/むししあつい/がいに×2/はれあいだ/よろびました/ついて/なにでも/まががって |
| broken grammar/collocation templates | 3 | 袋にとってあります (collocation), 家賃がはいっていません (semantically reversed frame — a partial fix from FIX-M10-CONTENT-JA-001), 電車が悪くて (wrong adjective) |
| machine-stripped/incorrect glosses | 130 | 70% of the file — holes like "I checked the content of the .", "be ed", empty parens |
| corrupted romaji fields | 173 | 93% — the batch-wide class was the field generator's own bug: youon y-glides dropped (ちょう→"chiu") plus geminate loss |
| cloze containment | 0 | clean (下味-class pair was fixed in FIX-M10-CONTENT-JA-001) |

The M10 review caught the reading class only because it walks the SERVED pack
surface; the supply file itself had never been audited line-by-line. That is the
C3 gap: bake/publish happens upstream of any pass-2-grade linguistic review.

A second structural finding: **the mechanical screen itself was defective.** The
lane's first romaji-vs-reading check carried the SAME y-glide bug as the
generator that corrupted the field, so it "validated" 173 corrupt rows. A gate
that mirrors the producer's logic cannot see the producer's class of error.
The screen now compares stored romaji to `romaji_gen.py` output with EXACT
equality.

## Audit run (this card)

- 185 rows audited in 8 fresh-context chunks (~24 rows each) with the
  pass-2 rubric + M8 hardening (quote-verbatim both surfaces, jmdict lookup on
  served AND proposed forms, whole-line recheck): `verdicts/a2-01..08.md`.
- Raw fix claims: 150/185. Adjudication (main agent, lookups re-run):
  - confirmed language-surface defects: 23 (table in fix-records.md);
  - 1 language claim dismissed as FP (一点点 = valid sports register, jmdict
    compound-form miss class);
  - 54 mechanical gloss holes ⊂ 130 confirmed via independent retranslation
    lane (fresh-context revisers, 64+64 rows, all retranslated, main-agent spot
    audit 24 rows: quality pass, 2 polish corrections);
  - romaji class closed by deterministic regeneration (derived field);
  - all residual pykakasi reading flags are jukujikun/rendaku FPs
    (にほん/ひ/しな/めだま/きょう classes), adjudicated per row in verdicts.
- Quarantine needed: 0 — every defect was repairable at source. The quarantine
  rule below is codified anyway.
- Audio: 23 ids re-baked on the pack narrator + ASR-gated (gates.log);
  words.jsonl holds no rows for the changed ids (no karaoke retiming needed).
  Pack 0.4.14 → 0.4.15 reposide; publishing stays owner-gated.

## The gate contract (binding for every future supply batch)

A supply batch may NOT be baked or published until ALL of these are green:

1. **Mechanical screen green** (`state/evidence/FIX-SUPPLY-JA-BATCH-AUDIT-001/
   tools/screen_supply.py` — promote to scripts/ at next tooling lane):
   cloze verbatim in text; romaji EXACTLY equals `romaji_gen.py(reading)`;
   reading-vs-text pykakasi drift with EVERY flag adjudicated; gloss
   stripped-hole patterns zero.
2. **Pass-2-grade full-file linguistic audit BEFORE first bake**: fresh-context
   reviewers chunk the file (~24 rows), one verdict line per row, hardening
   rules verbatim (rubric copy: `AUDIT-RUBRIC.md`). Reviewer claims are
   DISMISSED without reading when they violate quote-verbatim or the jmdict
   both-sides rule. Main agent adjudicates; reviewers never edit pack files.
3. **Derived fields are generated, never authored.** romaji comes from
   `romaji_gen.py`; any hand-written derived field is a defect.
4. **Gates are tested against known-defect fixtures** (the corpus itself before
   the lane is the fixture): a new gate must fail on the pre-fix file, else it
   encodes the producer's bug.
5. **Any kana-surface (text/reading) change → re-bake the id + ASR gate**;
   text change → re-align cloze_targets verbatim; karaoke sidecar rows for
   changed ids retimed or dropped.
6. **Fix or quarantine, never ship-as-is**: a defective row is corrected at the
   source with a provenance note, or quarantined — row removed from the batch,
   media row dropped, reason in the lane record.
7. **Provenance note on every touched row** (which card, what changed, evidence
   dir pointer).

## Reuse kit

- `tools/screen_supply.py` — mechanical screen (fixed romaji rule + extended
  gloss patterns).
- `tools/romaji_gen.py` — canonical Hepburn generator (gate: stored == generated).
- `tools/chunk_supply.py` — audit chunker.
- `AUDIT-RUBRIC.md` — pass-2 rubric adapted for supply batches.
- `verdicts/` + `adjudication/` — full per-row verdicts, raw claims, fix tables.
