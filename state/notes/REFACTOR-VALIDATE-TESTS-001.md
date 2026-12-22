# REFACTOR-VALIDATE-TESTS-001 — split tests/validate.rs per check family (contract)

**Board:** t_7b79f7e0 · **Base:** dede8884 · **Lane tier** (crates/langpack only) · **required_for_desktop_1_0: false** (optional pairing)

## Scope (pure test-tree move)

`crates/langpack/tests/validate.rs` (1163 lines, 52 `#[test]`) is the last monolith of
REFACTOR-PACK-VALIDATE-001 (shipped 94fedce5); its residual "tests/validate.rs per-family
split = slice 2+" is this card. Split it into per-family integration test files mirroring the
shipped src split (validate_schema / validate_ids / validate_gates / validate_media + graph +
audit_lexicon), with shared fixture builders in one `tests/common/mod.rs`.

## Decisions (banked before the move — family-map in state/evidence/.../family-map.txt)

- Families are assigned by **which src check module emits the diagnostic class the test asserts**,
  inventoried by grepping every asserted code literal against `crates/langpack/src/`:
  - `validate_schema.rs` (14) — layout preamble, jsonschema pass, manifest contracts
    (`schema`/`parse_error`/`engine_range`/`engine_incompatible`/`script_unknown`/`unknown_file`),
    clean-conformance of the schema contract fixtures.
  - `validate_ids.rs` (23) — identity/reference/structure guarantees: `id_grammar`, `duplicate_id`,
    `locale_mismatch`, `cloze_target_not_in_text`, `*_reference`, `content_outside_generation_contract`,
    `unit_capability_items_missing`, `scenario_*` (U07 + transfer), `per_case_orthography_entity`
    — all emitted in src/validate_ids.rs.
  - `validate_gates.rs` (4) — promotion/license/modality gates (`redistribution_blocked`,
    `review_promotion_unsupported` + the install-promotion cases).
  - `validate_graph.rs` (4) — src/graph.rs curriculum graph (`prerequisite_cycle`,
    `unreachable_goal`, `dependency_graph_mismatch`).
  - `validate_media.rs` (1) — `media_files()` + ja-demo install cleanliness (bulk of media
    conformance already lives in tests/media.rs / media_upgrade.rs).
  - `validate_audit_lexicon.rs` (1) — direct `audit_lexicon()` surface (audit/audit_lexicon.rs;
    tests/audit.rs stays the audit_licenses surface, no merge).
  - `validate_shipped_packs.rs` (5) — no-rot guards over the real `languages/*` trees
    (ja/ru seed conformance, script-introduction pins, help-promise declaration).
- **Shared helpers → `tests/common/mod.rs`** (used by ≥2 of the new files): `fixture`, `validate`,
  `codes`, `error_count`, `copy_dir`, `fixture_copy`, `add_scenario`, `pack_with_scenario`,
  `u07_scenario` + the U07 constants. Family-private helpers stay with their family file:
  `pack_with_unit` + CAP_* (ids), `transfer_scenario` + TR_* (ids), `copy_tree` (ids,
  per-case-ortho test only). Pre-existing near-duplicate `copy_dir`/`copy_tree` are kept
  **verbatim both** — fixing that dedup is out of scope for a verbatim move.
- `#![allow(dead_code)]` heads common/mod.rs (helpers are shared across separate test binaries;
  unused-per-binary is expected). This suppresses helper dead-code analysis only — zero effect
  on assertions.
- Test bodies move **byte-identical**; only `use` headers / `mod common;` adapt per file.
- `tests/explanation.rs` prose pointers to `validate.rs::valid_minimal…` re-pin to the new file
  (comment-only; no pin changes).

## Hard rules honored

No production-file edits; no `pub` additions; no test weakened/deleted/renamed; ACCEPTANCE =
test-name set identity (before/after lists + empty set-diff banked in gates.log).

## Gates (lane tier, full output banked in state/evidence/REFACTOR-VALIDATE-TESTS-001/gates.log)

1. before-run `cargo test -p lts-langpack` at detached worktree @ dede8884 (pass/fail sets),
2. `cargo fmt --all --check`,
3. `cargo clippy -p lts-langpack --all-targets -- -D warnings`,
4. after-run `cargo test -p lts-langpack` — same test binary count and pass/fail SET as before,
5. `git show --name-status` of the code commit = only `crates/langpack/tests/`.

## Result (2026-12-22)

CLOSED as shipped (not partial/exhaustion): all 7 families split, 52/52 tests moved verbatim. Family-private helpers: pack_with_unit+CAP_* and transfer_scenario+TR_* + copy_tree in validate_ids.rs. Deviation from contract, benign: common helpers needed `pub` (integration-test binaries need pub in the private module for the `use common::*;` glob) — documented in common/mod.rs header and gates.log note 8. Ledger close commits after code 3020523c.
