# CONTENT-SUPPLY-RU-005 — RU rolling supply batch #5 (contract)

Origin: standing cadence row in `tasks/KANBAN.md` next-order (`content-supply-ru-002+`):
"after every closed RU frontier supply card, stock the next ~130-160 row batch until the
A1+A2 frontier reaches >=900". `CONTENT-SUPPLY-RU-004` closed 2026-12-15 (board t_0cc13ed0,
pack bytes a25fbf45): RU frontier A1+A2 634 -> **811** (A2 sentence pool 149; 135 lex +
42 sent across 7 A2 units, ASR 177/177). Batch size per the standing row: 100-120 lexicon
+ 40-60 sentences; hard floors **>=40 sentence rows** and **>=6 distinct unlocked frontier
units**. Planner stocked this card 2026-12-22 (~7 days ahead of nominal ~12-29; accepted
phase shift). Read first: `state/notes/CONTENT-SUPPLY-RU-004.md` (contract shape + resume
recipes), `docs/design/SUPPLY-CADENCE-2026-11.md`.

Worker protocol (standard): gaming guard -> read notes/acceptance -> LANE-tier gates ->
heartbeat ~10 min -> ledger commit -> kanban_complete with gates+sha. Never `git add -A`;
stage only your own paths.

## MEASURED BASELINE (banked pre-authoring, 2026-12-22)

`python3 tools/pool_census.py . --chain lts-m11` (chain lts-m11, RU profile
prof-1a922f83-a38e-4360-9936-05209a85d478):
- frontier_A1_A2_content_singleband = **810** (`state/evidence/CONTENT-SUPPLY-RU-005/census-base.json`)
- bands A2: lex pool 635, sent pool **149** (A2 sentence pool >=50 -> standard mix, no
  sentence-heavy emphasis required); A1: lex pool 1, sent pool 0.
- Target floor for this batch (planner, standing rule): frontier **>= 900**.

## FROZEN UNIT LIST + per-unit row budgets (8 unlocked A2 frontier units, all previously
unused by supply batches; families proven unlocked at RU-004, lower-numbered members):

| unitkey | unit file            | lex rows | sent rows | theme |
|---------|----------------------|----------|-----------|-------|
| tr01    | 120-travel-01        | 14       | 6         | tickets / train travel |
| sv01    | 130-services-01      | 14       | 6         | service basics |
| wb01    | 140-wellbeing-01     | 14       | 6         | symptoms |
| ws01    | 150-work-study-01    | 14       | 6         | duties |
| sp01    | 160-social-plans-01  | 14       | 6         | invitations |
| in01    | 180-instructions-01  | 14       | 6         | steps / tools |
| ps01    | 190-problems-solutions-01 | 14  | 6         | problems |
| cp01    | 170-comparisons-01   | 14       | 6         | more and less |

Totals: **112 lex + 48 sent = 160 rows** (floors: 112>=100? card budget 100-120 lex ✓;
48>=40 sent ✓; 8 units >=6 ✓).

## Namespace

`sup6` — `sup5` is taken by FIX-RU-CORE-LEXEME-SUPPLY-001 (recorded in that card's notes:
"the next supply lane takes the next free namespace"). Shards:
`languages/ru-RU/lexicon/supply-2026-12-22-ru6.jsonl` (ids `ru.lex.sup6.<unitkey>.<latin-slug>`)
and `languages/ru-RU/sentences/supply-2026-12-22-ru6.jsonl` (ids `ru.sent.sup6.<unitkey>.NN`).
Activity ids: `ru.activity.a2.lexclaim-ru6-<unitkey>-01` (type encounter-read), inserted
before `generation_contract:`; every ref mirrored into that unit's
`generation_contract.allowed_vocab` (bidirectional, re-verified by script).
Sentence rows live ONLY in the new shard (RU-004 precedent: not in entries.jsonl or
content-parity/journeys shards).

## Stress provenance (per-word)

Every reading carries exactly one U+0301 at the Zalizniak-2010 placement table position
(scripts/data/ru-stress-paradigm.json.gz, checkout c39322c; position = 1-based character
index of the stressed vowel). Selection rule: table hit with a SINGLE placement only
(dual-placement surfaces like тамбур/кондуктор/лекарство were skipped); zero pack-lemma
collisions (1785 existing primaries checked); forms[] via `scripts/derive-ru-forms.py
--write` (dictionary-attested lexeme paradigm; predictive parses refused; pos-mismatch
refused — one such row (боковой) was replaced by верхний rather than shipping a
primary-only row). Sentence texts carry exactly one U+0301 on the cloze target (nominative
singular = lemma surface, table-backed exactly; sentence-initial targets capitalized).

## Scope / acceptance (mirrors card body)

1. >=110 new `ru.lex` rows + >=48 new `ru.sent` rows claimed by A2 frontier unit activities
   across 8 distinct units; `qa_stories` 0 FAIL; `lint languages/ru-RU` 0 errors 0 warnings
   after audio.
2. Audio baked + ASR-gated on BOSGAME (CPU; the 5090 NEVER bakes), media manifest rows with
   disk sha verified BEFORE the content commit; no manifest row for a failed clip.
3. Gate battery (full output -> `state/evidence/CONTENT-SUPPLY-RU-005/gates.log`): lint
   0/0; validate both packs; langpack test; `cargo test -p lts-langpack`; desktop test that
   installs the dev pack (russian install path); `tools/qa_stories.py` ru 20/0; media
   manifest row count == disk wav count + sha pass; RU stress-paradigm battery zero NEW
   violations; `tools/validate_handoff.py --require-explicit-ledger-records` exit 0.
4. Census re-run: frontier >= 900 (810 + 160 rows => expect ~970); post census
   `state/evidence/CONTENT-SUPPLY-RU-005/census-post.json` (RU-004 shape).
5. Ledger close (task-state flip + KANBAN standing row -> RU-006 name + numbers).
   NO publish, NO tag, NO version bump (ru stays 0.5.6); JA untouched (PARKED).

## RESUME RECIPE (run 1, 2026-12-22) — state at time of commit

DONE and committed (this commit):
- card-first ceremony (ROADMAP entry, task-state, this file, optional_tasks pairing);
- lexicon shard 112 rows (table-stressed, derive-ru-forms paradigms landed, 0 thin rows);
- sentence shard 48 rows (target-stressed, cloze verbatim);
- 8 unit yamls wired (activity + allowed_vocab, bidirectional script-verified);
- baseline census `state/evidence/CONTENT-SUPPLY-RU-005/census-base.json` (810);
- pre-flight: qa_stories 20/0, validate_handoff 0 FAIL, lint = 1 expected batched
  media_asset_missing (160 ids) + 0 warnings.

Remaining (run 2+):
1. AUDIO on BOSGAME per RU-004 chain pattern (`~/ru4-chain.sh` precedent):
   a. rsync pack shards + scripts/ to bosgame:~/LTS; md5-compare scripts/qa-asr.py
      (gate) first.
   b. Sentence clips (48, ru.sent.sup6.*): check the manifest's current RU sentence
      voice convention (owner directive 2026-12-15 standing voice = kokoro-ru-v2 dima;
      RU-004 shipped qwen3 — inspect manifest rows of recent ru.sent.sup4/sup5 + any
      0.5.7-era bakes and follow the newest convention; record the decision in gates.log).
   c. Lexicon drill clips (112): piper ladder lane (ru4_lexlane.py precedent) +
      duration cap 1.3+0.45*vowels; failures -> piper-bestof / bake-bestof ladders;
      NO tempo variants; a row exhausted at K must be DROPPED everywhere (shard row +
      unit content_refs + allowed_vocab + manifest-less).
   d. ASR-gate ALL landed clips (qa-asr.py, --lang ru); re-check per-id lists against
      actual FAILED lines in logs.
2. Copy-back wavs + manifest rows to main (synthesizer block {runtime,model,model_sha256,
   voice} only; sha/bytes/seconds from disk truth; K-65 text == shard text; `generated`
   DATE-ONLY). `python3 scripts/media-audit.py languages/ru-RU` must be 0/0 BEFORE commit.
3. Stage EXPLICIT paths only (2 shards, 8 unit yamls, media/manifest.jsonl, evidence dir,
   this file, ledger trio). Commit `feat(languages): RU rolling supply batch 5 —
   CONTENT-SUPPLY-RU-005`.
4. Full gate battery -> `state/evidence/CONTENT-SUPPLY-RU-005/gates.log` (RU-004 shape).
   Desktop dev-pack install test: `cargo build -p lts-langpack-cli && cargo run -q -p
   lts-langpack-cli -- build languages/ru-RU --out target/langpack-ru5` then the
   install-path test (RU-004 recipe step 6; expect current ru version 0.5.6).
5. Census detached -> `census-post.json` (frontier >=900) + `census-post.log` rc line.
6. Ledger close: task-state -> done (evidence paths, commit sha); KANBAN standing row ->
   "RU-005 closed ... frontier 810 -> N ... Next card CONTENT-SUPPLY-RU-006"; commit.
7. `kanban_complete` t_a7fb123a with commit shas + frontier before->after + rows + ASR
   counts + evidence paths.

Heartbeats: kanban_comment ~10 min with census numbers + rows authored.
