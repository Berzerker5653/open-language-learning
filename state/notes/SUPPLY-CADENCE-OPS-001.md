# SUPPLY-CADENCE-OPS-001 — rolling supply-cadence ops wiring (contract)

Origin: ESCALATE-R15-DEPTHS-001 remedy D1-a/D4-3. The supply failure mode was
operational, not pool-size: one batch landed, one recovery month, one collapse. This
card makes the cadence durable. Read first:
`state/evidence/ESCALATE-R15-DEPTHS-001/remedy-plan.md`.

## Scope (tooling/ops only — no pack content, no publish)
1. `tools/pool_census.py`: add an optional `--chain <prefix>` flag selecting the sim
   chain dir prefix (default stays `lts-m9`) so the census can be re-anchored to the
   live monthly chain; keep the existing algorithm byte-for-byte.
2. `tasks/KANBAN.md` next-order tables: add the standing rows "CONTENT-SUPPLY-RU-002+"
   / "CONTENT-SUPPLY-JA-002+" with the rolling 2-week rule (~130-160 rows per pack per
   2 weeks, ≥40 sentences, ≥6 distinct frontier units) so the planner stocks them
   automatically after each supply card closes.
3. One-line tripwire in the next learner-review contract: if a month opens with
   frontier < 350/pack (census on the live chain), the review card body must carry
   `SUPPLY-RUNWAY-WATCH` as a headline.

## Acceptance
- `tools/pool_census.py --chain lts-m11` reproduces
  `state/evidence/ESCALATE-R15-DEPTHS-001/census-day330.json` frontier numbers
  (RU 257; JA 229 with the documented JA banding note) — record the diff check in
  gates.log; `python3 tools/validate_handoff.py` green.
- KANBAN.md rows added (planner-readable), gates.log under
  `state/evidence/SUPPLY-CADENCE-OPS-001/`; no publish or tag.
