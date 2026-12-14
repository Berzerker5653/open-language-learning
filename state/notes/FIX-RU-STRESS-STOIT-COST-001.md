# FIX-RU-STRESS-STOIT-COST-001 (board t_0edb6521) — landed 2026-12-14

## What landed
- Text-side stress fix `стои́т → сто́ит` on the COST lexeme only:
  `ru.lex.shopping.stoit` (lexicon/shopping.jsonl), `ru.sent.cp.p34`
  (content-parity-2026-10-12.jsonl, text + cloze_targets), media mirrors
  `labels.jsonl` (p34 token) + `words.jsonl` (p34 + lex tokens). All id-keyed;
  the card's claim that `words.jsonl:2577` is the p14 STAND mirror was
  MEASURED WRONG (2577 = lex cost mirror; p14 mirror is 4679) — fixed by id.
- Standing `стои́т` (стоя́ть) surfaces untouched (p14 + 3 mirrors, p11/p37
  provenance quotations). `хлеба́` kept (corroborated).
- Lemma-scoped VERIFIED licence row appended to
  `scripts/data/ru-stress-verified.jsonl` (ru.wiktionary стоить paradigm,
  checked 2026-12-14) — required because the CORRECT norm trips the
  wrong-head rule while the WRONG reading sat invisible in UNVERIFIED
  (mechanism: evidence gates.log leg 0b). Table gz untouched.
- Audio lane: `ru.lex.shopping.stoit` re-baked (generate-pack-audio feed=reading
  `сто́ит`, bake-bestof pass@3 within duration cap, lane tool rewrote the
  manifest row; disk sha verified). `ru.sent.cp.p34` clip NOT touched —
  measured drift: its verb stress is already correct; it speaks `хле́ба`
  against corroborated `хлеба́` (pre-existing, stress-blind gate) → follow-up.
- M12 ledger re-adjudication: M12-D-002 WITHDRAWN, M12-D-003 DOWNGRADED to
  variant dispute, both with citations in `defect-ledger.md` cells.

## Escalations surfaced (owner picks, NOT fixed here)
- A: `у́став` vs `уста́в` (gramota-licensed served row vs ru.wiktionary/table
  + regional marking) — native pick; safe default = keep served (reversible).
- B: done as the card's disposition option 1 (retract/downgrade with citations).

## Verification
`state/evidence/FIX-RU-STRESS-STOIT-COST-001/gates.log`: unittest 3/0 (venv),
battery PASS 0 new violations (tokens 5687: SUPPORTED 4982 / UNVERIFIED 617 /
SUSPECT 45 / VERIFIED 43), `--explain 'сто́ит'` → CORROBORATED,
`--explain 'стои́т' --lemma 'стоять'` → UNVERIFIABLE_VERB_PERSONAL_FORM,
cargo `--lib russian` 4/0, validate_handoff PASSED (pre-existing WARNs only).

## REMAINING
1. Native canary audition of the re-baked clip (+ p34 control) —
   `state/evidence/FIX-RU-STRESS-STOIT-COST-001/canary-queue.json`; run in the
   next native review round (review_server.py desktop pattern).
2. p34 clip re-bake (audio `хле́ба` vs supply `хлеба́`) — follow-up board card.
3. Owner picks: A у́став; шире́ variant question (M12-D-003 ledger row).
4. Republish posture: new wav bytes ship only via the pending owner-gated
   ru 0.5.7 publish (O-05 / REL-001); CI audio-restore red pre-card for both
   packs (catalog pins 0.5.6/0.4.13 vs HEAD 0.5.7/0.4.18).
