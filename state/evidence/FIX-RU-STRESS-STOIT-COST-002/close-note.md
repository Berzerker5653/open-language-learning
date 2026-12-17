# FIX-RU-STRESS-STOIT-COST-002 — closure note (planner reconciliation, 2026-12-17)

Board card `t_751eec10` was closed 2026-12-16 16:16 MST as SUPERSEDED with
evidence — no re-bake owed. The ledger still read `blocked` ("AWAITING NATIVE
CANARY ROUND 2"); this note records the reconciliation per the card's recorded
completion summary and the banked verdict files. Nothing here is
self-certified: every acceptance claim below is a recorded artifact.

## Acceptance chain (recorded evidence)

1. **Drill clip approved (round 1).** The owner ear approved the drill clip
   (clip id `ru.lex.shopping.stoit`) GOOD/APPROVED on 2026-12-14
   20:21-20:23 MST (`state/evidence/FIX-RU-STRESS-STOIT-COST-002/verdicts.jsonl`;
   clip bytes sha `a9462081909e...` recorded in the same file). The round-1 v2
   artifacts (`bestof-v2.jsonl`, `asr-v2.jsonl`, `ru.sent.cp.p34.v2final.wav`,
   `cargo-russian.log`) remain banked in this evidence dir as the historical
   record.

2. **The round-2 re-bake premise was retracted, not failed.** The card's
   round-2 scope was a genitive re-stress of the p34 clip. On 2026-12-16 that
   premise was disproven with vendored-Zalizniak proof: the genitive keeps
   stress on the root (the old sidecar row was wrong; the verified-sidecar row
   was rewritten). Recorded in commits `faac4b10` (sidecar repair) and
   `6d4b4e99` (p34 rewritten to the native phrase, genitive stress retraction
   landed). No re-bake of the old p34 sentence is owed; the sentence itself was
   replaced.

3. **The replacement p34 take was certified by the owner ear (round 5).** The
   native rewrite shipped under FIX-RU-CANARY-P34-PHRASE-005 and earned the
   verdict `p34-r5` GOOD no-comment @ 2026-12-16T16:05:10-07:00
   (`state/evidence/FIX-M1-CANARY-P34-P36-001/verdicts.jsonl`). Canary cards
   closed in commit `b96dafdc` (task-states done). The close bar was a
   no-comment good — that bar was met.

4. **Republish posture.** The round-5 clip bytes ride the ru 0.5.7 wave: the
   republish evidence references `p34-r5 GOOD no-comment 2026-12-16T16:05`
   (`state/evidence/RU-REPUBLISH-057-001/gates.log`).

5. **p14 STAND rows untouched.** Proven by the round-1 id-keyed measurement
   (`state/notes/FIX-RU-STRESS-STOIT-COST-002.md`).

## Disposition

Both cost-verb clips now carry approved native-canary verdicts (drill: round
1; p34: round 5 via the native rewrite). The card's remaining acceptance items
were superseded by the recorded retraction. Ledger flipped `blocked` -> `done`
on 2026-12-17 by the planner pass, per the card's recorded completion summary
("SUPERSEDED with evidence") — no re-bake, no revert owed. Full history:
`state/notes/FIX-RU-STRESS-STOIT-COST-002.md`.