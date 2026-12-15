# FIX-RU-STRESS-STOIT-COST-002 (board t_751eec10) — 2026-12-14

## What landed (v2, after the owner's round-1 rejection)
- `ru.sent.cp.p34` audio re-baked under lane rules and re-banked by the best-of-K
  ladder: `bake-bestof.py --k 8` (lane tool rewrote `media/manifest.jsonl` — never
  hand-edited), winner take 2/8, sha256 `832517128a93…` (153644 B, 3.2 s, sr 24000,
  pack narrator ono_anna), disk sha/bytes verified == row.
- Root cause of the round-1 rejection (measured): the first re-bake ran
  `generate-pack-audio.py` WITHOUT `--language`, which DEFAULTS to **japanese** —
  the rejected clip's own manifest note says "speech language japanese"
  (preserved in git HEAD as sha `5c3860c3…`). Qwen3 rendered Russian through the
  japanese pipeline = the mushed words the owner heard.
- Owner requirement (a) proven at the args level: dry-run with `--language russian`
  feeds exactly `Ско́лько сто́ит бато́н хлеба́?` (the corroborated marked surface) to
  the engine; the v2 row note records "speech language russian".
- Owner requirement (b) fixed objectively: the ratio gate is mush-BLIND (the rejected
  v1 passed it at 0.91), so a dual raw-ASR tokenization screen (`segscreen.py`,
  calibrated against the owner's three known clips — see `calibrate.log`) now gates
  every ladder take (`stage: "segments"`, committed in `scripts/bake-bestof.py`).
  It rejected the standalone v2 take ("батойон" merged) and ladder take 1 (1.12 s
  gap) before the winner passed.
- qa-asr PASS + `cargo test -p lts-desktop --lib russian` green 4/0 on the v2 tree.
- Native canary round 1 verdicts BANKED (owner, 2026-12-14 20:21–20:23 MST,
  `verdicts.jsonl`): **drill `ru.lex.shopping.stoit` = GOOD (APPROVED)**;
  `p34-v1` = BAD (mush + word-3); `p34-ctrl` (old bake) = BAD — the `хле́ба` stress
  defect confirmed by ear, the control behaved as designed.

## Canary round 2 (OPEN — the only remaining acceptance item)
One card, `p34-v2-final`, the served v2 clip only (drill already approved; control
already adjudicated). Russian one-card UI at `http://127.0.0.1:8793/` on the
GamingPC desktop (systemd unit `lts-canary-002`), verdicts append to
`verdicts.jsonl` next to the gates.log. A 👍 with no defect comment closes the
card; 👍+defect comment = rejection (lts-pack-audio-qa). Re-arm if the page is gone:
`systemctl --user restart lts-canary-002 && zen-browser http://127.0.0.1:8793/`.
If rejected again: next rung is a genuinely different engine/approach (never another
round of the same bake, never a hand-edit), and the old 2026-11-27 clip
(sha `0738616a…`) stays available for byte-level revert.

## Not touched (measured id-keyed)
p14 STAND rows (manifest:5293), `хлеба́` pack text, paradigm table gz, parent's
VERIFIED sidecar row, labels/words mirrors (still exact), and the APPROVED drill
clip bytes (sha `a9462081909e…` re-verified unchanged). `words.jsonl:4698` p34
karaoke spans were measured on the OLD clip and stay structurally valid
(suite green) but slightly misaligned to the 3.2 s v2 audio — word-timing
follow-up, deliberately out of this card's scope.

## Republish posture (recorded, NOT published)
Served `ru.sent.cp.p34.wav` bytes are now sha `832517128a93…` (v2); they ride the
pending owner-gated ru 0.5.7 publish wave (O-05 / REL-001 row) together with the
parent's drill clip. No new CI red: audio-restore was already red pre-card (catalog
pins ru 0.5.6 / ja 0.4.13 vs HEAD 0.5.7 / 0.4.18). No tag, no version bump.
