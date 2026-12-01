# RU-ASR-REPAIR-002 — repair record

P2 from LEARNER-REVIEW-M7-001 M7-D-014 (board t_791032be). Contract: `state/notes/RU-ASR-REPAIR-002.md`.

## Inputs (verified at start)

Both clips' on-disk sha256 matched their manifest rows (bytes unchanged since the 2026-11-17 bake),
confirming the M7 subset double-audit (`sim/asr-ru-recheck.jsonl` sha256 cd26126c…) described the
shipped bytes: `ru.sent.b1.u247` stable garble (heard «Оте язык…», ratio 0.71 twice) and
`ru.sent.a1.podarok-dlya-mamy.u002` duration-suspect 4.32 s > 3.55 s cap twice (delivery class,
pronunciation side clean). Explicitly NOT re-opened per contract: `ru.lex.family.est`
(native-approved take) and `cp.p18/p20/p21` (repaired by RU-ASR-REPAIR-001; M7 re-appearances are
pre-repair snapshot bytes).

## Rung 1 — bake-bestof K=8 on the pack narrator (ono_anna, qwen3-tts) on omarchy

Lane `~/lts-qa/ru-asr-repair-002`, scripts md5-matched to repo HEAD, `LD_LIBRARY_PATH` set at launch
(the RU-ASR-REPAIR-001 false-exhausted pitfall avoided), qwen-tts venv interpreter, jobs=2 (a JA
bestof campaign shared the box).

| id | result | ratio | heard (winner) | duration vs cap |
|---|---|---|---|---|
| ru.sent.b1.u247 | pass@1 (take 1 of 8) | 1.00 | «Это язык.» | 2.32 s ≤ 3.10 s |
| ru.sent.a1.podarok-dlya-mamy.u002 | pass@1 (take 1 of 8) | 1.00 | «Мария наш друг.» | 1.44 s ≤ 3.55 s (old 4.32 s defect cleared) |

0 exhausted at K=8 ⇒ piper-bestof rung not needed, native-audition queue empty. No atempo /
post-slowed audio (contract prohibition). One narrator preserved (ono_anna qwen3-tts row unchanged).

## Re-gate + sync

Production `qa-asr.py` (md5 9b02b51c… = repo) on the final clips: `checked=2 passed=2 MISMATCH=0`
(`final-gate.jsonl`). Wavs scp'd back with sha256 lane==disk verification; manifest rows replaced in
place preserving order (5032 rows; only the 2 target rows differ from HEAD), synthesizer block
unchanged, best-of-K provenance in top-level notes. Full-pack audit: all 5032 rows match disk bytes
(sha + size). Pack version 0.5.5 → 0.5.6 (manifest.yaml only).

## Publishing consequence (owner gate)

Repo manifest rows + wavs for the 2 ids now differ from the published 0.5.5 archive bytes (ids exist
in the archive, so CI audio-restore of the archive itself still passes — hash drift, not breakage).
The 0.5.6 republish is owner-gated and lands in the t_b9628f10 republish window; until then the
catalog serves the pre-repair takes for these two clips.

## Pre-existing red exposed (NOT repaired here — different lane)

`cargo test -p lts-desktop --lib russian_contrast` is red at HEAD independent of this card:
CONTENT-SUPPLY-RU-001 (c806b37f) committed 140 lex + 120 sentence supply rows whose audio bake /
media-row leg has not landed → 260 `media_asset_missing` pack-build errors (CI red at 7d3859bb too).
Isolation proof of this lane's green (HEAD − c806b37f + lane manifest = test PASS) in `gates.log`.
