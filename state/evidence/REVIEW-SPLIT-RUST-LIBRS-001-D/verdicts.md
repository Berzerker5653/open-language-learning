# REVIEW-SPLIT-RUST-LIBRS-001-D — two-axis verdict (SPEC + STANDARDS)

Reviewer: Hermes default profile — Pocock two-axis pattern (REVIEW-A/B/C precedent).
Date: 2026-12-18. Review card: t_cf0931be. Lane card: t_52b966ed. Parent card: t_7c204ea5.
Subject lane: SPLIT-RUST-LIBRS-001 slice D (UX-001 + catalog banner-family carve).
Code commit: `4e51ee1a` "refactor(desktop): SPLIT-RUST-LIBRS-001 slice D — carve UX-001+catalog banner family into onboarding.rs + catalog.rs" (2026-12-17 20:20 MST; subject verified with git show).
Evidence: `658a6665`. Ledger close: `6b6f6da5`. Proof base: `dfe3897e` (= 4e51ee1a^, verified with git rev-parse).
Contract: state/notes/SPLIT-RUST-LIBRS-001.md "Slice D (closed 2026-12-17)" section + state/notes/PROGRAM-REVIEW-2026-12-15.md §1/§4.

Diff measured with git show --stat 4e51ee1a: lib.rs +4/−724, onboarding.rs +438 (new),
catalog.rs +322 (new) — 3 source files, 764 insertions / 724 deletions. No other files
touched. No Cargo.toml change. No product code outside the carve.

Reviewer method (independent algorithm, per card mandate — a DIFFERENT algorithm family
than both the lane runner and REVIEW-A/B/C): depth-based top-level declaration scanner
(brace/paren counting with full string/char/raw-string/comment awareness, including r#"…"#
and r# raw identifiers; zero regex literals; visibility-prefix-aware keyword detection)
+ banner-title range discovery (no hardcoded ranges) + three-stage per-decl identity
(raw bytes → expected pub(crate)-transform bytes → hand-rolled token stream with
rustfmt trailing-comma normalization; the deviation set DERIVED from the data, not
asserted) + splice reconstruction of head lib.rs from base (family-range deletion +
glue insertion; difflib opcode classification: deleted multiset == family content,
inserted == exactly the 4 glue lines) + whole-module byte accounting (header + banner +
transformed body, per-hunk token-equivalence for the two claimed rustfmt rewraps) +
brace-balance command-table span extraction + token-scanned ordered name lists +
#[tauri::command] conservation + whole-file test census + name-only presence scan for
the carved/neighbour checks (the 13k-line mod tests defeats line-based depth tracking
via multi-line raw strings — an existence check does not need it). Three negative
controls on corrupted in-memory copies. Lane proof re-run at the ledger close.
cargo fmt + validate_handoff re-run. Reviewer fixed NO code. All probes ran in a
scratch worktree at 6b6f6da5 (apps/ tree proven identical between code and ledger
commits: `git diff --stat 4e51ee1a 6b6f6da5 -- apps/` empty); never the live tree;
sibling WIP untouched.

## OUTCOME: APPROVED — axis A (SPEC) PASS; axis B (STANDARDS) PASS with 1 minor
## evidence-descriptive defect (DEF-1 filed, FIX card t_14bdd553 stocked per A2
## pattern) and 4 non-blocking observations.

## AXIS A — SPEC: PASS

Every contract claim (notes "Slice D" section, lane card, commit message) independently
re-measured; every number reproduced except DEF-1:

1. **Family & inventory.** Ranges re-derived by banner-title discovery (no hardcoded
   ranges): family = base L106–829 (724 lines); UX-001 sub-range L106–523 (418);
   catalog sub-range L524–829 (306 inclusive — the lane log's per-line count "305" is
   DEF-1; its endpoints are correct). 39 decls = 30 fn + 6 struct + 2 static + 1 const;
   onboarding side 18 (12fn+4struct+1static+1const), catalog side 21
   (18fn+2struct+1static) — kinds match the contract census exactly. The family range
   contains no non-decl items (blank/comment/decl only).
2. **Per-decl byte identity (39/39).** 37 exact after the pub(crate) prefix transform +
   2 rustfmt signature rewraps: resolve_data_dir (prefixed signature 103 chars) and
   install_pack (107 chars) — both > 100-char max_width, justification re-measured.
   The rewrap set DERIVED from the data == the claimed set {resolve_data_dir,
   install_pack} exactly. Token streams identical for all 39 (trailing-comma
   normalized). Raw-byte exact count is 0 — every decl carries the prefix (see OBS-1
   on the lane's "37 exact" terminology).
3. **lib.rs removal — splice reconstruction byte-identical.** head lib.rs reconstructed
   from base: base − family range + 4 glue lines == head, byte-exact. difflib: 11
   opcodes; deletes = 724 with content multiset == family range; inserts = 4 == exactly
   the glue lines (`mod catalog;`, `mod onboarding;`, `pub(crate) use catalog::*;`,
   `pub(crate) use onboarding::*;`). Line arithmetic closes: 24,351 − 724 + 4 = 23,631
   (wc -l measured on both sides).
4. **Module accounting — fully accounted, zero unexplained lines.** onboarding.rs
   (438) = 15 header lines (//! doc block + use set; all 11 expected crate imports
   present) + 3 banner lines + 420 body = 414 transformed base body + 2 rewrap hunks
   (per-hunk token-equivalence). catalog.rs (322) = 17 header (//! doc + use set; all 8
   expected imports present) + 3 banner + 302 body — byte-identical to the transformed
   base body. Banner blocks byte-identical in both modules. The 2 separator blanks
   inside the family range (base L523 between the sub-ranges, L829 trailing before the
   PRACTICE-GATE banner) are deliberately NOT moved — modules end at each sub-range's
   last `}`; format-only, arithmetic closes exactly (OBS-3).
5. **Command table & registration order.** macro_rules! lts_command_table +
   SERVE_COMMAND_NAMES span: 170 lines, byte-identical base vs head (macro body
   untouched). Ordered name lists token-scanned: desktop-only 5 == 5 (smoke_ack,
   install_pack, install_model, install_catalog_pack, import_pack — after the emit
   generator) and shared 112 == 112; registration order preserved.
   #[tauri::command] conservation: base 96 == head (lib + modules) 96; all 15 moved
   commands carry the attribute in their module.
6. **Tests.** Zero tests in the family range (measured — "tests move with their
   section" vacuously satisfied); whole-file test-function census 197 == 197
   (lib + modules): none moved, none added.
7. **Nothing more, nothing less.** Code commit touches exactly the 3 source files
   above; apps/ identical between code and ledger commits; the 4 glue lines are the
   only lib.rs additions; no Cargo.toml, no config, no sibling-lane files.
8. **Gates (re-run or reconciled).** Lane proof verify_pure_move_d.py re-run at
   6b6f6da5: exit 0, RESULT: PURE MOVE PROVEN, output byte-identical to banked
   slice-d.log. Reviewer proof (review_verify_d.py, this directory): exit 0, 64 PASS
   checks, 0 FAIL, 3/3 negative controls DETECTED. cargo fmt --all --check re-run at
   6b6f6da5: clean (exit 0) — the glue lines sit at rustfmt-sorted positions.
   validate_handoff --require-explicit-ledger-records re-run: exit 0, PASSED (7,737
   data files). Banked battery reconciled: test-workspace-slice-d.log = 70
   `test result: ok` lines, 678 passed / 0 failed / 3 ignored, WORKSPACE_EXIT=0;
   test-serve-walk-slice-d.log = serve walk-test ok, SERVE_WALK_EXIT=0; gates.log
   slice-D addendum: six gates PASS, check 0 err / 0 warn both feature sets.
   cargo check/test were NOT re-run by the reviewer (cold target dir; the banked logs
   are reconciled and the byte-identity proof is the stronger guarantee for a pure
   move).

## AXIS B — STANDARDS: PASS with findings (1 minor defect filed, 4 observations)

- **Lane contract compliance (notes hard rules).** Pure moves + re-exports only ✓;
  lts_command_table! body untouched + registration order preserved ✓ (byte-identical
  span, list equality); tests move with their section (zero in range) ✓; no module
  past the ~1.5k cap (438 / 322) ✓; per-slice gate set green ✓; slice-specific log
  names used (test-workspace-slice-d.log / test-serve-walk-slice-d.log — the
  FIX-SPLIT-LIBRS-A-RAWLOG-001 convention) ✓; git hygiene ✓ (three task-scoped
  commits: code → evidence → ledger).
- **Commit/ledger hygiene.** Code `4e51ee1a` (src only) → evidence `658a6665`
  (scripts + logs + gates.log addendum; append-only verified: 0 deleted lines in the
  diff) → ledger `6b6f6da5` (notes +116, task-state close record, KANBAN row).
  task-state at the close commit: SPLIT-RUST-LIBRS-001 status=done, all 15 evidence
  paths exist (verified one by one). KANBAN split-rust-librs row updated with the
  slice-D close + "Planner to stock REVIEW-SPLIT-RUST-LIBRS-001-D". Notes §Slice D
  records the pick-by-measurement, the moved/stayed correction list, the import-plan
  measurement note (data_dir cross-module import — 11 E0425s caught by cargo check
  before commit), and the run hygiene (banner-separator off-by-one found+fixed with
  banner bytes diff-verified; battery-vs-re-carve timing resolved via binary-link
  timestamp 20:19:58 vs re-carve window 20:20:04–08 + diff-verified trees).
- **AGENTS.md.** Docs updated in the same change ✓ (notes section shipped in the
  ledger close). No model binaries/secrets/generated dirs ✓. Testing minimum ✓:
  behavior unchanged (proven byte-identical), full workspace battery green at the
  committed bytes.
- **CODING_STANDARDS.md.** Section A: the lane-scoped gates named in the contract are
  green (fmt, check, test workspace, ledger validator); clippy is a CI-level gate
  (scripts/ci.sh rust job + ci.yml rustfmt/clippy components), not in the per-slice
  lane set — consistent across slices A–D (OBS-4). Section B judgement: no
  language-specific data into the engine, no persisted-schema/pack-format change, no
  ADR-worthy architectural decision (mechanical extraction on the established ladder)
  ✓.
- **Evidence discipline.** REVIEW-C OBS-1 resolution independently verified: the
  committed test-workspace-slice-c.log is a truncated run (ends mid-test, no
  WORKSPACE_EXIT terminator) and was left untouched as sibling WIP; the slice-D
  battery is the authoritative workspace gate for the lineage and is green. The
  review card's dirty-working-copy warning was honored (committed versions read via
  git show only; nothing reverted or staged from sibling lanes).

## DEFECTS (1 — minor, evidence-descriptive only; FIX card t_14bdd553 stocked per A2 pattern)

- **DEF-1 (lane-log range-count off-by-one).** Banked slice-d.log line 7 prints
  `catalog 524..829  (305 lines)` — the inclusive count of that range is 306
  (829 − 524 + 1). The line contradicts (a) its own range endpoints, (b) the family
  line on log line 5 (418 + 306 = 724 ✓; 418 + 305 = 723 ✗), and (c) notes L259
  ("catalog banner range L524-829 (306 lines: 3-line banner + 303 body…)" — the 303
  includes the unmoved trailing separator blank). Root cause identified by the
  reviewer: verify_pure_move_d.py L379 prints `fam_end-split_i` where the UX/family
  lines use the +1 inclusive form. **Descriptive only** — the carve itself is proven
  correct independently of the log line (catalog module accounting exact: 17+3+302 =
  322; family deletion byte-pinned at 724; splice reconstruction byte-identical).
  FIX scope (card t_14bdd553): correct the count expression, re-run the proof at
  base dfe3897e (must print 306 + RESULT: PURE MOVE PROVEN, exit 0, every other line
  unchanged), append a correction addendum to gates.log; do NOT rewrite slice-d.log
  (immutable banked record).

## OBSERVATIONS (4 — non-blocking, no FIX cards)

- **OBS-1 (terminology: "37 exact").** The lane's "37 exact + 2 re-wraps" counts
  transform-exact decls (after the pub(crate) prefix is applied); raw-byte exact is 0
  because all 39 decls carry the prefix. Same terminology class as REVIEW-C OBS-3
  (exact vs prefix-only vs rewrap under differing byte semantics; both records are
  true). Suggest the notes define the term at first use.
- **OBS-2 (line-count convention).** Lane per-item counts include leading doc/attr
  lines (carve_range's walk_up); the reviewer's decl ranges start at the
  attribute/keyword line. Example: resolve_data_dir lane 53→56 vs reviewer 35→38
  (both +3). Convention only; all totals reconcile.
- **OBS-3 (dropped separator blanks).** The 2 blank lines inside the family range
  (base L523 between the sub-ranges; L829 trailing before the PRACTICE-GATE banner)
  are deliberately not moved — the module files end at each sub-range's last `}`.
  Format-only; the line arithmetic closes exactly (24,351 − 724 + 4 = 23,631) and the
  lane's own byte-pinned removal proof accounts for both. Consistent with REVIEW-C's
  handling of the unmoved trailing separator.
- **OBS-4 (clippy coverage).** cargo clippy --workspace --all-targets is not in the
  per-slice lane gate set (slices A–D consistent); it is enforced at the CI level
  (scripts/ci.sh + ci.yml rust job), per the CODING_STANDARDS gate tier ("lane
  commits run the scoped gates for touched packages; full workspace sweeps run at
  release candidates only"). Informational: a byte-identical move modulo visibility
  prefixes + 2 rewraps is low clippy-risk, and cargo check is 0-warning on both
  feature sets at the committed bytes.

## EVIDENCE APPENDIX (verify.log in this directory)

- §1 Lane proof re-run (scratch worktree at 6b6f6da5, base dfe3897e): exit 0,
  RESULT: PURE MOVE PROVEN — output byte-identical to banked slice-d.log (diff empty).
- §2 Reviewer proof full output (review_verify_d.py committed beside this record):
  exit 0, RESULT: REVIEWER PROOF PASSED — 64 PASS / 0 FAIL. BLOCK 0 line counts +
  commit identity + apps/ code..ledger equality; BLOCK 1 banner-title range discovery
  (family 106..829 / 724; UX 418; catalog endpoints 524..829); BLOCK 2 inventory
  (39 decls = 30fn+6struct+2static+1const; sides 18/21 kinds == contract; no stray
  non-decl items); BLOCK 3 per-decl three-stage identity (37 transform-exact + 2
  rewraps; derived set == claimed set; rewrap justifications measured 103/107 > 100);
  BLOCK 4 splice reconstruction (head == base − 724 + 4 glue; difflib 11 opcodes,
  deletes == family multiset, inserts == glue exactly); BLOCK 5 module accounting
  (onboarding 15+3+420 with 2 rewrap hunks token-equivalent; catalog 17+3+302 exact;
  dropped separator blanks L523/L829 identified); BLOCK 6 command span 170 lines
  byte-identical + desktop-only 5 / shared 112 ordered lists equal + #[tauri::command]
  96 == 96 + all 15 moved commands carry the attribute; BLOCK 7 carved names gone /
  6 neighbours stay / glue anchors at rustfmt-sorted positions; BLOCK 8 test census
  197 == 197.
- §3 Negative controls (3/3 DETECTED): (1) string-literal corruption inside a carved
  decl → token-stream mismatch; (2) out-of-range lib.rs corruption (PRACTICE-GATE
  banner title char) → splice-reconstruction mismatch; (3) carved-struct field-line
  deletion → token-stream mismatch. The proof is not vacuous.
- §4 Gate re-runs at the ledger commit: cargo fmt --all --check exit 0 (clean);
  validate_handoff --require-explicit-ledger-records exit 0, HANDOFF VALIDATION
  PASSED (7,737 data files). cargo check/test not re-run (banked logs reconciled —
  §6).
- §5 Glue/fmt: glue anchors verified in §2 BLOCK 7; fmt clean at 6b6f6da5 → the 4
  glue lines sit at rustfmt-sorted positions.
- §6 Banked battery reconciliation (committed versions at 6b6f6da5):
  test-workspace-slice-d.log — 70 ok lines, 678 passed / 0 failed / 3 ignored,
  WORKSPACE_EXIT=0 (end 2026-12-17T20:27:11-07:00); test-serve-walk-slice-d.log —
  every_serve_command_name_resolves_through_the_wiring ok, SERVE_WALK_EXIT=0
  (20:27:59); gates.log slice-D addendum L156–174 (six gates PASS + run hygiene +
  REVIEW-C OBS-1 disposition); gates.log append-only check (git diff 658a6665^
  658a6665: 0 deleted lines); committed test-workspace-slice-c.log confirmed
  truncated (no terminator) and untouched.
- §7 Ledger hygiene: task-state status=done + 15/15 evidence paths exist at the close
  commit; KANBAN row updated; notes §Slice D present (ledger commit +116 lines).
- §8 Claim-vs-artifact cross-check: every quantitative claim in the lane card, commit
  messages, notes §Slice D, gates.log addendum, and KANBAN row matched measurement
  (724/418/306, 39/18/21, 438/322, 24,351→23,631, 37+2 rewraps, 170-line span, 5/112
  lists, 96 attributes, 197 tests, 678/0/3 over 70 binaries). The single discrepancy
  is DEF-1 (lane-log catalog count 305 vs 306).
- Reviewer proof script committed beside this record (review_verify_d.py) for
  reproducibility; probes ran in a scratch worktree at 6b6f6da5, never the live tree.