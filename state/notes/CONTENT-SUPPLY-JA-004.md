# CONTENT-SUPPLY-JA-004 — JA rolling supply batch #4 (contract)

Origin: standing cadence row in `tasks/KANBAN.md` next-order (`content-supply-ja-002+`).
`CONTENT-SUPPLY-JA-003` CLOSED 2026-12-14 run 4 (board t_e89f8cf8): JA frontier A1+A2
419 -> **626** (floor 520 met; 158 lex + 49 sent sup3 rows across 10 A2 frontier units,
207 clips baked on BOSGAME + ASR-gated, 12 lex rows dropped: 4 duration-cap runaways +
8 ASR-exhausted at K=8; `state/evidence/CONTENT-SUPPLY-JA-003/census-post.json`). This
batch's census floor is **>=730** (the standing row's step toward >=900). Read first:
`state/evidence/ESCALATE-R15-DEPTHS-001/remedy-plan.md` (D1-a/D1-b — the JA ladder
softening already landed at `27d91274`; **depth**, not breadth, is the JA constraint),
`docs/design/SUPPLY-CADENCE-2026-11.md`, and the JA-003 evidence dir for the shape of a
closed batch.

Worker protocol (standard): gaming guard -> read notes/acceptance -> LANE-tier gates ->
heartbeat ~10 min -> ledger commit -> kanban_complete with gates+sha. Never `git add -A`;
stage only your own paths. jmdict verification is required for every new row (cite the
ent_seq in the row provenance, per pack convention).

Supply-audit-scope note (mandatory, carried per the standing row): nothing here is
published. The batch rides the owner-gated archive republish, and **any 0.4.15 archive
needs the whole-batch audit lane (FIX-SUPPLY-JA-BATCH-AUDIT-001 precedent) first** —
state plainly in gates.log whether this batch's rows need their own audit pass before
the republish window; do not assume the earlier a2-supply audit covers new bytes.

Provenance-shape pitfall (learned from batch #3, recorded in the
lts-concurrent-lane-commits skill): every `sources[]` entry must be a source-registry id
defined in `languages/ja-JP/sources.jsonl` (e.g. `jmdict-simplified` — the id, not a
release string). The ent_seq / license prose belongs in the row's `notes` field. A
compound or prose string in `sources[]` is an unresolved_reference ERROR only at install
validation — copy an existing installed row's source shape, never invent a citation string.

## Scope

Frontier supply batch for JA: **>=130 lexicon rows + >=40 sentence rows** (jmdict-cited),
claimed by activities of **>=6 distinct unlocked A2/B1 frontier units** (wave-spreading —
spread the claims, do not stack them on one unit). Sentence rows go to
`languages/ja-JP/sentences/supply-<date>-ja4.jsonl`, lexicon to
`languages/ja-JP/lexicon/supply-<date>-ja4.jsonl` (id-keyed; grep existing ids first —
content ids are `[a-z0-9._-]` only, romanized, never a kana slug).

## Acceptance

1. >=130 new `ja.lex` rows + >=40 new `ja.sent` rows, jmdict-verified, claimed by A2/B1
   frontier unit activities across >=6 distinct units, `qa_stories` 0 FAIL.
2. Audio baked + ASR-gated per the `lts-pack-audio-qa` skill (bakes run on BOSGAME, never
   on the 5090); media manifest rows for landed audio only (never record a manifest row
   for a rejected/over-cap clip; bake-cap FAILED clips leave runaway wavs on disk —
   `--force` regen overwrites, never let a row be recorded for one).
3. Pack gates green: `qa_stories`, langpack build, and the desktop pack-install test that
   installs the dev pack (the unit-claim validator runs in the install path, not in the
   langpack suite — a content lane that skips it ships a pack every desktop install
   refuses).
4. Frontier census re-run against the lts-m11 JA chain (JA banding via unit `goal_id`;
   the pool_census regex is RU-id-specific — see the method note in
   `state/evidence/ESCALATE-R15-DEPTHS-001/census-day330.json`) lands with frontier
   A1+A2 **>= 730**; write `state/evidence/CONTENT-SUPPLY-JA-004/census-post.json` in
   the same shape as the JA-003 file.
5. `gates.log` under `state/evidence/CONTENT-SUPPLY-JA-004/`; ledger close (task-state
   flip + KANBAN row); **no publish, no tag, no version bump**.

Cadence bookkeeping: on close, update the standing `content-supply-ja-002+` row in
`tasks/KANBAN.md` with the new frontier number and name the next batch card.

## RUN 1 STATUS — bake+ASR chain RUNNING on BOSGAME (do NOT start a second bake)

Run 1 (2026-12-15 ~06:25-06:55 MST) authored the content into the working tree
(UNCOMMITTED on purpose — pack content without media manifest rows reds every
pack-consuming test on main; the commit happens only after audio merges):
- `languages/ja-JP/lexicon/supply-2026-12-15-ja4.jsonl` — 148 lex rows, all
  jmdict-3.6.2-verified (ent_seq cited in each row's `notes`; `sources[]` are the
  registry ids `jf-standard`/`ai-drafted-extension`/`jmdict-simplified` — the batch-3
  pitfall was designed out from the start).
- `languages/ja-JP/sentences/supply-2026-12-15-ja4.jsonl` — 47 sent rows (readings
  kanji-free; `cloze_targets` are verbatim substrings of `text`).
- 10 A2 frontier units claimed (wave-spread, disjoint claim sets, union == shard set,
  195 ids, zero collisions): 120-post-office, 126-shops, 131-seasonings, 136-meals,
  140-clothes, 153-sleep, 172-storms, 181-music, 188-parties, 200-family; every id in
  BOTH `generation_contract.allowed_vocab` and the `type: encounter-read` activity
  `content_refs` (programmatic self-check: both lists complete, no sup4 dupes; the one
  content_refs duplicate in 120-post-office — `ja.sent.send-letter` — is PRE-EXISTING
  legacy data, untouched).
- Authoring margin for ASR drops: 148 lex vs floor 130 (18 spare), 47 sent vs floor 40
  (7 spare). Dropped-word sentences were rejected at build time (all sentences
  reference surviving sup4 lexemes).
- Mid-census (run 1, claims landed, introduced-set unchanged —
  `~/.hermes/cache/scratch/ja4-census-mid.txt`): JA frontier A1+A2 single-band
  626 -> **821** (>= 730 floor met on the tree state; post-drop re-measure still
  required at close, never copy 821 blind).
- qa_stories --pack languages/ja-JP on the WIP tree: 3 stories, 0 FAIL.

Bake chain: `ssh bosgame` (user `aih`), unit `lts-ja4-chain`
(`systemctl --user status lts-ja4-chain`): bake (qwen3, ono_anna, --jobs 3 — proven
ceiling against the live gufo engine, do not raise) `> ~/ja4-bake.log` (watch
`BAKE_EXIT=`), then qa-asr `--lang ja --workers 8 --ids ~/ja4-ids.txt --out
~/ja4-asr.jsonl` `> ~/ja4-asr.log` (watch `ASR_EXIT=`). Ids file `~/ja4-ids.txt` (195).
Scripts on bosgame md5-identical to repo (`generate-pack-audio.py` 07f8a24b…,
`qa-asr.py` 97effccf…). One-id smoke PASSED pre-launch (ja.lex.sup4.post.yuubinpoke,
wav + manifest row ok). Smoke id already has its manifest row on bosgame.
Chain script: `bosgame:~/ja4-chain.sh`.

## RUN 2 STATUS (2026-12-15 ~08:00 MST) — chain2 ACTIVE on BOSGAME, do NOT start a third bake

Run-1 chain OOM-killed 07:15 MST (kernel OOM, Mem peak 25.9G with gufo live; 3 orphan
qwen3-tts-worker.py leaked ~25G; orphans died by 07:56). Key mechanics learned:
`generate-pack-audio.py` writes the manifest EXACTLY ONCE at the end of the run, so the
119 run-1 wavs have NO manifest rows, and `reusable()` requires a prior row — a relaunched
bake therefore RE-SYNTHESIZES all 194 shard ids fresh (verified: `[gen]` lines only, no
reuse markers, wavs rewriting live). This is the clean path: the fresh chain writes one
complete manifest at end; all sup4 rows are single-generation. `targets()` scans
sentences/ BEFORE lexicon/ — early progress is sentences, lex comes second.

Chain2: `ssh bosgame`, unit `lts-ja4-chain2` (launched 07:57:27 MST, script
`~/ja4-chain2.sh` = same as ja4-chain.sh with `--jobs 2` — jobs 3 is NOT safe against the
live gufo engine at current load; 2 workers ≈ 18G, gufo ≈ 76G, host 124G). Logs
`~/ja4-bake.log` (run-1 log preserved at `~/ja4-bake.log.run1`), `~/ja4-asr.log` /
`~/ja4-asr.jsonl` (auto-chained after bake; ASR jsonl did NOT exist before this run).
Observed rate jobs-2 ≈ 22-26 s/clip ≈ 5.5/min → bake done ~08:32, ASR (~195 ids, 8
workers) done ~08:50. kaimin2 bakes too (it is in ~/ja4-ids.txt); the copy-back helper
`state/evidence/CONTENT-SUPPLY-JA-004/copyback-ja4.py` derives the merge contract from the
LOCAL shards (194 ids, kaimin2 absent), verifies sha + production duration_cap per row,
rsyncs additively, appends manifest rows atomically, and `--sweep` proves
zero-wav-without-row. Steps 2+ of the RESUME RECIPE above apply unchanged.

## RUN 2 CHAIN OUTCOMES (2026-12-15 ~09:45 MST)

Bake (chain2, jobs 2): 192 generated + 1 reused (smoke) + 0 refused, BAKE_EXIT=1 — the
nonzero exit is exactly the 2 duration-cap runaways (ja.lex.sup4.clothes.waishaatsu 7.7s,
ja.lex.sup4.music.sokkyou 5.1s vs 3.0s cap; no rows recorded, JA-003 precedent). kaimin2
baked on bosgame but is NOT in the local shard (dropped in run-1 tail) so copyback never
fetches it. ASR (auto-chained): 193 attempted (the 2 runaways have no wav), 145 ok /
48 MISMATCH. Best-of rung (bake-bestof --k 8 --jobs 2, lts-ja4-bestof): 43/48 rescued
(pass@1-8), 5 exhausted: clothes.wata, music.waon, shops.reji, spice.komezu,
storm.rai. DROPS = 5 exhausted + 2 runaways = 7 lex rows -> 140 lex + 47 sent (floors
130/40 hold, headroom 10/7). Claim self-check post-drop: clean (187 ids == union of 10
units, exactly 2 occurrences/id, no cross-unit dupes, yaml parses).

Copy-back: copyback-ja4.py --merge (rsync additive + sha/duration-cap belts + atomic
manifest append). Evidence committed: asr-ja4.jsonl, ja4-bestof.jsonl,
asr-fails-ja4.txt, copyback-ja4.py, drop-exhausted-ja4.py, census-post.json, gates.log.

## RESUME RECIPE (run 2)

0. POST-AUTHORING FIXES (run 1 tail, langpack early signal): `cargo test -p
   lts-langpack` on the WIP tree caught and fixed two real row defects — dropped
   `ja.lex.sup4.sleep.kaimin2` (快眠, romaji digit + kana twin of 仮眠; row + both
   153-sleep claim lists removed; bosgame `~/ja4-ids.txt` still lists it and the
   chain WILL bake its wav: skip that wav + any manifest row at copy-back and
   DELETE the wav — zero wav-without-row before commit) and set `cloze_targets =
   ["ゆうびん受け"]` on `ja.sent.sup4.post.01` (schema requires >=1). Tree now
   147 lex + 47 sent, claims self-checked again. The remaining langpack failures
   are ONLY `media_asset_missing` (pending audio merge — this lane commits when it
   clears) plus the pre-existing K-65 `media_item_without_reading` Info row
   (contrast gemination/vowel-length ids, not this batch).

1. Wait condition: `BAKE_EXIT=` in `bosgame:~/ja4-bake.log` AND `ASR_EXIT=` in
   `bosgame:~/ja4-asr.log`. Disk truth, never log counters: bake-completion test is
   per-shard missing-wav census (`media/<id>.wav` exists for every id in
   `~/ja4-ids.txt`). Duration-cap runaways record NOTHING and may leave FAILED log
   lines (`still exceeds … cap`); `--force` is not needed — reruns overwrite.
2. ASR verdicts: parse `~/ja4-asr.jsonl` (`.get("ratio")` defensively — the summary
   KeyError:'ratio' crash on duration-suspect rows is the known cosmetic bug). FAILED
   ids -> ONE `bake-bestof.py --ids <fails> --k 8 --skip-done` rung on bosgame
   (launch with `LD_LIBRARY_PATH=$HOME/.cache/lts-bench/whisper.cpp/build/bin`,
   venv python `~/lts-qa/.venv/bin/python`, `--out ~/ja4-bestof.jsonl` required).
   Still failing at K=8 -> the row LEAVES the pack (shard row + both unit-claim lists
   in its unit yaml + wav + manifest row). Floors >=130 lex / >=40 sent must survive
   (headroom 18/7).
3. Copy-back to main tree `languages/ja-JP/`: the 195-id wavs (rsync, never --delete);
   extract sup4 manifest rows from `bosgame:~/LTS/languages/ja-JP/media/manifest.jsonl`
   and APPEND to local manifest (local HEAD has ZERO sup4 rows — assert). Record rows
   ONLY for clips that exist on disk AND pass the duration cap; delete over-cap wavs,
   record nothing. Media dir must hold ZERO wavs without manifest rows before commit.
4. Gates (LANE tier, repo venv for python gates): `tools/qa_stories.py --pack
   languages/ru-RU` AND `--pack languages/ja-JP` (run-1 already 0 FAIL on ja with the
   shards present), `cargo fmt --all --check`, `cargo test -p lts-langpack`,
   `cargo clippy -p lts-langpack --all-targets -- -D warnings`, `cargo test -p
   lts-desktop --lib -- <the 5 install-path tests named in
   state/evidence/CONTENT-SUPPLY-JA-003/gates.log>` (~180 s unit-claim validator
   surface), `cargo clippy -p lts-desktop --all-targets -- -D warnings`. If SIBLING
   WIP shards red the install tests, use the md5-pin/hide/restore procedure and record
   it in gates.log.
5. Census: `./.venv/bin/python tools/pool_census.py . --chain lts-m11` post-drop; write
   `state/evidence/CONTENT-SUPPLY-JA-004/census-post.json` in the JA-003 shape
   (method + introduced-set anchor prof-eb071f16-…-c6c7736f0 note included).
   Run-1 mid-census with the FULL 195 claimed = 821; floor 730 tolerates up to 90
   drops but re-measure, never copy.
6. Evidence: `state/evidence/CONTENT-SUPPLY-JA-004/gates.log` incl. the
   republish-window audit posture — these batch bytes are NOT covered by
   FIX-SUPPLY-JA-BATCH-AUDIT-001 (closed for a2-supply-2026-11-30); a fresh audit pass
   of the ja4 rows is REQUIRED before any owner-gated republish window; new manifest
   rows keep CI audio-restore red until that republish (fetch-pack-audio.sh
   mechanism). Copy `asr-ja4.jsonl` (+ `ja4-bestof.jsonl` if run) from bosgame.
7. Ledger close: task-state flip (evidence paths must exist), `tasks/KANBAN.md`
   `content-supply-ja-002+` row -> new frontier + name `CONTENT-SUPPLY-JA-005`,
   `python3 tools/validate_handoff.py --require-explicit-ledger-records` green, TWO
   commits staging ONLY this lane's explicit paths (code: 2 shards + 10 unit yamls +
   manifest; then evidence + ledger). NO publish, NO tag, NO version bump. Then
   `kanban_complete` (summary naming both shas). No sim/lts.md entry (pure product
   content lane).
