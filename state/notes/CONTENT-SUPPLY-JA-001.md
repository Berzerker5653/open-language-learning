# CONTENT-SUPPLY-JA-001 — JA frontier supply batch (A2 sentences urgent) + ladder decision stamp

Opened by POOL-DEPTH-AUDIT-001 (board t_fb4928e1), 2026-11-30. Read first:
`docs/design/SUPPLY-CADENCE-2026-11.md` +
`state/evidence/POOL-DEPTH-AUDIT-001/ja-throttle-root-cause.md`.

## Why
JA is the pack already throttling: nonreview supply fell to 8,6,6,6,6 on
sim days 266-270 and textnew troughs hit 0/0/1/1 (band 2-3) — the root
cause is the serial same-band hard-prereq ladder (A2 is a strict 10-goal
chain) exhausting the eligible slice (engine probe: exactly 6 items at
day-270 state). Frontier A2 sentence pool = 5 rows.

## Scope
1. **Owner decision stamp (blocking sub-step):** the memo proposes softening
   or fanning out the serial same-band goal prerequisites in
   `languages/ja-JP/curriculum/goals.yaml` (pack-side, validator-safe, no
   engine change). This is a pedagogy-order decision the card MUST NOT
   self-certify: if no owner grant exists in this card's comments, do the
   row authoring (below) and block ONLY the ladder edit with
   `--kind needs_input`.
2. **Row authoring:** ~250 new JA rows (≥100 sentences A2-first, ~150
   lexicon), claimed by A2/B1 unit activities, jmdict-verified readings,
   audio baked on the standard bake lane + ASR gate. Same conventions as
   the FIX-M8/M9-JA lanes.

## Acceptance
- ≥100 new ja.sent.* rows + ~150 ja.lex.* rows, schema-valid, claimed in
  unlocked-able units, audio baked + ASR-gated.
- langpack build + a desktop pack-install test green (allowed_vocab rule);
  qa gates green.
- Frontier A1+A2 unintroduced pool ≥ 550 rows after the batch (re-run the
  census program, log the number).
- Ladder sub-step: either shipped as an owner-granted goals.yaml edit with
  the grant quoted in card comments, or honestly blocked needs_input.
- No publish/tag.

## RUN 2 STATUS (2026-11-30, board t_3d973de3) — rows shipped, audio in flight

Data lane committed: `a36acd44` (pack data 0.4.13). 240 ja.lex.supply.a2-<band>
rows + 185 ja.sent.a2sup.<band>.NN rows, every form+reading pair jmdict-3.6.2
verified (32 unverifiable candidates dropped, 143 pack dups —
`state/evidence/CONTENT-SUPPLY-JA-001/verify-report.json`). Claimed by the ten
frontier units (808/810/812/814/816/818 A2 scenario units + 170/180/190/203;
sentences in content_refs AND allowed_vocab, lexicon in allowed_vocab).
Green gates on the tree WITHOUT audio: `cargo test -p lts-langpack` (all
targets incl. japanese_seed_is_install_eligible), `tools/audit_learner_copy.py`
(0 findings), `tools/qa_stories.py` (20 stories 0 FAIL).

AUDIO BAKE IS RUNNING DETACHED on the omarchy bake box — systemd unit
`lts-supja-bake`, workdir `/home/aih/LTS/supja` (pack copy synced from
`a36acd44`, media excluded; ids = `ids.txt`, 425), driver
`scripts/bake-repair-loop.sh <pack> japanese ids.txt 8` with
`WHISPER=$HOME/whisper.cpp/build/bin/whisper-cli
ASR_MODEL=$HOME/models/ggml-large-v3-turbo.bin`, logs `repair-rN.log`,
`qa-rN.{jsonl,log}`, convergence marker `~/LTS/supja/CHAIN.done`,
`loop.log` carries `LOOP-EXIT-<code>`. Bake-repair-loop CONSUMES ids.txt
(use the controller copy `~/.hermes/cache/scratch/ja-batch-ids.txt` to
select manifest rows). Throughput ~5 clips/min single lane — ETA ~1.5-2 h.
NOTE: this pack copy started from an EMPTY media manifest; its
`media/manifest.jsonl` therefore contains ONLY the 425 new rows after the
run (verified before merge — if other rows appear, filter by batch ids).

### MERGE RECIPE (run 3 — finish here; do NOT re-bake, do NOT re-author)
1. Gate check: `ssh omarchy "bash -lc 'test -e ~/LTS/supja/CHAIN.done && tail -3 ~/LTS/supja/loop.log; for i in 1 2 3 4 5 6 7 8; do [ -f ~/LTS/supja/qa-r$i.jsonl ] && tail -1 ~/LTS/supja/qa-r$i.jsonl | head -c 200; done'"`.
   If the loop exhausted 8 rounds with failures left, run one more round or
   treat the residuals per lts-pack-audio-qa (single-mora lex clips are the
   known failure class; a still-failing row ships text-only ONLY with a
   gates.log entry naming the id — never a manifest row without audio).
2. Copy back: rsync `omarchy:/home/aih/LTS/supja/languages/ja-JP/media/`
   (wavs + manifest.jsonl) into `languages/ja-JP/media/` WITHOUT deleting
   existing files; verify every batch id from `ja-batch-ids.txt` has both a
   wav and a manifest row whose sha256 matches the on-disk wav (python pass).
3. ASR-gate on the repo copy per the card contract:
   `.venv/bin/python scripts/qa-asr.py --pack languages/ja-JP --model
   ~/.cache/lts-bench/ggml-large-v3-turbo.bin --whisper
   state/evidence/PACK-AUDIO-VERIFICATION-001/whisper-gate.sh --lang ja
   --workers 8 --ids ~/.hermes/cache/scratch/ja-batch-ids.txt --out
   state/evidence/CONTENT-SUPPLY-JA-001/asr-final.jsonl` (lang MUST be `ja`).
   Aggregate by parsing the jsonl (`verdict()`/status rows, `.get("ratio")`);
   target: 100% ok or residuals named+justified in gates.log.
4. `cargo test -p lts-desktop --lib installing_a_pack_warms` (the
   allowed_vocab + media-completeness install gate) — must be green.
5. Census: `bash -lc 'cd /home/hunter/game-dev/LTS && .venv/bin/python
   /home/hunter/.hermes/cache/scratch/pool_census.py'` — record the JA
   A1/A2 pool line; acceptance needs frontier A1+A2 unintroduced >= 550.
   Run AFTER the media commit lands (rows are already counted by 1-4).
6. Commit exactly `languages/ja-JP/media/manifest.jsonl` as
   `feat(ja-media,CONTENT-SUPPLY-JA-001): 425 supply-clip rows baked +
   ASR-gated (pack 0.4.13)` — media rows ride separately from the data
   commit. Wavs are gitignored.
7. Write `state/evidence/CONTENT-SUPPLY-JA-001/gates.log` (gate table per
   FIX-M7 precedent) + flip task-state CONTENT-SUPPLY-JA-001 to `blocked`
   with blocker text "rows shipped + gated; ladder softening pending owner
   grant (card t_3d973de3 comments)" and evidence paths (verify-report.json
   + asr-final.jsonl + gates.log + this note). Ledger commit separate.
8. Card end-state: `hermes kanban --board lts comment t_3d973de3 "rows
   shipped <media-sha> + <ledger-sha>; gates green"` then
   `hermes kanban --board lts block t_3d973de3 "row lane DONE (gates green);
   ladder softening awaits owner grant in this card's comments" --kind
   needs_input`. The ladder sub-step is NOT self-certifiable; the card
   stays needs_input-blocked until the owner grants or waives it.
