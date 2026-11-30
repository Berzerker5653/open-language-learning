# RU-ASR-REPAIR-001 — repair record

P2 from LEARNER-REVIEW-M6-001 M6-D-014. Contract: `state/notes/RU-ASR-REPAIR-001.md`.

## Inputs (verified at start)

- Double-audit recheck (`state/evidence/LEARNER-REVIEW-M6-001/sim/asr-ru-recheck.jsonl`,
  copied here): ru.sent.cp.p18 ratio 0.72, ru.sent.cp.p21 ratio 0.74 (stable, not jitter);
  ru.lex.family.est 0.56; p20 duration-suspect confirmed in the run-1 audit row
  (5.20 s > 4.90 s cap) in `sim/asr-ru.jsonl`.

## Rung 1 — bake-bestof K=8 on the pack narrator (ono_anna, qwen3-tts)

Ran on omarchy (`~/lts-qa/ru-asr-repair-001`, current scripts md5-matched to repo).
Infra incident: bake-bestof's in-process grade spawned `whisper-cli` without
`LD_LIBRARY_PATH` (omarchy build links `libwhisper.so.1` outside the loader path), so
every take graded `heard=""` at ratio 0.0 and p20/p21 were falsely certified exhausted
(`bestof-ru001.jsonl`). **The take WAVs themselves are valid renders** — the failure is
grading, not audio. Takes were NOT re-rendered; they were re-scored offline with the
production gate modules (`score-takes.py` → `rescore.jsonl`), mirroring `qa-asr.check()`
(duration cap + qa-segments structure + whisper round-trip + verdict fold).

Per-clip outcome (take order = render order; first pass wins, per-clip K=8 budget):

| id | winner take | ratio | heard (winner) | structure/duration |
|---|---|---|---|---|
| ru.sent.cp.p18 | take 3 of 8 | 0.76 | «Мы едим с уепелой ёшкой.» | 2.80 s ≤ 4.00 cap (t1 gap-flag, t2 over-cap) |
| ru.sent.cp.p20 | take 4 of 8 | 0.86 | «Майма варит кауша уютром.» | 2.80 s ≤ 4.90 cap (original 5.20 s defect cleared) |
| ru.sent.cp.p21 | take 2 of 8 | 0.80 | «Сорья ленция светит ярко.» | 2.48 s ≤ 4.00 cap (t1 over-cap) |

All three above the 0.75 pass threshold on the production fold; NONE stubborn at K,
so the piper-bestof rung was not needed and **nothing went to the native-audition
queue** (0 entries). No atempo/post-slowed audio anywhere (contract prohibition).

## Rung 2 (ru.lex.family.est) — stays original

The clip is the **native-approved take** (r18 audition, 👍 2026-11-17):
`state/evidence/PACK-AUDIO-VERIFICATION-001/r18-final-selection/final-selection.json`
lists `есть → ru.lex.family.est, silero baya, «Есть ✓»`; the manifest row notes carry
the same. The contract routes this flag to phrase-context treatment *only if the native
audition agrees the bare-word take is bad* — the native already explicitly approved it,
and «Есть тюрьмы» is the recorded short-clip whisper hallucination class (the word IS
heard). **Action: keep original, no re-bake.** (Same precedent class as весь/цепь rows.)

## Re-gate + sync

Winners applied to the pack per manifest schema law (sha256/bytes/sample_rate/
channels/seconds regenerated from disk truth; synthesizer block unchanged —
qwen3-tts/ono_anna, no extra keys; best-of-K provenance folded into top-level `notes`).
Re-gated with production `qa-asr.py --ids` on omarchy: **checked=3 passed=3,
0 MISMATCH** (`final-gate.jsonl`). Sync to repo: scp wavs → local sha256 verify vs lane
rows → manifest rows replaced in place preserving order (5032 rows). On-disk verification
grep in `gates.log`. Pack version bumped 0.5.4 → 0.5.5 (manifest.yaml only;
catalog/packs.json still pins published 0.5.4 — publishing this fix lane is owner-gated).

## Republish consequence (for the owner gate)

Repo manifest rows for the 3 repaired ids now hash differently from the published
0.5.4 archive bytes (the 3 ids exist in the archive, so CI audio-restore still passes —
this is drift, not breakage). A 0.5.5 republish (owner-gated, per
references/pack-release-publication.md) carries the fix; until then the catalog serves
the pre-repair takes for these 3 clips.
