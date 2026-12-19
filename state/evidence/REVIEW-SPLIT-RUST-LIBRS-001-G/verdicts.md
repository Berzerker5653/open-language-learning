# REVIEW-SPLIT-RUST-LIBRS-001-G — two-axis review verdicts

**VERDICT: APPROVED on both axes** (AXIS A SPEC: PASS — AXIS B STANDARDS: PASS)

- Reviewer: hermes-default (board `lts`, card `t_25a0637d`)
- Date: 2026-12-19
- Lane card: `t_5f660326` (SPLIT-RUST-LIBRS-001 slice G); ladder parent: `t_7c204ea5`
- Code: `b2fd4f7b` "refactor(desktop): SPLIT-RUST-LIBRS-001 slice G — carve
  WRITE-001 production-writing section into writing.rs" (subject verified
  verbatim with git show; the em-dash form matches the ladder commit style);
  proof base: `ec86b15e` (= `b2fd4f7b^`, verified with git rev-parse);
  ledger close: `3a1180f4` (direct child of the code commit)
- Defects: **none**. Observations: 3 non-blocking (OBS-1 contract-prose
  off-by-one; OBS-2 task-state summary frozen at slice-D text — REVIEW-F
  OBS-2 recurrence; OBS-3 reviewer tooling — first proof run's probe bugs).

## 1. Reviewer method (different algorithm family — card mandate)

The lane runner (`verify_pure_move_g.py`) discovers the carve with banner/title
anchors and regex decl matching, re-applies the sanctioned transform to the
base section and byte-compares (rewrap-aware alignment), and byte-pins the
lib.rs removal expectation. REVIEW-F's reviewer proof used patch-derived
splice + column-0 tiling + token-stream compare. This reviewer proof
(`review_verify_g.py`, committed beside this file; full output in `verify.log`)
uses a distinct family per the card's own suggestion (independent
per-declaration token-stream comparison + independent range arithmetic +
difflib residue dump):

1. **Lexer-first decl discovery + depth-0 blank-line tiling** — a Rust-subset
   lexer (strings/char literals/line+block comments opaque, raw strings and
   nested block comments handled, lifetime disambiguation) drives per-line
   depth deltas; the item region is tiled by depth-0 blank-line-separated
   blocks on BOTH sides. No banner/title regex bounds the item regions, no
   per-line keyword regex drives discovery. The 6 names must be discovered
   identically and the blocks must tile both regions exactly.
2. **Patch-derived removal arithmetic + asserting splice** — `git diff base
   code -- lib.rs` is the oracle: deleted lines contiguous in base with every
   line equal to base at its number; insertions == exactly the two glue lines;
   an asserting hunk applier reconstructs head lib.rs and byte-compares.
3. **Per-decl compare (sig-line-relative, shared with the negative controls)** —
   doc/attr runs byte-identical; no-prefix trio raw byte-identical; prefixed
   trio single prefix insertion on the sig line (`new == 'pub(crate) ' + old`);
   writing_task signature token-equal modulo the sanctioned rewrap
   (whitespace + trailing comma) with BODY raw byte-identical.
4. **Rewrap set DERIVED, not assumed** — char-length arithmetic: base sig 99
   chars + 11-char prefix = 110 > 100 max_width (writing_task); writing_tasks
   28 / writing_submit 29 first lines ≤ 100 (no rewrap possible).
5. **Whole-section difflib opcode classification + residue dump** — every
   difference classified (prefix-only replace / sanctioned rewrap expansion /
   sanctioned EOF blank-line boundary); residue must be EMPTY; line-count
   arithmetic backs the classes (deletion-sensitive).
6. **String/comment-aware macro span** anchored at the macro's `{` — 119
   lines, byte-identical, name-list order identical, both carved commands
   listed; shifted by exactly -228 (glue +2, carve -230).
7. **Conservation + wiring** — `#[tauri::command]` census, test census,
   carved-defs-gone scan, glue uniqueness + rustfmt-sorted positions, neighbor
   pins at computed head positions, module-header accounting, use-block import
   resolution parsed FROM the module at the code commit (private crate-root
   fns included — pathview precedent).
8. **Three negative controls** on corrupted in-memory copies through the REAL
   compare path (non-vacuity).

Provenance: all probes ran in scratch worktree
`/home/hunter/.hermes/cache/scratch/wt-review-librs-g` (git worktree add
--detach at `3a1180f4`; apps/ tree proven identical code..ledger before
probing). The reviewer proof read git objects only. The lane proof was re-run
from a RENAMED copy with REPO repointed to the worktree. cargo fmt +
validate_handoff ran in the worktree. The live tree was never modified by
probes; sibling WIP untouched (tree was clean at run start). **The reviewer
fixed NO code.**

## 2. Subject and scope

| measure | claimed | measured | verdict |
|---|---|---|---|
| files touched | 2 (lib.rs, writing.rs) | numstat: exactly those 2 | MATCH |
| lib.rs numstat | +2 / -230 | +2 / -230 | MATCH |
| writing.rs | 248 lines (new) | 248 | MATCH |
| lib.rs wc -l | 22,967 -> 22,739 | 22,967 -> 22,739 | MATCH |
| arithmetic | 22,967 - 230 + 2 = 22,739 | closes | MATCH |
| removed range | 230 = 4 banner + 1 blank + 224 items + 1 trailing blank (base L4603-4832) | patch-derived, identical | MATCH |
| apps/ code..ledger | identical | empty diff | MATCH |
| decls | 6 (L4603-4832) | lexer-discovered 6, order == contract list | MATCH |

## 3. AXIS A — SPEC conformance: PASS

### 3.1 Range discovery (lexer tiling, no hardcoded lines)
The removed range was taken from the patch itself: exactly 230 deleted lines,
contiguous base L4603-L4832, every line equal to base at that number.
Composition: 4-line banner block WITH closing separator + blank + 224 item
lines + trailing blank = 230, exactly the contract's measured pick (WRITE-001,
largest still-clean cohesive candidate at base). Neighbors: retained blank +
`}` close of `reference_audio_at` before; the UX-003 banner opening separator
lands at the splice point after (computed head positions). Insertions across
all three lib.rs hunks == exactly `['mod writing;', 'pub(crate) use
writing::*;']` — nothing else added anywhere.

**EOF boundary note (measured, whitespace-only):** the base section's
trailing blank line separated it from the UX-003 banner; at the module's EOF
position it is not re-added (writing.rs ends with the section's final `}`).
The lane proof's whole-section compare used item regions excluding the
trailing blank on both sides; this review's difflib classification sanctions
the single EOF blank-line delete explicitly (exactly one blank line, at the
very end of the base section — anything else deletes = residue). Module
accounting: 17 header + 4 banner + 1 blank + 226 items = 248, zero unexplained
lines (226 = 224 + the 2-line rewrap expansion).

### 3.2 Per-decl identity + the sanctioned prefix pairs (3, all quoted)
- **Tiling**: 6 blocks + 5 depth-0 blank separators tile the base item region
  exactly (219 content + 5 = 224) AND the module item region (221 + 5 = 226),
  zero unexplained lines on either side; names discovered identically in
  contract order: WRITING_CACHE, writing_tasks, writing_tasks_for_profile,
  build_writing_tasks, writing_task, writing_submit.
- **No-prefix trio internal-only**: WRITING_CACHE (5 lines),
  writing_tasks_for_profile (10), build_writing_tasks (56) raw byte-identical
  with NO prefix — and the notes' internal-only claim is consistent with the
  moved section being the sole consumer (the prefixed trio's consumers are
  measured below).
- **Prefixed trio**: exactly one `pub(crate) ` prefix insertion on each sig
  line, doc runs + bodies byte-identical. Sanctioned pairs (old -> new,
  quoted in verify.log §3):
  - writing_tasks: `fn writing_tasks(` -> `pub(crate) fn writing_tasks(`
    (onboarding.rs sibling consumption: onboarding.rs L11 import + L410 call
    at the code commit; + lib.rs tests via use super::* — head lib.rs
    L21905-21933 subject test consumes it)
  - writing_task: 1-line sig -> 3-line rustfmt wrap, token-equal modulo
    whitespace + trailing comma; BODY byte-identical (lts_command_table!
    resolves through the glob re-export)
  - writing_submit: `fn writing_submit(` -> `pub(crate) fn writing_submit(`
    (same command-table resolution)
  Visibility is not a signature (slice-A/D precedent) — none false-flagged.
- **Rewrap set {writing_task} DERIVED**: base sig 99 chars + 11-char prefix =
  110 > 100 max_width -> rustfmt 3-line wrap (break after `(`, trailing comma,
  close `) -> RET {`); writing_tasks 28 / writing_submit 29 first lines stay
  under 100. The rewrap is whitespace + the trailing comma only; the body is
  byte-identical. FIRST non-empty re-wrap set in the lineage, as contracted.

### 3.3 Splice + difflib
Head lib.rs reconstructed from base by the patch applier: **BYTE-IDENTICAL**
to the committed head. Whole-section difflib: 226 equal lines; 2 prefix-only
replace ops (writing_tasks, writing_submit sigs); 1 rewrap op (writing_task
sig 1->3); 1 sanctioned EOF blank-line boundary; **ZERO residue** (dump
machinery present, empty). Line arithmetic closes both sides: base 230 = 226
+ 2 + 1 + 1; module 231 = 226 + 2 + 3. Glue at rustfmt-sorted positions: mod
list ... util < verify < writing; glob re-exports ... util < writing. Splice
join clean at the computed head positions.

### 3.4 Module accounting + use-block resolution
Accounting closes with zero unexplained lines: 17 header (9 `//!` doc + blank
+ 6-line use block + blank) + 4 banner + 1 blank + 226 items = 248. Banner
block byte-identical base vs module. The header shape follows the pathview.rs
(slice-E) / capstone.rs (slice-F) precedent. All **16 crate imports resolve**
at the code commit: Ctx/NO_ACTIVE_PACK/PACK_NOT_INSTALLED (ctx.rs), the
crate-root private fns ErrorSink/checked_unit/is_mined_item/lemma_rows/
practice_eligible/practice_pools_for_profile/record_form_error (pathview
precedent — reachable from a descendant module), data_dir (onboarding.rs
pub(crate)), rfc3339_utc (util re-export), lexicon_texts (home.rs pub(crate)),
packcache/packrows/packs (mod decls).

### 3.5 Command table + registration wiring
`lts_command_table!` macro definition **byte-identical base vs head, 119
lines** (string/comment-aware balance anchored at the macro's `{`; shifted by
exactly -228); macro name-list sequence identical; `writing_task` and
`writing_submit` both still listed; `#[tauri::command]` conservation
**78 == 76 (head lib) + 2 (writing.rs)** with the attributes inside the moved
blocks (doc/attr-run compare byte-identical). Glue present exactly once each.
All 6 carved defs gone from head lib.rs; neighbors intact.

### 3.6 Tests
Zero test attributes inside the carved range; whole-file census **base 197 ==
head lib 197 + writing.rs 0** (lineage figure 197 matches REVIEW-E/F) — no
tests moved, none lost. The subject test
`writing_targets_are_parsed_once_per_version_root` stays in lib.rs per the
slice-F precedent recorded in the notes (shared helpers install_reference_
pack_with / copy_tree; moved items reach it via use super::* + the glob).
Note: PROGRAM-REVIEW-2026-12-15 §1 says "tests move with their section"; the
ladder's established slices-B-F practice (recorded in the notes contract as
"established practice ... not re-litigated") keeps the subject test with the
shared helpers. This is a sanctioned, documented deviation of the ladder from
the program-review's general guidance — consistent A-G, not a slice-G defect.

### 3.7 Gates + banked-evidence reconciliation
- Lane proof re-run at `ec86b15e` in the worktree (renamed copy, REPO
  repointed): **exit 0, runner output BYTE-IDENTICAL to banked `slice-g.log`**
  (the banked file's 7-line worker-written header excluded; all 14 [ok] lines
  incl. the 119-line macro span).
- Workspace battery re-counted from the committed log: **681 passed / 0 failed
  / 3 ignored across 70 binaries** (70 `test result: ok` lines; zero FAILED/
  panicked lines) + `WORKSPACE_EXIT=0`. Reconciles gates.log, notes and KANBAN.
- Serve-walk: `every_serve_command_name_resolves_through_the_wiring ... ok`,
  1 passed / 0 failed / 321 filtered + `SERVE_WALK_EXIT=0`.
- gates.log **append-only proven byte-wise**: the base/code-commit content
  (16,842 bytes) is a verbatim prefix of the ledger-close content (18,275
  bytes; 1,433 appended — the slice-G GATE 1-6 section).
- task-state at `3a1180f4`: status done, **33 evidence paths, all existing at
  that exact commit** (6 slice-G paths included); active_task null (correct —
  no active card at close). Notes carry the `## Slice G (closed 2026-12-19)`
  contract section; KANBAN carries the slice-G close row (slice-F row
  demoted to **Prior** per the ladder convention).
- Reviewer re-runs at `3a1180f4`: `cargo fmt --all --check` **exit 0 (zero
  output)**; `tools/validate_handoff.py --require-explicit-ledger-records`
  **exit 0** (HANDOFF VALIDATION PASSED, 7,739 data files; WARNs = the
  pre-existing optional-task/scope class, same as the lane's gate 6 and
  REVIEW-F).

### 3.8 Negative controls (non-vacuity) — 3/3 DETECTED
NC1 string-literal corruption inside a prefixed decl (writing_tasks) breaks
the shared compare_decl; NC2 base corruption at a hunk context line breaks
the splice reconstruction (assertion fires); NC3 module-section line deletion
("let root =" line) breaks the residue class (delete opcode + line-count
arithmetic — REVIEW-F OBS-1 lesson applied: the metric is sensitive to the
injected corruption class).

**Axis A conclusion**: the diff does exactly what slice G asked — the pure-move
extraction of the measured WRITE-001 production-writing banner range into
writing.rs behind `mod writing;` + `pub(crate) use writing::*;`, byte-identical
behavior, lts_command_table + registration order unchanged (writing_task/
writing_submit still resolve through the wiring), no tests moved, glue at
rustfmt-sorted positions, lib.rs 22,967 -> 22,739. Nothing more (2 files only;
the 17-line module header follows the pathview/capstone precedent; the use
block is mechanically required and fully resolved; splice byte-exact; difflib
residue 0) and nothing less (arithmetic + accounting close; every contract
claim re-derived).

## 4. AXIS B — STANDARDS: PASS

- **Lane contract followed**: pure move; macro untouched; registration order
  preserved; the slice-G per-item prefix set and the FIRST non-empty re-wrap
  set are documented in the notes, the commit message and the proof docstring;
  slice-specific log names (hard rule from FIX-SPLIT-LIBRS-A-RAWLOG-001 —
  slice-g.log / test-workspace-slice-g.log / test-serve-walk-slice-g.log);
  serial detached battery (REFACTOR-RUST-INFRA-001 S2: unit
  lts-split-librs-001g-tests).
- **Commit/ledger hygiene**: code -> ledger, task-scoped commits; ledger close
  a direct child of the code commit with apps/ identical; gates.log
  append-only (byte-wise proven); task-state done + all evidence paths exist
  at the exact referenced names; KANBAN row reconciled; notes section complete
  (pick-by-measurement rationale incl. the K-01 grab-bag / K-46 mixed
  rejections, cross-boundary surface measured not assumed, purity analysis,
  re-wrap arithmetic, tests-stay precedent recorded, proof-runner addition
  described, gates, next-slice guidance).
- **AGENTS.md**: docs updated in the same change (notes §Slice G); testing
  minimum met (battery + census; the carve moves no tests by design and the
  proof pins that); content-as-code discipline (proof script committed, output
  banked, reproducible — byte-identical re-run proven).
- **CODING_STANDARDS**: lane gates green (fmt / check default+serve 0/0 / test
  / proof / validate_handoff); clippy remains the CI-level gate (consistent
  A-F, OBS-4 class — not a per-slice gate, by design).
- **Review pairing precedent**: verdicts + verify.log + reviewer proof script
  + review-record committed under `state/evidence/REVIEW-SPLIT-RUST-LIBRS-
  001-G/` (REVIEW-D/E/F dirs are the shape references); reviewer fixed no
  code; probes on renamed copies in a scratch worktree at the ledger close.

## 5. Defects

**None.** Every lane claim that could be re-derived from the bytes was
reproduced exactly (range, composition, decl kinds, tiling, transform counts,
rewrap set derived, macro span, name-list order, attribute conservation, test
census, arithmetic, battery sums, evidence paths, ledger append-only
property). The first reviewer proof run's 17 failures were ALL reviewer-probe
bugs — see OBS-3.

## 6. Observations (non-blocking)

- **OBS-1 (contract-prose off-by-one)**: the notes contract and the lane
  runner's docstring/comments state "writing_tasks (27) and writing_submit
  (29) stay under max_width". Measured: the prefixed writing_tasks sig line is
  **28** chars (writing_submit 29 — matches). The numbers appear in prose
  only (the lane runner computes neither; REWRAPS_EXPECTED is a hardcoded set
  the proof then verifies). The substantive claim holds independently: both
  lines are ≤ 100, no rewrap is possible for them, and the re-wrap set
  {writing_task} is DERIVED by this review's arithmetic (99 -> 110). No banked
  gate or verdict depends on the "27". Classification: prose imprecision, no
  code impact, no FIX card (future notes revision may correct the number).
- **OBS-2 (lane-side, note hygiene — REVIEW-F OBS-2 recurrence)**: the
  task-state `summary` field is still frozen at the slice-D text ("Slice D
  DONE (code 4e51ee1a) ..."); slice E/F/G closes appended to `notes` only.
  Pre-existing ladder convention, no banked claim or gate depends on it, and
  this lane did not change it — observation, not defect, no FIX card.
  Recommendation (non-blocking, unchanged from REVIEW-F): the ladder's next
  close may refresh `summary` or record the notes-as-record convention
  explicitly.
- **OBS-3 (reviewer tooling — SIM entry appended)**: the first proof run
  produced 17 failures, ALL reviewer-probe bugs; every lane claim stood
  (REVIEW-D/E/F "suspect your probe first" lesson re-applied). Root causes:
  (1) the block-tiling loop dropped blocks ending at a separator (never
  appended before `cur = None`); (2) the deletion walk counted only `-` lines
  toward the base line number, forgetting context lines (removed range
  reported L4600-4829 vs the true L4603-4832 — the splice applier, which
  handles context correctly, was green all along); (3) the macro-span scan
  was not anchored at the macro's `{` (it matched the first top-level `}` in
  the file); (4) sig-line extraction took block line 0 (the doc comment)
  instead of the first keyword line; (5) the use-block resolver missed
  crate-root PRIVATE fns (checked_unit et al. — pathview precedent). All
  fixed, re-run green 77 PASS / 0 FAIL. The EOF blank-line boundary (base
  trailing blank not re-added at module EOF) was MEASURED during debugging
  and is classified explicitly in §3.1/§3.3, not assumed.

## 7. Numbers (all re-measured)

| quantity | value |
|---|---|
| carved range | base L4603-L4832 = 230 lines (4 banner + 1 blank + 224 items + 1 trailing blank) |
| decls moved | 6 (1 static + 5 fn); tiling base 219+5=224, module 221+5=226 |
| sanctioned prefix pairs | 3 (writing_tasks, writing_task, writing_submit), all quoted old->new |
| no-prefix trio | WRITING_CACHE / writing_tasks_for_profile / build_writing_tasks raw byte-identical |
| rewrap set | {writing_task} DERIVED (99 + 11 = 110 > 100; 28/29 ≤ 100); body byte-identical |
| splice | byte-identical reconstruction from the patch; insertions == exactly the 2 glue lines |
| difflib | 226 equal + 2 prefix + 1 rewrap + 1 EOF-blank; residue 0 |
| module accounting | 17 + 4 + 1 + 226 = 248 (zero unexplained) |
| use-block | 16/16 resolve at the code commit |
| macro span | 119 lines, byte-identical, order identical; writing_task/writing_submit listed; shift -228 |
| #[tauri::command] | 78 == 76 + 2 |
| test census | 197 == 197 + 0 |
| lib.rs | 22,967 -> 22,739 (-230 +2) |
| battery | 681/0/3 over 70 binaries + serve-walk 1/0, both exit-0 terminators |
| lane-proof re-run | exit 0, runner output byte-identical to banked slice-g.log |
| fmt / validate re-run | exit 0 / exit 0 (7,739 files) at 3a1180f4 |
| reviewer proof | 77 PASS / 0 FAIL; 3/3 negative controls DETECTED |

## 8. Close

APPROVED on both axes. No FIX cards: the carve is proven correct independently
and every evidence claim reconciles; OBS-1 is prose imprecision with no
banked claim depending on it, OBS-2 is a pre-existing-convention recurrence,
OBS-3 is reviewer-side and recorded in SIM. The reviewer fixed NO product
code; probes ran in the scratch worktree at the ledger close, never the live
tree; sibling WIP untouched. Next-slice guidance per the notes contract stands
(pick-by-measurement; ~1.5k cap holds; GAME-001 next cohesive candidate with
the predicted {world_state_at} rewrap; K-01/K-46 stay rejected unless
decomposed) — note slice H has since shipped (stats.rs, code 135ca3b5) and
carries its own review pairing.