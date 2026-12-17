# REFACTOR-PACK-VALIDATE-001 — contract

Board: `t_d48bcca6` (recreated 2026-12-16 from archived `t_2bebeb29`, which
carried `workspace_kind=scratch`; the original had zero comments).
Contract source: `state/notes/PROGRAM-REVIEW-2026-12-15.md` §4 (+ LTSQ-01/04).
Review §4: the 846-line `Pack::validate()` stacks ~16 named check families in
one function body; a second 1.1k-line `impl Pack` in audit.rs carries three
unrelated audit surfaces. Pure-move risk profile, with the 1,163-line
`tests/validate.rs` suite as the net. Highest-leverage split for future
content work (every supply batch and republish flows through validate()).

## Measured baseline (at card open, base `eac87db2`)

- `crates/langpack/src/pack.rs`: 1,845 lines. `validate()` spans 409–1252
  (844 lines). Banner sections inside it, in emission order: preamble
  (parse_errors / unknown_files / manifest_missing), schema validation, ID
  collection, declared unresolved references, reference resolution,
  environment unlock rules, unit phase gates, curriculum graph, migrated
  prerequisites, engine compatibility, manifest scripts vs orthography,
  world declaration vs collection, install-mode promotion gates, trust
  promotion, media integrity adoption, learner-visible romaji adoption.
- `crates/langpack/src/audit.rs`: 1,293 lines; `impl Pack` spans 94–1192
  (audit_sources, audit_licenses/audit_v1/audit_v2, audit_lexicon,
  audit_media) + `build_report` + a 40-line tests mod (lemmas sidecar).
- Card premise measured: the yaml-depth guard (pack.rs 1712–1775) is ALREADY
  adjacent to its parser `parse_document` (1777–1791); both stay with the
  load path in pack.rs. No move needed — recorded, not assumed.
- External API surface that must not move: everything downstream imports via
  the lib.rs root re-exports (`lts_langpack::{Mode, Pack, Severity,
  Diagnostic, WordSpan, GrammarLabel, parse_word_timings,
  parse_grammar_labels, Instance}`) and `lts_langpack::audit::AttributionEntry`
  / `archive::*`. `pub(crate) references` is consumed by audit_sources.

## Split plan (frozen)

### pack.rs side — 16 ordered check families, emission order identical

`ValidateCtx` (defined in pack.rs, `pub(crate)`): mode, engine_version, v2
flag, `&SchemaSet` + the validator cache, plus the cross-section id state
(`defined`, `checked`, `unit_ids`, `declared_unresolved`) that the id
collection produces and later families consume.

Check families become `impl Pack` methods `fn check_*(&self, diags: &mut
Vec<Diagnostic>, ctx: &mut ValidateCtx)` in sibling modules:

- `validate_schema.rs`: check_preamble, check_schema, check_engine_compat,
  check_manifest_scripts, check_manifest_world (+ `compat_requirement`).
- `validate_ids.rs`: check_ids, check_declared_unresolved, check_references,
  check_curriculum_graph, check_migrated_prerequisites (+ `register`,
  `collect_ids`, `scenario_help_guarantees`, `scenario_transfer_guarantees`).
  Structural reference machinery (`references`, `RefCollector`,
  `structural_references`) STAYS in pack.rs: it is the crate's shared
  pub(crate) reference API (audit_sources consumes `crate::pack::references`;
  moving it would churn the audit lane for no line-budget gain).
- `validate_gates.rs`: check_environments (+ `environment_requirement_check`),
  check_unit_gates (+ `gate_reaches`), check_promotion_gates,
  check_trust_promotion.
- `validate_media.rs`: check_media_integrity (audit_media adoption),
  check_learner_visible_lexicon (audit_lexicon filtered adoption).

`validate()` collapses to: SchemaSet load (early internal-error return
unchanged) → ValidateCtx construction → the 16 ordered calls → the existing
stable sort. The call order below IS the contract; the final sort is stable,
so ties keep emission order:

preamble → schema → ids → declared_unresolved → references → environments →
unit_gates → curriculum_graph → migrated_prerequisites → engine_compat →
manifest_scripts → manifest_world → promotion_gates → trust_promotion →
media_integrity → learner_visible_lexicon.

`array()` stays in pack.rs (generic helper used by three validate modules).

### timings.rs — word-timing / grammar-label parsing (card-named move)

pack.rs 14–89 (`WordSpan`, `WordRow`, `GrammarLabel`, `LabelRow`,
`parse_grammar_labels`, `parse_word_timings`) → new `src/timings.rs`.
pack.rs re-exports the four public items so `lts_langpack::pack::*` and the
lib.rs root re-export resolve exactly as before; lib.rs gains
`pub mod timings;` and keeps its existing `pub use pack::{...}` list
untouched.

### audit.rs side — three-way split, per-file `impl Pack`

- `audit_licenses.rs`: AttributionEntry, unknown_license, Obligations,
  obligations, dropped_obligations, impl Pack { audit_sources,
  audit_licenses, audit_v1, audit_v2 }, build_report. The spdx obligations
  knowledge becomes named data constants (CC0 ids + the three CC suffix
  markers) next to the Obligations struct; parsing logic byte-identical —
  behavior pinned by tests/audit.rs.
- `audit_lexicon.rs`: impl Pack { audit_lexicon }.
- `audit_media.rs`: impl Pack { audit_media } + the lemmas-sidecar test
  (tests move with their section).
- `audit.rs` becomes the module root: doc comment, `mod` declarations,
  `pub use audit_licenses::AttributionEntry;` so the public path
  `lts_langpack::audit::AttributionEntry` is unchanged. lib.rs untouched
  here.

## Acceptance (card body, verbatim)

1. No lib file over ~800 prod lines in the touched set.
2. `cargo test --workspace` green (the 1,163-line validate suite is the
   spec). LANE tier first: `cargo fmt --all --check`,
   `cargo test -p lts-langpack`, `cargo clippy -p lts-langpack --all-targets
   -- -D warnings`.
3. BEFORE/AFTER diagnostics-set parity: `langpack validate --json` over BOTH
   reference packs (languages/ru-RU, languages/ja-JP) in BOTH modes
   (scaffold + install) at the pre-refactor sha (`eac87db2`, built in a
   detached worktree) and at the post-refactor commit; full JSON diagnostic
   output must diff EMPTY. Both runs recorded in
   `state/evidence/REFACTOR-PACK-VALIDATE-001/gates.log`.
4. tests/validate.rs per-gate-family split is slice 2+ — NOT this card.

## Parity protocol (exact commands)

```
# PRE (detached worktree at eac87db2, shared CARGO_TARGET_DIR)
cargo build --release -p lts-langpack-cli   # in the worktree
$WT/target/release/langpack validate languages/ru-RU --mode scaffold --json > pre-ru-scaffold.json 2>&1; echo $? >> ...
$WT/target/release/langpack validate languages/ru-RU --mode install  --json > pre-ru-install.json
$WT/target/release/langpack validate languages/ja-JP --mode scaffold --json > pre-ja-scaffold.json
$WT/target/release/langpack validate languages/ja-JP --mode install  --json > pre-ja-install.json
# POST: same four commands with the post-refactor binary, same pack dirs,
# same working tree state (pack bytes identical; no writer active).
# diff pre-X.json post-X.json must be empty for all four.
```

Exit codes are recorded but NOT part of the identity claim (install mode on
a source checkout legitimately reports media posture); the JSON diagnostic
arrays are the parity object.

## Gates run (this card)

- `cargo fmt --all --check`
- `cargo test -p lts-langpack` (the validate suite is the spec)
- `cargo clippy -p lts-langpack --all-targets -- -D warnings`
- `cargo test --workspace` (detached systemd-run unit, ~long)
- parity diff (above) → gates.log
- `python3 tools/validate_handoff.py --require-explicit-ledger-records`
  before push.

## Resume recipe (run 2, if this run dies)

1. `git status --short` + `git log --oneline -5`: if the code commit landed,
   do NOT redo it — continue at the gates/parity step only (NO-REVERIFY).
2. If the tree is dirty with this card's WIP: finish it, run the LANE gates,
   commit code (`refactor(langpack,REFACTOR-PACK-VALIDATE-001): ...`), then
   the ledger close.
3. Parity evidence lives in `state/evidence/REFACTOR-PACK-VALIDATE-001/`
   (pre-*.json / post-*.json + gates.log). If pre-* exist and post-* do
   not, only the POST runs remain.
4. Ledger close = task-state flip + evidence + KANBAN closed-row, commit
   `chore(ledger,REFACTOR-PACK-VALIDATE-001): ...`, then
   `kanban_complete` naming the shas.