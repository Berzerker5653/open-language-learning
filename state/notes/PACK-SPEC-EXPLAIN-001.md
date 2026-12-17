# PACK-SPEC-EXPLAIN-001 — decision record (schema versioning + field shape)

Date: 2026-12-17. Status: decided (task PACK-SPEC-EXPLAIN-001, kanban t_e11c29f5).

## Decision 1: `explanation` is an optional string field in schema 0.2 — no version bump

Added to the four card-facing content types:

- `schemas/v0.2/lexicon-entry.schema.json` (vocabulary, sibling of `glosses`)
- `schemas/v0.2/sentence.schema.json` (sentences, sibling of `gloss`)
- `schemas/v0.2/orthography-unit.schema.json` (letter items — scripts/kana/jamo/diacritics, sibling of `mnemonic`)
- `schemas/v0.2/kanji.schema.json` (character items, sibling of `mnemonic`)

Shape: `"explanation": { "type": "string", "minLength": 1 }`, optional.

Not added to `concept` or `phonology-contrast` rows: the task enumerates
vocabulary, sentences, and letter/character items; grammar concepts already
carry `definition`/`typical_errors` as their explanation surface, and
phonology-contrast items keep `gloss` (their explanation surface is the sound
itself).

### Why not a v0.3 bump

- **Additive and backward-compatible.** Every existing pack (ja-JP, ru-RU,
  eo-community, ar-ma, the test fixtures) validates unchanged: the field is
  absent, and `additionalProperties: false` only rejects *unknown* properties.
- **A bump is all cost, no gain.** It would force manifest re-versioning
  (`schema_version` const per schema file), a migration path for two reference
  packs, and CI matrix churn. The v0.1→v0.2 precedent: a version bump signals
  a breaking change (v0.1 is kept only as a frozen legacy seed contract so old
  packs still validate).
- **CI impact measured.** The schemas are embedded into `lts-langpack` via
  `include_str!` (`crates/langpack/src/schema.rs`) — they rebuild with the
  crate automatically. No other consumer parses them: `crates/activity/src/spec.rs`,
  `tools/audit_content_templates.py`, and `tools/test_validate_handoff.py`
  reference the path in comments/test-unlink only, and there is no TS-side
  schema mirror under `packages/`. So the blast radius is exactly
  `lts-langpack` + `lts-langpack-cli`.
- If locale-keyed explanations are ever needed (multi-`source_locales` packs),
  that is an additive future change — not a reason to hold or bump this field.

## Decision 2: field name and app-side coordination

EXPLAIN-PACK-001 (kanban t_b95453b5, app side) requirement 1 already specifies:
"prefer a purpose-built `explanation` field when present, fall back to `gloss`".
The schema uses exactly that name, so the two cards are coordinated without a
merge dependency — this card is spec/schema/CLI only, zero app code.

## Decision 3: the pedagogical stage rule is guidance, not a gate

The owner's rule (2026-12-17): explanations stay at or below the learner's
current stage; at alphabet stage, sound anchors are in the learner's own
language (х = ch in Bach), never target-language reference words the learner
cannot read yet; later stages use only already-taught words.

This cannot be machine-checked — no validator can tell an English anchor from
a Russian one. It is encoded in: the contract §Explanations, the AI author
prompt (`tools/AI_LANGUAGE_PACK_AUTHOR_PROMPT.md`), the unit brief
(`tools/pack-templates/unit-brief.md`), and the schema field description.
The human review kit is the enforcement point.

## Decision 4: language of explanations

The pack's **metalanguage** — a `source_locales` entry of the manifest (the
learner's language), not the target language alone. A French pack for Spanish
speakers explains in Spanish; the RU pack (source_locales `en-US`) explains in
English. Rationale: the single-pass generator scenario is "Spanish speaker →
French pack with Spanish explanations" (owner, 2026-12-17).