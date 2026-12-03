# CONTENT-SUPPLY-JA-002 — JA rolling supply batch #2 (contract)

Origin: ESCALATE-R15-DEPTHS-001 (day-330 census: JA frontier A1+A2 unintroduced = 229,
under the audit's 2-month red line; M11 textnew 305 with the Dec-1 batch nearly
consumed). Read first: `state/evidence/ESCALATE-R15-DEPTHS-001/remedy-plan.md`
(D1-a/D1-b/D2 — the JA ladder softening already landed at 27d91274; depth is the JA
constraint now) and `docs/design/SUPPLY-CADENCE-2026-11.md`.

Worker protocol (standard): gaming guard → read notes/acceptance → LANE-tier gates →
heartbeat ~10 min → ledger commit → kanban_complete with gates+sha. Never `git add -A`;
stage only your own paths. jmdict verification required for every new row.

## Scope
Frontier supply batch for JA: **≥130 lexicon rows + ≥40 sentence rows** (jmdict-cited),
claimed by activities of **≥6 distinct unlocked A2/B1 frontier units** (wave-spreading).
NOTE for the republish lane: rows landed here must wait for the FIX-SUPPLY-JA-BATCH-
AUDIT-001 scope extension before any republish (M11 finding — 6 surviving defect
strings gate the 0.4.15 archive; card t_358a62b1).

## Acceptance
- ≥130 new ja.lex rows + ≥40 new ja.sent rows, jmdict-verified, claimed by A2/B1
  frontier unit activities across ≥6 distinct units, qa_stories 0 FAIL.
- Audio baked + ASR-gated per lts-pack-audio-qa; manifest rows for landed audio only.
- Pack gates green: qa_stories, langpack build, desktop pack-install test.
- Frontier census re-run against the lts-m11 JA chain (JA banding via unit goal_id —
  the pool_census regex is RU-id-specific, see `state/evidence/ESCALATE-R15-DEPTHS-001/census-day330.json` method note) lands with frontier A1+A2 ≥ 400; write to
  `state/evidence/CONTENT-SUPPLY-JA-002/census-post.json`.
- gates.log under `state/evidence/CONTENT-SUPPLY-JA-002/`; no publish or tag.
