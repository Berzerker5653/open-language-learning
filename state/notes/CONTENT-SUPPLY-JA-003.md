# CONTENT-SUPPLY-JA-003 — JA rolling supply batch #3 (contract)

Origin: standing cadence row in `tasks/KANBAN.md` next-order (`content-supply-ja-002+`).
`CONTENT-SUPPLY-JA-002` closed 2026-12-13: JA frontier A1+A2 unintroduced 229 -> **419**
(`state/evidence/CONTENT-SUPPLY-JA-002/census-post.json`, measured at head
`a54f792f`, 140 lex + 50 sent = 190 rows, 190 clips baked). The cadence target is
frontier >= 900, so a third batch is due now. Read first:
`state/evidence/ESCALATE-R15-DEPTHS-001/remedy-plan.md` (D1-a/D1-b — the JA ladder
softening already landed at `27d91274`; **depth**, not breadth, is the JA constraint) and
`docs/design/SUPPLY-CADENCE-2026-11.md`.

Worker protocol (standard): gaming guard -> read notes/acceptance -> LANE-tier gates ->
heartbeat ~10 min -> ledger commit -> kanban_complete with gates+sha. Never `git add -A`;
stage only your own paths. jmdict verification is required for every new row (cite the
ent_seq in the row source field, per pack convention).

## Scope

Frontier supply batch for JA: **>=130 lexicon rows + >=40 sentence rows** (jmdict-cited),
claimed by activities of **>=6 distinct unlocked A2/B1 frontier units** (wave-spreading —
spread the claims, do not stack them on one unit). Sentence rows go to
`languages/ja-JP/sentences/supply-<date>-ja3.jsonl`, lexicon to
`languages/ja-JP/lexicon/supply-<date>-ja3.jsonl` (id-keyed; grep existing ids first —
content ids are `[a-z0-9._-]` only, romanized, never a kana slug).

Republish-lane note (carry it in gates.log): nothing here is published. The batch rides
the owner-gated archive republish, and the `FIX-SUPPLY-JA-BATCH-AUDIT-001` whole-batch
audit lane (`t_358a62b1`) has already closed for the a2-supply-2026-11-30 batch — state
plainly in gates.log whether this batch's rows need their own audit pass before that
republish window, and do not assume the earlier audit covers new bytes.

## Acceptance

1. >=130 new `ja.lex` rows + >=40 new `ja.sent` rows, jmdict-verified, claimed by A2/B1
   frontier unit activities across >=6 distinct units, `qa_stories` 0 FAIL.
2. Audio baked + ASR-gated per the `lts-pack-audio-qa` skill; media manifest rows for
   landed audio only (never record a manifest row for a rejected/over-cap clip).
3. Pack gates green: `qa_stories`, langpack build, and the desktop pack-install test that
   installs the dev pack (the unit-claim validator runs in the install path, not in the
   langpack suite — a content lane that skips it ships a pack every desktop install
   refuses).
4. Frontier census re-run against the lts-m11 JA chain (JA banding via unit `goal_id`;
   the pool_census regex is RU-id-specific — see the method note in
   `state/evidence/ESCALATE-R15-DEPTHS-001/census-day330.json`) lands with frontier
   A1+A2 **>= 520**; write `state/evidence/CONTENT-SUPPLY-JA-003/census-post.json` in the
   same shape as the JA-002 file.
5. `gates.log` under `state/evidence/CONTENT-SUPPLY-JA-003/`; ledger close (task-state
   flip + KANBAN row); **no publish, no tag, no version bump**.

Cadence bookkeeping: on close, update the standing `content-supply-ja-002+` row in
`tasks/KANBAN.md` with the new frontier number and name the next batch card.

## RUN 2 STATUS — bake chain RUNNING on BOSGAME (do NOT start a second bake)

Run 2 (2026-12-14 ~18:00-18:35 MST) authored+landed the content into the working tree
(UNCOMMITTED on purpose — pack content without media manifest rows reds every
pack-consuming test on main; the commit happens only after audio merges):
- `languages/ja-JP/lexicon/supply-2026-12-14-ja3.jsonl` — 170 lex rows (jmdict ent_seq cited)
- `languages/ja-JP/sentences/supply-2026-12-14-ja3.jsonl` — 49 sent rows
- 10 unit yamls claimed (170-seasons, 180-venues, 190-gym, 203-getting-along,
  808-shop-find-item, 810-city-send-parcel, 812-admin-bill-payment,
  814-food-reserve-phone, 816-body-clinic-phone, 818-comm-answer-phone):
  every id added to BOTH `generation_contract.allowed_vocab` and the
  encounter-read activity `content_refs` (validator-verified: claimed set == shard set,
  219 ids, zero collisions with existing shards/manifest).
- Mid-census (run 2, after claim, introduced-set unchanged): JA frontier
  A1+A2 single-band 419 -> **638** (>= 520 acceptance floor met on the tree state).

Bake chain: `ssh bosgame`, user `aih`, unit `lts-ja3-chain2`
(`systemctl --user status lts-ja3-chain2`): bake (qwen3, ono_anna, --jobs 3;
6 jobs OOM-killed at 46G peak against the running gufo engine — do not raise) into
`~/ja3-bake.log` (watch `BAKE_EXIT=`), then qa-asr `--lang ja --workers 8` into
`~/ja3-asr.jsonl` + `~/ja3-asr.log` (watch `ASR_EXIT=`). ~28 s/clip on 3 workers ->
ETA ~35 min bake + ~15 min ASR from 18:31 MST. Ids: `~/ja3-ids.txt` on bosgame (219).
Scripts synced to `bosgame:~/LTS` (scripts/ + languages/ja-JP minus wavs); ASR venv
`~/lts-qa/.venv/bin/python`, gate wrapper `~/lts-qa/whisper-gate.sh`,
model `~/.cache/lts-bench/ggml-large-v3-turbo.bin`. sox-missing warnings in the bake
log are benign noise (renders still log ok=True).

## RESUME RECIPE (run 3) — remaining acceptance

1. Wait condition: `BAKE_EXIT=` in `bosgame:~/ja3-bake.log` AND `ASR_EXIT=` in
   `bosgame:~/ja3-asr.log` (a wake cron `lts-ja3-wake` unblocks this card when they
   land; the OOM-killed first chain `lts-ja3-chain` left a STALE `ASR_EXIT=1` pair —
   chain2's bake step truncates both logs at start, so a fresh pair means chain2.
   Verify bake landed wavs: `find ~/LTS/languages/ja-JP/media
   -name '*sup3*' | wc -l` must be <= 219, and never trust log counters over disk.
2. Copy-back: rsync the 219 id wavs (`media/<id>.wav`) into main-tree
   `languages/ja-JP/media/`; extract the sup3 manifest rows from
   `bosgame:~/LTS/languages/ja-JP/media/manifest.jsonl` and APPEND to local
   `languages/ja-JP/media/manifest.jsonl` (local HEAD has zero sup3 rows — assert).
   Record manifest rows ONLY for clips that exist on disk AND pass the duration cap;
   over-cap/cap-reject wavs are runaway files — delete them, record nothing.
3. ASR verdicts: parse `~/ja3-asr.jsonl` (rows per id, `.get("ratio")` defensively).
   FAILED ids -> one `bake-bestof.py --ids <fails> --k 8 --skip-done` rung on bosgame
   (launch with `LD_LIBRARY_PATH=$HOME/.cache/lts-bench/whisper.cpp/build/bin`,
   venv python, `--out` required). Still failing at K -> the row LEAVES the pack
   (shard row + both unit-claim lists + wav + manifest row). Floors: >=130 lex +
   >=40 sent must survive (headroom 40/9).
4. Gates (LANE tier, repo venv `./.venv/bin/python` for python gates):
   `tools/qa_stories.py --pack languages/ru-RU` AND `--pack languages/ja-JP`
   (story band-metadata fix landed via FIX-JA-STORIES-QA-BAND-001 / t_cfd94e72 — if
   ja still reds identically to the JA-002 gates.log record, do NOT weaken; cite it),
   `cargo fmt --all --check`, `cargo test -p lts-langpack`,
   `cargo clippy -p lts-langpack --all-targets -- -D warnings`,
   `cargo test -p lts-desktop --lib -- <5 install-path tests named in
   state/evidence/CONTENT-SUPPLY-JA-002/gates.log STEP 2>` (~180 s; this is the
   unit-claim validator surface), `cargo clippy -p lts-desktop --all-targets -- -D warnings`.
5. Census: `tools/pool_census.py --chain lts-m11` ja-chain mode exactly per the method
   note in `state/evidence/CONTENT-SUPPLY-JA-002/gates.log` STEP 1 (introduced-set =
   prof-eb071f16-c8aa-4fea-b49f-ab4c6c7736f0 in ~/.hermes/sim-chains/lts-m11-ja-data/
   profiles.db); write `state/evidence/CONTENT-SUPPLY-JA-003/census-post.json` in the
   JA-002 shape (run-2 mid-census = 638 with the rows claimed; post must match after
   any ASR-exhausted row drops — re-measure, never copy 638 blind).
6. `state/evidence/CONTENT-SUPPLY-JA-003/gates.log` incl. the republish-lane note:
   this batch's bytes are NOT covered by the FIX-SUPPLY-JA-BATCH-AUDIT-001 audit
   (that closed for a2-supply-2026-11-30) — a fresh audit pass is required before any
   republish window. Plus `asr-ja3.jsonl` (copy of the verdict file).
7. Ledger close: task-state flip (evidence paths must exist), `tasks/KANBAN.md`
   `content-supply-ja-002+` cadence row -> new frontier + name `CONTENT-SUPPLY-JA-004`,
   `python3 tools/validate_handoff.py --require-explicit-ledger-records` green,
   TWO commits staging only this lane's explicit paths (code: 2 shards + 10 units +
   manifest; then evidence + ledger). NO publish, NO tag, NO version bump.
   Then `kanban_complete` (summary naming both shas). No sim/lts.md entry (pure
   product content lane).

## RUN 4 STATUS — CLOSED 2026-12-14

Chain completed on BOSGAME (bestof rung 19:49-20:40, 64 ids, --k 8 --skip-done:
56 pass, 8 certified exhausted). Run 4 verified disk truth (id-set arithmetic:
151 ASR + 56 bestof = 207 = shards = manifest = wavs = unit claims), dropped the
12 failures fully (shard row + both claim lists + wav + manifest row), and fixed a
sources-reference defect run 2 introduced: `sources[2]` must be a source-registry id
("jmdict-simplified", defined in languages/ja-JP/sources.jsonl); the ent_seq citation
lives in the row `notes` field (pack convention, function-words precedent) and was
already there. All five acceptance bullets closed with evidence:
state/evidence/CONTENT-SUPPLY-JA-003/ (gates.log, census-post.json frontier 626 >= 520
measured identically twice, asr-ja3.jsonl, ja3-bestof.jsonl). RU lane's untracked WIP
shards were md5-pinned aside during the install-test runs only and restored identical.
