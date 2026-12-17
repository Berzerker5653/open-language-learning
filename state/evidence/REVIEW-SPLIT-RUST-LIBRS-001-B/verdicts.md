# REVIEW-SPLIT-RUST-LIBRS-001-B — two-axis Pocock review verdicts (hermes-default, 2026-12-17)

Subject lane: SPLIT-RUST-LIBRS-001 slice B — settings.rs pure-move extraction from lib.rs.
Code a3f4683c, ledger close c0a0eabb (parent board t_7c204ea5; slice-B lane card t_1f050537;
review card t_20a85f4f). Base for the byte-identity audit: 208080b4 (= a3f4683c^, rev-parse
confirmed). Contract: state/notes/SPLIT-RUST-LIBRS-001.md (slice-B section) +
state/notes/PROGRAM-REVIEW-2026-12-15.md §1/§4.
Reviewer method: independent re-derivation with a reviewer-written proof using a DIFFERENT
algorithm than both the lane's committed runner and the REVIEW-A reviewer proof — a real
Rust-subset tokenizer (comments, strings with escapes, raw strings, char literals vs
lifetimes are content-SENSITIVE atoms), unique-exact-signature + tokenizer-depth declaration
ranges, token-stream comparison after pub(crate)-run stripping, independently derived prefix
transform + byte comparison, MEASURED rewrap justification (>100-char rule), deterministic
two-pointer whole-file reconstruction + SequenceMatcher opcode classification, settings.rs
forward classification + declaration-region decomposition, base-vs-settings declaration order
(ground truth derived from both files), token-scanned command name lists + #[tauri::command]
conservation, wiring/forced-rewrite census, test-fn census, and two negative controls
(in-memory string-byte corruption + identifier corruption — both must be detected). Probes ran
on sha256-grounded RENAMED copies in a scratch worktree at a3f4683c, never the live tree.
Lane proof re-run at the code commit; validate_handoff re-run at live HEAD; banked raw logs
re-counted. Reviewer fixed NO code.

## OUTCOME: approved — axis A PASS, axis B PASS; ZERO defects; 5 non-blocking observations; no FIX cards

## AXIS A — SPEC: PASS

- Scope is exactly the contract. `git show --stat a3f4683c` = 10 files: TWO product files —
  lib.rs (674 +-: 25,503 → 24,833 lines, wc -l re-derived) and settings.rs (717, new) — plus
  8 evidence/contract files (carve_slice_b.py, verify_pure_move_b.py, run_tests_slice_b.sh,
  slice-b.log, gates.log addendum, the 2 raw cargo logs, the notes slice-B section). No
  Cargo.toml change (`mod settings` needs no manifest entry), no test re-pin (banked suite
  661/0/3 identical to the S1/S2 baseline — recounted from the raw log below), no other
  product file touched.
- Moved set == the contract's move list, nothing more and nothing less: settings.rs = 11-line
  `//!` module-doc header + use block (crate names 11 + std names 2 == the contract's 13 names,
  set-equal; rustfmt re-wrapped the crate use block) + banner block (settings.rs:19..25
  byte-identical to base lib.rs:1312..1318) + 42 carved declarations + `#[cfg(test)] mod
  tests` wrapper + the moved test. 42 = 39 fns + ImportPreview + ImportOutcome (both structs,
  fields pub(crate)) + PACK_GOALS_CACHE static — kind counts re-derived independently
  (BLOCK 1 manifest). Section boundary re-derived from the banner text: SETTINGS-001 banner
  1312..1318, section end 1952, PRACTICE-GATE-001 banner starts 1953 → 641 lines == the
  measured pick (0 hard blockers). All 42 base declaration ranges lie inside 1312..1952
  (membership asserted, BLOCK 3). The goal-lock family + PACK_GOALS_CACHE (base 1781..1934)
  are physically inside the range, as the notes state. Neighbours stay: data_dir,
  create_local_profile, parse_goal_modality, split_item_id, derive_pairs, band_sort_key,
  lesson_plan_at, practice_eligible, resume_profile_at, pack_goal_files, ProfileInfo, PackUnit
  — all still defined in head lib.rs (enumerated presence check, verify.log).
- BYTE-IDENTITY INDEPENDENTLY RE-DERIVED (review_verify_b.py, exit 0 — full output verify.log
  §1): 36/42 declarations byte-exact modulo the declared `pub(crate) ` prefix run (per-item
  prefix counts asserted: 1 per fn/static, 1 + field count per struct); 6 re-wraps
  token-stream-identical after comma normalization, the rewrap set == the known six EXACTLY
  (set_microphone_enabled_at, microphone_device_at, set_romaji_mode_at, set_kana_keyboard_at,
  profile_import_preview_at, profile_import_at — 6 of 6 used, none spare), and the
  justification is MEASURED, not asserted: exactly those six signatures exceed 100 chars with
  the prefix (rustfmt max_width). This agrees with the lane's banked claim (36 exact + 6
  re-wraps) from a different algorithm. Unlike the lane's whitespace-COLLAPSE rewrap fallback,
  the reviewer tokenizer treats string/comment content as atomic — the rewrap tolerance cannot
  mask a whitespace change inside a literal — and the negative controls (BLOCK 9) prove the
  proof DETECTS a string-byte corruption inside the moved test and an identifier corruption
  inside a carved fn body (both on in-memory copies; live files untouched).
- Moved test: profile_import_path_must_live_inside_the_data_dir, base 19388..19417 ==
  settings.rs 687..716, byte-identical INCLUDING leading whitespace (30 lines, exact-indent
  asserted per line); the test-mod wrapper is present (#[cfg(test)] / mod tests { / use
  super::*;); the test is absent from head lib.rs.
- Stayed tests per the notes' measured corrections: settings_microphone_and_romaji_round_trip
  (calls onboarding's create_local_profile + reads p.id),
  profile_export_writes_bundle_and_delete_is_one_shot, and
  a_supported_backup_restores_saved_words_and_history all STAY and are present in head.
  Census (BLOCK 8): flat test fns base=228 — the notes' corrected anchor, re-confirmed (not
  the parent review's ~199) — head=227 = 228 − 1 (the moved test), settings mod tests = 1
  (conservation holds). Enumerated moved-name references in head lib.rs: exactly the 3 named
  stayers + 4 incidental users (capstone_node_runs_the_full_ladder_on_the_reference_pack,
  claimed_orphan_lexicon_words_seed_new_material_for_a_b1_b…, learning_facts_counts_days_and_
  units_and_never_the_capsto…, simulated_word_listening_practice_unlocks…) — the notes' "four
  incidental-use tests stay and resolve via the re-export" is CONFIRMED; resolution is
  empirical via the green gates (0 errors). The stay-reason WORDING is imprecise — see OBS-2.
- Whole-file removal exactness (the check the lane runner does NOT perform): head == base −
  section (1312..1952) − moved-test range (19387..19417, incl. the preceding blank) + the 2
  glue lines, byte-for-byte (24,834 vs 24,834 split lines; deterministic two-pointer
  reconstruction — the authoritative alignment check). SequenceMatcher cross-check: ZERO
  replace opcodes (no substituted byte anywhere), zero insert anomalies (both insertions
  anchored: `mod settings;` after `mod scenarios;`; `pub(crate) use settings::*;` after the
  packdata re-export — rustfmt sorts the use block packdata < settings < util, as the notes
  state); two delete-opcode boundary artifacts enumerated and explained (SM aligns base 1310
  and 1951 '}' lines and blank 19418 across the deletion region — non-unique matching over
  repeated lines; a benign alignment shift, the reconstruction is exact).
- lts_command_table + registration order unchanged, re-derived independently:
  macro_rules! lts_command_table (base 12363) .. end of the SERVE_COMMAND_NAMES list (base
  12531) = 169 lines == head 11724..11892 = 169 lines, byte-identical. Name lists
  token-scanned (not the lane's line-rstrip): the desktop-only list at the wire_commands call
  site (head 11864..11870) = 5 idents (smoke_ack, install_pack, install_model,
  install_catalog_pack, import_pack), ordered-equal base vs head; the shared list (macro body,
  base 12363..12502) = 111 idents (app_mode..error_review_grade), ordered-equal; total 116.
  #[tauri::command] conservation: base 112 == head 98 + settings 14; all 14 attributes sit
  inside the carved section (they moved with it). Registration itself stays in lib.rs
  (wire_commands) outside the carved range — untouched.
- Resolution shape + forced-rewrite census: repo-wide `settings::` / `crate::settings` grep at
  a3f4683c hits ONLY the glue re-export line itself → zero path-qualification rewrites
  anywhere; forced-rewrite families: 0, old-new pairs quoted: none exist (BLOCK 7). The glob
  re-export rationale re-measured: exactly 21 of the 42 names would be left UNUSED in lib.rs
  under plain `cargo check` with an explicit 42-name list — 14 referenced only from lib.rs's
  cfg(test) mod + 7 not referenced in lib.rs at all (consumed inside settings.rs prod:
  parse_mode, read_bundle, preview_bundle, resolve_bundle_path, ImportPreview, ImportOutcome,
  PACK_GOALS_CACHE) — matching the commit's/notes' count of 21 (the wording "referenced only
  from cfg(test) code" strictly covers 14 of the 21; see OBS-2). The 0-warning bar is green
  as banked (cargo check + --features serve -p lts-desktop: 0 errors 0 warnings).
- Module-size rule honored: settings.rs 717 lines (wc -l), far under the ~1.5k prod-line cap.
- Build-verification basis (the reviewer did NOT re-run cargo; stated honestly): banked raw
  logs RE-COUNTED — test-workspace.log: 69 result lines, 661 passed / 0 failed / 3 ignored
  totals, 0 FAILED lines, WORKSPACE_EXIT=0 (end 2026-12-17T02:05:11-07:00);
  test-serve-walk.log: serve::tests::every_serve_command_name_resolves_through_the_wiring,
  1 passed. Both generic-name logs are UNTOUCHED since a3f4683c (git log: no later commit
  touches them — slice C followed the per-letter convention). gates.log slice-B battery
  (runs 666-667): fmt --all --check exit 0; verify_pure_move_b.py 208080b4 exit 0;
  validate_handoff exit 0. Serial-run discipline honored (run_tests_slice_b.sh: concurrent
  cargo test is the forbidden pattern — REFACTOR-RUST-INFRA-001 S2 close note, run 665;
  detached systemd-run unit lts-split-librs-001b-tests).

## AXIS B — STANDARDS: PASS (zero defects this slice)

- Commit/ledger hygiene: code a3f4683c + ledger close c0a0eabb are task-scoped. The ledger
  diff flips ONLY the SPLIT-RUST-LIBRS-001 record (attempts 1→2, updated 2026-12-16→2026-12-17,
  evidence += slice-b.log, notes rewritten to point at board card t_1f050537 + runs 666-667 +
  proof base 208080b4) plus the KANBAN.md row — no foreign task-state keys touched.
  gates.log append-only honored: HEAD's gates.log (6,701 bytes) starts with a3f4683c's 4,577
  bytes VERBATIM (cmp — re-verified at review time, PREFIX-OK; the FIX t_554ad5d4 addendum
  appends after).
- Every commit-message claim reproduces: line counts 25,503→24,833 (wc -l re-derived, BLOCK 0);
  settings.rs 717 (wc -l; the notes say "718 lines" = split-element count incl. the trailing
  empty — OBS-3); 42 decls = 39 fns + 2 structs + 1 static (kind counts re-derived); the six
  re-wraps named exactly + the >100-char justification measured; proof exit 0 at base 208080b4
  (reviewer re-ran it at the code commit in the scratch worktree: exit 0, PURE MOVE PROVEN —
  verify.log §2); workspace 69 binaries / 661 passed / 0 failed / 3 ignored + serve-walk
  1 passed (re-counted from the banked raw logs, above); fmt/check "0 errors 0 warnings"
  consistent with the banked gates.log. Measurement corrections honest: lib.rs 25,503 (not the
  parent review's 26,152) and 228 flat test fns (not ~199) — both re-confirmed by the reviewer
  (BLOCK 0 + BLOCK 8). The E0425 measurement-correction narrative (initial import plan missed
  slice A's re-exports; cargo check caught all 17; fixed before commit) is an honest process
  record, exactly what the measurement-wins rule asks for.
- validate_handoff: reviewer re-ran `--require-explicit-ledger-records` at live HEAD: exit 0,
  HANDOFF VALIDATION PASSED (14,666 data files; WARNs are the pre-existing optional-task set
  ADV-001/WEB-001/STORY-LISTEN-001; the count is environment-sensitive, the exit code and
  zero-FAIL set are the audited claims). This confirms the ledger close's validate_handoff
  claim at review time (the slice-A OBS-2 pattern — bank re-runs beside the note when they
  happen; here the re-run output IS banked, in verify.log §3).
- Evidence discipline: slice-b.log banks the full proof output (RESULT: PURE MOVE PROVEN +
  per-item table + gates); carve/proof/runner scripts committed for reproducibility
  (carve_slice_b.py, verify_pure_move_b.py, run_tests_slice_b.sh); gates.log carries explicit
  per-gate exit lines + the deferred-evidence narrative (run 666 hit the iteration cap → run
  667 resumed and re-confirmed — the commit message asserts only what ran). CODING_STANDARDS
  rule J8 honored (no gate weakened — every gate green as banked); no public-history rewrite;
  no out-of-scope additions in the diff (all 10 files slice-B scoped); the notes' doc claims
  are measured from artifacts (pick table re-derived: section sizes, pick 641/0-blockers,
  runner-up UX-002 488 clean).
- Raw-log naming: slice B banked under the generic names (test-workspace.log /
  test-serve-walk.log) because the per-letter convention (FIX t_554ad5d4) landed AFTER the
  slice shipped; the logs are intact and slice C followed the convention
  (test-workspace-slice-c.log exists). Continuity risk noted as OBS-4.

## OBSERVATIONS (non-blocking, no FIX card)

- OBS-1 (lane-proof docstring): verify_pure_move_b.py's docstring says the settings re-export
  goes "after the util re-export" — the proof's own code anchors it after the PACKDATA
  re-export (with the rustfmt-sort comment), and the bytes + notes agree (head lib.rs:24 sits
  between packdata:23 and util:25). Docstring-only inaccuracy; proof logic and content
  unaffected.
- OBS-2 (notes/commit wording precision, two instances): (a) the notes say
  settings_microphone_and_romaji_round_trip stays because "cross-module private-field access
  would not compile" — the reviewer's rustc privacy probe (clean compile, no E0616/E0425)
  shows a child module of the crate root CAN construct a root struct with private fields, read
  private fields, and call private fns. The stay decision is still CORRECT under the pure-move
  rule, but the operative coupling is name resolution: the test calls create_local_profile
  unqualified, which is not in settings.rs scope, and adding an import would break the moved
  test's byte identity. The notes' purity criterion carries the same imprecision. (b) "21
  names are referenced only from cfg(test) code" — the count 21 is correct under the
  operationally meaningful reading (names an explicit lib.rs list would leave unused under
  plain cargo check: 14 test-only + 7 unreferenced in lib.rs entirely), but strictly
  "referenced only from cfg(test)" covers 14 of the 21. Suggest future notes state the
  scope/resolution mechanism rather than the privacy claim.
- OBS-3 (line-count convention): notes say settings.rs "(718 lines)"; wc -l = 717 (the file
  ends with \n; 718 = split("\n") element count incl. the trailing empty). Commit message +
  ledger + gates use wc -l (717) consistently. Suggest the notes adopt wc -l for
  cross-artifact consistency.
- OBS-4 (raw-log naming continuity): slice B's raw cargo logs remain under the generic names
  because the per-letter convention landed after the slice shipped. They are intact (no later
  commit touches them) and slice C followed the convention — but a future slice writing to
  the generic names would repeat slice A's overwrite defect class against slice B's evidence.
  Cheap additive follow-up (NOT filed as a FIX card — no content lost, convention is
  forward-looking, A2 pattern reserves FIX cards for actual defects): re-bank the two logs as
  test-workspace-slice-b.log / test-serve-walk-slice-b.log from the a3f4683c bytes + gates.log
  addendum, mirroring the slice-A remediation.
- OBS-5 (commit-shape continuity): slice B bundles its evidence files INTO the code commit
  (REVIEW-A OBS-1 pattern continues; sibling lanes S1 d2203df0 / S2 83bde006 keep code
  commits product-only). Zero content impact; flagged once more so the lane picks one shape
  deliberately.

## FIX cards

None — zero defects found this slice. (Slice A's raw-log defect was remediated pre-review by
FIX t_554ad5d4; its convention bullet is cited above. The OBS-4 re-bank recommendation is
deliberately left unfiled — additive hygiene, no lost content.)

Both axes PASS. Slice B ships as a proven pure move — independently re-derived from a
different proof algorithm, zero defects, 5 non-blocking observations (2 wording-precision,
1 line-count convention, 1 hygiene-continuity risk, 1 shape-continuity).