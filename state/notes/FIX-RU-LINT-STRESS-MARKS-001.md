# FIX-RU-LINT-STRESS-MARKS-001

Board: `t_fed2ce66` (lts board). Filed by FIX-CI-SH-JA-LEXICON-MIRROR-001
(board `t_bab3cbca`) run 1, 2026-12-14, after its full local `bash scripts/ci.sh`
attempt died in the conformance section. Parent of `t_bab3cbca` in the board
dependency graph — completing this card auto-resumes that one for its own
full-run evidence + ledger close.

## Scope

`cargo run -q -p lts-langpack-cli -- lint languages/ru-RU` exited 1 at HEAD with
`lint: 0 error(s), 128 warning(s)`, every warning `lexicon_stress_missing`, all
in `languages/ru-RU/lexicon/supply-2026-12-03.jsonl` (readings of rows 0-154,
the CONTENT-SUPPLY-RU-002 batch, landed f25f659f 2026-12-03). The lint command
fails on warnings>0 by design (`crates/langpack-cli/src/main.rs` Command::Lint);
the rule (`crates/langpack/src/audit.rs` ~743) requires exactly one combining
acute (U+0301) per Cyrillic word with >=2 vowels in readings. Pre-existing red
reproven IDENTICAL at pure HEAD 6492e94a in a clean worktree by the filing card;
it sat unnoticed ~11 days because CI never reaches lint (rust-conformance dies
earlier at the media-restore archive-drift step, tracked in tasks/KANBAN.md
REL-001 row) and local cards run targeted legs, never the full ci.sh.

Out of scope: ci.yml, scripts/ci.sh, the ja-lexicon gates, the archive-drift
republish (REL-001 lane), security-job reds. No publish, no tag, no version bump.

## Acceptance (frozen)

1. lint ru-RU exits 0 at HEAD, route NAMED with evidence:
   (a) content lane — dictionary-verified stress marks on the flagged readings,
   per-word ru.wiktionary/paradigm citation (FIX-RU-STRESS-STOIT-COST-001
   pattern x128), readings-only; or (b) gate-policy adjudication with its own
   owner-visible rationale. Never silently flip the fail-on-warnings design.
2. One full local `bash scripts/ci.sh` run attempted and banked; if a DIFFERENT
   pre-existing red blocks `CI OK`, file THAT as its own card (never fix
   out-of-scope, never relax a gate).
3. validate_handoff --require-explicit-ledger-records green; ledger close
   (task-state + ROADMAP record + KANBAN row + this notes file).

## CLOSE RECORD (2026-12-14, board t_fed2ce66, runs 1-2)

Route taken: **(a) content lane**. No gate, test or script was edited or
weakened; Command::Lint fail-on-warnings semantics untouched.

- Code: `21d21350` — readings[0].text of all 128 flagged sup2 rows carry exactly
  one U+0301 on the dictionary-stressed vowel; forms untouched (orthography);
  the 128 matching `media/manifest.jsonl` text fields moved WITH the readings
  (K-65); 3 provenance rows appended to `scripts/data/ru-stress-verified.jsonl`
  for the table-absent adjudications (валида́тор, уны́ло, делопроизводи́тель).
- Evidence: `e0a5c06c` — `state/evidence/FIX-RU-LINT-STRESS-MARKS-001/`
  (gates.log + lint-before/after logs + citations.json per-word decision table +
  fetch_stress.py/apply_marks.py tooling + stress-battery + langpack +
  qa_stories logs). Decision basis: 118 ru.wiktionary inflection-table rows
  (116/118 byte-match the vendored Zalizniak-2010 table; the 2 exceptions are
  table-ABSENT modern forms), 10 cited adjudications incl. 2 homograph
  resolutions (тупи́к=dead end vs ту́пик=seabird; та́мбур=vestibule vs
  ТАМБУ́Р=instrument); apply-time cross-check 125 MATCH / 3 ABSENT / 0 MISMATCH.
- Post-fix gates at the lane commit: lint exit 0 (0/0); validate 0/0; langpack
  `test` 0/0; `check-ru-stress-paradigm.py --check` 0 new violations (5,815
  tokens; SUSPECT 45→48 = exactly the 3 homograph-head pairs entering the
  reviewer queue by design); `cargo test -p lts-langpack` green;
  `qa_stories.py` 20 stories 0 FAIL.
- Audio impact: VERIFIED NONE — manifest sha256/bytes/file multiset identical
  HEAD~1→HEAD; exactly 128 manifest `text` fields changed, each old+one-acute;
  no wav re-bake (the acute notates the stress the clips already speak).
- Acceptance 2 (full ci.sh attempt): banked in
  `state/evidence/FIX-RU-LINT-STRESS-MARKS-001/ci-sh-run.log`; outcome and any
  filed follow-up card recorded in gates.log section 5.
- Ledger: this notes file + ROADMAP entry + task-state record + KANBAN.md row,
  this commit.
