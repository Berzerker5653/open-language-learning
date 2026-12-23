# REVIEW-FIX-RU-LEX-MOCH-001 — two-axis review of the moch verb-family lane (board t_20869f54)

Reviewed lane: FIX-RU-LEX-MOCH-001 (board `t_f0bb070e`, parent FIX-RU-CORE-LEXEME-SUPPLY-001
`t_60469cdb`): ceremony `120cc338`, content `75c77c5c`, ledger close `b44dbda8`.
Reviewed tree: tip `5e1d6283` (lane tip `75c77c5c` is an ancestor, ancestry verified).
Verdict: **APPROVED — axis (a) SPEC PASS (5/5), axis (b) STANDARDS PASS.** 0 blocking defects,
0 mandatory FIX cards, 4 OBS. Full evidence: `state/evidence/REVIEW-FIX-RU-LEX-MOCH-001/verdicts.md`
(+ `review-record.jsonl`, `gates.log`, `exits.tsv`, `review-battery.sh`, `census-recompute.sh`,
`rev-census-{before,after}-recompute.json`).

## What this review had to prove that the lane could not prove alone

1. **The doctrine-(b) choice was forced, not cosmetic.** The lane measured the headword tie;
   the reviewer ran the counterfactual — the UNCHANGED `scripts/derive-ru-forms.py::derive()` on a
   copy of the shipped row re-keyed by the headword returns `([], "pos-mismatch:NOUN")`, while the
   same call on the shipped row returns `([], "")`. So (i) the headword-keyed verb row really is
   refused by the POS guard, and (ii) the 40-surface paradigm is exactly the generator's lexeme
   closure of the keyed preterit surface — nothing hand-written, nothing missing.
2. **The census attribution was recomputed, not read.** The census tool was re-run in a detached
   worktree at `75c77c5c^` and at HEAD; both outputs canonicalise to the SHA-256 of the lane's
   banked pair, and the entry-set diff is exactly `[mog x3, mozhet x1]` removed, none added.
3. **The non-ASCII trap was audited at codepoint level** (reading bytes, media/verdict text
   equality against the reading, and a damage-class scan of row notes + task-state notes + notes
   contract), because transport normalisation has dropped characters from ledger prose before.
4. **The install-path leg was checked for existence** (RU-SENTENCE-CLAIM-001 doctrine): the
   battery does contain `cargo test -p lts-desktop --lib installing_a_pack_warms … russian` and
   it passes at the tip in the reviewer's own run, so a pack-data lane is exercised by tests that
   install the pack — no finding.

## Gate posture at the tip (reviewer machine pass, `5e1d6283`)

The lane's `battery.sh` was byte-copied with only the output paths repointed (`review-battery.sh`;
the 17 step/command lines diff-identical) and re-run: **16/16 exit 0** (`nonzero steps: 0`),
including validate_handoff (PASSED, exit 0), the RU stress gate + its tests, `derive --check`
(`entries 4785, touched 0`), `langpack lint/validate` ru+ja, `qa_stories` (20 stories, 0 FAIL),
media_drift_census (`rows 6074 drift 0 missing 0 orphan_wavs 0`), the desktop install leg
(6 passed / 298 filtered), `langpack build`, and the two content audits.

## OBS (non-blocking) and the proposed housekeeping

- **OBS-1** `state/notes/FIX-RU-LEX-MOCH-001.md:85` states `derive --check ... entries 4784`;
  the gate's own JSON says `4785` in the lane's banked log **and** in this reviewer's re-run (and
  in a direct count of the lexicon rows). Notes-only — no commit message, task-state record or
  KANBAN row carries the wrong figure. Because evidence prose is immutable, the fix is an APPENDED
  dated correction, not a rewrite of line 85.
- **OBS-2** `census-attribution.json` omits the counting convention inline; future attribution
  files should carry a `convention` bullet (the repo's cross-lane lesson).
- **OBS-3** `asr-lane-verdicts.jsonl` marks a 0.83 take `ok` with no `threshold`/`selected`
  field; the selection is only visible in `lane-ladder-report.jsonl`.
- **OBS-4** the reviewed lane's KANBAN done row was written complete at the **ceremony** commit —
  completed-tense ledger prose one commit ahead of its evidence. Every claim in it verified true
  here, so nothing lied; the hazard is structural (a drifting later lane would strand a false
  row). Pattern call for the planner, same shape as the est-split precedent.

Proposed card (planner stocks, P3, zero product code): `FIX-RU-LEX-MOCH-NOTES-COUNT-001` —
append the dated 4784→4785 correction to the reviewed lane's notes file and add the
`convention` bullet to the census-attribution template guidance (OBS-1 + OBS-2).

## Reviewer boundaries respected

Reviewer fixed nothing in the reviewed lane — no product data, no lane ledger line, no lane
evidence file was touched (only reads, plus the reviewer's own new evidence directory and this
ledger record). `reviewer_category` is `ai-assisted`; qualified-human / native-speaker review is
not self-certified here, and the shipped rows stay `status: draft` with Human-review-required
notes. No version bump, no tag, no publish.
