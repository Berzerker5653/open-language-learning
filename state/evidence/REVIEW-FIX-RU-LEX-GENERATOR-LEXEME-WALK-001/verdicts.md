# REVIEW-FIX-RU-LEX-GENERATOR-LEXEME-WALK-001 — two-axis verdict

- **Reviewed:** FIX-RU-LEX-GENERATOR-LEXEME-WALK-001 (board `t_00449661`,
  closed 2026-12-16) — code `cef94f7e` (scripts/derive-ru-forms.py, +308/-0),
  evidence `6520fc9f`, ledger `e1c36551`. All three ancestors of HEAD.
- **Review board:** `t_c32d4dbb`. **Reviewer:** hermes-default (ai-assisted),
  2026-12-16.
- **Method:** independent two-axis Pocock review per lts-concurrent-lane-commits.
  Every claim re-measured by the reviewer (`verify.py`, 71 checks, exit 0;
  `gates-rerun.log`); no claim taken from the lane's prose.

## VERDICT: approved-with-notes

Zero defects in the reviewed diff. Both axes PASS. No FIX cards against the
reviewed lane. The single note is **out-of-scope and benign**: the
`validate_handoff` red recorded at the lane's close was a pre-existing sibling
ledger edge (proven pre-existing by the lane's detached-worktree addendum) and
has since been independently repaired by `t_5894c4f6`, so the review HEAD is
green; the reviewed lane added no ledger violations (see §4).

---

## Axis (a) SPEC — the diff does exactly what the card asked: PASS

1. **The design decision is recorded with the parent census numbers as the
   constraint set and BOTH contamination proofs as explicit constraints**
   (`state/notes/FIX-RU-LEX-GENERATOR-LEXEME-WALK-001.md`):
   - Constraint set (§"Constraint set"): the parent census's 90-of-4652 rows,
     the 52-row/+811-surface blanket projection, and the 26-row/+321-surface
     out-of-POS-scope subset, each cited to
     `state/evidence/FIX-RU-LEX-FORMS-GAP-CLOSE-001/under-collection-census.json`.
   - **Contamination proof 1** (§ constraint list + re-measured): NOUN `честь`
     ("honor", `ru.lex.future2.chest`) also has a dictionary parse
     INFN,impf,tran with the same normal_form whose lexeme carries the chtit'
     verb paradigm; re-measured at this HEAD the sibling lexeme is 27 surfaces
     (26 VERB) and the existing POS_CLASS_COMPAT guard blocks all of them
     (V1 projects +0 for the row).
   - **Contamination proof 2**: the cost row `ru.lex.shopping.stoit`
     top-parses across stoit(Impe)/stoit(tran)/stoyat' — a POS-compatible
     walk would import the standing verb's paradigm into a "costs, is worth"
     row (the lexeme line FIX-RU-STRESS-STOIT-COST-001 already drew).
   - The DECISION section records option A (widening REJECTED, per-row
     adjudication stays the doctrine, read-only reporting mode ships) with the
     five sub-decisions and a constraint-survival table.

2. **The implementation is the card's option A only — a READ-ONLY reporting
   mode, no lexicon content change.** `git show cef94f7e --
   scripts/derive-ru-forms.py` is **additive-only: +308/-0** (reviewer-verified,
   verify.py [02]). The added structure is exactly the card's list:
   - a docstring design-decision section;
   - the `REGISTER_GRMEMES = ("Infr", "Slng", "Dist")` constant;
   - four small helpers (`_dict_attested`, `_is_register_parse`, `_member_pos`,
     `_sorted_uniq`);
   - `report_lexeme_siblings()`;
   - one `main()` branch (a third mutually-exclusive flag + its dispatch).
   **`derive()` is byte-identical** between `cef94f7e^` and `cef94f7e`
   (reviewer diff of the function body, verify.py [01]). `process()` and the
   `--write`/`--check` paths are untouched. No lexicon row, form, reading,
   gloss, or source is modified anywhere in the three commits.

3. **The measurements underpinning the rejection reproduce** (reviewer
   re-ran `--report-lexeme-siblings` at review HEAD; the regenerated report is
   **byte-identical to the banked evidence report**, verify.py [25]):
   - **41 identity-only rows**: the parent census keyed lexemes by
     `(normal_form, POS)` and structurally misses same-POS rows; keyed by
     lexeme identity the class is **87 rows of 4671** (46 census-keyed + 41
     identity-only), and **both contamination-proof rows** —
     `ru.lex.shopping.stoit` and `ru.lex.stories202611.pahnut` — are in the
     identity-only set (verify.py [28]-[31], [42]-[43]).
   - **5 blob rows**: exactly `stoit`/`pomeshaet`/`urezat`/`izmenit`/
     `otstoyat` (verify.py [40]-[41]) — merged paradigms under one normal_form,
     same-POS, so no POS/register filter bounds the walk.
   - **V1 26 rows / +446 surfaces, V2 24 / +423** (verify.py [32]-[35]);
     V3m 22/+360, V3l 19/+329, rescue_candidates 0 (verify.py [36]-[39], [52]).
   - **The register filter reproduces the parent adjudication exactly**: +0 on
     pahnut and +0 on chto (both `v2_adds == []`, verify.py [44]-[45]);
     register-withheld totals reconcile at 41 member entries / 23 unique
     surfaces (verify.py [46]-[47]).
   - **`ru.lex.family.est` semantic-mismatch flag**: gloss "there is; have"
     while the row's top lexeme carries the **58-surface EAT-verb paradigm**
     (verify.py [48]-[51]); dictionary-attested, POS-compatible, cohesion-clean
     — every guard stack projects +0 for the row, so only a gloss-aware reader
     sees the mismatch. Correctly flagged for the adjudication batch, not
     fixed here.

   No out-of-scope additions or omissions: the diff is the reporting mode and
   its documentation only; the rejection decision, the census-key correction,
   and the adjudication-batch population (24 V2-positive rows / +423 surfaces)
   are all recorded in the notes contract and the report's `decision` field.

## Axis (b) STANDARDS — repo conventions + ledger hygiene: PASS

1. **Reporting mode never writes; `--check` stays drift-only-green.**
   `report_lexeme_siblings()` opens lexicon shards read-only, prints JSON, and
   returns 0; it never calls `process(write=...)` (verify.py [15]-[16]).
   `--check` exits 0 with touched 0, added_forms 0, multi_before ==
   multi_after (4423) (verify.py [17]-[21]). Two consecutive report runs are
   byte-identical (determinism, verify.py [22]-[24]).

2. **Dictionary-attested doctrine.** Report projections use
   DictionaryAnalyzer parses only — `_dict_attested` filters
   `type(p.methods_stack[0][0]).__name__ == "DictionaryAnalyzer"` and every
   projection reads through it (verify.py [03]). `POS_CLASS_COMPAT` and
   `LEXEME_SCOPE` are **modeled, not modified**: both constants are present
   unchanged in parent and commit (verify.py [11]-[12]) and are consulted via
   `.get()` inside the projections. `REGISTER_GRMEMES` is referenced only by
   the reporting path — never inside `derive()` or `process()` (verify.py
   [13]-[14]) — matching the recorded sub-decision that the filter is doctrine
   for any future widening, not wired into `--write`.

3. **Ledger consistent; all evidence paths exist.** ROADMAP card present
   (`required_for_desktop_1_0: false`) and paired into
   `execution_scope.optional_tasks` (verify.py [53]-[55]); task-state done
   entry (attempts 1) whose six evidence paths all resolve on disk (verify.py
   [56]-[58]); KANBAN done row present (verify.py [59]); the evidence dir and
   the design notes file exist with all six banked files (verify.py [60]-[67]).

4. **`validate_handoff` — no SECOND FAIL; the lane added no violations.**
   At the lane's close the gate exited 1 with a SINGLE FAIL (the done-canary
   card's dependency on blocked FIX-M1-CONTENT-RU-001), proven PRE-EXISTING at
   HEAD 66b46d7f by the lane's detached-worktree addendum in its gates.log —
   the working-tree run showed the same single FAIL and nothing else. At review
   HEAD `8b34af6f` the reviewer re-ran the gate: **exit 0, 0 FAIL**
   (verify.py [70]-[71], gates-rerun.log GATE 4) — the pre-existing canary edge
   was independently repaired after the lane closed by sibling `t_5894c4f6`
   (FIX-M1-CANARY-LEDGER-PREREQ-001, `f5902053` + `77a190c1`). The reviewed
   lane is blameless for both states; the card body's "single pre-existing
   FAIL" premise was accurate at close time.

5. **No pack content, no audio, no version bump, no publish.** The three lane
   commits touch only `scripts/`, `state/`, and `tasks/` (file-by-file,
   verify.py [68]-[69]); no `languages/`, `catalog/`, `.wav`, `packs.json`, or
   manifest-version file appears in any of the three diffs.

## Gate re-verification (independent re-run at review HEAD 8b34af6f)

| gate | result |
|---|---|
| `scripts/derive-ru-forms.py --check` | exit 0 (touched 0, added_forms 0, multi 4423==4423) |
| `--report-lexeme-siblings` | exit 0; two runs byte-identical; regen == banked evidence |
| `scripts/check-ru-stress-paradigm.py --check` | exit 0 (0 new violations) |
| `tools/validate_handoff.py --require-explicit-ledger-records` | exit 0 at review HEAD (pre-existing red since repaired by sibling) |

The lane's own battery (9/10 exit 0; validate_handoff the pre-existing red at
close time) is banked in `state/evidence/FIX-RU-LEX-GENERATOR-LEXEME-WALK-001/`
(`gates.log` + `exits.tsv` + addendum).

## Defects

**None.** Zero defects in the reviewed diff; no FIX cards filed against the
reviewed lane. The est semantic mismatch and the 24-row/+423-surface
adjudication population are correctly handed to the next adjudication batch by
the lane's own decision record — they are content work, not review defects.

## Note (out of scope, benign)

The `validate_handoff` state moved between the lane's close and this review:
single pre-existing red at close (sibling canary edge, detached-worktree
proven) → fully green at review HEAD (sibling repair `t_5894c4f6` landed).
Recorded here so the ledger reconciles the card body's "single pre-existing
FAIL" premise with the current green gate. It does not touch the reviewed diff.

---

**Evidence:** `state/evidence/REVIEW-FIX-RU-LEX-GENERATOR-LEXEME-WALK-001/`
(verdicts.md, verify.py/verify.log 71/71, gates-rerun.log, review-record.jsonl).
**Contract:** `state/notes/REVIEW-FIX-RU-LEX-GENERATOR-LEXEME-WALK-001.md`.