# REVIEW-SPLIT-RUST-LIBRS-001-E — two-axis review verdicts

**VERDICT: APPROVED on both axes** (AXIS A SPEC: PASS — AXIS B STANDARDS: PASS)

- Reviewer: hermes-default (board `lts`, card `t_90170e08`)
- Date: 2026-12-18
- Lane card: `t_7d94c34b` (SPLIT-RUST-LIBRS-001 slice E); ladder parent: `t_7c204ea5`
- Code: `fd33a402` "refactor(desktop): SPLIT-RUST-LIBRS-001 slice E — carve PATH-VIEW-001
  unit-path section into pathview.rs" (subject verified verbatim with git show);
  proof base: `ab44550b` (= `fd33a402^`, verified with git rev-parse);
  ledger close: `b4bfde40` (direct child of the code commit)
- Defects: **none**. Observations: 2 non-blocking (OBS-1 lane-side note completeness;
  OBS-2 reviewer tooling lesson).

## 1. Reviewer method (different algorithm family — card mandate)

The lane runner (`verify_pure_move_e.py`) discovers the carve with startswith/banner
anchors and brace-COUNT ranges, and compares per-decl after a sanctioned prefix strip.
REVIEW-D used a depth-based scanner. The reviewer proof (`review_verify_e.py`, committed
beside this file; full output in `verify.log`) uses a distinct family:

1. **Whole-file Rust-subset lexer** — string/char literals with escapes, raw strings
   with hash counts (`r#"…"#`, may span lines), raw identifiers, line comments, NESTED
   block comments, and lifetime disambiguation (`'a`/`'n`/`'static` are never char-literal
   state). Brace deltas are counted ONLY in code context. String line-continuation
   skips (`\<newline>`) keep the line counter in sync (see OBS-2 — this exact edge was
   the first run's biggest bug).
2. **Lexer-derived structural decl boundaries** — top-level items found by code-context
   depth, not by startswith/regex carve ranges; struct field lines found structurally
   (depth-1 + field shape), not by line pattern alone.
3. **Whole-block two-way comparison** — the base item region transformed with the
   derived sanctioned-prefix transform is compared BYTE-IDENTICAL to the module item
   region; every differing line is enumerated, classified (sig-prefix / field-prefix)
   and QUOTED as an old->new pair (visibility is not a signature, slice-A/D precedent —
   never false-flagged).
4. **Splice reconstruction + difflib opcode classification** — head lib.rs rebuilt from
   base (range deletion + 2 glue lines at rustfmt-sorted anchors), byte-compared, then
   classified with difflib opcodes (deleted multiset == carved content; inserted ==
   exactly the glue; any replace residue dumped).
5. **Module line accounting + two-path import resolution** — every module line
   accounted (header/banner/items, zero unexplained); use-block names resolved either
   literally at the crate root or via `pub(crate)` module item + glob/named re-export.
6. **Wiring + conservation** — command-table span via lexer brace-balance (byte
   identity, line count, `unit_path` still listed), `#[tauri::command]` conservation,
   glue uniqueness, carved-defs-gone name scan, neighbour pins, tests-mod `use super::*`
   anchor, whole-file test census.
7. **Banked-evidence reconciliation** — lane-proof re-run in a scratch worktree
   (output byte-compared to `slice-e.log`), battery sums + exit terminators re-counted
   from the committed logs, gates.log append-only check, task-state evidence paths,
   notes section, KANBAN row.
8. **Three negative controls** on corrupted in-memory copies (non-vacuity).

Provenance: all probes ran in scratch worktree
`/home/hunter/.hermes/cache/scratch/wt-review-librs-e` (git worktree add --detach at
`b4bfde40`). apps/ tree proven identical between code and ledger commits before
probing (`git diff --stat fd33a402 b4bfde40 -- apps/` -> empty). The lane proof was
re-run from a RENAMED copy with REPO repointed to the worktree. The live tree was
never modified by probes; sibling WIP (incl. the dirty `test-workspace-slice-c.log`)
was read only via `git show` of committed versions and left untouched.
**The reviewer fixed NO code.**

## 2. Subject and scope

| measure | claimed | measured | verdict |
|---|---|---|---|
| files touched | 2 (lib.rs, pathview.rs) | numstat: exactly those 2 | MATCH |
| lib.rs numstat | +2 / -384 | +2 / -384 | MATCH |
| pathview.rs numstat | +399 / -0 | +399 / -0 | MATCH |
| lib.rs wc -l | 23,625 -> 23,243 | 23,625 -> 23,243 | MATCH |
| pathview.rs wc -l | 399 | 399 | MATCH |
| arithmetic | 23,625 - 384 + 2 = 23,243 | closes | MATCH |
| apps/ code..ledger | identical | empty diff | MATCH |

## 3. AXIS A — SPEC conformance: PASS

### 3.1 Range discovery (no hardcoded lines)
The carved range was re-derived from banner titles alone: PATH-VIEW-001 separator at
base L1786, 11-line comment run (no closing separator — matches the carve script's
banner handling), blank, item lines, trailing blank L2169, UNIT-CAPSTONE-001 separator
adjacent at L2170. **Range base L1786-L2169 = 384 lines** — composition
11 banner + 1 blank + 371 items + 1 trailing blank = 384, exactly the contract's
measured pick. The range carries **exactly 4 top-level decls** (lexer-derived):
`UnitPathNodeView` (struct), `unit_kind` (fn), `unit_path_at` (fn), `unit_path` (fn) —
no stray top-level items; every non-decl line in the range is blank/comment/attribute
(doc comments and `#[derive]`/`#[tauri::command]` ride with their decls); **zero test
functions in the range**.

### 3.2 Per-decl identity + the sanctioned prefix pairs (19, all quoted)
- **Whole-block**: transform(base item region) == module item region, BYTE-IDENTICAL
  (371 lines).
- Every differing line is a sanctioned `pub(crate)` prefix pair — **19 total: 4
  signature + 15 field** — each quoted old->new in `verify.log` §3 (struct sig +
  15 fields of `UnitPathNodeView`; `fn unit_kind`, `fn unit_path_at`,
  `#[tauri::command] async fn unit_path` sigs). Visibility is not a signature
  (slice-A/D precedent); none false-flagged.
- Per-decl classification: **0 raw-exact, 4 transform-exact, 0 rewraps** — the lane's
  "4/4 decls byte-identical after the sanctioned prefix strip" and "re-wrap set EMPTY"
  are both DERIVED == CLAIMED.
- Longest prefixed signature line = **100 chars <= 100** (rustfmt default max_width;
  no rustfmt.toml in repo) — the notes' "no moved signature exceeds the 100-char
  max_width" holds (100 does not exceed 100; the re-wrap set is empty as claimed).

### 3.3 Splice + difflib
Head lib.rs reconstructed as base - carved range + 2 glue lines: **BYTE-IDENTICAL**.
difflib: 7 opcodes; deleted multiset == carved range content (384 lines); inserted ==
exactly `['mod pathview;', 'pub(crate) use pathview::*;']`; **zero replace opcodes —
no residue**. Glue at rustfmt-sorted positions: `mod packs` < `mod pathview` <
`mod progress` (L24/25/26); `use packdata` < `use pathview` < `use settings` (L34/35/36).

### 3.4 Module accounting + use-block resolution
Module accounting closes with **zero unexplained lines**: 16 header (7 doc + 3 use
statements [5-line crate block + serde + std] + 2 blank) + 11 banner + 1 blank + 371
items = 399. Banner block byte-identical base vs module. All **14 crate imports** in
the pathview use block resolve at the head crate root: 9 literally (decl or named
re-export) + 5 via `pub(crate)` module item + glob re-export (`data_dir` <-
`onboarding::*`; `split_item_id` <- `home::*`; `pack_goals`/`unit_goal_locked`/
`prereq_satisfied` <- `settings::*`). External-crate refs (lts_storage, lts_langpack,
lts_domain, tauri, serde, std::path) present in the module.

### 3.5 Command table + registration wiring
`lts_command_table!` macro definition **byte-identical base vs head, 119 lines**
(re-measured with the lexer brace-balance span — see OBS-2 for the first-run 117
misreport); `unit_path` listed in the table base AND head; `#[tauri::command]`
conservation **81 == 80 (head lib) + 1 (pathview)**; the attribute sits directly above
the moved `unit_path` decl. Glue present exactly once each; carved top-level defs gone
from head lib.rs; removal point joined cleanly (`fn home_state` + blank +
UNIT-CAPSTONE-001 banner intact — both neighbour pins hold); tests-mod `use super::*`
anchor present (the module doc-header's resolution claim).

### 3.6 Tests
Zero tests in the carved range; whole-file census **base 197 == head lib 197 +
pathview 0** (lineage figure 197 matches) — no tests moved, none lost.

### 3.7 Gates + banked-evidence reconciliation
- Lane proof re-run at `ab44550b` in the worktree: **exit 0, output BYTE-IDENTICAL to
  banked `slice-e.log`** (all 10 ok lines incl. the 119-line macro span).
- Workspace battery re-counted from the committed log: **681 passed / 0 failed /
  3 ignored across 70 binaries** + `WORKSPACE_EXIT=0`; no FAILED/panicked lines.
  Reconciles gates.log (681/0) and KANBAN (681/0/3-ignored) simultaneously.
- Serve-walk: `every_serve_command_name_resolves_through_the_wiring ... ok` +
  `SERVE_WALK_EXIT=0`.
- gates.log carries the slice-E addendum (six gates) and is **append-only** at the
  ledger commit (0 deleted lines).
- task-state: **21 evidence paths, all existing at `b4bfde40`** (incl. the 6 slice-E
  paths); `updated` = 2026-12-18; slice-E CLOSE record appended.
- Notes carry the `## Slice E (closed 2026-12-18)` contract section.
- KANBAN split-rust-librs row (committed, planner pass `968aef2a`) records the
  slice-E close + REVIEW-E stocking.
- Committed `test-workspace-slice-c.log` untouched by the code+ledger commits
  (empty diff base..ledger) — the card's dirty-sibling-WIP warning honored.
- Reviewer re-runs at `b4bfde40`: `cargo fmt --all --check` **exit 0 (clean)**;
  `tools/validate_handoff.py --require-explicit-ledger-records` **exit 0**
  (HANDOFF VALIDATION PASSED, 7,737 data files; WARNs = the pre-existing
  optional-task/scope class, same as the lane's gate 6).

### 3.8 Negative controls (non-vacuity) — 3/3 DETECTED
NC1 string-literal corruption inside a carved decl breaks token identity; NC2
out-of-range lib.rs corruption breaks splice reconstruction; NC3 carved-struct
field-line deletion breaks block identity (content + line count).

**Axis A conclusion**: the diff does exactly what slice E asked — the pure-move
extraction of the measured PATH-VIEW-001 banner range into pathview.rs behind
`mod pathview;` + `pub(crate) use pathview::*;`, byte-identical behavior,
lts_command_table + registration order unchanged (`unit_path` still resolves through
the wiring), no tests moved, glue at rustfmt-sorted positions, lib.rs
23,625 -> 23,243. Nothing more (2 files only; splice byte-exact; difflib residue 0)
and nothing less (arithmetic + accounting close; every contract claim re-derived).

## 4. AXIS B — STANDARDS: PASS

- **Lane contract followed**: pure move; macro untouched; registration order
  preserved; slice-specific log names (hard rule from FIX-SPLIT-LIBRS-A-RAWLOG-001 —
  slice-e.log / test-workspace-slice-e.log / test-serve-walk-slice-e.log); serial
  detached battery (REFACTOR-RUST-INFRA-001 S2: concurrent cargo test forbidden).
- **Commit/ledger hygiene**: code -> evidence -> ledger, task-scoped commits;
  gates.log append-only; task-state done + all evidence paths exist at the exact
  referenced names; KANBAN row reconciled by the planner pass; notes section complete
  (pick-by-measurement rationale, PATH-WHATSNEXT rejection, purity analysis, gates,
  next-slice guidance).
- **AGENTS.md**: docs updated in the same change (notes §Slice E); testing minimum met
  (battery + census; the carve moves no tests by design and the proof pins that);
  content-as-code discipline (proof script committed, output banked, reproducible).
- **CODING_STANDARDS**: lane gates green (fmt / check default+serve / test / proof /
  validate_handoff); clippy remains the CI-level gate (consistent A-D, OBS-4 class —
  not a per-slice gate, by design).
- **Review pairing precedent**: verdicts + verify.log + reviewer proof script +
  review-record committed under `state/evidence/REVIEW-SPLIT-RUST-LIBRS-001-E/`
  (REVIEW-D dir is the shape reference); reviewer fixed no code; probes on renamed
  copies in a scratch worktree.

## 5. Defects

**None.** Every lane claim that could be re-derived from the bytes was reproduced
exactly (range, composition, decl kinds, transform counts, re-wrap set, macro span,
name lists, attribute conservation, census, arithmetic, battery sums, evidence paths).
The first reviewer proof run's 6 failures were all reviewer-probe bugs — see OBS-2.

## 6. Observations (non-blocking)

- **OBS-1 (lane-side, note completeness — no FIX card)**: the notes' visibility
  justification (L396-398) says the field-level `pub(crate)` is needed "because the
  stay side (current_offer) reads review_due/unit_id/title across the module
  boundary". Measured prod stay-side surface is **5 fields**: `current_offer_at`
  reads `review_due` (head L2189), `unit_id`/`title` (L2200-2201) — AND
  `learning_facts_at` (L2094-2096) also reads `n.done`/`n.kind` on
  `&UnitPathNodeView`. The note's statement is true as far as it goes; the enumeration
  is incomplete (the tests-mod surface is wider still: 14 fields). The transform
  (field-level `pub(crate)` on ALL 15 fields) is correct regardless — a superset that
  rustfmt/cargo verify. Classification rationale: REVIEW-D's DEF-1 was a numerically
  FALSE banked-log count contradicting its own endpoints; this is a true-but-
  incomplete design-justification sentence that no banked claim or gate depends on —
  observation, not defect. Recommendation (non-blocking): a future notes revision may
  enumerate the full 5-field prod surface.
- **OBS-2 (reviewer tooling — SIM entry appended)**: the first reviewer-proof run
  produced 6 failures, ALL reviewer-probe bugs; every lane claim stood (REVIEW-D
  lesson "when your own re-check contradicts a claim, suspect the probe first"
  re-applied). Root causes: (1) the whole-file lexer's string-continuation skip
  (`\<newline>`; 61 occurrences, first at base L9374) did not advance the line
  counter, shifting every later brace event by one line and misreporting the macro
  span as 117 vs the true 119 — the lane's 119 is correct (textual macro_rules!..}
  span AND lexer depth both confirm); (2) `macro_re` has one group vs `item_re`'s
  two (IndexError, surfaced only once fix (1) made the macro visible at depth 0);
  (3) the use-block import check needed two-path resolution for glob re-exports
  (5 of 14 names). All fixed; re-run green 72 PASS / 0 FAIL. Lesson recorded in
  ~/.hermes/sim/lts.md.

## 7. Numbers (all re-measured)

| quantity | value |
|---|---|
| carved range | base L1786-L2169 = 384 lines (11 banner + 1 blank + 371 items + 1 trailing blank) |
| decls moved | 4 (1 struct + 3 fn); 0 raw-exact / 4 transform-exact / 0 rewraps |
| sanctioned prefix pairs | 19 (4 sig + 15 field), all quoted old->new |
| longest prefixed sig | 100 chars (<= 100 max_width) |
| splice | byte-identical; difflib 7 opcodes, 0 replace |
| module accounting | 16 + 11 + 1 + 371 = 399 (zero unexplained) |
| use-block | 14/14 resolve (9 literal + 5 glob) |
| macro span | 119 lines, byte-identical; unit_path listed |
| #[tauri::command] | 81 == 80 + 1 |
| test census | 197 == 197 + 0 |
| lib.rs | 23,625 -> 23,243 (-384 +2) |
| battery | 681/0/3 over 70 binaries + serve-walk, both exit-0 terminators |
| lane-proof re-run | exit 0, byte-identical to banked slice-e.log |
| fmt / validate re-run | exit 0 / exit 0 (7,737 files) at b4bfde40 |
| reviewer proof | 72 PASS / 0 FAIL; 3/3 negative controls DETECTED |

## 8. Close

APPROVED on both axes. No FIX cards: the carve is proven correct independently and
every evidence claim reconciles; OBS-1 is a note-completeness observation with an
explicit classification rationale, OBS-2 is reviewer-side and recorded in SIM.
The reviewer fixed NO product code; probes ran in the scratch worktree at the ledger
close, never the live tree; sibling WIP untouched. Next slice guidance per the notes
contract stands (pick-by-measurement; ~1.5k cap holds; PRACTICE-GATE/UX-003 out
pending sub-banner decision; SPEECH-005 measured-blocked).