# CONTENT-SUPPLY-RU-001 — audio lane gate log (run 2, board t_af9fe825, 2026-11-30)

Parent data lane: c806b37f (140 ru.lex.supply + 120 ru.sent.sup A2/B1 frontier rows).
This run ships the missing media: bake + ASR gate + manifest rows, and repairs the
ADR-0024 install-validation defect found in the LEARNER-REVIEW-M10-001 RUN 432 HANDOFF
(260 RU supply rows had no media-manifest row -> install_pack of the RU dev pack FAILED;
HEAD pack was not app-installable).

## Lanes
- Sentences (120, ru.sent.sup.*): baked on omarchy (qwen3-tts ono_anna, pack narrator per
  media/narrator.json), generate-pack-audio.py --force, 2 checkpointed 60-id batches
  (units supru_s1/s2 pattern, /tmp/supru*.log on omarchy). Transferred tar + per-file
  sha256 verify vs dumped rows.
- Lexicon (140, ru.lex.supply.*): GamingPC piper multi-voice ladder fast lane
  (4 voices + rerolls, early-stop, in-line duration cap 1.3+0.45xvowel-graphemes,
  production qa.verdict grading). 134 first-pass; 3 recovered via unmarked-surface feed
  rung (medal/dorogo/parol; deviation recorded in row notes); 1 qwen3 retry garbled
  (see drop).
- Reports: asr-final.jsonl (259 ids, 8-worker production gate), asr-final-late3.jsonl
  (late merges), asr-p07-repair.jsonl (1 id), lex lane reports in lane logs.

## Drops (1 row, JA-001 run-6 precedent: audio-addressable row w/o verified audio is not pack-legal)
- ru.lex.supply.travel.otel: FAILED on ALL three engines — piper marked+unmarked x 4
  voices x 2 rounds, qwen3 bake-bestof K=8 (exhausted; final-ь class, piper espeak
  cannot voice final -ЛЬ, qwen adds phantom vowel). Dropped: lexicon shard row +
  121-travel-02.yaml content_ref + allowed_vocab refs. Census moves 556 -> 555 (>= 550).

## ASR final numbers (authoritative repo-side gate, ggml-large-v3-turbo + whisper-gate.sh)
- Pass over 259 shipped ids: 258 ok / 1 MISMATCH (ru.sent.sup.problems.07
  duration-suspect 8.96s > 8.50s cap).
- Repair: bake-bestof K=8 on omarchy (narrator ono_anna) -> solved take@1 (3.28 s);
  winner sha-verified back, manifest row replaced in place, re-gate ok
  (asr-p07-repair.jsonl). FINAL: 259/259 ok. 0 rows exhausted among shipped.
- qa-asr.py summary printout crashes with KeyError 'ratio' on duration-suspect rows
  (known gate-script quirk, NOT edited here); tallies above parsed from the jsonl.

## Gates (this tree, post-drop, post-repair)
| gate | result |
|---|---|
| tools/qa_stories.py (.venv) | 20 stories, 0 FAIL |
| cargo test -p lts-langpack | all targets green (22 result lines, 0 failed) |
| cargo test -p lts-desktop --lib installing_a_pack_warms | 1 passed (AFTER drop re-run, 90.8 s) — proves ADR-0024 install_pack green for the RU dev pack |
| tools/audit_learner_copy.py v1.7.0 | 0 findings (1856 pack files) |
| media sha sweep | 259/259 new supply manifest rows sha256-match on-disk wavs; 0 unlisted supply wavs |
| tools/pool_census.py re-run (frontier acceptance) | RU frontier A1+A2 unintroduced = 555 >= 550 ACCEPTANCE MET (pre-audio 556; otel drop -1) |
| tools/validate_handoff.py --require-explicit-ledger-records | PASSED (12928 data files) |

Census snapshots: census-pre.json (data lane), census-final-2026-11-30.json (this run;
frontier ru 555; ja field in this program is meaningless — RU-profile constant by design,
JA number lives in CONTENT-SUPPLY-JA-001 census-postmerge log: 684).

## Version / publish posture
- Pack version unchanged (0.5.6, no bump per CONTENT-SUPPLY-JA-001 precedent — rows ride
  the in-tree version awaiting the owner-gated RU-REPUBLISH-055-001 window).
- NO publish/tag/push-side effects in this card. CI posture note (skill): these manifest
  rows reference wavs the published 0.5.x archives lack -> the fetch-pack-audio CI leg
  stays red for ru until the owner-gated republish lands; that window is already booked
  (task-state note).
