# REVIEW-SPLIT-RUST-LIBRS-001-I - two-axis review verdicts (SPEC + STANDARDS)

**VERDICT: APPROVED on both axes - 0 defects, 0 FIX cards, 3 non-blocking observations.**

- Reviewer: hermes-default (AI-assisted), 2026-12-19
- Lane card: t_8565dcef (slice I); review card: t_145a52ac; ladder parent: SPLIT-RUST-LIBRS-001 (board t_7c204ea5)
- Code commit: 2805ba60 "refactor(desktop): SPLIT-RUST-LIBRS-001 slice I - carve GAME-001 capability-driven
  world layer into world.rs"
- Proof base: 0a1ccaf3 (verified = 2805ba60^); ledger close: 9f026fbc; apps/ identical code..ledger (empty diff verified)
- Reviewer proof: review_verify_i.py (committed beside this file) - 76 PASS / 0 FAIL, exit 0;
  negative controls 6/6 detected; lane proof re-run byte-identical to banked slice-i.log;
  cargo fmt --all --check zero-diff re-run; validate_handoff --require-explicit-ledger-records PASSED at HEAD 21fea6d6.

## 1. Reviewer method and provenance

Algorithm family - DIFFERENT from the lane proof per the card mandate (the lane runner
verify_pure_move_i.py is a forward-visibility transform + reverse regex strip + byte
reconstruction with an alignment tolerance; REVIEW-H used whole-section token equality):

- PER-DECLARATION token-stream comparison: a purpose-built Rust-subset lexer (strings/char
  literals/line+block comments opaque, NESTED block comments, raw strings, string-continuation with
  line counting, lifetime-vs-char-literal disambiguation for `&'static str`) tiles both regions into
  the 6 top-level decls; the module's 10 `pub ( crate )` groups are located IN THE TOKEN STREAM,
  classified (2 fn + 2 struct + 6 field), stripped, and the per-decl remaining token streams must be
  exactly equal; doc/comment tokens compared as a separate byte stream per decl.
- INDEPENDENT RANGE ARITHMETIC: the carved range re-derived from first principles (GAME-001 banner
  anchor + SPEECH-005 next-banner anchor) + a PINNED TWO-POINTER WALK base->head proving
  head == base + exactly two single-line insertions at pinned anchors + exactly one contiguous
  140-line deletion at the derived range, every other line pair-equal. No reconstruction, no diff parsing.
- difflib opcode classification of the item regions with residue dump (block-walk: byte-equal /
  indent-aware prefix-only replace / the ONE 1->4 rewrap).
- Rewrap set DERIVED, never assumed: over the token-derived prefix census only, by char arithmetic
  (91 + 11 = 102 > 100); the rustfmt vertical-list trailing comma is LOCATED and counted as the
  signature's only token-level deviation; all 9 non-rewrap prefixed lines re-measured <= 88 chars.
- String/comment-aware macro DEFINITION span (`macro_rules! lts_command_table`), byte identity,
  name-list membership, position shift; conservation census (pub census 0 base / 10 module,
  tauri::command, carved-defs-gone, glue uniqueness/sorted, world.rs zero test content, import
  resolution of every crate:: import at the head tree, world.rs max-width invariant); stay-side
  consumption (6 call sites + 6 field reads cited by enclosing test spans, display_name zero reads).

Provenance: all probes ran in a scratch worktree (git worktree add --detach at 2805ba60); the live
tree was not modified by the reviewer; the reviewer fixed NO code. Negative controls corrupted
worktree copies and restored them (git checkout + sha256 verification, RESTORED-OK x6). The lane
proof was re-run from a renamed copy with REPO repointed at the worktree.

Reviewer-probe honesty record (lane claims all reproduced; these were REVIEWER-probe bugs, fixed
before any verdict was reached): (1) a greedy two-pointer walk shifts the contiguous deletion by
ONE line because the GAME-001 and SPEECH-005 banners share the identical separator string - the
walk is pinned to the derived range; (2) field-line prefixes insert AFTER the 4-space indent, not at
column 0 - alignment made indent-aware; (3) rustfmt verticalises the rewrapped signature and ADDS a
trailing comma after `profile_id: &str,` - the per-decl token equality and the rewrap identity must
locate and count that exact comma. See verify.log SECTION 0.

## 2. Subject and scope - claimed vs measured

| Claim (contract / lane log) | Measured by reviewer | Verdict |
|---|---|---|
| code 2805ba60, 2 files: lib.rs -140+2, world.rs +160 new | git show --stat: 2 files, 162 insertions(+), 140 deletions(-); lib.rs +2/-140 | MATCH |
| lib.rs 22,597 -> 22,459 | wc: base 22597, head 22459; 22597 - 140 + 2 = 22459 | MATCH |
| world.rs 160 lines (wc -l) | 160 (18 header lines + 6 banner + 1 blank + 135 items to EOF) | MATCH |
| carve 140 lines, base L2859-2998 (6 banner + 1 blank + 132 items + 1 trailing blank) | re-derived from anchors: removed=140, banner=6, items=132, base L2859-L2998 | MATCH |
| 10 sanctioned prefixed lines (2 fn + 2 struct + 6 field) | token-derived: exactly 10 pub(crate) groups, classification 2/2/6 == sanctioned sets, all quoted in 3.2 | MATCH |
| display_name + world_config_at + pack_label_index NO prefix (internal-only) | base pub census 0; module census exactly the 10 sanctioned; the three carry zero prefix | MATCH |
| re-wrap set {world_state_at}; 1 line -> 4; 91 -> 102 > max_width 100 | derived: only prefixed fn over 100; 4-line wrap token-equal to the prefixed line modulo the located rustfmt trailing comma; all 9 single prefixed lines <= 88; world.rs max line 97; cargo fmt zero-diff | MATCH |
| whole-section 131/132 EXACT + sanctioned rewrap (lane runner) | module item region 135 = 132 + 3 rewrap lines; difflib: 9 prefix replaces + 1 rewrap, ZERO residue | MATCH |
| lts_command_table! 119-line macro byte-identical, world_state listed | macro DEFINITION span 119/119 lines byte-identical, world_state listed, shift -138 (base L9482 -> head L9344) | MATCH |
| tests stay in lib.rs (slices F/G/H precedent) | walk covers the entire file: tests module byte-identical; world.rs contains zero test attributes | MATCH |
| glue at rustfmt-sorted position | `mod world;` unique at head L33 (verify < world < writing); `pub(crate) use world::*;` unique at L44 (util < world < writing) | MATCH |
| lane proof exit 0; NCs 2/2 detected | lane repro (renamed copy, REPO repointed) exit 0, output byte-identical to banked slice-i.log; reviewer NCs 6/6 (section 5) | MATCH |
| workspace 681/0/3 across 70 binaries; serve-walk 1/0/321 | banked logs re-aggregated programmatically at 9f026fbc (70 result lines, 681/0/3, WORKSPACE_EXIT=0, zero FAILED lines; serve-walk 1/0/321); not re-run by reviewer (OBS-2) | BANKED |

## 3. AXIS A - SPEC conformance: PASS

### 3.1 Pure move - nothing more, nothing less

The pinned two-pointer walk proves head lib.rs == base lib.rs with exactly two single-line
insertions (glue, pinned rustfmt-sorted) and exactly one contiguous 140-line deletion at the
independently derived range - no out-of-scope additions, no reordering, no edits anywhere else in
the 22.6k-line file. Per-decl token streams are EXACTLY equal after stripping the 10 derived prefix
groups (world_state_at modulo the one located rustfmt trailing comma); all 6 doc/comment streams
byte-identical (attrs `#[derive(Serialize, PartialEq, Debug)]` x2 + `#[tauri::command]` x1 moved
with the section); whole-section difflib: 9 prefix-only replaces + 1 sanctioned 1->4 rewrap, ZERO
residue. Nothing less either: all 6 decls + the banner are present in world.rs.

### 3.2 The sanctioned prefix set - all 10 lines quoted old->new with consumption evidence

| # | base item line (abs lib.rs L) | world.rs line | old -> new | consumed by |
|---|---|---|---|---|
| 1 | item L48 (L2913) | L73 | `struct WorldMissing {` -> `pub(crate) struct WorldMissing {` | element type of the pub(crate) WorldEnvironment.missing field (private_interfaces) |
| 2 | item L51 (L2916) | L76 | `target: String,` -> `pub(crate) target: String,` | stay-side world tests read `.target` (enclosing test spans) |
| 3 | item L52 (L2917) | L77 | `modality: &'static str,` -> `pub(crate) modality: &'static str,` | stay-side world tests read `.modality` |
| 4 | item L56 (L2921) | L81 | `label: Option<String>,` -> `pub(crate) label: Option<String>,` | stay-side world tests read `.label` |
| 5 | item L60 (L2925) | L85 | `struct WorldEnvironment {` -> `pub(crate) struct WorldEnvironment {` | return type of both pub(crate) fns (private_interfaces) |
| 6 | item L61 (L2926) | L86 | `id: String,` -> `pub(crate) id: String,` | stay-side world tests read `.id` |
| 7 | item L63 (L2928) | L88 | `unlocked: bool,` -> `pub(crate) unlocked: bool,` | stay-side world tests read `.unlocked` |
| 8 | item L64 (L2929) | L89 | `missing: Vec<WorldMissing>,` -> `pub(crate) missing: Vec<WorldMissing>,` | stay-side world tests read `.missing` |
| 9 | item L68 (L2933) | L93 | `fn world_state(profile_id: String) -> Result<Vec<WorldEnvironment>, String> {` -> `pub(crate) fn world_state(profile_id: String) -> Result<Vec<WorldEnvironment>, String> {` (77 -> 88) | lts_command_table! name list, resolved through the glob re-export |
| 10 | item L103 (L2968) | L128-131 | `fn world_state_at(data: &Path, profile_id: &str) -> Result<Vec<WorldEnvironment>, String> {` (91) -> `pub(crate) fn world_state_at(` + `    data: &Path,` + `    profile_id: &str,` + `) -> Result<Vec<WorldEnvironment>, String> {` (102 > 100, re-wrap) | stay-side tests, EXACTLY 6 call sites: head lib.rs L13970/L13978/L14067/L14099/L14194/L14197 (== contract base sites L14108/116/205/237/332/335 each shifted -138) via `use super::*` + glob |

Per slice-A/D precedent (re-affirmed by the slice-H card), pub(crate) is a VISIBILITY change, not a
signature change - counted and quoted above, never flagged as a defect. The 2 struct-decl and 6
field-line prefixes follow the slice-H precedent and each is consumed by a stay-side test or a
sibling type-resolution path as measured. The unprefixed items are justified: `display_name` has
ZERO reads in the enclosing stay-side test spans and is consumed inside world.rs (field + both
struct-literal constructions); `world_config_at` + `pack_label_index` are called only inside the
moved section (world_state_at) - and the compile-sufficiency of the whole unprefixed set is proven
by the banked cargo check (0/0 both legs) + workspace suite.

### 3.3 Re-wrap set DERIVED == {world_state_at}

Over the token-derived prefix census: only `world_state_at`'s prefixed signature crosses max_width
(91 + 11 = 102 > 100; derived arithmetic, never assumed). The 4-line wrap is token-equal to the
prefixed single line modulo EXACTLY ONE rustfmt vertical-list trailing comma (located + counted);
body byte-identical (the slice-G {writing_task} pattern). All 9 single-line prefixed lines <= 88
chars; world.rs max line width 97; cargo fmt --all --check re-run exit 0 zero-diff on the workspace.

### 3.4 Command table + registration order unchanged

`macro_rules! lts_command_table` DEFINITION span byte-identical base vs head (lexer-aware brace
match - string/comment content cannot perturb depth), 119 lines both sides; `world_state` still
listed; position shift -138 = (+2 glue - 140 carve), consistent with every other measured shift. The
`#[tauri::command]` attribute moved with the section (census lib.rs 75 -> 74, world.rs exactly 1)
and the bare name resolves through the glob re-export (banked serve-walk
every_serve_command_name_resolves_through_the_wiring 1/0/321).

### 3.5 Glue placement

`mod world;` unique, immediately after `mod verify;` and before `mod writing;` (rustfmt-sorted:
verify < world < writing). `pub(crate) use world::*;` unique, immediately after the util re-export
and before the writing re-export. Both pinned by the two-pointer walk anchors.

### 3.6 Tests unmoved; stay-side consumption

The tests module is inside the walk-proven byte-identical region - no tests moved, none edited;
world.rs contains ZERO test attributes. world_state_at: exactly 6 call sites, all in stay-side test
fns; all 6 sanctioned field lines have measured read hits in those enclosing test spans;
display_name zero reads there.

### 3.7 Import plumbing (module-boundary only, zero new plumbing)

world.rs's 4 `use` lines resolve at the head tree with the home.rs/stats.rs precedent set:
data_dir (onboarding.rs L329 pub(crate)), lexicon_entries (home.rs L155 pub(crate)), derive_pairs
(lib.rs L315, stays PRIVATE - descendant access, visibility UNCHANGED), packs/packcache (crate-root
mods L25/L22), dimension_kebab/now_secs/rfc3339_utc (util.rs via the root re-export line). No new
pub(crate) items were added anywhere in lib.rs (the walk proves lib.rs's only edits are glue + the
deletion).

### 3.8 EOF boundary note (sanctioned class)

The carved section's trailing blank line is not re-added at world.rs EOF (135 item lines to EOF, the
last a closing brace). Whitespace-only, at the EOF boundary, same class as the slice-G/H precedent.

## 4. AXIS B - STANDARDS: PASS

- Commit hygiene: task-scoped 2-file diff; message claims all reproduced by measurement (the
  carve-log line-count "22598 -> 22460" is the carve script's split('\n') convention - a constant
  +1 on wc -; the commit/contract wc figures 22,597 -> 22,459 are the ones that match git and were
  the ones verified).
- Evidence discipline: lane artifacts committed at the ledger close 9f026fbc (carve script, lane
  proof, slice-i.log with the honest two-iteration CARVE_EXIT=1 convergence transcript, gates.log,
  negative-controls record, both test logs, notes contract, KANBAN row, task-state); apps/ empty
  diff code..ledger verified. Reviewer artifacts (review-record.jsonl, review_verify_i.py,
  verdicts.md, verify.log) committed here in the REVIEW-D/E/F/G/H shape.
- AGENTS.md: behavior tested (banked workspace 681/0/3 re-aggregated + serve-walk 1/0/321, OBS-2);
  docs updated in the same change (contract slice-I section + KANBAN row + task-state all present at
  the ledger close); no ADR required (pure move on the established slice pattern, no new decision).
- CODING_STANDARDS.md: no out-of-scope additions (walk-proven); review records are honest evidence
  (this document + verify.log, including the reviewer-probe honesty record).
- validate_handoff --require-explicit-ledger-records PASSED at HEAD 21fea6d6 (14673 data files;
  WARN lines are pre-existing optional-task advisories, unchanged in class from prior ladder runs).
- SIM clause: this card changes review artifacts under state/evidence/ only -> no sim entry
  appended, per precedent (REVIEW-D..H appended none).

## 5. Negative controls (proof independence)

| Control | Corruption | Result | Failing checks |
|---|---|---|---|
| NC1 over-prefix | display_name field given pub(crate) | exit 1, 4 checks | 11 groups detected; field set; S6/S7 counts |
| NC2 missing-prefix | world_state_at decl unprefixed | exit 1, 9 checks | 9 groups; fn set; DERIVED rewrap set empty; token stream; alignment |
| NC3 body-tamper | 'profiles.db' -> 'profiles-dbx' | exit 1, 5 checks | 2 token streams; alignment; difflib residue |
| NC4 rewrap-collapse | 4 wrapped sig lines -> 1 over-width line | exit 1, 9 checks | wc 160; +3 rewrap layout; trailing-comma locator; rewrap identity; width 102 > 100 |
| NC5 out-of-scope edit | stray line inserted in lib.rs | exit 1, 5 checks | wc; arithmetic; walk; range |
| NC6 glue-misplacement | mod world; after mod writing; | exit 1, 1 check | glue1 rustfmt-sorted pin |

All 6 detected, each failing for the RIGHT reason (not incidentally). Restores sha256-verified
(RESTORED-OK x6); final clean re-run after restores: 76 PASS / 0 FAIL, exit 0. The lane proof's own
2/2 negative controls are banked and the reviewer's independent 6 re-exercised the same classes plus
rewrap-collapse and out-of-scope-edit.

## 6. Observations (non-blocking)

- OBS-1 (tooling lesson): banner separator strings repeat verbatim across sections, so any naive
  line-diff or greedy two-pointer alignment can shift the deletion window by one line while still
  "proving" content equality - ladder review walkers must pin the deletion to the independently
  derived range. Related: rustfmt's vertical parameter list ADDS a trailing comma; per-decl token
  identity across a rewrap must locate and count it, not ignore it. Both bit the REVIEWER probe
  first; the lane's numbers were correct throughout.
- OBS-2 (cost posture): the workspace (681/0/3) and serve-walk (1/0/321) legs were verified as
  banked at 9f026fbc and re-aggregated programmatically, but not re-run by the reviewer; the
  independently re-run gates are the reviewer proof (76/0) + 6 NCs + lane repro (byte-identical) +
  cargo fmt zero-diff + validate_handoff. Same posture as REVIEW-G/H.
- OBS-3 (informational): the EOF trailing-blank boundary (3.8) - whitespace-only, sanctioned class.
  No action.

## 7. Defects and FIX cards

0 defects found -> no FIX follow-up cards. (Per the A2 lane pattern, any found defect would get a
FIX card; fixes are never folded into the review budget.)

---
Evidence: verify.log (honesty record + clean proof run, 6 NC re-runs with full failing-check lists,
lane repro + byte-identity statement, cargo fmt, validate_handoff, banked-log re-aggregation) and
review_verify_i.py committed beside this file. Review record: review-record.jsonl (same line).
