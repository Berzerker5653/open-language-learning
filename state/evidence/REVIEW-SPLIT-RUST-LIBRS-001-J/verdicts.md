# REVIEW-SPLIT-RUST-LIBRS-001-J — two-axis Pocock review, slice J (f22796ba)

Date: 2026-12-20 (MST). Reviewer: hermes-default (fresh-context, this card).
Subject: `refactor(desktop): SPLIT-RUST-LIBRS-001 slice J - carve SPEECH-003 model manager into speech_models.rs`
(code f22796ba; base 7e422449 = verified `f22796ba^`; evidence 6cca7c93; ledger close 21fea6d6;
ledger-close tree == code-commit tree under apps/ — `git diff --quiet f22796ba 21fea6d6 -- apps/` clean).

## Verdicts

| Axis | Verdict |
| --- | --- |
| (a) SPEC — does exactly slice J asked, nothing more, nothing less | **PASS** |
| (b) STANDARDS — repo conventions, commit/ledger hygiene, evidence discipline | **PASS** |

**0 defects, 0 FIX cards, 3 non-blocking observations.**

## Reviewer proof (mandated DIFFERENT algorithm family)

`review_verify_j.py` — pure-file inputs (extracted from git before the run; no git subprocess,
no HEAD, no unified-patch oracle — the lane derives the removal from the committed patch), a
hand-written string/comment/char-aware Rust-subset LEXER, per-decl FORWARD brace-depth
extraction (anchor at column-0 `fn name(`, walk back the contiguous ///-doc/#[attr run),
token-stream comparison modulo one located `pub ( crate )` token group per decl, a difflib
SequenceMatcher whole-file opcode walk with residue dump, a banner-pinned true-window
recomputation, a whole-section zip alignment with per-line diff CLASSIFICATION (PREFIX vs
RESIDUE), and an independent brace/string/comment scanner for the macro spans. This is disjoint
from both the lane's git-patch-oracle/anchor+walk-back family and REVIEW-I's pinned-two-pointer
family. Result: **PASS=51 / FAIL=0, exit 0**.

Negative controls on MY runner, 6/6 DETECTED (exit 1, tampered copies in scratch only):
over-prefix (double `pub(crate)`) 7 fails; missing-prefix (delete_model) 7; body-tamper
(string-literal drift `unknown model id`→`unknown model`, 2 sites) 5; out-of-scope head edit
(`mod util;`→`mod utilx;`, caught by opcode walk + reconstruction) 5; rewrap-collapse
(install_model_at signature joined onto one >100-char line — tokens survive, zip residue +
width check catch) 6; glue-misplacement (`mod speech_models;` moved after `mod util;`,
catches the rustfmt-sorted-position assertion) 3. Clean re-run after controls: 51/0, exit 0.

Lane proof re-run: `verify_pure_move_j.py` copied under a new name with REPO repointed to a
DETACHED worktree at 21fea6d6 (HEAD must be the slice-J tree; the live tip carries slice K on
top and would pollute the patch oracle), run `7e422449`: exit 0, `[ok]` block **byte-identical**
to banked `state/evidence/SPLIT-RUST-LIBRS-001/slice-j.log` (diff empty).

## AXIS A — SPEC, every contract claim reproduced at base

- Diff shape: exactly two files (`lib.rs` M, `speech_models.rs` A), 79 insertions / 64 deletions.
- lib.rs **22,459 → 22,397** (git-show wc), arithmetic `22459 − 64 + 2 = 22397` exact. Module **77 lines**.
- Removal is exactly ONE contiguous 64-line block. difflib's greedy window L8643 is the SAME
  deletion shifted across the duplicated edge lines `['}', '']` (the `}` closing
  `speech_audio_at` equals the section's final `}`; the pre-banner blank equals the trailing
  blank); pinned on the SPEECH-003 banner run to the true window **base L8645–L8708** and proved
  alignment-identical (`base[d_start:s] == base[d2:s+64]`). Full-list reconstruction holds:
  **head − the 2 glue insertions == base − section, byte-exact** (zero replace opcodes, zero
  coverage gap: 22,395/22,395 equal). Neighbors: K-01 banner L8437 above, K-46 banner L8710 below,
  intact; glue at head **L30 / L43**, rustfmt-sorted between `settings` and `stats` in both blocks.
- **No tests moved**: deleted range carries ZERO `#[test`/`cfg(test)` lines; tests module stays at
  head L9535 with `use super::*;` at L9536; the `install_model_at` rejection test stays at
  head L10865 (base L10927 − 62; the −62 = −64 + the 2 upstream glue insertions).
- Prefix set = ALL FOUR decls, **visibility change not signature change** (slice-A/D precedent).
  Old→new pairs (token streams equal after removing exactly one located `pub ( crate )` group —
  67 / 94 / 76 / 99 tokens; doc/attr runs byte-identical):
  - `async fn available_models() -> Vec<models::ModelStatus> {` → `pub(crate) async fn available_models() -> Vec<models::ModelStatus> {`
  - `fn install_model_at(` → `pub(crate) fn install_model_at(` (the non-async decl; first of its kind in the lineage)
  - `async fn install_model(` → `pub(crate) async fn install_model(`
  - `async fn delete_model(model_id: String) -> Result<(), String> {` → `pub(crate) async fn delete_model(model_id: String) -> Result<(), String> {`
  Census: exactly **4** `pub ( crate )` token groups in the module (comments excluded), exactly 4
  code lines start `pub(crate) `, all fn decls; zero structs, zero field lines — confirmed.
- Whole-section zip (module from banner to EOF vs base section, 64 vs 62 lines): **4 diff pairs,
  4 classified PREFIX insertions, 0 residues**; the only structural delta is the removed
  section's trailing blank line (module EOF). Zero residue dump.
- Re-wrap set **EMPTY, independently derived**: prefixed decl widths [68, 31, 34, 74] all ≤ 100
  (contract quoted the same 68/31/34/74); module max line 92; my independent
  `cargo fmt --all --check` on the pinned worktree at 21fea6d6: **exit 0 (zero diff)**.
- `lts_command_table!`: DEFINITION span (119 lines) **byte-identical** base L9344 → head L9282;
  ALL **3 invocation spans** byte-identical (base L9487/L9503/L9513 → head L9425/L9441/L9451);
  registration: `available_models` + `delete_model` in the definition list, `install_model` in
  the wire_commands INVOCATION — contract's L9491 citation lands exactly on the
  `install_model,` name line inside the invocation starting L9487. All 4 defs gone from head lib.rs.
- Stay-side consumption, per decl: `available_models` → macro definition list (head L9282 span);
  `delete_model` → macro definition list (same span); `install_model` → head L9425 invocation
  span (serve-mode names via L9451); `install_model_at` → **serve.rs L350**
  `crate::install_model_at(...)` (serve.rs byte-identical base→close) + lib.rs test call
  **head L10865** via `use super::*`.
- Nothing more: two files, no other opcode; nothing less: every numbered contract/gate claim reproduced.

## AXIS B — STANDARDS

- Commit shape follows `type(scope):` with measured body (line counts, prefix set, re-wrap
  widths, precedent citations E/H + F–I) — matches slices A–I hygiene.
- Ledger close 21fea6d6 carries the full expected set: notes section (pick adjudication +
  cross-boundary surface + proof + gates + next-slice guidance), `state/task-state.json`,
  `tasks/KANBAN.md` row, `gates.log`, raw `test-workspace-slice-j.log` + `test-serve-walk-slice-j.log`.
- Banked logs re-aggregated by me (not trusted): workspace **681 passed / 0 failed / 3 ignored
  across 70 result lines**, 0 FAILED lines, WORKSPACE_EXIT=0 — matches slice-I baseline claim;
  serve-walk **1/0, 321 filtered**, SERVE_WALK_EXIT=0.
- `validate_handoff.py --require-explicit-ledger-records` re-run by me on the pinned worktree:
  **exit 0, HANDOFF VALIDATION PASSED** (WARN lines = the standing optional-task class also
  present in REVIEW-G/H/I windows).
- Lane runner's declared tolerance set (read from its header, enumerated per card mandate):
  dedent-free pure move; sanctioned 4-line `pub(crate)` prefix strip; EMPTY re-wrap set with
  every prefixed line ≤ 100 measured; reverse strip 59/59 item lines byte-exact; anchor+walk-back
  per-decl 4/4 (12/20/11/13 lines); macro definition + ALL 3 invocation spans byte-identical;
  negative controls 2/2 (over-prefix + missing-prefix each exit 1 in a detached worktree while
  the battery owned the live tree). All reproduced — the 2/2 controls' exact detections also
  re-verified in the banked `slice-j-negative-controls.txt`.
- Evidence discipline: carve script + `inventory_j.py`/`inventory-j.txt` (003P convention) +
  independent runner + slice-j.log + negative-controls + raw test logs all banked in
  `state/evidence/SPLIT-RUST-LIBRS-001/`; small-section-vs-exhaustion call EXECUTED with both
  candidates re-measured at base (SPEECH-003 64/4 picked over WARM-MOMENTS 45/3 — the stay-side
  `unit_path_at` coupling argument is checkable: `learning_facts_at` calls it, WARM-MOMENTS'
  decl, stay-side).

## Non-blocking observations (0 defects)

1. **Reviewer-probe honesty record** (lane numbers correct throughout; reviewer bugs fixed
   before verdict): difflib aligns a blank/brace-edged deletion across duplicated edge lines
   (here `['}', '']`) — pin on the banner run and prove the shift is alignment-identical before
   reading line numbers; SequenceMatcher insert blocks must be measured in the j-slots; my
   initial decl regex missed the non-async `pub(crate) fn` form (install_model_at — the first
   non-async carve in the lineage).
2. **validate_handoff file-count is tree-state-dependent**: banked lane log says 14,673 data
   files; my clean-worktree run says 7,742. The validator rglobs `.yaml/.json/.jsonl` on DISK
   under schemas/languages/examples/tasks/state, and the live tree carries ~6.9k additional
   gitignored state/languages artifacts (live tree measures 14,607 under just languages+state).
   PASS verdict identical both ways; next lane should note the worktree/live distinction in the
   gate line so counts stop looking like drift.
3. **First uniformly-prefixed slice with a measured-empty re-wrap set** (all four prefixed
   widths ≤ 74, module max 92): strengthens the E/H predicted-empty pattern; if WARM-MOMENTS or
   a future slice ships, deriving re-wrap widths from the per-item prefix set up front remains
   the cheap gate that it was here.

## Files

- `review_verify_j.py` — reviewer proof runner (pure-file, lexer/opcode/zip family). Run:
  `python3 review_verify_j.py --base-lib B --head-lib H --mod M --serve S` (extract via
  `git show 7e422449:apps/desktop/src-tauri/src/lib.rs` etc.).
- `verify.log` — runner output, negative-control summary, lane re-run, fmt + validate_handoff legs.
- `review-record.jsonl` — machine-readable verdict per repo review-record shape.
