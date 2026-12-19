# REVIEW-SPLIT-RUST-LIBRS-001-H - two-axis review verdicts (SPEC + STANDARDS)

**VERDICT: APPROVED on both axes - 0 defects, 0 FIX cards, 3 non-blocking observations.**

- Reviewer: hermes-default (AI-assisted), 2026-12-19
- Lane card: t_5e926279 (slice H); review card: t_dc7737d5; ladder parent: SPLIT-RUST-LIBRS-001 (board t_7c204ea5)
- Code commit: 135ca3b5 "refactor(desktop): SPLIT-RUST-LIBRS-001 slice H - carve PROGRESS-STATS memory stats
  strip into stats.rs"
- Proof base: b7de0c42 (verified = 135ca3b5^); ledger close: d9b0292a; apps/ identical code..ledger (empty diff verified)
- Reviewer proof: review_verify_h.py (committed beside this file) - 38 PASS / 0 FAIL, exit 0;
  negative controls 4/4 detected; lane proof re-run byte-identical to banked slice-h.log;
  cargo fmt --all --check zero-diff re-run; validate_handoff PASSED at HEAD 8362c8b0.

## 1. Reviewer method and provenance

Algorithm family - DIFFERENT from the lane proof per the card mandate (the lane runner
verify_pure_move_h.py is a regex line-state-machine + byte reconstruction; REVIEW-G used
lexer-first decl tiling + patch-derived splice):

- A purpose-built Rust-subset lexer (strings/char literals/line+block comments opaque; raw
  strings; escape handling incl. string-continuation) drives WHOLE-SECTION token-stream
  equality: the 12 'pub ( crate )' groups are located IN THE TOKEN STREAM of the module item
  region, classified against the sanctioned set (2 fn decls + 3 struct decls + 7 field lines),
  stripped, and the remaining token streams must be exactly equal; comment tokens are compared
  as a separate byte stream.
- INDEPENDENT RANGE ARITHMETIC on the lib.rs removal: the carved range is re-derived from
  first principles (banner-title anchor + next-banner anchor) and a TWO-POINTER WALK base->head
  proves head == base + exactly two single-line insertions at pinned anchors + exactly one
  contiguous 144-line deletion at the derived range, every other line pair-equal. No
  reconstruction, no diff parsing.
- difflib opcode classification + residue dump (item regions and whole section).
- Lexer-aware decl/macro spans (string/comment content cannot perturb brace depth), per-decl
  token+comment equality, attribute-line byte identity.
- Rewrap set DERIVED by character-length arithmetic (never assumed).
- Conservation census: tauri::command attributes, carved-defs-gone scan, stay-side consumption
  of every sanctioned prefix, stats.rs module accounting, use-block import resolution at the
  code commit, glue uniqueness + rustfmt-sorted positions.

Provenance: all probes ran in a scratch worktree (git worktree add --detach at 135ca3b5); the
live tree was not modified by the reviewer; the reviewer fixed NO code. Negative controls
corrupted worktree copies and restored them (git checkout + sha256 verification). The lane
proof was re-run from a renamed copy with REPO repointed at the worktree.

Reviewer-probe honesty record: two bugs in the REVIEWER'S OWN probe were found and fixed during
the run, before any verdict was reached - (a) a decl/macro span off-by-one (1-based vs 0-based
closing-brace line); (b) the lexer skipped a string-continuation newline (backslash + newline
inside the MEDIA_MISSING_CODE multi-line string at lib.rs L8870) without incrementing the line
counter, desyncing every token line number after that point and initially misreporting the
macro span as 117/118 lines. The lane's banked 119-line macro count was CORRECT throughout;
the reviewer probe was wrong. Both fixed, full re-run: 38 PASS / 0 FAIL (see OBS-1).

## 2. Subject and scope - claimed vs measured

| Claim (contract / lane log) | Measured by reviewer | Verdict |
|---|---|---|
| code 135ca3b5, 2 files: lib.rs -144+2, stats.rs +158 new | git show --stat: 2 files, 160 insertions(+), 144 deletions(-) | MATCH |
| lib.rs 22,739 -> 22,597 | wc -l: base 22739, head 22597; 22739 - 144 + 2 = 22597 | MATCH |
| stats.rs 158 lines (wc -l) | 158 | MATCH |
| carve 144 lines, base L2857-3000 (6 banner + 1 blank + 136 items + 1 trailing blank) | re-derived from anchors: removed=144, banner=6, items=136, base L2857-L3000 | MATCH |
| 12 sanctioned prefixed lines (2 fn + 3 struct + 7 field) | token-derived: exactly 12 pub(crate) groups, classification 2/3/7, all quoted in section 3.2 | MATCH |
| re-wrap set EMPTY; max prefixed width 93 <= 100 | derived: 12 prefixed lines, max 93, over-width 0; cargo fmt --all --check exit 0 zero-diff | MATCH |
| lts_command_table! macro 119 lines byte-identical, memory_stats listed | lexer-aware span 119/119, byte-identical, name listed, shift -142 (L9624 -> L9482) | MATCH |
| decl spans 9/5/11/98/5 (banked slice-h.log) | lexer-aware spans identical both sides: BandRetention 9, ActivityDay 5, MemoryStats 11, memory_stats_at 98, memory_stats 5 | MATCH |
| tests stay in lib.rs (slices F/G precedent) | two-pointer walk covers the entire file: tests module byte-identical, not moved | MATCH |
| lane proof exit 0; NCs 2/2 detected | lane repro (renamed copy, REPO repointed) exit 0, output byte-identical to banked slice-h.log runner section; reviewer NCs 4/4 (section 5) | MATCH |
| workspace 681/0/3 across 70 binaries; serve-walk 1/0/321 | banked at d9b0292a (test-workspace-slice-h.log, test-serve-walk-slice-h.log); not re-run by reviewer (OBS-2) | BANKED |

## 3. AXIS A - SPEC conformance: PASS

### 3.1 Pure move - nothing more, nothing less

The two-pointer walk proves head lib.rs == base lib.rs with exactly two single-line insertions
(glue) and exactly one contiguous 144-line deletion (the carved range), every other line
pair-equal - no out-of-scope additions, no reordering, no edits anywhere else in the 22.6k-line
file. Whole-section token streams are EXACTLY equal after stripping the 12 derived prefix
groups (1021 code tokens both sides); the comment stream is byte-identical (17 vs 17 doc
comments); all 5 decl spans token+comment-equal; attribute lines (3x #[derive(Serialize,
Debug)] + 1x #[tauri::command]) byte-identical and directly above each decl (moved with the
section). difflib: exactly 12 prefix-only replaces, zero inserts/deletes, ZERO residue;
whole-section compare adds exactly 1 sanctioned EOF trailing-blank delete (3.8).

### 3.2 The sanctioned prefix set - all 12 lines quoted old->new with consumption evidence

| # | base item line | stats.rs line | old -> new | consumed by |
|---|---|---|---|---|
| 1 | item L2 | L24 | `struct BandRetention {` -> `pub(crate) struct BandRetention {` | return type of both pub(crate) fns (element type) |
| 2 | item L8 | L30 | `retention_pct: Option<u32>,` -> `pub(crate) retention_pct: Option<u32>,` | stay-side test lib.rs L14286 (retention_pct) |
| 3 | item L13 | L35 | `struct ActivityDay {` -> `pub(crate) struct ActivityDay {` | field type of MemoryStats.activity_days (element type) |
| 4 | item L15 | L37 | `date: String,` -> `pub(crate) date: String,` | stay-side test lib.rs L14310 (d.date) |
| 5 | item L16 | L38 | `events: usize,` -> `pub(crate) events: usize,` | stay-side test lib.rs L14310 (d.events) |
| 6 | item L20 | L42 | `struct MemoryStats {` -> `pub(crate) struct MemoryStats {` | return type of both pub(crate) fns |
| 7 | item L21 | L43 | `due_today: usize,` -> `pub(crate) due_today: usize,` | stay-side test lib.rs L14276 (fresh.due_today) |
| 8 | item L25 | L47 | `est_minutes: u32,` -> `pub(crate) est_minutes: u32,` | stay-side test lib.rs L14277 (fresh.est_minutes) |
| 9 | item L26 | L48 | `band_retention: Vec<BandRetention>,` -> `pub(crate) band_retention: Vec<BandRetention>,` | stay-side test lib.rs L14279/L14288 (fresh.band_retention) |
| 10 | item L29 | L51 | `activity_days: Vec<ActivityDay>,` -> `pub(crate) activity_days: Vec<ActivityDay>,` | stay-side test lib.rs L14291/L14308/L14312 (activity_days) |
| 11 | item L32 | L54 | `fn memory_stats_at(data: &Path, profile_id: &str) -> Result<MemoryStat` -> `pub(crate) fn memory_stats_at(data: &Path, profile_id: &str) -> Result` | stay-side tests lib.rs L14275/L14305 (2 call sites via use super::*) |
| 12 | item L132 | L154 | `async fn memory_stats(profile_id: String) -> Result<MemoryStats, Strin` -> `pub(crate) async fn memory_stats(profile_id: String) -> Result<MemoryS` | lts_command_table! name list, resolved through the glob re-export |

Per slice-A/D precedent, pub(crate) is a VISIBILITY change, not a signature change - counted and
quoted above, never flagged as a defect. Each of the 7 field lines + 3 struct decls is consumed
by a stay-side test or a sibling resolution path as required by the slice-F CapstoneResultView
precedent. BandRetention.band and BandRetention.scheduled_items carry NO prefix (verified in the
token stream); head lib.rs has zero '.band ' field reads and its only 'scheduled_items' hit
(L16431) is outcome.scheduled_items - a different struct - confirming both fields are consumed
only inside the moved section.

### 3.3 Re-wrap set DERIVED EMPTY

All 12 prefixed lines measured <= 100 chars; max = 93 (memory_stats_at: base sig 82 + 11-char
prefix); memory_stats: base 74 + 11 = 85. cargo fmt --all --check re-run at 135ca3b5: exit 0,
zero diff on the whole workspace. The slice-G/E tolerance machinery was retained by the lane
proof but never exercised (rewrap tolerance EXACT, per the banked runner line).

### 3.4 Command table + registration order unchanged

lts_command_table! span 119 lines base == head, byte-identical (lexer-aware brace match,
string/comment content cannot perturb depth); carved command 'memory_stats' still listed in the
name list; macro position shift -142 (base L9624 -> head L9482 = glue +2, carve -144). Census:
#[tauri::command] attributes 76 (base) -> 75 (head) - exactly the moved memory_stats; stats.rs
carries exactly 1. memory_stats resolves through the glob re-export into the macro-expanded
registration (banked serve-walk test passed: 1/0/321).

### 3.5 Glue placement

'mod stats;' unique, immediately after 'mod settings;' and before 'mod util;' (rustfmt-sorted:
settings < stats < util). 'pub(crate) use stats::*;' unique, immediately after the settings
re-export and before the util re-export. Both pinned by the two-pointer walk anchors.

### 3.6 Tests unmoved; stay-side consumption

The tests module is inside the walk-proven byte-identical region - no tests moved, none edited.
memory_stats_at: exactly 2 call sites in head lib.rs (L14275, L14305, tests via use super::*).
All 7 sanctioned field lines have measured stay-side read expressions (citations in 3.2).

### 3.7 Pick-by-measurement consistency

The contract's slice-H section (written at ledger close d9b0292a) records: PROGRESS-STATS
(144 lines / 5 decls, L2857-3000) PICKED as the largest still-clean cohesive candidate; K-01
(209) REJECTED a third time on cohesion (grab-bag, no new structural evidence); K-46 (158)
mixed; K-40 (102) structurally split. The committed diff matches the picked range exactly -
nothing carved beyond it. Next candidate GAME-001 (140 lines / 6 decls) was recorded in the
contract's next-slice guidance and shipped separately as slice I (9f026fbc close record).

### 3.8 EOF boundary note (sanctioned class)

The carved section's trailing blank line is not re-added at stats.rs EOF (144 carved lines ->
143 section lines + 15 header lines = 158). Whitespace-only, at the EOF boundary, same class as
the slice-G writing.rs precedent; provenance recorded in the proof (exactly 1 sanctioned
delete opcode in the whole-section difflib compare, zero other residue).

## 4. AXIS B - STANDARDS: PASS

- Commit hygiene: task-scoped 2-file diff; commit message style per ladder precedent; no
  out-of-scope additions (walk-proven); no test weakening or gate edits.
- Evidence discipline: lane artifacts (carve script, lane proof, runner log, gates log, test
  logs) committed at the ledger close d9b0292a; reviewer artifacts (review-record.jsonl, proof
  script, verdicts.md, verify.log) committed here in the REVIEW-D/E/F/G shape.
- AGENTS.md: behavior tested (banked workspace 681/0/3 + serve-walk 1/0/321, OBS-2); docs
  updated in the same change (notes contract slice-H section + KANBAN.md row + task-state
  ladder entry - all three verified present and current at d9b0292a); no ADR required (pure
  move following the established slice pattern, no new architectural decision).
- CODING_STANDARDS.md section B checklist: out-of-scope additions (none, walk-proven); commit
  messages claim only verified things (the 119-line macro claim was verified CORRECT - see the
  honesty record in section 1); review records are honest evidence (this document + verify.log).
- validate_handoff PASSED at HEAD 8362c8b0 (14672 data files checked, exit 0; 2 pre-existing
  WARN lines unchanged from prior ladder runs).
- SIM clause: this card changes review artifacts under state/evidence/ only (no harness/config/
  skills/tooling changes) -> no sim entry appended, per precedent (REVIEW-D/E/F/G appended none).

## 5. Negative controls (proof independence)

| Control | Corruption | Result | Failing checks |
|---|---|---|---|
| NC1 over-prefix | BandRetention.band given pub(crate) | exit 1, 6 checks | 13 groups detected; private-field prefix; classification; per-decl counts; difflib residue; width |
| NC2 missing-prefix | memory_stats_at decl unprefixed | exit 1, 5 checks | 11 groups; classification; per-decl counts; difflib; width |
| NC3 body-tamper | 83 -> 84 days constant | exit 1, 4 checks | token-stream mismatch; per-decl; difflib item + whole-section |
| NC4 glue-misplacement | 'mod stats;' moved after 'mod util;' | exit 1, 2 checks | two-pointer walk; glue position |

All 4 detected, each failing for the RIGHT reason (not incidentally). Restores verified by
sha256 + clean worktree status; final clean re-run after restores: 38 PASS / 0 FAIL, exit 0.
The lane proof's own 2/2 negative controls (over-prefix + missing-prefix, each exit 1) are
banked in slice-h.log and were re-exercised by the reviewer's independent set above.

## 6. Observations (non-blocking)

- OBS-1 (tooling lesson): a string-continuation backslash+newline (lib.rs L8870, the
  MEDIA_MISSING_CODE string) desyncs any naive line counter; the reviewer's lexer had to be
  fixed mid-run. Future line-numbered ladder tooling must be string-aware. The lane's numbers
  were correct throughout - this is a lesson for review tooling, not a lane defect.
- OBS-2 (cost posture): the workspace (681/0/3) and serve-walk (1/0/321) test logs were
  verified as banked at d9b0292a but not re-run by the reviewer; the independently re-run gates
  are the proof + 4 NCs + lane repro + cargo fmt + validate_handoff. Same posture as REVIEW-G.
- OBS-3 (informational): the EOF trailing-blank boundary (3.8) - whitespace-only, sanctioned
  class, provenance recorded. No action.

## 7. Defects and FIX cards

0 defects found -> no FIX follow-up cards. (Per the A2 lane pattern, any found defect would get
a FIX card; fixes are never folded into the review budget.)

---
Evidence: verify.log (clean proof run, 4 NC re-runs with full failing-check lists, lane repro +
byte-identity statement, cargo fmt, validate_handoff) and review_verify_h.py committed beside
this file. Review record: review-record.jsonl (same line).
