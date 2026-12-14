# FIX-RU-STRESS-STOIT-COST-002 (board t_751eec10) — 2026-12-14

## What landed
- `ru.sent.cp.p34` audio re-baked under lane rules: scoped
  `generate-pack-audio.py --force --only ru.sent.cp.p34` (dry-run-verified feed =
  corrected supply text `Ско́лько сто́ит бато́н хлеба́?`, pack narrator ono_anna,
  continuous-text voice policy), first take ok=True 18.9 s; lane tool rewrote
  `media/manifest.jsonl:5313` (text now EXACT supply text; was the stale
  2026-11-27 bake feed `…батон хле́ба?`), sha256/bytes verified against disk.
- qa-asr gate PASS on the new clip: ratio 0.91, heard
  "Сколько стоит ботой он хлеба?" (whisper reduction artifact on бато́н; fold
  passed — and whisper is stress-blind, so this row certifies phonemes only).
- `cargo test -p lts-desktop --lib russian` green 4/0 (K-65 text↔audio).
- Native canary round prepared and opened on the GamingPC desktop (Russian
  one-card UI, port 8793, systemd unit lts-canary-002): BOTH стои́т-class clips
  in ONE round — the p34 re-bake + the parent's `ru.lex.shopping.stoit`
  re-bake — plus the old p34 clip (sha `0738616a…`, old row preserved in the
  evidence dir) as an unlabeled calibration control (variant 2).
- Parent card's `canary-queue.json` extended with the p34 row (per card).

## Not touched (measured id-keyed)
p14 STAND rows (manifest:5293), `хлеба́` pack text, paradigm table gz,
parent's VERIFIED sidecar row, labels/words mirrors (already corrected by the
parent and still exact). `words.jsonl:4698` p34 karaoke timing tokens are
correct but spans (0.0–2.08) were measured on the OLD 2.88 s clip; new clip is
2.48 s so spans stay structurally valid (last_end < seconds, suite green) but
are slightly misaligned to the new audio — single-clip re-timing is an
M13/word-timing follow-up, deliberately out of this card's scope.

## Republish posture (recorded, NOT published)
New `ru.sent.cp.p34.wav` bytes (sha `5c3860c3…`, 119084 B) exist only in the
working set (wavs gitignored; off-box copy appears only on publish). They ride
the pending owner-gated ru 0.5.7 publish wave (O-05 / REL-001 row), exactly as
the parent's drill clip bytes. No new CI red: audio-restore was already red
pre-card (catalog pins ru 0.5.6 / ja 0.4.13 vs HEAD 0.5.7 / 0.4.18).

## REMAINING (blocks card close)
Native verdicts on the three cards (`verdicts.jsonl` next to this note):
`drill-stoit-new` and `p34-v1` need 👍 with no defect comment (a 👍+defect
comment = rejection); `p34-ctrl` is the calibration control (old `хле́ба`
bake — a 👎 there is the expected ear-working signal). Verdicts banked into
gates.log leg 6 + close-out ledger commit when they land. If the clip is
rejected: old clip sha `0738616a…` is preserved for byte-level revert, and the
re-bake ladder (bake-bestof --k 8) is the next rung — never a hand-edit.
