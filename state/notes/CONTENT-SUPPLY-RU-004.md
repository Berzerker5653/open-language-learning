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

## RESUME RECIPE (run 1, 2026-12-15) — state when this run ended

Content is authored, validated and wired; the audio chain is DETACHED on BOSGAME
(`lts-ru4-chain.service`, launched 2026-12-15 ~14:20Z; never rerun blindly — check
`~/ru4-out/stages.log` for `RU4-CHAIN-DONE` and per-stage `*_RC`).

Done in run 1 (all UNCOMMITTED in the main working tree):
- `languages/ru-RU/lexicon/supply-2026-12-15-ru4.jsonl` — 135 rows, every reading
  table-stressed (Zalizniak positions + pymorphy DictionaryAnalyzer attestation +
  ru.wiktionary cross-cite 131 exact / 3 no-mark-compounds / 1 plural→singular; 0
  contradictions), sources = registry ids only, notes carry full provenance.
- `languages/ru-RU/sentences/supply-2026-12-15-ru4.jsonl` — 42 rows, 6 per unit,
  exactly one U+0301 per text, cloze target verbatim (capitalized when
  sentence-initial), ids `ru.sent.sup4.<unitkey>.NN`.
- 7 A2 units wired (bidirectional lexclaim content_refs ⇄ allowed_vocab verified):
  144-wellbeing-05, 188-instructions-09, 122-travel-03, 133-services-04,
  158-work-study-09, 168-social-plans-09, 198-problems-solutions-09
  (activity `ru.activity.a2.lexclaim-ru4-<unitkey>-01`).
- Gates already green on content: `tools/qa_stories.py` 0 FAIL; lint pre-bake =
  only expected media_asset_missing (1 reported, batched), 0 warnings.
- Baseline census artifact: `~/.hermes/cache/scratch/ru4-census-base.json`
  (frontier_A1_A2 = 634, `--chain lts-m11`, profile prof-1a922f83-a38e-4360-9936-05209a85d478).
- BOSGAME: piper 1.9.1 venv `~/.venvs/piper-tts` + `~/.cache/piper-voices` installed;
  gate `~/lts-qa/whisper-gate.sh` (md5-clean: qa-asr.py 97effccf…, generate 07f8a24b…);
  sentence pilot PASSED (`ru.sent.sup4.wb05.01` ok=True 5.76s; manifest row on
  bosgame copy carries canonical model_sha256 a0829281…b247293).
- Chain scripts on BOSGAME: `~/ru4-chain.sh`, `~/ru4_lexlane.py`, `~/ru4_manifest.py`
  (sources in `~/.hermes/cache/scratch/` on GamingPC).

Resume steps (run 2):
1. Poll: `ssh bosgame 'tail -4 ~/ru4-out/stages.log; grep -c . ~/ru4-out/lex-report.jsonl ~/ru4-out/asr-ru4.jsonl'`
   — wait for `RU4-CHAIN-DONE` (expect SENT_RC=0 LEX_RC=0 MAN_RC=0 ASR_RC=0; lex lane
   ~135 pass, ASR over all 177). If any stage rc!=0, re-run ONLY that stage's line from
   `~/ru4-chain.sh` (each stage is idempotent except `--force` regeneration, which is fine).
2. Collect failures: lex `ALL FAILED` ids from `~/ru4-out/lex-report.jsonl` and ASR
   mismatches from `~/ru4-out/asr-ru4.jsonl` (parse jsonl, don't trust the summary —
   `KeyError 'ratio'` quirk on duration rows). Remediate per lts-pack-audio-qa
   (piper-bestof ladder; if the piper venv/voices already exist skip install; NO tempo
   variants; a row that fails every rung gets dropped — then also remove it from its
   unit's lexclaim refs + allowed_vocab + both shards and re-check bidirectionality).
3. Copy back: wavs for all 177 ids (`rsync -aR` per-id from `~/LTS/languages/ru-RU/media/`)
   into `languages/ru-RU/media/`; manifest merge on MAIN: append 42 sentence rows
   taken from the bosgame `media/manifest.jsonl` (grep `ru.sent.sup4`) with
   `synthesizer.model` relabeled `qwen3-tts-customvoice` → `qwen3-tts-customvoice-1.7b`,
   and 135 lexicon rows rebuilt locally with the canonical
   `synthesizer={"runtime":"piper","model":<voice>,"voice":<voice>}` + sha256/bytes of
   the copied wav + `sample_rate 22050` (K-65: text byte-equal to shard reading/target).
4. `python3 scripts/media-audit.py languages/ru-RU` must be 0/0 BEFORE any commit.
5. Stage EXPLICIT paths only: both shards, 7 unit yamls, `media/manifest.jsonl`,
   177 wavs, evidence dir, notes, ledger trio. Commit `feat(languages): RU rolling
   supply batch 4 — CONTENT-SUPPLY-RU-004`.
6. LANE gates (stash the JA sibling shards if they reappear untracked):
   lint 0/0; `tools/vocab-budget-check.py`; `tools/validate_handoff.py
   --require-explicit-ledger-records`; `tools/audit_learner_copy.py`;
   `tools/qa_stories.py`; `cargo test -p lts-langpack-cli`;
   desktop `TMPDIR=$HOME/.cache/lts-testtmp cargo test -p lts-desktop --no-default-features --features test,dev --lib`;
   `cargo build -p lts-langpack-cli && cargo run -p lts-langpack-cli -- build
   languages/ru-RU --out target/langpack-ru4`; dev-pack install test
   (`LTS_DEV_PACK=<path>/ru-RU.lpkg npm --prefix apps/desktop run test -- src/tauri/invoke-bridge.test.ts`,
   expect `ru-RU@0.5.6`). Copy ASR evidence to `state/evidence/CONTENT-SUPPLY-RU-004/`.
7. Census re-run detached (systemd-run; ~6 min, chain `lts-m11`, same profile):
   frontier must be >= 740 (baseline 634 + 178 rows ⇒ expect ~810). Write
   `state/evidence/CONTENT-SUPPLY-RU-004/census-post.json` in the RU-003 shape
   (+ `census-post.log` rc line + A2 sentence pool: pre = 107, post from `a2_sentence_pool`).
8. `state/evidence/CONTENT-SUPPLY-RU-004/gates.log` (RU-003 gates.log shape incl. the
   ASR summary line `ASR ru 177/177` or N/N-minus-drops with drop list).
9. Ledger close: `state/task-state.json` content-supply-ru-004 → done (evidence paths,
   commit hash); `tasks/KANBAN.md` standing `content-supply-ru-002+` row → next batch
   `CONTENT-SUPPLY-RU-005 (2026-12-29)` with this batch's numbers; commit ledger.
   NO version bump (ru stays 0.5.6), NO tag, NO publish.
10. `kanban_complete` with summary + gates + commit hash.


Cadence bookkeeping: on close, update the standing `content-supply-ru-002+` row in
`tasks/KANBAN.md` with the new frontier number and name the next batch card.


## RESUME RECIPE v2 (run 2, 2026-12-15) — audio COMPLETE, gates in flight
AUDIO DONE on BOSGAME (units lts-ru4-stage2/3b/4, all finished): sentences 42/42
(qwen3, 3 duration rerolls re-gated ok), lexicon 131 piper first-pass + 4 qwen3
bake-bestof winners (corn@t2 heat@t1 badminton@t4 craft@t2), 0 drops. Production
gate over ALL 177: **ASR ru 177/177 ok** (~/ru4-out/asr-ru4.jsonl, 177 rows status=ok).
Copy-back MERGED to main: 177 wavs + 177 manifest rows (5715->5892), sha/bytes/K-65
sweep 0 drift, 46 qwen rows labeled -1.7b, 0 unlisted wavs. NOT YET COMMITTED.

Remaining (run 3):
1. Gates unit `lts-ru4-gates` results: ~/.hermes/cache/scratch/ru4run2/gate-*.log +
   gates-unit.status. lint must be 0/0; handoff validator may FAIL until ledger
   records land (step 4) — expected. desktop_install = the dev-pack install-path family.
2. Census detached: systemd-run `python3 tools/pool_census.py . --chain lts-m11` ->
   frontier >=740 (base 634 +177 -> ~811); write state/evidence/CONTENT-SUPPLY-RU-004/
   census-post.json in RU-003 shape (A2 sent pool pre=107, post from a2_sentence_pool).
3. Evidence: copy asr-ru4.jsonl + stages*.log to evidence dir; write gates.log
   (RU-003 shape, ASR line `ASR ru 177/177`, bake-chain provenance: chain lts-ru4-chain
   started 07:14 MST + stage2/3b/4; lexlane wave.open(str) fix; bestof4 temp-row
   inject/strip + fix4rows note; drift NOTE: ru.lex.shopping.bulk canary row differs
   on bake-box copy, NOT touched by this lane).
4. Ledger: task-state content-supply-ru-004 -> done (evidence paths + commit);
   KANBAN.md content-supply-ru-002+ row -> RU-004 closed with numbers + next batch
   CONTENT-SUPPLY-RU-005 (2026-12-29). NO version bump (ru 0.5.6), NO tag, NO publish.
5. Stage EXPLICIT paths only (2 shards, 7 unit yamls, media/manifest.jsonl, evidence
   dir, notes, ledger trio). NEVER git add -A (JA-004 lane WIP lives in this tree).
   Commit: feat(languages): RU rolling supply batch 4 — CONTENT-SUPPLY-RU-004
6. kanban_complete t_0cc13ed0 with summary+gates+commit sha.

Provenance extras this run: BOSGAME bake-bestof needs ids pre-existing in manifest
(inject4.py/strip4.py pattern); winner rows must be rebuilt manually (fix4rows.py —
bake-bestof reads manifest at startup, TEMP rows added later are invisible to it).


## CLOSED — run 3 (2026-12-15, board t_0cc13ed0)

Consumed resume recipe v2 + the controller run-3 diagnostic. The two run-2 battery reds
(JA install-path failures + the 135 lint "provenance is a required property" errors) were
BOTH stale mid-copyback snapshots — live on the final tree: full langpack suite rc=0,
install-path family 6/6, lint 0/0, and all 177 sup4 manifest rows verified to carry
`"provenance": "model-output"` (no fix was needed; none was made). Run-2 scratch
census-post-raw was re-measured fresh per contract (bands byte-identical across reps).
Pack bytes commit **a25fbf45**; full battery + advisories (vocab-budget/readability
non-gate evidence, the 2 out-of-lane JA learner-copy findings → triage card t_bebf3160,
and the phantom npm/dev-pack-invocation attribution) in
`state/evidence/CONTENT-SUPPLY-RU-004/gates.log`. Census frontier **811** ≥ 740; A2
sentence pool 149. No publish, no tag, no version bump. Next: RU-005 due ~2026-12-29
(planner stocks per the standing row).
