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

## Lane commit record
```
commit ff18cc087c23aa24b6a38bccf7457eee56e1a6ea
Author: Berzerker5653 <12285165+Berzerker5653@users.noreply.github.com>
Date:   Sun Dec 13 17:06:48 2026 -0700

    content(lanes): close paused 12-03 lanes — bake ja2 media (190 clips), record ru re-takes, bump ja 0.4.18; code deslop + review evidence [JA-MEDIA-BAKE-001]
    
    ja-JP: 190 supply-2026-12-03-ja2 clips baked via BOSGAME scoped offload
    (--only batch ids per the 12-13 incident rule); media manifest now 5,540 rows
    = 5,540 wavs on disk, every pair sha256-verified (0 drift / 0 orphan / 0
    missing). bangou disposition: the 15:03 duration-cap reject was never
    recorded; the row carries the successful 15:08 retry (1.36 s, note
    documents retry-1 runaway-length). 141 sha-changed core/a2sup rows trace to
    BOSGAME unit lts-ja2-refix (exit 0, note refix-141 post-audit wave
    2026-12-13); artifact-verified: 0 sha mismatch, 0 synthesizer-identity
    drift. Pack version 0.4.17 -> 0.4.18.
    
    ru-RU: the three FIX-M11-CONTENT-RU-001 re-take rows are recorded here
    (explicitly, per planner directive — row-level proof on board t_e05278ca);
    all 3 re-take wav bytes present and sha-verified; pack version 0.5.6 ->
    0.5.7. Published ru archive still carries pre-retake bytes for these ids —
    republish stays an owner decision (REL-001 posture).
    
    Code: explain.rs / speech-readiness.tsx / word-timing.ts deslop from the
    paused lane. Evidence: SLOP-REVIEW-2026-12-11 (incl. ja2-lane-record.md
    forensics + full gate logs), ADVERSARIAL-UX-2026-11-29/-30,
    FIX-M11-CONTENT-RU-001, LEARNER-REVIEW-M10-001/sim/raw-seed,
    LEARNER-REVIEW-M12-001.
    
    Gates (full logs in state/evidence/SLOP-REVIEW-2026-12-11/):
    cargo test --workspace exit 0 (lts-desktop --lib 278 passed / 0 failed /
    2 ignored; 654 passed workspace-wide, zero FAILED lines); tsc --noEmit 0;
    vitest 87 files / 747 tests; clippy -p lts-desktop --all-targets -D
    warnings 0; cargo fmt --check 0; audit_learner_copy 0 findings;
    validate_handoff --require-explicit-ledger-records PASSED.
    
    No push (owner gate). state/evidence/ADVERSARIAL-UX-2026-12-12/ intentionally
    left unstaged (foreign WIP).

 apps/desktop/src-tauri/src/explain.rs              |    5 +-
 apps/desktop/src/speech-readiness.tsx              |   14 -
 apps/desktop/src/word-timing.ts                    |    5 -
 .../ja-JP/lexicon/supply-2026-12-03-ja2.jsonl      |  140 +
 languages/ja-JP/manifest.yaml                      |    2 +-
 languages/ja-JP/media/manifest.jsonl               |  472 +-
 .../ja-JP/sentences/supply-2026-12-03-ja2.jsonl    |   50 +
[...stat excerpt truncated — full record: git show --stat ff18cc08]
 .../evidence/SLOP-REVIEW-2026-12-11/ja2-dryrun.txt | 5540 ++++++++++++++++++++
 .../SLOP-REVIEW-2026-12-11/ja2-lane-record.md      |   41 +
 1559 files changed, 49535 insertions(+), 565 deletions(-)
```
