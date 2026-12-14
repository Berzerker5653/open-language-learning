# ASR-LANE-REPROVISION-BOSGAME-001 — status: DONE (chain complete + verified 2026-12-14 ~05:20 MST)

The BOSGAME whisper.cpp ASR lane was re-provisioned post-Arch-reinstall and the month-12 ASR tail ran to completion.

- Provisioning + launch gate: see `state/evidence/ASR-LANE-REPROVISION-BOSGAME-001/gates.log` Legs 0-1 (md5 gate green vs scripts.md5; pilot-20 CHECK-ERROR=0 TIMEOUT=0 WAV-MISSING=0; chain on user unit `lts-asr-m12-r1`, never re-run — finished naturally, unit inactive, 0 residual procs measured at close).
- Completion verified by LANDED ROW COUNTS (not the CHAIN_DONE marker): asr-ru.jsonl 1,537/1,537 and asr-ja.jsonl 1,998/1,998, id-set identity vs the banked id files (`state/evidence/LEARNER-REVIEW-M12-001/sim/asr-ids-{ru,ja}.txt`), zero duplicates, zero shortfall.
- ok-rates (parsed from jsonl rows, never the summary print): **ru 100.00% (1537/1537) vs M11 99.85% (1344/1346); ja 93.24% (1863/1998) vs M11 93.29% (1627/1744)** — same model (ggml-large-v3-turbo) + same gate (md5-pinned), directly comparable. Mismatch composition + ja-on-trust posture in gates.log Leg 2.
- Results banked in the evidence dir: asr-{ru,ja}.jsonl, asr-{ru,ja}-full.log, m12-nonok-{ru,ja}.txt (ru 0 ids, ja 135 ids).
- Lane posture: `~/lts-qa/lts-m12` on BOSGAME holds the same outputs, untouched; lane free for reuse.
