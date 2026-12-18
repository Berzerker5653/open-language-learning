# CONTENT-SUPPLY-EXPLANATIONS-001 — first pack-explanation batch (RU)

Board card `t_e0a72ae8` (lane `default`, run 2026-12-17). Content side of
EXPLAIN-PACK-001: the app renders pack-authored `explanation` text first;
this lane stocks the text.

## Scope shipped

84 rows, two sets:

1. **Full Cyrillic orthography set (34 rows)** — `languages/ru-RU/orthography/cyrillic.jsonl`,
   every symbol from а to the stress mark.
2. **Complete on-ramp lexicon window (50 rows)** — every lexicon item claimed
   by curriculum units 000–009 (greetings, personal/self-introduction,
   classroom, everyday, numbers-time). Selection rule: the whole on-ramp
   window, because that is exactly where a first learner's wrong picks happen.

No new shard files — explanations are additive fields on existing rows
(PACK-SPEC-EXPLAIN-001: optional string, schema 0.2, no version bump).

## Authoring rules applied (docs/PACK_AUTHORING_CONTRACT.md §Explanations)

- **Wrong-answer first**: every explanation answers "why is the answer I
  picked wrong" before explaining what the item is (template: what the item
  is → why the tempting wrong answer is wrong → stage-honest hook).
- **Metalanguage**: pack `source_locales` = `en-US` → all explanations in
  English.
- **Length**: 1–3 sentences each (audited programmatically).
- **Field placement**: `explanation` inserted as sibling of `mnemonic`
  (orthography) / `glosses` (lexicon), per PACK-SPEC-EXPLAIN-001.

## Stage rule (owner comment 2026-12-17 — hard constraint)

Explanations stay at or below the learner's current stage:

- **Alphabet stage**: sound anchors are English words/names only —
  "х = the ch in Bach", "у = oo in moon", "ь softens like n in new". No
  Russian reference words (the learner cannot read Cyrillic yet; even a
  transliterated reference would be circular). Sibling letters are
  referenced by English shape description ("the gate-letter", "the
  three-stem letter"), never by Cyrillic surface or letter name.
- **Lexicon distractors**: a distractor surface may be named only if it is
  taught at the item's own curriculum unit or an earlier one. Example:
  стол (006) may name дом/книга (006) but not стул (007); спасибо (000) may
  not name пожалуйста (001) — the reverse direction is legal.
- **Proof of invariance**: the audit (`audit_stage_rule.py`, committed next
  to its output) checks every Cyrillic token in every explanation against
  the item's own surface/symbol + named distractor surfaces, computes
  first-teaching units from `curriculum/units/*.yaml`, and enforces the
  1–3 sentence bound. Result: PASS, 84 rows, 0 errors
  (`stage-rule-audit.md`). Sound anchors are additionally recorded per
  orthography item for the manual review the spec decision 3 requires (no
  validator can tell an English anchor from a Russian one).

## Byte-safety architecture

Every template is pure-ASCII English with placeholders (`{sym}`, `{item}`,
`{d1}`..`{d3}`, `{g1}`..`{g3}`). All non-ASCII content — the item's own
surface/symbol and every distractor surface — is interpolated from the
pack's own row data at apply time (`author-explanations.py`, committed).
No Cyrillic is ever typed into authored content, so transport
normalization cannot corrupt a surface.

Integrity proof (in `gates.log`): touched rows differ from HEAD by exactly
one `explanation` key; every other field is equal; untouched rows are
byte-identical (line-level passthrough); `languages/ru-RU/media/` diff is
empty — `explanation` is a text field, no media rebake owed.

## Gates (all green, recorded in gates.log)

- `langpack validate/lint/test languages/ru-RU` — 0 errors, 0 warnings
  (pre-existing info lines only)
- `cargo test -p lts-langpack` — 165 passed, 0 failed (incl. the
  `explanation.rs` schema pins)
- `cargo fmt --all --check` rc=0; `cargo clippy --workspace --all-targets
  -D warnings` rc=0
- `qa_stories` — 20 stories, 0 FAIL (pre-existing WARN only)
- `audit_learner_copy.py` — 0 findings (1,869 pack files scanned)
- stage-rule audit — PASS (above)

## Not in this lane

- No publish, no tag, no version bump (REL-001 posture — rides the
  owner-gated ru republish).
- No new rows, no media work, no schema change.
- The remaining ~6K pack items: later batches on the same contract
  (templates + audit script are the reusable kit; the planner sizes each
  batch).

## Evidence

- `state/evidence/CONTENT-SUPPLY-EXPLANATIONS-001/gates-langpack.log` —
  gate battery output
- `state/evidence/CONTENT-SUPPLY-EXPLANATIONS-001/stage-rule-audit.md` —
  audit method + per-item tables + verdict
- `state/evidence/CONTENT-SUPPLY-EXPLANATIONS-001/author-explanations.py` —
  the authoring kit (templates + distractor map + apply logic)
- `state/evidence/CONTENT-SUPPLY-EXPLANATIONS-001/audit_stage_rule.py` —
  the stage-rule audit runner