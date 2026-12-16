# FIX-RU-STRESS-SUP4-BRUISE-001 (board t_63425f07) — landed 2026-12-15

## What landed
- One-line VERIFIED sidecar licence (lemma-scoped to `ушибить`) in
  `scripts/data/ru-stress-verified.jsonl` for surface `уши́б`, cited to the
  vendored dictionary itself (Zalizniak-2010 @ c39322c: noun head
  `уши́б м 1a` Нарицательные/Б.txt:58; `ушиби́ть` past masc = `уши́б` via
  `спряж. см. зашиби́ть` Глаголы/Ь.txt:12186→12175 `прош. заши́б`).
  Fix sha `a5f582bf`. No lexicon/audio/table/gate/allowlist edits.
- The serving reading was dictionary-correct all along; the gate's
  taught-lexeme heuristic ties 3-ways on the homograph primary surface
  (verb past masc wins pymorphy3 tie-break at equal 0.333) and blamed the
  noun row with the verb's unverifiable-paradigm status.

## Escalations / follow-ups (filed, not fixed here)
- The row teaches a NOUN (`gloss bruise`, `part_of_speech: noun`) but its
  inflected `forms` list is the VERB paradigm (ушибить/ушибла/ушибут… —
  pymorphy3 derived it from the verb top-parse of the ambiguous surface).
  Content defect for a drill card; not a gate lever (`lexeme_primary_lemma`
  reads only the primary form). → follow-up card.
- Same-generator exposure: every ru4 supply row whose primary surface is a
  homograph could hit the same wrong-head VIOLATION when the derived lexeme
  differs from the taught one — the sidecar mechanism covers it per-surface;
  a batch lint is worth a planner pass (not blocked by this card).

## Verification
`state/evidence/FIX-RU-STRESS-SUP4-BRUISE-001/gates.log` — local repro,
pristine red-at-parent vs green-at-fix, `--explain` SIDEWAY_LICENSED,
CI schemas step table (run id banked).
