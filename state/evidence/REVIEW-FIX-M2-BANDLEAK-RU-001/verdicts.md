# REVIEW-FIX-M2-BANDLEAK-RU-001 — two-axis review verdicts (2026-11-28)

Reviewer lane: board t_b2682401. Reviewed commits `630c685e` (band-appropriate
required_concepts), `9c7efd97` (RU B2-entry edges → comprehension-listening),
`ff6a3323` (JA mirror), `b0f205e0` (publish RU 0.5.3 / JA 0.4.6 + catalog flip),
`482137b8` (fmt), `fd024f6b` (close row); RC records `RC-0.5.3-2026-11-29/`,
`RC-0.4.6-2026-11-29/`. Judged from git objects at HEAD, never the dirty working
tree (lib.rs carries another lane's WIP, untouched).

## AXIS (a) SPEC — PASS WITH DEFECTS (1 MAJOR, 1 MINOR)

Scope conformance — VERIFIED, no out-of-scope additions, no omissions:
- `9c7efd97` RU goals.yaml touches ONLY `dimension:` lines: 44 `-recall-meaning` /
  `+comprehension-listening` (counted from diff). `ff6a3323` JA: 3 +/− likewise.
- `630c685e` RU/JA goals.yaml touches ONLY `required_concepts:` lexicon values
  (zero other keys in the diff); 22 RU + 1 JA goal swapped per
  `state/evidence/FIX-M2-SUPPLY-RU-001/goal-band-rewrite-report.json`.
- Test fixture `claimed_orphan_lexicon_words_seed_new_material_for_a_b1_band_profile`
  was NOT touched by any commit in the lane (`git log e012cf13..HEAD -- lib.rs` empty)
  → gate integrity intact.
- Manifest bumps (ru 0.5.3 / ja 0.4.6) and catalog pins match the RC records:
  sha `3e2565d1…`/`eb9972cd…`, sizes 293,902,323 / 298,023,552 B @ built-tree
  ff6a3323. CI run 46175693944 on `b0f205e0` verified live green via gh
  (conclusion=success, headSha=b0f205e0…).

Measured claims — VERIFIED against committed evidence + independent static re-derivation:
- Static model at HEAD over the pack YAMLs: RU hard B2/C1→≤B1 edges on
  comprehension-listening = 44/44 (0 bypass left); JA = 3/3. RU has 22 B2 (+0 C1)
  goals, JA 27 → "22/22 RU, 27/27 JA goals locked" matches the goal census; no
  low-band (≤B1) hard edge was re-gated (0/104 RU, 0/43 JA wrongly locked).
- nextest band gate green at the final code tree ff6a3323 in both RC dirs (the JA
  first-run FAIL is honestly logged and documented as a spurious media-hardlink
  miss with a standalone green rerun — record quality: good).

### DEFECT-1 (MAJOR): the re-gated RU rung is unearnable by REAL learners — B2 stays locked forever
The card asked to check exactly this; the answer is NO, the rung is not walkable.
Evidence chain (all at HEAD):
1. `prereq_satisfied` (lib.rs:2181) settles a goal-target edge by
   `goal_derived_state(target, edge.dimension)` over the target's
   `required_concepts`. All 44 RU re-gated edges demand comprehension-listening
   ≥ Independent on the SAME 4 lexicon words (ru.lex.everyday.eto/dom/mama,
   ru.lex.personal.ya).
2. The NEW/progression stream mints `ComprehensionListening` only for SENTENCE ids
   with audio; words are stamped `vec![M::RecallMeaning]` only ("comprehension-listening
   rides sentences", lib.rs ~2690). Word listening exists only as the free-practice
   gloss-choice fallback.
3. The fallback drill stamps prompt_family = content_id (`drill_family` covers
   OrthographyRecognition only, lib.rs ~10886-10920) → exactly ONE prompt family.
   MASTERY_POLICY `independent` requires `min_distinct_prompts: 2`. This is the SAME
   engine cap RUN 4 measured for recall-meaning (run4-findings.md #4/#5) — the fix
   moved the gate onto a dimension with an identical cap.
4. No RU `listen-and-choose` activity references any of the 4 words
   (measured: 0 hits; the 14 RU listening activities reference only
   `ru.sent.*`/`ru.contrast.*`). So no pack-declared stage can supply a second
   listening prompt family for those words either.
5. Net: comprehension-listening Independent on those 4 words is unreachable for a
   real learner ⇒ all 22 RU B2 goals remain permanently locked even after
   ACTIVITY-MODEL-001 lands (that fix targets recall-meaning). The lane's claim
   "real learners grade the rung on baked-audio listen-and-choose activities"
   (9c7efd97 message) is NOT verifiable for RU as shipped.
Note: the leak itself IS closed (fixture proves B2 no longer seeds for mastered-B1)
and reverting is not warranted — but the ladder fix trades "ungradeable rung" for
"unreachable rung" on the same problem RUN 4 already flagged. FIX card spawned
(FIX-M2-BANDLEAK-002, with acceptance that any remedy must prove both directions).

### DEFECT-2 (MINOR): JA same-shape, partially supplied
JA's 6 required words ARE referenced by 6 `listen-and-choose` stage activities, so
stage prompt families exist; but one stage activity per word still yields
distinct_families=1 ≤ the `min_distinct_prompts: 2` cap unless a word has ≥2 stage
families. Same FIX card covers the JA audit.

## AXIS (b) STANDARDS — PASS WITH LEDGER GAP (MINOR)

- Repo conventions: commit shapes (fix/feat/docs/evidence), evidence dirs, RC
  scripts, publish-before-pin ordering, and the JA spurious-failure correction note
  are all conforming. Close row content matches the git/RC/CI record (all shas and
  sizes verified above).
- LEDGER GAP (real, worth a FIX card): the close row and commit trailers cite card
  id `FIX-M2-BANDLEAK-RU-001`, which has NO record in `state/task-state.json`,
  `tasks/ROADMAP.yaml`, or `state/notes/`. validate_handoff PASSES at HEAD (it only
  validates declared records), so this is not a validator break — but a published,
  code-shipping lane with no task-state record defeats ledger-vs-board reconciliation
  (the planner reconciles by commit evidence against task-state). The KANBAN.md row
  itself is unusually honest and complete (records the FAIL→correction, the blocker
  it resolves, and the CI run) — honest hygiene in substance, a record gap in form.
  Spawned FIX-LEDGER-BANDLEAK-001 (administrative backfill; ROADMAP + task-state +
  notes record pointing at the existing RC evidence, no evidence rewriting).

## Verdicts
- SPEC: PASS WITH DEFECTS (1 MAJOR: RU rung unearnable for real learners; 1 MINOR: JA same-shape supply thinness).
- STANDARDS: PASS WITH MINOR ledger gap (missing FIX-M2-BANDLEAK-RU-001 task-state/ROADMAP record).
- No revert warranted; the band leak is genuinely closed and the publish lane is clean.
