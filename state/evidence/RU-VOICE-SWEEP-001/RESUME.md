# RESUME — RU-VOICE-SWEEP-001 (run 2 handoff → run 3)

Run 2 (attempt 2) banked: P1 committed (4f1c849d) + P2 interim (this commit).
The card blocks transient until the BOSGAME chain finishes; a wake cron
(lts-ru-voice-sweep-wake) unblocks it when CHAIN-STATUS=DONE.

## State at handoff (2026-12-16 ~22:40 MST)
- BOSGAME detached chain: `bash scripts/chain-sweep.sh` (pid in chain.log),
  workdir /home/aih/lts-qa/sweep, marker file CHAIN-STATUS.
  Stages: wait turbo pass -> settle to 5,897 rows -> tier
  (population-tier.py, P1-frozen logic verbatim) -> piper confirm subset
  (build-confirm-subset.py: turbo-HARD piper rows + R2 positive controls
  бисер/мазоль/бадминтон/отгруз) -> reference large-v3 confirm pass
  (mem-scaled workers 1-4) -> confirm-summary.py -> DONE.
  Log: ~/lts-qa/sweep/chain.log. Marker: ~/lts-qa/sweep/CHAIN-STATUS
  (RUNNING | SETTLED:n | DONE | FAILED:<stage>).
- Turbo pass at handoff: ~432/5,897 (22:26 MST), ~17-19 rows/min,
  ETA ~03:40-04:00 MST. DO NOT re-run the turbo pass; the chain settles it.
- Raw per-row turbo evidence (s1s2-population.jsonl, ~5,897 rows) stays on
  BOSGAME at /home/aih/lts-qa/sweep/ — do not delete; the tiered join is the
  committed analysis artifact.
- large-v3 model: ~/.cache/lts-bench/ggml-large-v3.bin (renamed from .part
  after smoke test transcribed «Брат» correctly; 3,095,033,483 B).
- Citation gate batch 1: citations-batch1.jsonl + citations-summary.json
  (evidence dir). Priority set = p14 marked tokens + S3 21 risk tokens +
  top ~75 citation-tier forms; backlog remainder in the summary.
  Re-run resumable: `.venv/bin/python citation-gate.py --limit N`.

## Run 3 recipe (when CHAIN-STATUS=DONE)
1. Gaming gate: ~/gaming-active exists -> block+end (card protocol).
2. Verify on BOSGAME: CHAIN-STATUS=DONE; tier-summary.json reconciles==true,
   missing_keys==0, malformed==0, duplicate_keys==0; s1s2-population.jsonl
   wc -l == 5,897.
3. If CHAIN-STATUS=FAILED:<stage>: read chain.log tail, fix that stage
   (all scripts are resumable per key), re-run the chain.
4. Pull chain outputs into the evidence dir:
   ssh bosgame 'bash -lc "cd ~/lts-qa/sweep && tar czf - s1s2-population-tiered.jsonl tier-summary.json piper-confirm-input.jsonl confirm-subset.json s1s2-piper-confirm.jsonl piper-confirm-summary.json confirmed-ids.txt chain.log"' | tar xzf - -C state/evidence/RU-VOICE-SWEEP-001/
5. Join evidence -> owner-report.md (P3): flag counts by class x voice
   (tier-summary by_screen/tier_x_voice); S2 duration flags; S3 heteronym
   list with citations (citations-summary s3_multi_reading_tokens);
   S4 citation-tier resolution rate + backlog; piper CONFIRMED vs
   TURBO_ONLY vs BORDER_ON_REF (piper-confirm-summary); p14 correction
   (REFUTED by citation: no text defect, no fix card, no re-bake);
   estimated re-bake volume + ear spend if all flags were acted on;
   recommendation. STOP AND REPORT — no re-bakes from this card (P4 is a
   future card).
6. Ear-sampling queue (report only): BORDER tier rows + TURBO_ONLY +
   unresolved high-frequency citation forms + a sampled re-check of the
   5 R1 ear-approved GOODs (constraint 3: sampled ear re-check, never a
   silent re-bake).
7. Commit evidence-only with explicit paths (.gitignore excludes
   qa-asr.py + bosgame-stage/). Then kanban_complete with summary+metadata.

## RUN 3 COMPLETE (2026-12-17, attempt 3)

Chain verified DONE (marker 02:22:27 MST; 5,897/5,897 settled; tier
reconciles=true, missing/malformed/duplicate = 0). Chain outputs pulled
into this dir. P3 owner report written: owner-report.md. Ear-sampling
queue (496 entries) written: ear-sampling-queue.jsonl. Backlog POS
characterization: backlog-top50-pos.json. Constraint 3 re-verified
against the population run: 5/5 R1 ear-approved GOODs CLEAN. Card
completed with the P3 report; NO re-bakes (P4 = future owner-gated card).
This RESUME.md is spent — do not re-execute its recipe.
