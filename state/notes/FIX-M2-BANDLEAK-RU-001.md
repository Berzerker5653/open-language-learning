# FIX-M2-BANDLEAK-RU-001 — claimed-orphan band leak closed (RETROSPECTIVE record)

**RETROSPECTIVE.** This note was written 2026-11-28 by FIX-LEDGER-BANDLEAK-001 to
backfill the missing ledger record for a lane that had already shipped and
published. The lane ran without a ROADMAP/task-state/notes record (the STANDARDS
axis ledger gap in `state/evidence/REVIEW-FIX-M2-BANDLEAK-RU-001/verdicts.md`).
Every fact below is re-derived from git objects and committed evidence at HEAD,
not from worker-session memory.

## What shipped (commit evidence)

- `630c685e` — B2+ goal `required_concepts` made band-appropriate: 22 RU + 1 JA
  goals swapped per `state/evidence/FIX-M2-SUPPLY-RU-001/goal-band-rewrite-report.json`.
- `9c7efd97` — RU: the 44 hard B2/C1→≤B1 ladder edges re-gated from
  `recall-meaning` onto `comprehension-listening` (only `dimension:` lines touched).
- `ff6a3323` — JA mirror: same edge gating, 3 edges.
- `b0f205e0` — publish: RU reference **0.5.3** (293,902,323 B, sha `3e2565d1…`)
  and JA reference **0.4.6** (298,023,552 B, sha `eb9972cd…`), built at
  `ff6a3323`; catalog flipped surgically; CI green `46175693944` on the catalog
  commit. RC records: `state/evidence/RC-0.5.3-2026-11-29/`,
  `state/evidence/RC-0.4.6-2026-11-29/`.
- `fd024f6b` — close row in `tasks/KANBAN.md` (done, 2026-11-28). Owner grant on
  the publish: "Do what you need to. You're in charge."

## Root cause

The `8a8b34c6` ladder fix routed every **B2-entry gate through the
recall-meaning rung** on lexicon words. A simulated mastered-B1 profile
auto-passed those prerequisites (its B1-word recall-meaning evidence satisfied
the edges), so B2 lexicon (клятва et al.) seeded for B1 learners — the
claimed-orphan band leak that survived the earlier concepts rewrite.

## Fix scope

Pack data only, no engine code: hard B2/C1→≤B1 ladder edges re-gated onto
`comprehension-listening` — evidence a B1-only learner provably lacks — plus
band-appropriate `required_concepts` swaps on B2+ goals. The
`claimed_orphan_lexicon_words_seed_new_material_for_a_b1_band_profile` nextest
fixture was untouched by the lane (gate integrity, re-verified by the review).

## Measured claims (verified at ff6a3323/HEAD by REVIEW-FIX-M2-BANDLEAK-RU-001)

- RU 22/22 + JA 27/27 B2+ goals locked for a mastered-B1 profile; claimed B1
  words still seed new material (fixture green unedited).
- Static re-derivation over the pack YAMLs: 44/44 RU (0 bypass left) + 3/3 JA
  hard edges on comprehension-listening; 0/104 RU and 0/43 JA low-band hard
  edges wrongly locked.
- JA nextest first-run FAIL was **spurious** (missing gitignored media hardlinks
  in a re-created worktree); standalone green rerun logged in the RC record.

## Known defect spawned by this lane

DEFECT-1 (MAJOR, `verdicts.md`): the re-gated RU rung was *unearnable* by real
learners — word listening is never proposed in the new-item stream and the
free-practice word drill mints a single prompt family (`min_distinct_prompts: 2`
cap). This is the same engine cap RUN 4 measured for recall-meaning — see
`state/evidence/FIX-M2-SUPPLY-RU-001/run4-findings.md` (#4/#5). Fixed by
FIX-M2-BANDLEAK-002 (code `4a9ae24e`, ledger `3f5df063`).

## Lineage

Grew out of FIX-M2-SUPPLY-RU-001 (RUN 4 findings). Board references: close row
`fd024f6b`; review board t_b2682401; backfill board FIX-LEDGER-BANDLEAK-001.
