# JA-MEDIA-BAKE-001 — lane close record (2026-12-13, lane commit run)

## Final media state (physical census, script-verified)
- ja media manifest: **5,540 rows = 5,540 wavs on disk**; sha256 verified for every
  row/wav pair: **0 drift, 0 orphan (wav w/o row), 0 missing (row w/o wav), 0 sha mismatch**.
- Batch coverage: `*.sup2.*` (supply-2026-12-03-ja2) **190/190** rows+wavs;
  `*.a2sup.*` (supply-2026-11-30) 185/185; core 5,165/5,165.
- Diff vs HEAD manifest: +190 rows (all sup2), 0 removed, **141 sha-changed** (89 core + 52 a2sup).
- ru media manifest: 3 changed rows (the FIX-M11-CONTENT-RU-001 re-takes); all 3 wav
  bytes present on disk and sha-verified. ru pack version 0.5.6 → 0.5.7 (retake bump, part of the paused lane).

## ja.lex.sup2.comm.bangou disposition — KEPT (legitimate retry output, not cap-reject junk)
- The scoped BOSGAME run (`lts-ja2-scoped`) FAILED bangou at 15:03:23 MST
  (`6.2 s still exceeds 3.0 s cap after retries`) and exited 1 **without** a bangou row
  (its summary line: `assets=5539` — bangou absent).
- A follow-up scoped `--force` re-bake on BOSGAME at 15:08:01 MST produced a fresh clip;
  its row note documents `retry-1 runaway-length` (first attempt runaway, recorded take passed).
- Verified legitimate: **1.36 s** 24 kHz mono (a runaway would be ≥6.2 s); text `ばんごう`;
  synthesizer identity identical to sibling sup2 rows (qwen3-tts-customvoice,
  model_sha256 a0829281…, voice ono_anna); `provenance: model-output`; row sha matches the
  on-disk wav byte-for-byte. No manifest row was ever recorded for the rejected take.

## The 141 sha-changed rows — refix-141 (audit and accepted)
- Produced by BOSGAME systemd unit `lts-ja2-refix`, 15:18–15:37 MST, exit 0,
  `generated=141 reused=0 refused=0`, note `refix-141 post-audit wave 2026-12-13`,
  same speaker/model command.
- Board provenance note: no board comment names who launched `lts-ja2-refix`; treated as
  controller-chain work. Artifact accepted on object evidence, not on claim: every changed
  row sha-matches its on-disk wav in the main tree (0 mismatch across all 5,540 pairs), and
  synthesizer identity fields (runtime/model/model_sha256/voice/format/sample_rate) show
  **zero drift** vs the HEAD rows for all 141 ids.

## Version bumps
- `languages/ja-JP/manifest.yaml`: 0.4.17 → **0.4.18** (ja2 media close).
- `languages/ru-RU/manifest.yaml`: 0.5.6 → **0.5.7** (3 retake ids recorded).
- No code/test pin to the old versions was found (grep 0.4.17 across apps/tools/catalog).

## Owner decision still outstanding (unchanged)
- CI republish: the published **ru archive still carries pre-retake bytes for the 3 ids**
  (owner gate, O-05 posture). Published ja 0.4.13 archive likewise predates the sup2 batch;
  a republish decision covers both.
