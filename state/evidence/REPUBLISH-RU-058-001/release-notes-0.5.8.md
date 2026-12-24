# Russian Reference Pack 0.5.8

Payload over 0.5.7 (published 2026-12-17, tag 1ac14100) — December-22 supply delivery,
audio included for the first time in a published archive (commits 23020cef, f53a0903):

- **176 new media rows, manifest 5912 -> 6088, removals: 0.**
- sup6 supply units: 8 unlocked unit sets (cp01/in01/ps01/sp01/sv01/tr01/wb01/ws01), each 14
  lexeme clips + 6 sentence clips = 160 rows.
- sup7 open-class lexeme drills: 14 rows (divan, molcha, molchat, oba, podnyat, podpisat,
  polozhit, posmotret, poyavitsa, priezzhat, tihiy, tretiy, troe, znyat).
- `ru.lex.food.est` (est-split follow-through) and `ru.lex.sup5.moch`.

Why this release exists: the 0.5.7 archive predates the December-22 batch, so the app and CI
(`scripts/fetch-pack-audio.sh`, ADR-0016/0024 — reference-pack audio ships only inside the
published archive) could not restore those 176 clips. Every clip is ASR-gated and sha256-
verified into `media/manifest.jsonl`; install round-trip re-hashes every installed wav against
its manifest row at build time.

Archive: 6,088 media rows + `media/words.jsonl` sidecar. License CC0-1.0 content, per-clip
provenance in media/manifest.jsonl. AI-synthesized audio (Qwen3-TTS / Piper / Kokoro), not
human recordings.

Rollback target: 0.5.7 stays published (immutable release, tag org.openlanguage.ru-ru.reference-0.5.7).
