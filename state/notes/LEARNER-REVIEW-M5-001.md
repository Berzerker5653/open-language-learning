# LEARNER-REVIEW-M5-001 — audit the Month-5 learner experience (days 121-150, RU + JA)

Same frozen contract as LEARNER-REVIEW-M1/M2/M3/M4-001 (read
state/notes/LEARNER-REVIEW-M1-001.md first; it is the contract). Chained from
the M4 card per the owner's per-month program.

## M4-informed focus (defect distribution carried forward, 2026-11-29)

- **If FIX-M4-SUPPLY-JA-001 has NOT shipped, JA months 5+ are starved by
  construction** — measure JA supply first (same first-move as M4) and
  annotate the audit's JA coverage bound (R-14: verdicts speak only for the
  served slice).
- **RU pool horizon**: RU held 9-10/day (293) but tail-week textnew decayed
  14→4→5→5→3→15 — RU is ~1 month behind JA on the same wall; measure first.
- Re-verify before the content audit: FIX-M4-SUPPLY-JA-001 (blocker),
  FIX-M3-REVIEW-QUEUE-001 (pinned strip + due growth, now 3 windows),
  FIX-M3-CONTENT-RU-002 (156-entry allowlist — M4 proved 4 of its tokens are
  served at scale with audio, one inside an already re-baked WAV row).
- **MANDATORY adjudication rule (M4-D-012)**: every fresh-lane RU stress fix
  claim passes the `check-ru-stress-paradigm.py` table + served-string grep +
  an external dictionary spot-check BEFORE the ledger. Lane raw files stay
  untouched; adjudication lives in tally.json.
- Carries: D-013/M3-D-006/M4-D-007 (owner-intent pairs), R-6/R-10 (JA surface
  policy, now with served counts), R-9 owner visual pass, R-1..R-14 manifest.
- ASR posture unchanged (large-v3-turbo judge, ALWAYS `CUDA_VISIBLE_DEVICES=''`).

## Method

Sim days 121-150 chained from the M4 state
(`~/.hermes/sim-chains/lts-m4/{ru,ja}-data`; `scripts/sim_month1.py
--from-day 121 --profile-id <id>` — profile-id flag + practice>0 sanity are
MANDATORY; copy chain state into a fresh lts-m5 chain dir, never mutate the
M4 one). Profiles: RU `prof-1a922f83-a38e-4360-9936-05209a85d478`, JA
`prof-eb071f16-c8aa-4fea-b49f-ab4c6c7736f0`. Raw logs chained 1-150;
worklist days 121-150; days 1-120 are seed. Fidelity selfcheck of the month's
helper on the M4 official logs before trusting any number. Mech pass before
reviewer lanes; fresh-eyeball per-chunk verdicts ja/ru separate lanes with
disjoint file sets. Offer-strip + drill-repetition metrics standing pass-3.

## Acceptance

Same six bullets as M1-M4 (sim logs 121-150 both packs; mech pass 100%;
per-chunk fresh-context verdicts; defect ledger with dispositions; residual
manifest + M6 card created; gates.log under
state/evidence/LEARNER-REVIEW-M5-001/).

## RUN 1 STATUS BLOCK (2026-11-29 ~11:35-12:35, board t_851b43f5) — banked in f04691aa

DONE+COMMITTED: fresh chain `~/.hermes/sim-chains/lts-m5/{ru,ja}-data` (copy of
lts-m5 never touches lts-m4; RU pack rsync-refreshed in 0.5.3/, JA installed as
NEW dir 0.4.7/ + `current` file updated — the ja pack dir layout is
`<packid>/<version>/` + a `current` FILE containing the version string); engine
rebuilt at HEAD (`cargo build --bin lts-serve --features serve` — the feature
flag is required). Walk units `lts-m5-sim-{ru,ja}` COMPLETED days 121-150 both
packs (60 logs, practice 39-40/day, 0 errored calls, smoke on throwaway copy
first). Fidelity gate PASS exact-vs-M4-official BEFORE any number
(`tools/m5_helpers.py selfcheck`). Worklists built (ru 3010 / ja 2395). Mech
pass 100% coverage — failures ONLY the known key-rotation tooling classes
(ru 287 = key-conflict 142 + shape-drift 142 + keys-file-mismatch 3; ja 200 =
96+96+8) and `tools/m5_keys_proof.py` proves occurrence-clean: 3946/3946 graded
submits, v1 (never-ended-uncorrect) + v2 (wrong-text-accepted) zero violations.
NOTE: keys_proof granularity MUST be (day, contentId, modality) — sessions
split sid/sid+k/sid+b within one attempt (first-pass grouping gave 594/508
false violations). `tools/m5_exp_extra.py` + `tools/m5_chunker.py` ready.

HEADLINE MEASUREMENTS (contract's first moves, all fidelity-gated):
1. JA SUPPLY FIXED (FIX-M4-SUPPLY-JA-001 verified): non-review plan-new 300,
   textnew 576, 30/30 days novelty, max_starve_run 0 (M4: flat 6/day, textnew
   32, zero 27/30). R-14 coverage bound no longer needed for supply claims.
2. RU HOLDS: 287 non-review, 30/30 days, textnew 507 (M4 652 — tail decay
   continues, pool-horizon watch stays open, not starved).
3. FIX-M3-REVIEW-QUEUE-001 verified (3rd+ window = M5 now): offer strip 16 ru
   / 26 ja unique units, max consecutive run 1 (was pinned 1 unit 30/30);
   total_due 476->588 / 552->630 (was 4021->4472 double-count).
4. FIX-M3-CONTENT-RU-002 still open: 4 of 93 allowlist tokens served in window
   (запча́сть 3d, короче́ 2d, шире́ 2d, слаще́ 1d) — lesson_plan surface only,
   NO practice-item/audio-scale serving (down from M4). Zalizniak table
   adjudication: all 4 TABLE-CONFLICT but table placement for запчасть is
   [[6]] = acute after consonant с = IMPOSSIBLE -> table-side build bug
   suspected (source row `за̀пча́сть ж 8e` dual-accent+grave); external
   dictionary spot-check PENDING before any ledger claim on these 4.

REMAINING RECIPE (run 2):
1. Pass-2: `python3 state/evidence/LEARNER-REVIEW-M5-001/tools/m5_chunker.py`
   (needs committed worklist.json — already in f04691aa); copy M4 rubric
   verbatim from `state/evidence/LEARNER-REVIEW-M4-001/review/PASS2-RUBRIC.md`
   to review/PASS2-RUBRIC.md; delegate_task lanes, ru and ja separate, DISJOINT
   chunk sets (~9 lanes), verdicts -> review/verdicts/, merge gap-free ->
   review/tally.json. EVERY ru stress claim then M4-D-012 controller
   adjudication: check-ru-stress-paradigm table (`tools/stress_adjudicate.py`
   + the positions-scheme validation: placement = 1-based index of stressed
   char in stripped base, verified vs вода[[4]] город[[2]]) + served-string
   grep + external dict spot-check, BEFORE ledger. Table is NOT infallible —
   запчасть [[6]] precedent: impossible placement = table bug, not content bug.
2. ASR: ids staged `sim/asr-ids-{ru,ja}.txt` (1008 ru / 916 ja); wav file lists
   in `~/.hermes/cache/scratch/m5-asr-files-{ru,ja}.txt` (all 1924 verified
   present). omarchy lane: `~/lts-qa/lts-m5/{scripts,languages}` — scripts/qa-
   asr.py md5 MUST equal repo (repo 19dafbfc3070ae069344815c6e37a5d0; stale
   copies silently re-fail good audio); media NOT yet synced (355M ru + 377M
   ja — rsync the 1924-file list, not whole dirs); pilot 20 ids first (landed
   rows = evidence), then full: `/home/aih/lts-qa/.venv/bin/python scripts/
   qa-asr.py --pack languages/ru-RU --model ~/.cache/lts-bench/ggml-large-
   v3-turbo.bin --whisper ~/lts-qa/whisper-gate.sh --lang ru --workers 8
   --ids <file> --out asr-ru.jsonl` (ja: same with --lang ja; verify pykakasi
   in that venv FIRST — old ~/.venvs/lts-qa is gone on omarchy). Merge jsonls
   back to evidence dir as asr-{ru,ja}.jsonl.
3. Pass-3: `python3 tools/m5_exp_extra.py` (already run once — rerun after any
   log changes), write experience-review.md (novelty chain, offer strip,
   drill repeats max 30d contrast items still; path 823/158 ru 819/561 ja).
4. Ledger M5-D-001.. with dispositions (carries: RU pool horizon watch, allowlist
   queue evidence incl. the table-bug finding, drill-repeat known-limit,
   D-013/M3-D-006/M4-D-007 owner-intent pairs, R-6/R-10 ja surface policy,
   R-9 owner visual pass); residual manifest; create LEARNER-REVIEW-M6-001
   (days 151-180, same contract chained from lts-m5); gates.log; ledger
   ceremony (ROADMAP/task-state/KANBAN); stage only explicit paths; commit.

## RUN 2 STATUS BLOCK (2026-11-29 ~14:00-17:00, board t_851b43f5)

DONE+COMMITTED:
- PASS-2 (e3e7a13d): 89/89 verdict files gap-free (ru 1289 / ja 835 items;
  ok 1693 / fix 40 / known-limit 391). `review/tally.json` +
  `review/EXTERNAL-SPOTCHECK.md` carry the M4-D-012 controller adjudication.
  HEADLINE: vendored `scripts/data/ru-stress-paradigm.json.gz` positions scheme
  CONFIRMED CORRUPT (вода=[[4]] impossible) — do NOT use the table for any
  adjudication until rebuilt (FIX-RU-STRESS-TABLE-001 candidate, ledger M5-D).
  RU lane fix claims: 12 valid / 6 FALSE-POSITIVE / 12 annotation-only (rubric
  label misclassifications) / 1 open-low-conf (обслуживать) — FP rate 18/31.
  All served-flagged forms lesson_plan-only; zero audio overlap w/ asr-ids.
- PASS-3: `experience-review.md` written; m5_exp_extra.py rerun (logs unchanged).
- ASR PILOT: 20/20 ru pilot rows landed/passed on omarchy (md5-gate re-checked
  9b02b51c vs repo HEAD; pykakasi verified in ~/lts-qa/.venv).
RUNNING (do NOT duplicate): omarchy `~/lts-qa/lts-m5` chain
`nohup bash -c qa-asr(ru 1008) then qa-asr(ja 916)` launched ~2026-11-29 16:5x
local, CUDA_VISIBLE_DEVICES='' per gaming posture, expected logs asr-{ru,ja}-full.log,
outputs ~/lts-qa/lts-m5/asr-{ru,ja}.jsonl, DONE marker `M5-ASR-DONE` in
full-chain.log. Monitor: `ssh omarchy pgrep -f qa-asr.py` + jsonl line counts.
REMAINING RECIPE (run 3 — short):
1. Wait for M5-ASR-DONE (expect 1008 + 916 rows; audit summary line in each
   *-full.log). scp asr-{ru,ja}.jsonl to state/evidence/LEARNER-REVIEW-M5-001/sim/.
2. Residual manifest R-1..R-18 (R-15 pool horizon watch open, R-16 on-ramp
   label mix, + table-corruption R-n); ledger M5-D-001.. with dispositions;
   gates.log under state/evidence/LEARNER-REVIEW-M5-001/ (walk/mech/keys/
   fidelity/pass2 numbers + ASR numbers).
3. Create LEARNER-REVIEW-M6-001 (days 151-180, chain from ~/.hermes/sim-chains/
   lts-m5/{ru,ja}-data, same contract shape, M5-informed first moves: table
   rebuild card decision, RU pool horizon, JA sawtooth watch).
4. Ledger ceremony: ROADMAP card + task-state done w/ evidence paths + KANBAN
   row; `python3 tools/validate_handoff.py --require-explicit-ledger-records`;
   commit; kanban_complete (no publish/tag — HARD STOP unchanged).
