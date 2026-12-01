# RU-ASR-REPAIR-002 — one new stable-garbled ru sentence clip + one duration row from the M7 served-audio subset

P2 from LEARNER-REVIEW-M7-001 M7-D-014 (board t_c7e3cf45). The month-7
served-audio subset (omarchy ~/lts-qa/lts-m7, large-v3-turbo, md5-gated
qa-asr.py 9b02b51c…, CPU-only, pilot 20/20) audited 1167 ids: 1161 ok /
6 flags. Double audit (`state/evidence/LEARNER-REVIEW-M7-001/sim/asr-ru-recheck.jsonl`,
sha256 cd26126c74a6…) — all six stable; four belong to RU-ASR-REPAIR-001's
dispositioned set (p18/p20/p21 proven PRE-REPAIR snapshot bytes + est known
short-clip class). TWO rows are unrepaired work:

- `ru.sent.b1.u247` — text `Это язык.` heard `Оте язык...` ratio 0.71
  (twice, identical) — month-7's only NEW stable garble. Clip bytes
  unchanged since the original bake (sha256 8d6943b7… at HEAD).
- `ru.sent.a1.podarok-dlya-mamy.u002` — duration-suspect 4.32 s > 3.55 s
  cap (twice, deterministic recompute; pronunciation side clean —
  stretched-delivery class). Flagged identically in the M8 subset
  (LEARNER-REVIEW-M8-001 M8-D-025, RU-ASR-REPAIR-001 comment 187) and never
  repaired; same clip bytes both months.

Explicitly NOT re-opened: ru.lex.family.est (prior-card native-approved
take), p18/p20/p21 (repaired; recurrences are pre-repair snapshot bytes,
proof in LEARNER-REVIEW-M7-001 gates.log ASR completion block).

## Contract

Repair per the certified ladder in skill lts-pack-audio-qa: bake-bestof --k 8
on the pack narrator (ono_anna) first; residuals → piper-bestof; NEVER
atempo; a clip stubborn at K stays original + native-audition queue (RU
reviewer). Sentence clips keep ONE narrator (voice-consistency rule).
Re-gate new clips with production qa-asr.py; manifest schema law +
`cargo test -p lts-desktop --lib russian_contrast` after any manifest
rewrite; version bump + verification grep. Publishing owner-gated (fix lane
only) — land rides the t_b9628f10 republish window.
Evidence dir state/evidence/RU-ASR-REPAIR-002/.
Worker protocol per skill lts-concurrent-lane-commits; no publish/tag.
