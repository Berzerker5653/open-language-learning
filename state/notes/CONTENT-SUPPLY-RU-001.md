# CONTENT-SUPPLY-RU-001 — RU frontier sentence+lexicon supply batch (A2/B1)

Opened by POOL-DEPTH-AUDIT-001 (board t_fb4928e1), 2026-11-30. Read first:
`docs/design/SUPPLY-CADENCE-2026-11.md` + `state/evidence/POOL-DEPTH-AUDIT-001/runway-table.md`.

## Why
RU frontier runway ~1.0 month (296 unintroduced A1+A2 rows); engine-eligible
NEW slice at day-270 sim state = 12 items — RU holds the 10/day supply card
by a 2-item margin and is 1-2 days from the same throttle JA hit (days
266-270: 8,6,6,6,6). Frontier **sentences** are the scarcest rows: RU A2
unintroduced sentence pool = 3.

## Scope (content authoring — the diagnosis is DONE, do not redo it)
Author ~250 new RU rows (≥100 sentences across A2/B1 bands, ~150 lexicon),
following all pack-content conventions (id charset, stress verified,
cloze_targets verbatim, generation_contract.allowed_vocab coverage — see
lts-pack-audio-qa + qa_stories gates; audio baked + ASR-gated per the
standard bake lane). Claim the new rows in unit activities (claimed-by-
ladder rule: unclaimed rows fail closed for NEW seeding and are NOT supply).

## Acceptance
- ≥100 new ru.sent.* rows + ~150 ru.lex.* rows, schema-valid, stress-checked,
  attached to A2/B1 unit activities, audio baked where modality demands.
- `python3 tools/qa_stories.py` green; langpack build green; a desktop pack-
  install test green (unit allowed_vocab rule — see skill pitfalls).
- Frontier A1+A2 unintroduced pool ≥ 550 rows after the batch (re-run the
  census program in state/evidence/POOL-DEPTH-AUDIT-001/ and log the number).
- No publish/tag (rides the next owner-gated republish window).
