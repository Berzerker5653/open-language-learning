# AUDIT-RU-STRESS-TABLE-001 — root cause, decisions, and what must happen next

## Root cause (one sentence)

The table is a **string index over the whole dictionary text**, but pass-2 lanes
were instructed to treat its per-base print as a **lexeme-and-form-scoped
dictionary verdict** — so for any inflected surface whose exact string is printed
elsewhere (a homograph, a proper noun, another case/number, or a cost-verb that
shares letters with a stand-verb) the print contradicts correct content.

## Why it burned both ways

* **False positives (measured, 2 of 16 M12 claims).** `стои́т` (stands) in
  ru-078 i7/i18: table prints `[[3]]` (the cost verb) → lanes filed a fix.
  Same mechanism is live on 7 more bases (see `mismatch-table.md`), each one an
  FP waiting for a lane to walk that row.
* **False negatives (this audit found them).** `стои́т` is also served for the
  **cost** sense in `ru.lex.shopping.stoit` (gloss "costs, is worth") and
  `ru.sent.cp.p34` ("Ско́лько стои́т бато́н хлеба́?"). ru.wiktionary `стоить`
  paradigm (2026-12-14): сто́ю, сто́ишь, **сто́ит**, сто́им, сто́ите, сто́ят —
  the pack row is wrong there and the table's `[[3]]` is right. The gate cannot
  see it because verb personal forms fall into the UNVERIFIED class by design
  (Zalizniak never prints them), and the naive print that would have hinted at
  it was being read backwards. A lane reading the *fixed* print sees the
  asymmetry instead of a verdict: `--explain` cannot adjudicate the stress, but
  it does say *which lexeme the table's number belongs to*
  (`top_parse.normal_form = стоить`).
* **Repo-internal contradiction (latent, high cost).** The M12 close promoted
  fix rows that **contradict the repo's own cited sidecar**:
  `M12-D-002` (хлеба́ → хле́ба) vs `scripts/data/ru-stress-verified.jsonl`
  "GEN sg of хлеб is end-stressed … Row stress is CORRECT" (gramota, 2026-11-29);
  `M12-D-003` (шире́ → ши́ре) vs the same file's "SOURCE DISPUTE … licensed
  variant". A future FIX lane that trusts the ledger will corrupt corroborated
  content. Resolve before any M12 follow-up FIX lane runs.

## Decisions taken in this card

1. **Convention documented, not invented.** The docstring now states the metric
   (1-based **character** index of the accented letter in the accent-stripped
   NFC base), the accent-carrier set, the bare-`ё` and grave rules, and the three
   measured collision classes, with worked examples `по́лка=[2]`, `сто́ит=[3]`,
   `стои́т=[4]`. It agrees with the pre-existing (test-only) scheme doc from
   FIX-RU-STRESS-TABLE-001, so nothing drifts.
2. **No table surgery.** Every audited print is faithful to the Zalizniak source;
   "correcting" `сахара`/`хлеба`/`ряды` to the modern served norm would make the
   table lie about its own source and would silently disarm the gate's real
   VIOLATION class. The fix belongs in the layer a lane reads.
3. **The footgun now self-adjudicates.** `--explain TOKEN [--lemma LEXEME]`
   prints the old fields **plus** the gate's own verdict class and
   `usable_as_correction_evidence`, so "content wrong" vs "table blind" vs
   "already cited" is a field, not an inference. Verdict classes:
   `CORROBORATED`, `SIDEWAY_LICENSED`, `NOT_IN_TABLE`,
   `UNVERIFIABLE_VERB_PERSONAL_FORM`, `TABLE_CONTRADICTS` (the only usable one),
   `NO_ACCENT_MARKED`.
4. **Behaviour pinned by test** (`scripts/test_check_ru_stress_paradigm.py::audit_units`):
   the convention units, the `полка` refutation, per-base source placements the
   table does *not* attest, and the hard invariant that **no audited base may
   print `usable_as_correction_evidence: true`**.

## Required follow-ups (cards, not prose)

1. **FIX-RU-STRESS-STOIT-COST-001** (created on the board, id in the completion
   metadata): correct the cost-sense `стои́т` surfaces to `сто́ит`
   (`lexicon/shopping.jsonl:42`, `sentences/content-parity-2026-10-12.jsonl:34`,
   then the media `labels`/`words` mirrors and a re-bake of the affected clips —
   `media/manifest.jsonl:2674` is bake-bound, REL-001 rules apply), and put the
   `у́став` SOURCE DISPUTE in front of the owner as a native-pick question
   instead of letting a lane guess.
2. **M13 rubric change** (owner/planner, non-blocking default already applied by
   this card): the pass-2 rubric must demand the `--explain` print **and** a
   dictionary quote; a raw `table_placements_for_base` number is no longer a
   citable correction. `m13_lookup.py stress` should delegate to
   `check-ru-stress-paradigm.py --explain` instead of re-emitting the raw print.
3. **Re-adjudicate M12-D-002 / M12-D-003** against the sidecar before any FIX
   lane touches those rows (they are currently scheduled work that would damage
   corroborated content).

## Verification

`gates.log` in this directory: `python3 -m unittest
scripts/test_check_ru_stress_paradigm.py -v` (repo venv) → **Ran 3 tests, OK**;
the full script battery incl. the `--check` gate → **PASS, 0 new violations**;
system python fails only on the pre-existing `import pymorphy3` (env artifact,
recorded per card); `--explain` prints for the FP bases shown verbatim.
