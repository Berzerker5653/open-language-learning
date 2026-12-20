# REVIEW-SPLIT-RUST-LIBRS-001-K — two-axis Pocock review, slice K (0798d8ed)

Date: 2026-12-20 (MST). Reviewer: hermes-default (fresh-context, this card).
Subject: `refactor(desktop): SPLIT-RUST-LIBRS-001 slice K - carve WARM-MOMENTS gentle-facts into warm_moments.rs`
(code 0798d8ed; proof base ee56ba16 = verified `0798d8ed^^`, and the src-tauri tree is IDENTICAL
ee56ba16..`0798d8ed^` — the card-first 22ae8115 between them touched only state/; evidence ce5c7b64;
ledger close 43682d6b; `git diff --quiet 0798d8ed 43682d6b -- apps/` clean — ledger-close tree ==
code-commit tree under apps/).

## Verdicts

| Axis | Verdict |
| --- | --- |
| (a) SPEC — does exactly slice K asked, nothing more, nothing less | **PASS** |
| (b) STANDARDS — repo conventions, commit/ledger hygiene, evidence discipline | **PASS** |

**0 defects, 0 FIX cards, 3 non-blocking observations.** This closes the MECHANICAL CARVE LADDER
(A–K) with the ladder's final rung proven.

## Reviewer proof (mandated DIFFERENT algorithm family)

`review_verify_k.py` — pure-file inputs (extracted via `git show ee56ba16:…` / `git show 43682d6b:…`
before the run; no git subprocess, no HEAD dependency, no unified-patch oracle — the lane derives
its stay-side by CONSTRUCTIVE rebuild with a brace-depth ITEM WALKER + bisect over sorted glue +
strict per-line shape classifier). Mine: removal range derived from a **difflib SequenceMatcher
opcode walk** over the whole lib.rs with **independent range arithmetic**, then PINNED to the
WARM-MOMENTS banner; per-decl identity via a hand-written string/comment/char-aware Rust-subset
**LEXER** + FORWARD brace-depth spans with **token-stream equality modulo exactly k located
`pub ( crate )` token groups** (k = 1 / 1 / 3); a whole-file reconstruction with **residue =
difflib unified_diff dump** (empty); consumption census cited by MEASURED base→head line pairs.
Result: **PASS=42 / FAIL=0, exit 0**.

Negative controls on MY runner, **6/6 DETECTED** (exit 1, tampered copies in scratch only):
over-prefix (double `pub(crate)`) / missing sanctioned prefix (struct decl) / stay-side line added
inside pathview.rs (the coupling leg bites) / body-tamper string literal (`capstone`→`capstons`,
caught by token-stream + byte-body) / re-wrap collapse (4-line signature rejoined onto one
>100-char line — tokens survive, cluster-shape + width + unwrap checks catch) / out-of-scope head
edit (`mod util;`→`mod utilx;`, caught by REPLACE opcode + reconstruction). Clean re-run after
controls: 42/0, exit 0.

Lane proof re-run: `verify_pure_move_k.py` copied under a new name (`verify_lane_k_repro.py`) with
REPO repointed to a DETACHED worktree at 43682d6b (live tip carries review commits; the worktree
pins the slice-K tree), run at `ee56ba16`: exit 0, `[ok]` block **byte-identical** to banked
`slice-k.log` (diff empty). Independent `cargo fmt --all --check` on the pinned worktree: **exit 0
(zero diff)**.

## Lane tolerance set (read from the runner header, enumerated per card mandate)

All reproduced: brace-depth ITEM-WALKER localization (not banner arithmetic); CONSTRUCTIVE
whole-file stay-side rebuild-and-byte-compare (covers the lts_command_table! region, tests mod and
every other stay-side line in one byte-exact assertion); strict per-line shape classifier with an
explicit re-wrap cluster grammar; structural coupling proof (pathview.rs byte-identical +
`pub(crate) fn unit_path_at` + live crate-root glob + unchanged call site); positivity pins exactly
5 prefixed lines and the command-table name list byte-identical with `learning_facts` registered
once; NEGATIVE CONTROLS 3/3 DETECTED in a detached worktree (banked `slice-k-negative-controls.txt`
re-grepped: 3× `exit 1 DETECTED`, baseline/restore re-runs exit 0).

## AXIS A — SPEC, every contract claim reproduced at base

- Diff shape: exactly two files (`lib.rs` M 47-line hunk, `warm_moments.rs` A 65 lines),
  67 insertions / 45 deletions.
- lib.rs **22,397 → 22,354** (git-show wc), arithmetic `22397 − 45 + 2 = 22354` exact. Module
  **65 lines**.
- Removal is exactly **ONE contiguous 45-line block**; opcode walk reports zero REPLACE, coverage
  22,352/22,352 equal lines. difflib's greedy window L1796 slid 2 lines above the true window
  across duplicated edge lines `['}', '']` (home_state's closing brace + pre-banner blank mirror
  the section's closing brace + trailing blank — the REVIEW-J class of artifact); pinned on the
  indent-0 banner title to the true window **base L1798–L1842** and proved alignment-identical
  (slid-off chunks byte-equal). Reconstruction: **head − the 2 glue insertions == base − window,
  byte-exact**, empty residue dump.
- Glue `mod warm_moments;` head **L34** and `pub(crate) use warm_moments::*;` head **L47**, both
  inside rustfmt-sorted declaration blocks (`verify < warm_moments < world` in both).
- **No tests moved**: deleted range carries ZERO `#[test`/`cfg(test)`; `#[test]` count invariant
  base→head (197); tests mod intact at head L9492 with `use super::*;` L9493; the four
  `learning_facts_at` test calls shift exactly −43 (base L14806/14870/14903/14928 → head
  L14763/14827/14860/14885).
- Prefix set = **5 lines, visibility changes not signature changes** (slice-A/D precedent).
  Token streams equal after stripping exactly one located `pub ( crate )` group per fn (129/57
  tokens) and THREE per struct (23 tokens: decl head + 2 fields). Old→new pairs:
  - `fn learning_facts_at(data: &Path, profile_id: &str) -> Result<LearningFactsView, String> {` → `pub(crate) fn learning_facts_at(` + 3-line param wrap (re-wrap, see next bullet)
  - `async fn learning_facts(profile_id: String) -> Result<LearningFactsView, String> {` → `pub(crate) async fn learning_facts(profile_id: String) -> Result<LearningFactsView, String> {`
  - `struct LearningFactsView {` → `pub(crate) struct LearningFactsView {`
  - `    days_active: u32,` → `    pub(crate) days_active: u32,`
  - `    units_done: u32,` → `    pub(crate) units_done: u32,`
  Census: exactly **5** prefixed lines in the module item region (no stray prefix).
- Re-wrap set **{learning_facts_at}, independently derived**: base signature measures **90** chars
  ≤ max_width 100; prefixed **101** > 100 → rustfmt splits the signature **1 line → 4 lines**;
  prefix-strip UNWRAP of the 4-line cluster rejoins to `PREFIX + base signature` **byte-exactly**;
  body **byte-identical** (18 lines). The lone token delta beyond the prefix group is rustfmt's
  vertical-list **trailing comma** after the last param — an artifact of the split, normalized in
  the token comparison, not a signature change. The other prefixed decl measures 98 ≤ 100:
  the measured re-wrap set is exactly {learning_facts_at}, matching contract + lane prediction.
- `lts_command_table!`: DEFINITION region **byte-identical** base L9282–9398 → head L9239–9355
  (independent lexer-token brace scanner); `learning_facts` registered exactly ONCE in the
  definition list, base L9300 = head L9257 (−43 shift consistent).
- Nothing more: two files, zero REPLACE opcodes, no other insertion. Nothing less: every numbered
  contract/gate claim reproduced.
- Stay-side consumption, cited per line (measured base, each shifted exactly −43 to head):
  `learning_facts_at` → lib.rs tests L14763/14827/14860/14885 via `use super::*` (glob re-export
  chain); `learning_facts` → macro definition list head L9257 + `#[tauri::command]`;
  `LearningFactsView` → return type of both prefixed fns (module-side) + test reads of its value;
  `days_active` → field reads head L14764/14828/14862/14895; `units_done` → head
  L14765/14861/14891. Zero declarations of any moved item remain in head lib.rs.
- Coupling (settled visibility question, verified): **pathview.rs byte-identical base→close**
  (399 lines); `pub(crate) fn unit_path_at(` still at pathview **L121**; crate-root glob
  `pub(crate) use pathview::*;` live (base L41 → head L42); the module writes
  `use crate::{data_dir, unit_path_at};` and the call line
  `let units_done = unit_path_at(data, profile_id)?` is byte-identical base-section → module.
  ZERO stay-side changes beyond the two glue lines — as the contract adjudicated.

## AXIS B — STANDARDS

- Commit shape follows `type(scope):` with a measured body (pick adjudication, coupling
  adjudication, prefix set with consumption, re-wrap widths, precedent citations C/D/F–J, G/I) —
  matches slices A–J hygiene; the ladder-CLOSED framing is honest (CARVE executed under the
  card's pick-by-measurement clause, not forced).
- Ledger close 43682d6b carries the full expected set: notes section (pick + coupling + surface +
  move + proof + gates + ladder status + open planner items a–d, none silently started),
  `state/task-state.json` (in_progress → done, attempts 3, active_task reset), `tasks/KANBAN.md`
  row, nine evidence files, raw `test-workspace-slice-k.log` + `test-serve-walk-slice-k.log`.
- Banked logs re-aggregated by me (not trusted): workspace **681 passed / 0 failed / 3 ignored
  across 70 result lines**, 0 FAILED markers, WORKSPACE_EXIT=0 — matches the slice-F–J baseline
  claim; serve-walk **1 passed / 0 failed / 321 filtered**, SERVE_WALK_EXIT=0.
- `validate_handoff.py --require-explicit-ledger-records`: banked exit 0 (14,675 data files — the
  live-tree count; see REVIEW-J OBS-2 for the disk-state-count nuance, verdict unchanged).
- Inventory discipline: `inventory_k.py` + `inventory-k.txt` per the 003P convention; WARM-MOMENTS
  45/3 the ONLY sub-100 section; every adjudicated-out residual reproduces its contract size
  (K-40 102, K-46 158, K-01 209, PATH-WHATSNEXT 405, K-43 513, SPEECH-005 1,464, UX-003 3,338,
  PRACTICE-GATE 1,674, K-15 773, WRITE-PRACTICE 729) — zero drift, nothing re-litigated. The
  LADDER-CLOSED claim is consistent with the banked inventory: no cohesive sub-100 member remains.
- Concurrency hygiene: negative controls ran in a detached scratch worktree at the code commit
  while the test battery owned the live tree — the recorded pattern from slices I/J, honored.

## Non-blocking observations (0 defects)

1. **Contract field-read line citations are 4/7 exact** (notes Slice-K section): `.days_active`
   is actually at base L14807/14871/14905/**14938** (contract cites L14808/…/**L14930**) and
   `.units_done` at L14808/14904/**14934** (contract cites L14809/…/**L14931**); the
   `learning_facts_at` call cites are all four exact. The CONSUMPTION claim itself is fully true
   (every field read stay-side; counts and shift verified) — doc-citation imprecision only, no
   code impact, no FIX card warranted. A future ledger touch-up could correct the four cites.
2. **Reviewer-probe honesty record** (lane numbers correct throughout; my probe bugs fixed
   before verdict): the raw substring `WARM-MOMENTS-001` appears in TWO stay-side comments (base
   L12282 indented comment, L14791 ///-doc) — banner pinning needs the indent-0 `"// TITLE"`
   anchored pattern; difflib slid the window 2 lines across duplicated `['}', '']` edge lines
   (same class as REVIEW-J OBS-1); the re-wrap cluster's rustfmt trailing comma must be normalized
   in token-stream comparison (byte-level UNWRAP join is the load-bearing assertion).
3. **First lineage slice whose re-wrap set is non-empty AND uniform-prefix** (5/5 items prefixed,
   exactly one re-wrap at 101/100 — the thinnest predicted margin in the ladder, 1 char): the
   contract predicted it pre-hoc from the prefix set and the fmt diff confirmed; keeping the
   derive-re-wrap-widths-up-front gate is what made this slice's shape checkable before running
   rustfmt at all.

## Files

- `review_verify_k.py` — reviewer proof runner (pure-file, lexer/token-stream + difflib
  opcode/pinned-window/residue family). Run:
  `python3 review_verify_k.py --base-lib B --head-lib H --mod M --base-pv P0 --head-pv P1`
  (extract via `git show ee56ba16:apps/desktop/src-tauri/src/{lib,pathview}.rs` and
  `git show 43682d6b:apps/desktop/src-tauri/src/{lib,warm_moments,pathview}.rs`).
- `verify.log` — runner output, 6 negative-control codes, lane re-run + byte-identity note,
  independent fmt leg, banked-log re-aggregation.
- `review-record.jsonl` — machine-readable verdict per repo review-record shape.
