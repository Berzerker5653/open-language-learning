# REVIEW-SPLIT-RUST-LIBRS-001-F — two-axis review verdicts

**VERDICT: APPROVED on both axes** (AXIS A SPEC: PASS — AXIS B STANDARDS: PASS)

- Reviewer: hermes-default (board `lts`, card `t_91b0c33b`)
- Date: 2026-12-19
- Lane card: `t_685c7503` (SPLIT-RUST-LIBRS-001 slice F); ladder parent: `t_7c204ea5`
- Code: `98c35081` "refactor(desktop): SPLIT-RUST-LIBRS-001 slice F — carve
  UNIT-CAPSTONE-001 section-capstone section into capstone.rs" (subject verified
  verbatim with git show; the commit uses the em-dash form matching the ladder
  commit style — the card body's hyphen is a transcription artifact);
  proof base: `553c0766` (= `98c35081^`, verified with git rev-parse);
  ledger close: `e4d4c2e5` (direct child of the code commit)
- Defects: **none**. Observations: 2 non-blocking (OBS-1 reviewer tooling lesson;
  OBS-2 lane-side note-hygiene observation).

## 1. Reviewer method (different algorithm family — card mandate)

The lane runner (`verify_pure_move_f.py`) discovers the carve with banner/title
anchors and regex decl matching, counts braces naively from the first '{' line,
and compares per-decl after a byte-exact prefix strip (token compare only as a
rewrap fallback). REVIEW-E's reviewer proof used a whole-file Rust-subset lexer.
This reviewer proof (`review_verify_f.py`, committed beside this file; full
output in `verify.log`) uses a distinct family, per the card's own suggestion:

1. **Patch-derived splice** — the git patch of the code commit's lib.rs is the
   oracle for what changed (fetched with `git diff base code -- lib.rs`, never
   `git show`, so no commit-message body can pollute the hunk walk). An
   independent patch applier (hunk headers + body walk, every context and
   deleted line asserted against base) reconstructs head lib.rs and
   byte-compares. Nothing about the removal is re-derived from banner anchors.
2. **Removal-range arithmetic from the patch's '-' lines** — contiguity
   (base L1788-L2065), the 12+1+264+1 composition, per-line equality with
   base, neighbor context (retained blank before; WARM-MOMENTS separator +
   title after), insertions == exactly the two glue lines.
3. **Column-0 item tiling** — the 11 decl ranges (located by token signature
   match, extended UP over contiguous `///`/`#[` runs and DOWN by a
   string/comment-aware brace/semicolon balance) must tile the 264-line item
   region exactly: 255 content + 9 blank separators, zero unexplained lines,
   on BOTH sides. A structural completeness check neither prior proof performs.
4. **Per-decl token-stream comparison** (custom tokenizer: strings/char
   literals/comments opaque, whitespace-insensitive) for all 11 decls, PLUS
   raw-diff enumeration: every raw differing line must be exactly one
   sanctioned `pub(crate) ` prefix insertion (all 11 old->new pairs quoted in
   `verify.log` §5; visibility is not a signature, slice-A/D precedent — none
   false-flagged). Zero whitespace-only raw differences => the re-wrap set is
   EMPTY **derived**, not assumed.
5. **Whole-section difflib opcode classification + residue dump** — 253 equal
   lines, 11 prefix-only differing lines, ZERO residue.
6. **String/comment-aware brace balance** for the `lts_command_table!` span,
   cross-checked against a naive count on quote-free lines (span soundness).
7. **Wiring + conservation** — macro name-list order, `#[tauri::command]`
   census, test census, glue uniqueness + rustfmt-sorted positions, two-path
   use-block import resolution (module files read at the CODE commit, never a
   moved HEAD), carved-defs-gone scan, neighbor pins, splice-join cleanliness.
8. **Three negative controls** on corrupted in-memory copies (non-vacuity).

Provenance: all probes ran in scratch worktree
`/home/hunter/.hermes/cache/scratch/wt-review-librs-f` (git worktree add
--detach at `e4d4c2e5`). apps/ tree proven identical between code and ledger
commits before probing (`git diff --stat 98c35081 e4d4c2e5 -- apps/` -> empty).
The lane proof was re-run from a RENAMED copy with REPO repointed to the
worktree. The live tree was never modified by probes; sibling WIP untouched.
**The reviewer fixed NO code.**

## 2. Subject and scope

| measure | claimed | measured | verdict |
|---|---|---|---|
| files touched | 2 (lib.rs, capstone.rs) | numstat: exactly those 2 | MATCH |
| lib.rs numstat | +2 / -278 | +2 / -278 | MATCH |
| capstone.rs numstat | +293 / -0 (new) | +293 | MATCH |
| lib.rs wc -l | 23,243 -> 22,967 | 23,243 -> 22,967 | MATCH |
| capstone.rs wc -l | 293 | 293 | MATCH |
| arithmetic | 23,243 - 278 + 2 = 22,967 | closes | MATCH |
| removed range | 278 = 12 banner + 1 blank + 264 items + 1 trailing blank (base L1788-2065) | patch-derived, identical | MATCH |
| apps/ code..ledger | identical | empty diff | MATCH |

## 3. AXIS A — SPEC conformance: PASS

### 3.1 Range discovery (patch-derived, no hardcoded lines)
The removed range was taken from the patch itself: exactly 278 deleted lines,
contiguous base L1788-L2065, every line equal to base at that number.
Composition: 12-line banner block WITH closing separator (L1788-1799) + blank
(L1800) + 264 item lines (L1801-2064) + trailing blank (L2065) = 278, exactly
the contract's measured pick. Neighbors: base L1787 (retained blank) before;
base L2066-2067 = WARM-MOMENTS-001 separator + title after. Insertions across
all three lib.rs hunks == exactly `['mod capstone;', 'pub(crate) use
capstone::*;']` — nothing else added anywhere.

### 3.2 Per-decl identity + the sanctioned prefix pairs (11, all quoted)
- **Tiling** (new structural check): 11 decl ranges tile base AND module item
  regions exactly — 255 content lines + 9 blank separators = 264, zero
  unexplained lines on either side. Per-decl line counts (incl. doc/attr
  runs): CAPSTONE_ITEM_CAP 4, CAPSTONE_ITEM_SECONDS 1, band_key 10,
  capstone_pool 31, capstone_select 25, capstone_passes 11, capstone_plan_at
  86, capstone_plan 12, CapstoneResultView 9, capstone_complete_at 53,
  capstone_complete 13.
- **Token streams**: 11/11 identical (8 prefix-strip-exact + 3 raw
  byte-identical); **raw diff enumeration**: every differing line is exactly
  one sanctioned prefix insertion — **11 total: 8 signature + 3 field**
  (7 fn sigs + 1 struct sig + 3 CapstoneResultView fields), each quoted
  old->new in `verify.log` §5. Zero whitespace-only differences => **re-wrap
  set EMPTY (derived)** — the notes' "no moved signature exceeds the 100-char
  max_width" holds with no signature re-wrap anywhere.
- **No-prefix trio internal-only**: `capstone_select`, `CAPSTONE_ITEM_CAP`,
  `CAPSTONE_ITEM_SECONDS` raw byte-identical with NO prefix, and git grep at
  the code commit confirms ZERO consumers outside capstone.rs (the no-prefix
  choice is sound, not merely permitted).
- **Prefixed set justified by measured consumers**: band_key + capstone_pool
  consumed by pathview.rs (L278/L334/L342, across the glob re-export);
  capstone_plan_at / capstone_complete_at / capstone_passes consumed in head
  lib.rs tests; CapstoneResultView fields read by tests (res.items/res.correct/
  res.passed); capstone_plan / capstone_complete resolved by lts_command_table!
  through the glob re-export (attribute adjacency verified).

### 3.3 Splice + difflib
Head lib.rs reconstructed from base by the patch applier: **BYTE-IDENTICAL**
to the committed head. Whole-section difflib: 253 equal lines of 264; 11
prefix-only differing lines; **ZERO residue** (dump machinery present, empty).
Glue at rustfmt-sorted positions: mod list capstone < catalog < ctx <
explain...; glob re-exports capstone < catalog < home < onboarding < pathview <
settings. Splice join clean: home_state close `}` + retained blank + WARM
separator + WARM title.

### 3.4 Module accounting + use-block resolution
Accounting closes with zero unexplained lines: 16 header (7 `//!` doc + blank
+ 7-line use block + blank) + 12 banner + 1 blank + 264 items = 293. The
header shape matches the pathview.rs (slice-E) precedent exactly. Banner block
byte-identical base vs module. All **11 crate-root imports resolve**: 4 root
decls (PackUnit, PlanItemView, PlanView, pack_units) + 3 named re-exports
(fnv1a/now_secs/rfc3339_utc <- util::{...}) + 4 glob re-exports (data_dir <-
onboarding::*; lexicon_entries/orth_entries <- home::*; pack_goals <-
settings::*); `crate::ctx::PACK_NOT_INSTALLED` exists in ctx.rs; external
crates (serde, std, tauri, lts_storage, lts_langpack, lts_domain) present.

### 3.5 Command table + registration wiring
`lts_command_table!` macro definition **byte-identical base vs head, 119
lines** (string-aware balance cross-checked; span quote-free so the naive
count is sound); macro identifier sequence (registration order) identical;
`capstone_plan` and `capstone_complete` both still listed; `#[tauri::command]`
conservation **80 == 78 (head lib) + 2 (capstone.rs)** with the attribute
directly above each moved command. Glue present exactly once each; all 11
carved defs gone from head lib.rs; neighbors (fn home_state, WARM-MOMENTS-001)
intact.

### 3.6 Tests
Zero test attributes inside the carved range; whole-file census **base 197 ==
head lib 197 + capstone.rs 0** (lineage figure 197 matches REVIEW-E/D) — no
tests moved, none lost. The lib.rs tests-mod `use super::*` anchor resolves
the moved items through the crate-root glob (measured consumers in §3.2).

### 3.7 Gates + banked-evidence reconciliation
- Lane proof re-run at `553c0766` in the worktree: **exit 0, output BYTE-
  IDENTICAL to banked `slice-f.log`** (all 19 ok lines incl. the 119-line
  macro span).
- Workspace battery re-counted from the committed log: **681 passed / 0 failed
  / 3 ignored across 70 binaries** + `WORKSPACE_EXIT=0`; zero FAILED/panicked
  lines. Reconciles gates.log, notes and KANBAN simultaneously.
- Serve-walk: `every_serve_command_name_resolves_through_the_wiring ... ok` +
  `SERVE_WALK_EXIT=0` (1 passed, 321 filtered).
- gates.log **append-only proven byte-wise**: the pre-append content (+ the
  trailing newline the append added) is a verbatim prefix of the ledger-close
  content (1270 appended bytes; the ledger diff's single '-' line is the
  `\ No newline at end of file` marker re-emitted, not a deletion).
- task-state at `e4d4c2e5`: **27 evidence paths, all existing at that exact
  commit** (5 slice-F paths included). Notes carry the `## Slice F (closed
  2026-12-18)` contract section; KANBAN carries the slice-F close row.
- Reviewer re-runs at `e4d4c2e5`: `cargo fmt --all --check` **exit 0 (clean)**;
  `tools/validate_handoff.py --require-explicit-ledger-records` **exit 0**
  (HANDOFF VALIDATION PASSED, 7,739 data files; WARNs = the pre-existing
  optional-task/scope class, same as the lane's gate 6).

### 3.8 Negative controls (non-vacuity) — 3/3 DETECTED
NC1 string-literal corruption inside a PREFIXED decl (capstone_pool's "orth"
arm) breaks token identity after the sanctioned prefix strip; NC2 a corrupted
lib.rs line outside the carve breaks splice reconstruction; NC3 a deleted
CapstoneResultView field line breaks whole-section identity via the residue
classifier. (The first run's NC3 metric was wrong — see OBS-1.)

**Axis A conclusion**: the diff does exactly what slice F asked — the pure-move
extraction of the measured UNIT-CAPSTONE-001 banner range into capstone.rs
behind `mod capstone;` + `pub(crate) use capstone::*;`, byte-identical
behavior, lts_command_table + registration order unchanged (capstone_plan/
capstone_complete still resolve through the wiring), no tests moved, glue at
rustfmt-sorted positions, lib.rs 23,243 -> 22,967. Nothing more (2 files only;
the 16-line module header follows the pathview.rs precedent; the use block is
mechanically required and fully resolved; splice byte-exact; difflib residue 0)
and nothing less (arithmetic + accounting close; every contract claim
re-derived).

## 4. AXIS B — STANDARDS: PASS

- **Lane contract followed**: pure move; macro untouched; registration order
  preserved; the slice-F per-item prefix deviation from slice E's blanket
  transform is documented in the notes, the commit message and the proof
  docstring; slice-specific log names (hard rule from FIX-SPLIT-LIBRS-A-
  RAWLOG-001 — slice-f.log / test-workspace-slice-f.log /
  test-serve-walk-slice-f.log); serial detached battery (REFACTOR-RUST-INFRA-
  001 S2: unit lts-split-librs-001f-tests).
- **Commit/ledger hygiene**: code -> ledger, task-scoped commits; ledger close
  a direct child of the code commit with apps/ identical; gates.log append-only
  (byte-wise proven); task-state done + all evidence paths exist at the exact
  referenced names; KANBAN row reconciled; notes section complete (pick-by-
  measurement rationale incl. the K-01 grab-bag / K-46 mixed rejections, the
  corrected intertwinement note — capstone_passed/capstone_attempted_unpassed
  are lts_storage::Store methods, not in the range; purity analysis; gates;
  next-slice guidance).
- **AGENTS.md**: docs updated in the same change (notes §Slice F); testing
  minimum met (battery + census; the carve moves no tests by design and the
  proof pins that); content-as-code discipline (proof script committed, output
  banked, reproducible — byte-identical re-run proven).
- **CODING_STANDARDS**: lane gates green (fmt / check default+serve 0/0 / test
  / proof / validate_handoff); clippy remains the CI-level gate (consistent
  A-E, OBS-4 class — not a per-slice gate, by design).
- **Review pairing precedent**: verdicts + verify.log + reviewer proof script
  + review-record committed under `state/evidence/REVIEW-SPLIT-RUST-LIBRS-
  001-F/` (REVIEW-D/E dirs are the shape references); reviewer fixed no code;
  probes on renamed copies in a scratch worktree at the ledger close.

## 5. Defects

**None.** Every lane claim that could be re-derived from the bytes was
reproduced exactly (range, composition, decl kinds, tiling, transform counts,
re-wrap set derived empty, macro span, name-list order, attribute conservation,
test census, arithmetic, battery sums, evidence paths, ledger append-only
property). The first reviewer proof run's 2 failures were both reviewer-probe
bugs — see OBS-1.

## 6. Observations (non-blocking)

- **OBS-1 (reviewer tooling — SIM entry appended)**: the first proof run
  produced 2 failures, BOTH reviewer-probe bugs; every lane claim stood
  (REVIEW-D lesson "when your own re-check contradicts a claim, suspect the
  probe first" re-applied). Root causes: (1) the splice-join expectation
  asserted `}` directly under the retained blank, forgetting the WARM banner's
  OWN opening separator between them (the carve consumed the range between
  base L1787's blank and the WARM separator; the separator belongs to the
  WARM banner, not to the carve) — the actual join is correct; (2) NC3's
  detection metric used difflib's equal-line count, which is insensitive to a
  module-side line deletion (the sequence shrinks and equal stays at 253) —
  deletion-class corruption must be detected through the residue classifier
  (a deleted field line surfaces as a delete opcode), which the fixed NC3
  does. Lesson: a negative control's metric must be sensitive to the
  corruption class it injects. Fixed; re-run green 81 PASS / 0 FAIL.
- **OBS-2 (lane-side, note hygiene — no FIX card)**: the task-state `summary`
  field has been frozen at the slice-D text since the slice-D close (slice E
  and slice F closes appended to `notes` only). This is the pre-existing
  ladder convention (REVIEW-E's review verified the same shape without
  flagging it), no banked claim or gate depends on it, and this lane did not
  change it — observation, not defect. Recommendation (non-blocking): the
  ladder's next close may refresh `summary` or record the notes-as-record
  convention explicitly.

## 7. Numbers (all re-measured)

| quantity | value |
|---|---|
| carved range | base L1788-L2065 = 278 lines (12 banner + 1 blank + 264 items + 1 trailing blank) |
| decls moved | 11 (9 fn/async-fn + 1 struct + ... kinds: 7 prefixed fns + 1 prefixed struct + 3 no-prefix); tiling 255 content + 9 blanks |
| sanctioned prefix pairs | 11 (8 sig + 3 field), all quoted old->new |
| token streams | 11/11 identical (8 strip-exact + 3 raw-exact); re-wrap set EMPTY (derived) |
| splice | byte-identical reconstruction from the patch; insertions == exactly the 2 glue lines |
| module accounting | 16 + 12 + 1 + 264 = 293 (zero unexplained) |
| use-block | 11/11 resolve (4 root decl + 3 named + 4 glob) + ctx const |
| macro span | 119 lines, byte-identical, order identical; capstone_plan/capstone_complete listed |
| #[tauri::command] | 80 == 78 + 2 |
| test census | 197 == 197 + 0 |
| lib.rs | 23,243 -> 22,967 (-278 +2) |
| battery | 681/0/3 over 70 binaries + serve-walk 1/0, both exit-0 terminators |
| lane-proof re-run | exit 0, byte-identical to banked slice-f.log |
| fmt / validate re-run | exit 0 / exit 0 (7,739 files) at e4d4c2e5 |
| reviewer proof | 81 PASS / 0 FAIL; 3/3 negative controls DETECTED |

## 8. Close

APPROVED on both axes. No FIX cards: the carve is proven correct independently
and every evidence claim reconciles; OBS-1 is reviewer-side and recorded in
SIM, OBS-2 is a pre-existing-convention observation with an explicit
classification rationale. The reviewer fixed NO product code; probes ran in
the scratch worktree at the ledger close, never the live tree; sibling WIP
untouched. Next slice guidance per the notes contract stands (pick-by-
measurement; ~1.5k cap holds; PRACTICE-GATE/UX-003 out pending sub-banner
decision; SPEECH-005 measured-blocked) — note slice G has since shipped
(writing.rs, code b2fd4f7b) and carries its own review card.