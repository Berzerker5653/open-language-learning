# ASR-LANE-REPROVISION-BOSGAME-001 — status (2026-12-14 ~01:10 MST)

**Chain RUNNING on BOSGAME, unit `lts-asr-m12-r1` (user aih). DO NOT re-run, DO NOT touch the lane (`~/lts-qa`), DO NOT kill the unit.** The run is resumable; a duplicate launch would double-compute and race the same output files.

- Lane was freshly re-provisioned post-Arch-reinstall (whisper.cpp build + ggml-large-v3-turbo.bin + pykakasi venv + espeak-ng + jmdict + pack copies); launch gate green — see `state/evidence/ASR-LANE-REPROVISION-BOSGAME-001/gates.log` Leg 1 (pilot-20 CHECK-ERROR=0 TIMEOUT=0 WAV-MISSING=0, 20/20 landed).
- Results land on BOSGAME: `~/lts-qa/lts-m12/asr-ru.jsonl` (expect 1,537 rows) and `~/lts-qa/lts-m12/asr-ja.jsonl` (expect 1,998 rows). Full logs: `asr-ru-full.log` / `asr-ja-full.log` beside them.
- Follow progress: `ssh bosgame "bash -lc 'wc -l ~/lts-qa/lts-m12/asr-ru.jsonl ~/lts-qa/lts-m12/asr-ja.jsonl'"` or the unit journal (`journalctl --user -u lts-asr-m12-r1`).
- ETA chain complete ≈ 2026-12-14 03:15 MST (measured ≈1,900 rows/hr on 8 workers).
- M11 ok-rate baseline for comparison: ru 99.85% (1344/1346), ja 93.29% (1627/1744).
