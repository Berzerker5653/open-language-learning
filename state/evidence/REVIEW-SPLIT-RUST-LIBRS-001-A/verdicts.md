# REVIEW-SPLIT-RUST-LIBRS-001-A — two-axis Pocock review verdicts (hermes-default, 2026-12-17)

Subject lane: SPLIT-RUST-LIBRS-001 slice A — util.rs + packdata.rs pure-move extraction from lib.rs.
Code 03e23dfd, ledger close eac87db2 (parent board t_7c204ea5; review board card t_0c083993).
Base for the byte-identity audit: 1082ded7 (= 03e23dfd^, rev-parse confirmed).
Contract: state/notes/SPLIT-RUST-LIBRS-001.md (slice-A section) + state/notes/PROGRAM-REVIEW-2026-12-15.md §1/§4.
Reviewer method: independent re-derivation with a DIFFERENT proof algorithm than the lane's committed
runner — strict unique-exact-signature derivation + brace-DEPTH ranges, WHOLE-FILE lib.rs reconstruction,
git-diff deletion-hunk reconciliation, two-way module-line classification, regex-tokenized name lists,
exact-indent test assertion, difflib residue dump (review_verify.py, committed beside this file; full
output verify.log). Probes ran on sha256-grounded RENAMED copies in a scratch worktree at 03e23dfd,
never the live tree. Lane proof re-run at the code commit; validate_handoff re-run at live HEAD.
Reviewer fixed NO code.

## OUTCOME: approved — axis A PASS, axis B PASS with 1 minor defect (FIX card t_554ad5d4 filed); 2 non-blocking observations

## AXIS A — SPEC: PASS

- Scope is exactly the contract. `git show --stat 03e23dfd` touches three product files — lib.rs
  (137 +-: 4 glue insertions + 133 deletions), util.rs (78, new), packdata.rs (70, new) — plus 7
  evidence files. No other product file, no Cargo.toml change, no test re-pin (repo-wide grep at
  03e23dfd: the carved names appear only in the lane files, the two re-export consumers, and one
  doc-comment prior-art mention in crates/storage/src/journal.rs:132-134 — no text pin anywhere).
- Moved set == the contract's move list, nothing less: util.rs = dimension_kebab, fnv1a, now_secs,
  rfc3339_utc (+ their doc comments); packdata.rs = PackGoals/PackGoal/PackPrereq (ALL fields
  pub(crate), per the cross-module struct-literal requirement) + parse_dimension, parse_state; test
  rfc3339_conversion_is_correct moved WITH its subject into util.rs `#[cfg(test)] mod tests`.
  Nothing more: derive_pairs, band_sort_key, reason/kind/state/band_kebab, parse_goal_modality,
  split_item_id all stay in lib.rs (reviewer-enumerated presence check, verify.log), and
  derive_pairs/band_sort_key are absent from both modules (leak check).
- BYTE-IDENTITY INDEPENDENTLY RE-DERIVED (verify.log BLOCK 1, exit 0): 9/9 items exact modulo the
  declared `pub(crate) ` prefix — prefixed counts 1/1/1/1 (fns), 2/9/5 (structs), an independent
  agreement with the lane's banked counts from a different algorithm; item line counts 19/21/12/10/
  4/16/7/6/24 identical to the lane's table. The moved test is byte-identical INCLUDING leading
  whitespace (exact-indent asserted per line; this lane has no dedent at all — items are column 0 in
  both files — so the review card's exact-indent-dedent rule reduces to byte identity, never
  min-common-collapse).
- Whole-file removal exactness (the check the lane runner does NOT perform): head lib.rs == base
  lib.rs − the 5 deletion-hunk ranges + the 4 glue lines, byte-for-byte (26,024 vs 26,024 split
  lines). Deletion-hunk reconciliation in base coordinates: [829..870] (dimension_kebab +
  parse_dimension + separators, 42 lines), [884..896] (parse_state, 13), [2156..2195] (fnv1a +
  3 structs, 40), [12941..12972] (now_secs + rfc3339_utc, 32), [13727..13732] (test, 6) — every
  deleted base line is blank or inside a carved item; every carved item is fully deleted inside
  exactly one hunk; nothing else deleted; no item split across hunks.
- Module files two-way classified: util.rs 79 split lines = 4-line `//!` header + 68 item lines +
  test-mod wrapper (#[cfg(test)] / mod tests { / use super::*; / test / }) + separator blanks,
  0 unclassified; packdata.rs 71 = 5-line header + 60 item lines + blanks, 0 unclassified. The only
  added bytes beyond moved items are the two module-doc headers, the two `mod` declarations, the two
  `pub(crate) use` re-export lines (name sets == the carved names exactly), and the tests-mod
  wrapper — all required new-file glue.
- lts_command_table + registration order unchanged, re-derived independently: brace-depth spans —
  macro_rules! lts_command_table 118 lines, wire_commands 12, wire_serve_commands 7 — all
  byte-identical base vs head; the macro-start..SERVE_COMMAND_NAMES region re-counts at the claimed
  169 lines (lib.rs:12897..13065 at 03e23dfd) and is byte-identical. Name lists re-tokenized with a
  regex (not the lane's line-rstrip): 5 desktop-only (smoke_ack..import_pack) + 111 shared
  (app_mode..error_review_grade) = 116 total, ordered-equal base vs head.
- Resolution shape correct: no `crate::packdata::` / `crate::util::` path exists anywhere at
  03e23dfd (repo grep empty), so the private `mod` declarations + crate-root `pub(crate) use`
  re-exports are the right shape; scenarios.rs:12 reaches the moved names through the root
  re-export (`use crate::{PackGoals, derive_pairs, now_secs, parse_dimension, parse_state,
  rfc3339_utc};` — derive_pairs staying is exactly the contract's disposition); packs.rs reaches
  the time fns the same way; the lib.rs tests-mod `use super::*` resolves through the re-exports
  (empirical backstop: the banked workspace suite ran green).
- Module-size rule honored: 78 / 70 lines, far under the ~1.5k prod-line cap.

## AXIS B — STANDARDS: PASS (1 minor defect, FIX card filed; slice A's own banking was correct)

- Commit/ledger hygiene: code 03e23dfd + ledger eac87db2 are task-scoped. The ledger diff flips ONLY
  the SPLIT-RUST-LIBRS-001 record (status ready→done, attempts 1, updated 2026-12-16 as an ISO
  date, evidence = 3 file paths that exist, notes/summary) plus the KANBAN.md row OPEN→CLOSED — no
  foreign task-state keys touched (contrast the 003J review's OBS-1). gates.log slice-A section is
  byte-preserved at HEAD (append-only respected across the slice-B commit; verified: HEAD's
  gates.log starts with 03e23dfd's 31 lines verbatim).
- Every commit-message claim reproduces: 26,152→26,023 lines (wc re-derived); 169-line span +
  5/111 name lists (re-derived above); verify_pure_move.py exit 0 at base 1082ded7 (reviewer re-ran
  it at the code commit in the scratch worktree: exit 0, PURE MOVE PROVEN — verify.log BLOCK 2);
  workspace suite 69 binaries / 654 passed / 0 failed / 3 ignored (the reviewer re-counted the
  03e23dfd banked raw log: exactly those numbers); serve walk-test 1 passed with the named test ok
  (banked 03e23dfd log); fmt/check/check-serve "0 errors 0 warnings" consistent with the banked
  gates.log.
- Build-verification basis (the reviewer did NOT re-run cargo; stated honestly): banked raw logs
  verified byte-for-byte from git history at 03e23dfd; 03e23dfd is an ancestor of slice B's base
  208080b4 with util.rs/packdata.rs ZERO drift between them (`git diff 03e23dfd 208080b4 --` on
  both = 0 bytes), so slice B's re-confirmed battery (run 667: 661/0/3 across 69 binaries,
  serve-walk 1 passed) empirically covers the slice-A code exactly as shipped; and CI descendant
  run 50008453495 (head 5c3d28ef, which carries slice A) is green on EVERY Rust job (rust-test
  ×4, rust-static, rust-conformance, desktop-smoke, schemas, web) — the run-level red is the
  security job (JS-advisory churn from the FIX-CI-JS-DEPENDENCY-AUDIT-001 lane), unrelated to this
  slice.
- validate_handoff: reviewer re-ran `--require-explicit-ledger-records` at live HEAD: exit 0,
  HANDOFF VALIDATION PASSED (14,657 data files; WARNs are the pre-existing optional-task set; the
  count is environment-sensitive, the exit code and zero-FAIL set are the audited claims). This
  retroactively confirms the ledger close's "validate_handoff exit 0" — see OBS-2.
- **DEFECT (minor, evidence hygiene — FIX card t_554ad5d4 filed, A2 pattern):** slice B's commit
  a3f4683c OVERWROTE the two raw cargo logs slice A had banked (test-workspace.log 471 +-,
  test-serve-walk.log 83 +- in `git diff --stat 03e23dfd HEAD`). The slice-A gates.log section says
  "full log: test-workspace.log"; at HEAD that name resolves to slice B's 661-test bytes, not
  slice A's 654 — a reader following the banked reference would measure a number that contradicts
  the claim. Repo rule: evidence logs are immutable records. Slice A's own banking was honest
  (claims true at commit time; the bytes survive in git history at 03e23dfd and the reviewer
  re-counted them), so this is not a rework of the slice — the FIX re-banks the two logs
  additively under slice-specific names + a gates.log addendum + a per-letter raw-log naming rule in
  the notes contract, so a later slice can never overwrite an earlier one's evidence again.
- Evidence discipline otherwise sound: slice-a.log banks the full proof output; carve + proof
  scripts committed for reproducibility; gates.log carries explicit per-gate exit lines.

## OBSERVATIONS (non-blocking, no FIX card)

- OBS-1 (commit shape): slices A and B bundled their evidence files INTO the code commits
  (03e23dfd: 7 evidence files alongside 3 product files; a3f4683c likewise), deviating from the
  repo's trio-separation precedent — the 003J review credited code/evidence/ledger separation, and
  the sibling Rust lanes of the same week (S1 d2203df0, S2 83bde006) kept code commits
  product-only with evidence riding the ledger commits. Zero content impact; the commits remain
  task-scoped. Future lanes: pick one shape deliberately — silent shape drift across sibling lanes
  is what makes ledger archaeology harder.
- OBS-2 (banked re-run): the slice-A gates.log note promises the validate_handoff re-run "after the
  ledger close" but its output was never banked; the reviewer's HEAD re-run (exit 0, above)
  confirms the claim is true at HEAD. Bank re-run outputs beside the note when they happen.

## FIX cards

- t_554ad5d4 — FIX-SPLIT-LIBRS-A-RAWLOG-001: re-bank slice-A raw cargo logs under slice-specific
  names (test-workspace-slice-a.log / test-serve-walk-slice-a.log from the 03e23dfd bytes) +
  append-only gates.log addendum + per-letter raw-log convention bullet in the notes contract.
  Evidence hygiene only; slice A's code and ledger stand as shipped.

Both axes PASS. Slice A ships as a proven pure move; the single defect is additive evidence
re-banking and does not touch the reviewed diff.