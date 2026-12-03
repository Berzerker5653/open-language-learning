# CONTENT-SUPPLY-RU-002 — RU rolling supply batch #2 (contract)

Origin: ESCALATE-R15-DEPTHS-001 (R-15 re-collapse, RU textnew 229 < 550). Read first:
`state/evidence/ESCALATE-R15-DEPTHS-001/diagnosis.md` (why M10 recovered and M11
collapsed — one batch = one recovery month) and `remedy-plan.md` D1-a/D1-b.

Worker protocol (standard): gaming guard → read notes/acceptance → LANE-tier gates →
heartbeat ~10 min → ledger commit → kanban_complete with gates+sha. Never `git add -A`;
stage only your own paths. Python gates that touch RU morphology use `.venv/bin/python`.

## Scope
Frontier supply batch for RU: **≥130 lexicon rows + ≥40 sentence rows** (target ~100
sentences/250 total per SUPPLY-CADENCE-2026-11.md — sentence-heavy preferred; RU A2
unintroduced sentence pool measured **3 rows**), claimed by activities of
**≥6 distinct UNLOCKED frontier units** (wave-spreading per remedy D1-a; unlocked set
measured at day-330: all A2 except `ru.unit.a2.jpast-03`, all B1 except
`ru.unit.b1.jprob-03`). A2-first, B1 allowed. Content ids `[a-z0-9._-]` only; grep for
id collisions first. Every claimed content_ref must also appear in the hosting unit's
`generation_contract.allowed_vocab` (RU-SENTENCE-CLAIM-001 pitfall). Cloze targets
verbatim against the marked surface, sentence-initial targets carry the capital.

## Acceptance
- ≥130 new ru.lex rows + ≥40 new ru.sent rows, claimed by A2/B1 frontier unit
  activities across ≥6 distinct units, qa_stories 0 FAIL.
- Audio baked + ASR-gated per lts-pack-audio-qa (sent qwen3 ono_anna, lex piper
  ladder); manifest rows recorded for landed audio only.
- Pack gates green: qa_stories, langpack build, desktop pack-install test.
- Frontier census re-run (`tools/pool_census.py` against the lts-m11 chain) lands with
  frontier A1+A2 ≥ 430 (257 + batch − slack) and RU A2 sentence pool ≥ 40; write it to
  `state/evidence/CONTENT-SUPPLY-RU-002/census-post.json`.
- gates.log under `state/evidence/CONTENT-SUPPLY-RU-002/`; no publish or tag
  (rides owner-gated republish).
