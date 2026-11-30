# CONTENT-SUPPLY-JA-001 — JA frontier supply batch (A2 sentences urgent) + ladder decision stamp

Opened by POOL-DEPTH-AUDIT-001 (board t_fb4928e1), 2026-11-30. Read first:
`docs/design/SUPPLY-CADENCE-2026-11.md` +
`state/evidence/POOL-DEPTH-AUDIT-001/ja-throttle-root-cause.md`.

## Why
JA is the pack already throttling: nonreview supply fell to 8,6,6,6,6 on
sim days 266-270 and textnew troughs hit 0/0/1/1 (band 2-3) — the root
cause is the serial same-band hard-prereq ladder (A2 is a strict 10-goal
chain) exhausting the eligible slice (engine probe: exactly 6 items at
day-270 state). Frontier A2 sentence pool = 5 rows.

## Scope
1. **Owner decision stamp (blocking sub-step):** the memo proposes softening
   or fanning out the serial same-band goal prerequisites in
   `languages/ja-JP/curriculum/goals.yaml` (pack-side, validator-safe, no
   engine change). This is a pedagogy-order decision the card MUST NOT
   self-certify: if no owner grant exists in this card's comments, do the
   row authoring (below) and block ONLY the ladder edit with
   `--kind needs_input`.
2. **Row authoring:** ~250 new JA rows (≥100 sentences A2-first, ~150
   lexicon), claimed by A2/B1 unit activities, jmdict-verified readings,
   audio baked on the standard bake lane + ASR gate. Same conventions as
   the FIX-M8/M9-JA lanes.

## Acceptance
- ≥100 new ja.sent.* rows + ~150 ja.lex.* rows, schema-valid, claimed in
  unlocked-able units, audio baked + ASR-gated.
- langpack build + a desktop pack-install test green (allowed_vocab rule);
  qa gates green.
- Frontier A1+A2 unintroduced pool ≥ 550 rows after the batch (re-run the
  census program, log the number).
- Ladder sub-step: either shipped as an owner-granted goals.yaml edit with
  the grant quoted in card comments, or honestly blocked needs_input.
- No publish/tag.
