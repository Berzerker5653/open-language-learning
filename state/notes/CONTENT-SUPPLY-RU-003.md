# CONTENT-SUPPLY-RU-003 — RU rolling supply batch #3 (contract)

Origin: standing cadence row in `tasks/KANBAN.md` next-order (`content-supply-ru-002+`):
"after every closed RU frontier supply card, stock the next ~130-160 row batch until the
A1+A2 frontier reaches >=900". `CONTENT-SUPPLY-RU-002` closed 2026-12-03: RU frontier
A1+A2 257 -> **435**, A2 sentence pool 3 -> 59
(`state/evidence/CONTENT-SUPPLY-RU-002/census-post.json`, 225 rows = 155 lex + 70 sent).
The row scheduled the next batch for ~2026-12-17; this card was stocked by the 2026-12-14
planner pass at lower board priority so it dispatches after the higher-priority queue and
lands on schedule. Read first:
`state/evidence/ESCALATE-R15-DEPTHS-001/remedy-plan.md` (D1-a/D1-b/D2) and
`docs/design/SUPPLY-CADENCE-2026-11.md`.

Worker protocol (standard): gaming guard -> read notes/acceptance -> LANE-tier gates ->
heartbeat ~10 min -> ledger commit -> kanban_complete with gates+sha. Never `git add -A`;
stage only your own paths.

## Scope

Frontier supply batch for RU: **>=130 lexicon rows + >=40 sentence rows** (dictionary-
cited: ru.wiktionary paradigm rows for stress, per the pack's provenance convention —
record source URL/title/license/access-date in the row provenance), claimed by activities
of **>=6 distinct unlocked A2/B1 frontier units** (wave-spreading). Hard floors from the
standing row: **>=40 sentence rows** (a batch below that is rejected) and **>=6 distinct
units**; sentence-heavy emphasis while the A2 sentence pool is low (59 post RU-002).
Stress marks are mandatory on every reading and every sentence text surface — a
supply batch without them re-opens `FIX-RU-LINT-STRESS-MARKS-001`.

Files: `languages/ru-RU/lexicon/supply-<date>-ru3.jsonl` and
`languages/ru-RU/sentences/supply-<date>-ru3.jsonl`; sentence rows also have to be
reflected in the shard set the pack validator reads (`sentences/entries.jsonl` plus the
`content-parity-*.jsonl` / `journeys-*.jsonl` shards only if a sentence is claimed there —
follow the RU-002 batch's actual file set, do not invent new surfaces). `cloze_targets`
are checked verbatim by the engine, so a sentence-initial target carries its capital, and
every unit `content_ref` must also appear in that unit's `generation_contract.allowed_vocab`.

## Acceptance

1. >=130 new `ru.lex` rows + >=40 new `ru.sent` rows claimed by A2/B1 frontier unit
   activities across >=6 distinct units, `qa_stories` 0 FAIL, `lint languages/ru-RU`
   reports 0 errors **and 0 warnings**.
2. Audio baked + ASR-gated per the `lts-pack-audio-qa` skill; media manifest rows for
   landed audio only, with every new `media/manifest.jsonl` text field moved together with
   the lexicon/sentence surface (K-65: manifest text must equal the pack text).
3. Pack gates green: `qa_stories`, langpack build, and the desktop pack-install test that
   installs the dev pack.
4. Frontier census re-run against the lts-m11 RU chain lands with frontier A1+A2
   **>= 540** and the A2 sentence pool recorded; write
   `state/evidence/CONTENT-SUPPLY-RU-003/census-post.json` in the same shape as the
   RU-002 file.
5. `gates.log` under `state/evidence/CONTENT-SUPPLY-RU-003/`; ledger close (task-state
   flip + KANBAN row); **no publish, no tag, no version bump** — new bytes ride the
   owner-gated republish (`REL-001`).

Cadence bookkeeping: on close, update the standing `content-supply-ru-002+` row in
`tasks/KANBAN.md` with the new frontier number and name the next batch card.
