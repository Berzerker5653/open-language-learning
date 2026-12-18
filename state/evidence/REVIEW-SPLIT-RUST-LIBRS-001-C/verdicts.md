# REVIEW-SPLIT-RUST-LIBRS-001-C — two-axis verdict (SPEC + STANDARDS)

Reviewer: Hermes default profile — Pocock two-axis pattern (REVIEW-A/REVIEW-B precedent).
Date: 2026-12-18. Review card: t_442b04f0. Lane card: t_871c4d72. Parent card: t_7c204ea5.
Subject lane: SPLIT-RUST-LIBRS-001 slice C (UX-002 home carve).
Code commit: `aac34088` "refactor(desktop): SPLIT-RUST-LIBRS-001 slice C — carve UX-002 home section into home.rs" (2026-12-17 07:43 MST; subject verified with git show).
Evidence: `c798b3c0`. Ledger close: `dea505fe`. Proof base: `08555a05` (= aac34088^, verified).
Contract: state/notes/SPLIT-RUST-LIBRS-001.md "Slice C (closed 2026-12-17)" section + state/notes/PROGRAM-REVIEW-2026-12-15.md §1/§4.

Diff measured with git show --stat aac34088: lib.rs −500 lines, home.rs +525 lines (new),
5 lane-evidence files (+1,282). No other files touched. No Cargo.toml change. No product
code outside the carve.

Reviewer method (independent algorithm, per card mandate): hand-rolled content-sensitive
tokenizer (zero regex literals; strings, raw strings, char literals incl. \u{...} escapes,
// and /* */ comments scanned atomically) + per-declaration token-stream comparison after
pub(crate)-prefix stripping and rustfmt trailing-comma normalization + two-pointer
whole-file walk over lib.rs (range-skip + glue-line + substitution branches; SequenceMatcher
opcodes as cross-check only) + order-preserving inter-declaration sequence comparison +
command-table span byte-identity + token-scanned ordered name lists + #[tauri::command]
conservation + test census + struct/fn visibility census. Three negative controls on renamed
corrupted copies in a scratch worktree at aac34088 (never the live tree). Lane proof
re-run at the code commit. validate_handoff re-run at dea505fe. Reviewer fixed NO code.

## OUTCOME: APPROVED — axis A (SPEC) PASS; axis B (STANDARDS) PASS with 2 minor doc/ledger
defects (FIX card t_6ee36624 stocked, A2 pattern; no product-code or proof defects);
3 non-blocking observations. The pure move itself is proven twice by independent algorithms.

## AXIS A — SPEC: PASS

- Scope == contract, nothing more: the diff is exactly the measured carve + lane evidence.
  No out-of-scope additions; nothing less (every contract element below verified present).
- Carved range == measured pick: base lib.rs lines 826..1325 (1-based), 500 lines, banner
  `// UX-002: home, time-budget practice, capability progress` at 827 (dash-title-dash
  826/827/828). Independently re-derived (verify.log §1 BLOCK 1); notes claim confirmed.
- Moved set: 29 declarations = 18 fn + 8 struct + 2 const + 1 static, all 29 present in
  home.rs in base order (BLOCK 2/3). The notes' kind breakdown says "22 fns" — measured 18;
  22+8+2+1=33 contradicts the section's own "29 decls" total and the lane proof's own
  per-item table. Doc defect only (DEF-1); the total 29 is correct everywhere else
  (commit, proof, ledger, notes).
- Byte identity, per declaration (BLOCK 3): exact=7 (the 7 structs that already carried
  pub(crate): byte-identical), prefix-only=18 (pub(crate) prefix added, body token-identical),
  rewrap=4. Rewrap family measured: POLICY_YAML (4→5 lines, prefixed sig 101 chars),
  lexicon_texts (7→11, 103), lexicon_entries (6→10, 107), display_settings_at (30→33, 101) —
  all four exceed rustfmt max_width 100 after the prefix; justification measured, not
  assumed. Token streams equal modulo the prefix run + trailing-comma normalization for all
  29. Cross-check: lane/notes "25 exact" = 7 byte-exact + 18 prefix-transform-exact; 25+4=29
  and 7+18=25 both reconcile (OBS-3 terminology note).
- Removal exactness (BLOCK 4, two-pointer walk — authoritative): head lib.rs == base − range
  (500 lines) + 2 glue lines + 1 prefix substitution; every other byte pinned. Glue:
  `mod home;` at head L12, `pub(crate) use home::*;` at head L24 (BLOCK 10 anchors).
  Substitution: orth_confusable_pair base L3911 `fn` → head L3413 `pub(crate) fn` (BLOCK 8;
  the single in-range reference resolves through the glob re-export — hence the prefix).
  SequenceMatcher delete-opcode boundary shift across repeated blank/dash lines is the known
  benign artifact class (REVIEW-B precedent); walk total deleted = 500 == range length.
- Banner + header identity (BLOCK 5): home banner bytes == base banner bytes; header use line
  `use crate::{data_dir, orth_confusable_pair, packcache, packrows, packs, parse_dimension};`
  — same set as the notes' quote (rustfmt-sorted order differs; DEF-1 companion item 3).
- Inter-declaration content (BLOCK 5): order-preserving sequence comparison — 33 lines
  (gap blanks + the standalone 3-line // comment block, base 940-942 → home 133-135)
  preserved verbatim in order. The base's trailing separator blank (range last line, 1325)
  has no home counterpart: home's section sits at EOF — benign, accounted.
- lts_command_table + registration order unchanged (BLOCK 6): command-table span
  byte-identical (base 11726..11894 == head 11228..11396, 169 lines); desktop-only ordered
  list 5 idents equal; shared ordered list 111 idents equal (first=app_mode,
  last=error_review_grade); #[tauri::command] conservation 98 (base) == 96 (head) + 2 (home),
  and the in-range count == the home count. Notes claims confirmed.
- Tests per the notes' measured corrections (BLOCK 7): zero test attributes in the range,
  zero inside carved declarations; base total test attrs == head total == 197. No test moves
  with this section — the notes' claim holds. Neighbours stay (walk pins every non-range
  byte): PRACTICE-GATE section adjacent, orth_confusable_pair, lesson_plan_at,
  practice_eligible, PracticeQueueEntry/PlanItemView/PlanView all confirmed in place.
- Visibility census (BLOCK 9): base structs already carrying pub(crate) = 7 (notes: "7
  already had pub(crate), DisplaySettings gained it" — confirmed: DisplaySettings is the 8th,
  prefix-only); fns already pub(crate) in base = 0; all 29 home declaration signature lines
  carry pub(crate).
- Line counts (BLOCK 0, split convention as used by every committed artifact): base lib.rs
  24,836; head 24,338; home.rs 525. Notes/ledger/slice-c.log claims confirmed.
- Lane proof reproduction: verify_pure_move_c.py re-run at the code commit in a scratch
  worktree against base 08555a05: exit 0, "RESULT: PURE MOVE PROVEN" (verify.log §3). Two
  independent algorithms agree.
- Forced-rewrite families: none beyond the declared rewrap quartet + orth prefix
  substitution; every old-new pair quoted above. No residue outside the walk's accounted
  branches (the difflib residue dump is the SM boundary-shift artifact, explained).

## AXIS B — STANDARDS: PASS with findings (2 minor defects filed, 3 observations)

- Commit/ledger hygiene: code (aac34088), evidence (c798b3c0), ledger close (dea505fe)
  committed separately per the lane instruction; commit messages name base + claims; no
  public-history rewrite; no gate weakened (CODING_STANDARDS J8).
- Claim-vs-artifact cross-check (verify.log §5): slice-c.log header (base sha, line counts)
  reproduces; per-item table reproduces under the lane's transform-match terminology;
  notes' range/29-decls/rewrap-quartet/169-span/5+111-lists/zero-tests/glue claims all
  reproduce; serve-walk claim reproduces from the committed log (`every_serve_command_name_
  resolves_through_the_wiring ... ok; test result: ok. 1 passed`); workspace-suite handling
  is honestly labeled partial (OBS-1). Two claims do NOT reproduce: the notes' "22 fns"
  (DEF-1) and the task-state close record (DEF-2).
- Evidence discipline: raw logs banked under slice-specific names (test-workspace-slice-c.log,
  test-serve-walk-slice-c.log — the per-letter convention REVIEW-B OBS-4 asked for is
  honored); carve + proof scripts committed for reproducibility; slice-c.log banks the full
  proof output; the partial workspace log ends mid-run with an explicit
  "tests still in progress at commit time" narrative in the commit message.
- gates.log: no slice-C addendum (last addendum = slice-A re-bank 1e464d37; slice B banked
  one). Append-only rule honored (file untouched). Gate results live in the commit message +
  notes section; the enforced naming-convention rule is satisfied → OBS-2, not a defect.
- validate_handoff re-run at dea505fe (scratch worktree, exact ledger-close state):
  `--require-explicit-ledger-records` exit 0, HANDOFF VALIDATION PASSED (7,735 data files;
  WARNs = pre-existing optional-task set WEB-001/STORY-LISTEN-001 + scope notice — same
  set REVIEW-B documented). verify.log §4.
- DEF-1 (notes doc accuracy — minor): Slice C section numbers/quotes vs measurement.
  (a) "22 fns" — measured 18 at base 08555a05 (reviewer scanner + lane table agree);
  the breakdown sums to 33 vs the section's own correct 29; the notes' own protocol
  ("measurement wins and the correction is recorded") was not exercised. (b) orth line
  number: "line 3413" is the post-carve position; base position is 3911 — convention
  unlabeled. (c) use-line quote order differs from the file (set identical, rustfmt sort).
  (d) removal-exactness formula omits the +1 prefix substitution the walk requires.
  No product-code impact; FIX card item group 1-4.
- DEF-2 (ledger completeness — minor): the lane close instruction required appending the
  slice-C close record to the task-state SPLIT-RUST-LIBRS-001 entry AND the KANBAN row;
  dea505fe touched only the notes file. The KANBAN row was reconciled since by the evening
  planner pass (06272a79) and now reads "the lane close record lives in the notes Slice C
  section + task-state" — but task-state.json's entry still carries the slice-B-era
  narrative (2,526 chars; zero mentions of home.rs/aac34088/dea505fe; file last updated
  08555a05, pre-slice-C). The citation is currently dangling; the repo's status indexes
  under-report ladder progress. validate_handoff does not catch this (exit 0 anyway).
  FIX card item group 5 (+ OBS-1 adjunct check).
- SIM: this card changes no harness/config/skills/tooling (evidence artifacts only) → no
  sim-changelog entry, per REVIEW-B precedent.

## DEFECTS (2 — minor, doc/ledger only; FIX card t_6ee36624 stocked per A2 pattern)

- DEF-1: notes Slice C section doc accuracy (items a-d above; full citations + corrected
  values in the FIX card body).
- DEF-2: task-state.json SPLIT-RUST-LIBRS-001 entry lacks the slice-C close record; KANBAN
  row's "task-state" citation dangling until fixed.
Neither defect touches product code, the proof, or the gates. The slice's correctness does
not depend on either fix.

## OBSERVATIONS (3 — non-blocking, no FIX cards beyond the adjunct check)

- OBS-1 (workspace-suite completion open at close): contract gate 3 (cargo test --workspace)
  was still running when the lane committed and closed. Disclosed consistently (commit
  message, ledger notes, lane card result); the committed log is honestly partial — 5 binary
  summaries ok (25+5+5+5+5 passed), zero FAILED/panicked in the committed portion, tail =
  "has been running for over 60 seconds". No later commit banks a completed run (evidence
  dir untouched dea505fe..HEAD); the dirty working copy of test-workspace-slice-c.log is
  sibling-lane work and was NOT read or touched per card instruction. Mitigation: behavioral
  identity is independently proven at source level by two different algorithms — the only
  edits are visibility prefixes + measured rewraps — so regression risk from this move is
  ~zero; the suite is defense-in-depth. Recommendation (no card): confirm completion and
  bank the finished log (or record the outcome) BEFORE slice D (t_52b966ed, UX-001) builds
  on this base. The FIX card carries a cheap check-only adjunct for this.
- OBS-2 (gates.log addendum absent for slice C): slice B banked one (REVIEW-B verified
  PREFIX-OK 4577→6701 bytes); slice C's gate results live in commit messages + notes
  instead. Raw logs are banked under the convention's slice-specific names, which is the
  enforced rule. Optional addendum folded into the FIX card as item 6 (skip-if-costly).
- OBS-3 ("25 exact" terminology): the lane/notes count 25 "exact" under transform-match
  semantics (7 byte-exact + 18 identical after the declared pub(crate) prefix transform);
  the reviewer proof reports exact=7 / prefix-only=18 / rewrap=4 under byte semantics.
  Both are true; the arithmetic cross-reconciles (25+4=29, 7+18=25). Suggest future notes
  define the term at first use.

## EVIDENCE APPENDIX (verify.log in this directory)

- §1 reviewer proof output (review_verify_c.py at aac34088, base 08555a05): exit 0,
  RESULT: PURE MOVE INDEPENDENTLY RE-DERIVED — BLOCK 0 line counts; BLOCK 1 range 826..1325
  (500 lines); BLOCK 2 inventory 29 = 18fn+8struct+2const+1static, no non-decl items;
  BLOCK 3 per-decl token streams (exact=7, prefix-only=18, rewrap=4, order preserved);
  BLOCK 4 two-pointer walk (head == base − range + 2 glue + 1 substitution; SM boundary
  shift benign, deleted total == 500); BLOCK 5 banner/header/inter-decl sequence + EOF
  trailing-blank accounting; BLOCK 6 command span byte-identical + 5/111 lists + attr
  conservation 98==96+2; BLOCK 7 test census (0 in range; 197==197); BLOCK 8 orth
  substitution pinned (3911→3413, 1 in-range ref, not defined in home); BLOCK 9 visibility
  census (structs 7+DisplaySettings; fns 0; 29/29 home sigs prefixed); BLOCK 10 glue
  anchors (head L12/L24).
- §2 negative controls (3/3 DETECTED, controls passed): (1) string-literal corruption
  inside a carved decl (MASTERY_POLICY.yaml → MASTERY_POLICY_X.yaml) → BLOCK 3 token-stream
  mismatch; (2) out-of-range lib.rs corruption (PRACTICE-GATE-001 title char) → BLOCK 4
  walk mismatch; (3) carved-decl field-line deletion (pack_has_stress) → BLOCK 3
  token-stream mismatch. The proof is not vacuous.
- §3 lane proof re-run at the code commit (scratch worktree, base 08555a05): exit 0,
  RESULT: PURE MOVE PROVEN.
- §4 validate_handoff --require-explicit-ledger-records at dea505fe (scratch worktree):
  exit 0, HANDOFF VALIDATION PASSED (7,735 data files).
- §5 claim-vs-artifact cross-check table (committed evidence vs measurements; the two
  non-reproducing claims → DEF-1/DEF-2).
- Reviewer proof script committed beside this record (review_verify_c.py) for
  reproducibility; probes ran on renamed copies in scratch worktrees, never the live tree.