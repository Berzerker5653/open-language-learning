# CONTENT-SUPPLY-RU-004 — RU rolling supply batch #4 (contract)

Origin: standing cadence row in `tasks/KANBAN.md` next-order (`content-supply-ru-002+`):
"after every closed RU frontier supply card, stock the next ~130-160 row batch until the
A1+A2 frontier reaches >=900". `CONTENT-SUPPLY-RU-003` closed 2026-12-14 (board t_a9eeb74c,
repo ledger f55b2739): RU frontier A1+A2 435 -> **632** (floor 540 met; A2 sentence pool
59 -> 107; `state/evidence/CONTENT-SUPPLY-RU-003/census-post.json`; 149 lex + 48 sent =
197 rows, ASR 197/197 shipped). This batch's census floor is **>=740** (the standing row's
on-ramp to >=900). Read first: `state/evidence/ESCALATE-R15-DEPTHS-001/remedy-plan.md`
(D1-a/D1-b/D2), `docs/design/SUPPLY-CADENCE-2026-11.md`, and the RU-003 evidence dir for
the shape of a closed batch.

Worker protocol (standard): gaming guard -> read notes/acceptance -> LANE-tier gates ->
heartbeat ~10 min -> ledger commit -> kanban_complete with gates+sha. Never `git add -A`;
stage only your own paths.

## Scope

Frontier supply batch for RU: **>=130 lexicon rows + >=40 sentence rows** (dictionary-
cited: ru.wiktionary paradigm rows for stress, per the pack's provenance convention),
claimed by activities of **>=6 distinct unlocked A2/B1 frontier units** (wave-spreading).
Hard floors from the standing row: **>=40 sentence rows** (a batch below that is rejected)
and **>=6 distinct units**. Stress marks are mandatory on every reading and every sentence
text surface — a supply batch without them re-opens `FIX-RU-LINT-STRESS-MARKS-001`.

Provenance-shape pitfall (learned from batch #3, recorded in the
lts-concurrent-lane-commits skill): every `sources[]` entry must be a source-registry id
defined in `languages/ru-RU/sources.jsonl` (the id, not a release string or prose
citation). Free-text citations belong in the row's `notes` field (function-words.jsonl
precedent). A compound or prose string in `sources[]` is an unresolved_reference ERROR
only at install validation — copy an existing installed row's source shape, never invent
a citation string.

Files: `languages/ru-RU/lexicon/supply-<date>-ru4.jsonl` and
`languages/ru-RU/sentences/supply-<date>-ru4.jsonl`; sentence rows also have to be
reflected in the shard set the pack validator reads (`sentences/entries.jsonl` plus the
`content-parity-*.jsonl` / `journeys-*.jsonl` shards only if a sentence is claimed there —
follow the RU-003 batch's actual file set, do not invent new surfaces). `cloze_targets`
are checked verbatim by the engine, so a sentence-initial target carries its capital, and
every unit `content_ref` must also appear in that unit's `generation_contract.allowed_vocab`.

## Acceptance

1. >=130 new `ru.lex` rows + >=40 new `ru.sent` rows claimed by A2/B1 frontier unit
   activities across >=6 distinct units, `qa_stories` 0 FAIL, `lint languages/ru-RU`
   reports 0 errors **and 0 warnings**.
2. Audio baked + ASR-gated per the `lts-pack-audio-qa` skill (bakes run on BOSGAME, never
   on the 5090); media manifest rows for landed audio only, with every new
   `media/manifest.jsonl` text field moved together with the lexicon/sentence surface
   (K-65: manifest text must equal the pack text). Never record a manifest row for a
   rejected or duration-cap-failed clip; re-check the retry list against the log's actual
   FAILED lines.
3. Pack gates green: `qa_stories`, langpack build, and the desktop pack-install test that
   installs the dev pack (the unit-claim validator runs in the install path, not in the
   langpack suite).
4. Frontier census re-run against the lts-m11 RU chain
   (`python3 tools/pool_census.py <root> --chain <live-chain>`) lands with frontier A1+A2
   **>= 740** and the A2 sentence pool recorded; write
   `state/evidence/CONTENT-SUPPLY-RU-004/census-post.json` in the same shape as the
   RU-003 file.
5. `gates.log` under `state/evidence/CONTENT-SUPPLY-RU-004/`; ledger close (task-state
   flip + KANBAN row); **no publish, no tag, no version bump** — new bytes ride the
   owner-gated republish (`REL-001`).

Cadence bookkeeping: on close, update the standing `content-supply-ru-002+` row in
`tasks/KANBAN.md` with the new frontier number and name the next batch card.
