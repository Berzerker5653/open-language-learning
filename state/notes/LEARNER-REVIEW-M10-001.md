# LEARNER-REVIEW-M10-001 — audit the Month-10 learner experience (days 271-300, RU + JA)

Same frozen contract as LEARNER-REVIEW-M1..M9-001 (read
state/notes/LEARNER-REVIEW-M1-001.md first; it is the contract). Chained
from the M9 card per the owner's per-month program.

## M9-informed focus (defect distribution carried forward, 2026-11-30)

- **REPUBLISH-WINDOW CONFIRMATION is the headline if the owner-gated
  republish has landed by then**: FIX-M3-CONTENT-RU-002 (allowlist program
  complete, repo 9be22007), FIX-M7-CONTENT-JA-001 (repo e4997dd7) and
  FIX-M8-CONTENT-JA-001 (repo 95026717) all shipped repo-side on
  2026-11-30 — if the published archives carry them, PROVE the exact
  strings gone from served bytes (all rows individually: хо́лодное, короче́,
  слаще́, тяжелее́, еще́, в ку́хне, хорошее утро + addendum-4 surfaces;
  かふく; のうほうしょ/とうか/ほけんじょう/きょうふきん/さげん/きお
  truncations + the M9-D-003..018 surfaces). If NOT yet republished,
  re-count exposure as a 7th month and re-assert the queue position.
- **New M9 row batches to re-count if unshipped**: the M9 defect-ledger
  RU stress rows (M9-D-001/002) + 16 JA rows (M9-D-003..018 — reading/
  non-word/collocation + the missing-。 generator class M9-D-015).
  Fix lanes follow the usual FIX-M10 content card ceremony (may already
  exist as children — check the board first).
- **Pool-depth audit follow-through (R-15/R-18 ESCALATED at M9)**: RU
  textnew 533 < 550 floor; JA troughs 0/0/1/1 below the 2-3 band with the
  nonreview queue itself throttling 6-8/day days 266-270. POOL-DEPTH-
  AUDIT-001 owns the diagnosis; M10 reports supply numbers against its
  outcome (fresh supply landed? does textnew recover above 550?).
- **ja strip first max_run 2** (politeness-basics) — confirm still ≤2 and
  not a repeat class. RU strip 8th window.
- **R-16 RU side**: ru.orth.cyrillic.z repeated 27x (rising); M10 records
  the trend + the gate-vs-RU-tile-mastery read if POOL/curriculum lane
  produced one. JA gate confirmed working (max 2x) — keep the number
  reported monthly.
- **R-6/R-10 owner ruling still pending** — served-unit share four times
  quantified: 0.9/0.8/1.1/0.6%.
- **MANDATORY adjudication rule unchanged (M4-D-012/M5-D-007)** with the
  M8 rubric (M9: 1/28 FP, and the one FP was a grammar claim with a wrong
  government rule — re-check case-government claims against ru.wiktionary
  declension tables before the ledger): (1) RU stress claims cite the
  table placement number for the served surface (lookup on the EXACT served
  bytes — NFD vs NFC matters); (2) JA claims quote the jmdict entry for
  BOTH surfaces; (3) absent-string claims auto-FP.
- Carries: R-1..R-18 manifest updates (R-15/R-18 in ESCALATED state),
  R-12 owner judgment, owner-intent pairs (D-013/M3-D-006/M4-D-007).

## Method

Sim days 271-300 chained from `~/.hermes/sim-chains/lts-m9/{ru,ja}-data`
(copy to fresh lts-m10 dir, never mutate lts-m9; `scripts/sim_month1.py
--from-day 271 --profile-id <id>` MANDATORY flags; practice>0 sanity).
Profiles: RU `prof-1a922f83-a38e-4360-9936-05209a85d478`, JA
`prof-eb071f16-c8aa-4fea-b49f-ab4c6c7736f0`. Fidelity selfcheck of the
month's helper on the M9 official logs (state/evidence/LEARNER-REVIEW-
M9-001/sim/raw window_241_270 per-day arrays) before trusting any number.
Pack verification vs HEAD byte-identity acceptable INSTEAD of reinstall
(see M9 RUN 1 note) ONLY if the tree shows no pack-content commits after
the chain refresh — otherwise reinstall per M1-M8 method. Mech pass 100%,
per-chunk fresh-context verdicts (ja/ru disjoint lanes, INCREMENTAL
per-chunk verdict writes — a 21-chunk lane that batched its writes died
mid-loop in M9 RUN 2), keys_proof granularity (day, contentId, modality),
offer-strip + drill metrics pass-3.

## Acceptance

Same six bullets as M1-M9 (sim logs 271-300 both packs; mech pass 100%;
per-chunk verdicts; defect ledger with dispositions; residual manifest +
LEARNER-REVIEW-M11-001 created with this contract; gates.log under
state/evidence/LEARNER-REVIEW-M10-001/). ASR tail on omarchy CPU lane
~/lts-qa per M9 recipe (md5-gate qa-asr.py vs repo HEAD, pilot-20 first,
verify landed-row count within minutes — never wait on a CHAIN_DONE
marker alone).

## Budget note (M9 lesson)

RUN 1 hit the 80-iteration cap after banking walk+metrics+exposure+ASR-
queue; RUN 2 finished adjudication+pass-3+cards+tail. If running
single-run: budget the six pass-2 delegate lanes ~35 iterations and do
card ceremony via kanban_create tool (no CLI archaeology).

## RUN 1 STATUS (2026-11-30, board t_c6bf0d25 run 432) — IN FLIGHT

Chain + walk state (this run):
- Fresh chains `~/.hermes/sim-chains/lts-m10-{ru,ja}-data` (copies of
  lts-m9; lts-m9 never mutated). Pinned profiles present.
- RU pack TRUST GAP CLOSED MANUALLY: `install_pack` from HEAD FAILS —
  HEAD ru pack has **260 audio-addressable supply rows with no media
  manifest row** (ADR-0024 validator refuses the build; ru.lex.supply.*
  from CONTENT-SUPPLY-RU-001 c806b37f, audio lane not landed). Finding
  for the ledger: the published/HEAD ru pack is currently NOT
  app-installable — surface at close + FIX card candidate.
  => Chain RU pack hand-built: `packs/org.openlanguage.ru-ru.reference/
  0.5.5` replaced by rsync of HEAD dev tree text (diff -rq excl. media
  empty) + hardlinked existing media; old M9 bytes kept at `0.5.5.m9-bak`.
  Serve-time walk exercises text modality fully (supply rows DO appear in
  plan/practice/lesson from day 271; practice 40/day); supply-row audio
  simply absent (ASR ids unaffected — manifest-driven).
- JA chain pack via engine install_pack with the MAIN-TREE binary:
  0.4.13 installed green (91 s) — tree media/manifest.jsonl carries the
  425-row CONTENT-SUPPLY-JA-001 audio merge (uncommitted, wavs verified
  on disk). DEVIATION, state in gates.log: JA chain = HEAD pack +
  uncommitted audio-merge rows (text byte-identical to HEAD, verified
  diff -rq). HEAD-only install FAILS for the same ADR-0024 reason (425).
- Walk days 271-300 both packs launched as systemd-run units
  `lts-m10-walk-{ru,ja}` (~40 s/day, ETA ~20 min; resumable — per-day
  logs never redone). Verify after: 30 raw files/pack in
  sim/raw/, practice=40/day sanity, unit inactive.
  NEXT BURST: if units active, read journal (`journalctl --user -u
  lts-m10-walk-ru --since today | tail`) and do NOT restart walks.
- FIDELITY GATE PASS (m10_helpers selfcheck reproduced M9 official
  window_241_270 per-day arrays EXACTLY: ru 533/291, ja 469/282).
- sim/raw-seed = M9 raw-seed + M9 raw (days 1-270, 540 files).
- Tools cloned+re-keyed to 271-300: state/evidence/LEARNER-REVIEW-M10-
  001/tools/m10_{helpers,exposure,keys_proof,exp_extra,r6,chunker,
  attribution,lookup}.py; exposure CARDS re-scoped (FIX-M3/M7/M8-JA now
  ZERO-proofs vs HEAD chain; M9-D-001..018 surfaces = exposure month 2).

REMAINING RECIPE (run 2):
1. After walks green: mech pass (copy M9 mech-pass command shape from
   state/evidence/LEARNER-REVIEW-M9-001/mech-pass/ + gates.log),
   keys-proof, exposure, exp-metrics, exp-extra, r6, attribution (orth
   tiles + ja strip), drill repetition, offer strip.
2. `python3 scripts/sim_month1.py --build-worklist --out
   state/evidence/LEARNER-REVIEW-M10-001/sim` then m10_chunker.py.
3. Pass-2: fresh-context delegate lanes over chunks (ja/ru disjoint),
   INCREMENTAL per-chunk verdict writes; rubric at
   state/evidence/LEARNER-REVIEW-M9-001/review/PASS2-RUBRIC.md (copy to
   M10 review/, fix paths).
4. Adjudication per M8 rubric + M4-D-012/M5-D-007 rule (check declension
   tables before case claims; EXACT served bytes NFC/NFD); defect
   ledger M10-D-001+ (check FIX queue dupes first — M9-D rows already
   queued are NON-rows); experience-review (POOL-DEPTH-AUDIT-001
   follow-through: RU textnew vs 550 floor after CONTENT-SUPPLY-RU
   supply landed? JA troughs?; ja strip max_run; orth.z trend; R-6
   5th quantification); residual-uncertainty R-1..R-18.
5. ASR tail on omarchy ~/lts-qa (m9 recipe: md5-gate qa-asr.py 9b02b51c
   == repo HEAD (re-measure), rsync media trees + ids, CUDA_VISIBLE_
   DEVICES='' , pilot-20, verify landed rows within minutes). ids from
   m10_helpers.py asr-ids.
6. Cards: FIX cards for new rows (check board first), LEARNER-REVIEW-
   M11-001 contract, gates.log, validate_handoff, task-state flip
   (active_task currently CONTENT-SUPPLY-RU-001 — check at close),
   ledger commit, push, kanban_complete.

PROGRESS AT RUN-432 CAP: walks still running, ru through day 278, ja
through 276 (of 300). Raw logs are per-day resumable — a successor must
NOT relaunch units if `systemctl --user is-active lts-m10-walk-{ru,ja}`
says active (wait instead; ~30 s/day). Once 30+30 raw files exist and
units are inactive, continue at RECIPE step 1.

## TAKEOVER-2 STATUS (2026-12-03, board t_0296c494) — NEAR COMPLETE

RESUME MAP for the closing run (everything else is DONE and committed):
1. DONE: walks complete (60 raw, units inactive); all step-1/2 artifacts
   committed (252cbb03); sim/raw-seed left OUT of git (474 MB byte-dup of
   tracked M9 trees; README in dir).
2. DONE: pass-2 150/150 verdict files (bc45a93a). Lanes R1-R4/J1-J3,
   controller-verified structurally (3587 lines, numbers match chunks,
   quote-verbatim programmatic). 43 fix claims, 547 KL.
3. DONE: ASR tail — had ALREADY LANDED from run-432 (omarchy ~/lts-m10,
   CHAIN_DONE_M10): ru 1413/1413 ok (100.0%), ja 1400/1486 ok (94.2%;
   68 ratio-flags + 18 duration-suspects). Rows pulled to sim/. md5 gate
   9b02b51c... == repo HEAD. The ja summary-print KeyError('ratio') is
   the known cosmetic post-print (M9 record) — data intact.
4. DONE: republish-window proof (headline). Published 0.5.6/0.4.13
   sha-verified + text-compared: ALL 957 ru / 992 ja text files
   byte-identical to HEAD (scratch m10_head_vs_published.json — copy to
   evidence before final commit). => published served bytes == HEAD ==
   chain walk bytes; sim exposure IS the published-archive proof.
   RESULT: FIX-M3 addendum-4 rows NOT cleared (13 surfaces bleed in
   0.5.6; sidecar/allowlist both lack them — grep-verified); M9-D rows
   not fixed pre-republish so they ride the new archives
   (れいしゅうしょを, とうきょとどけ, ぐちょう, がんこう,ほうもんしょ,
   いんかんしょう, がんかじょう, ちゅうおみまい, со́звон live; the rest
   ZERO). FIX-M7/M8-JA + FIX-M5/M6-JA surfaces: ZERO. Full table goes in
   defect-ledger.md (class sections C1/C2 — already drafted below in the
   pending ledger commit).
5. REMAINING: defect-ledger.md M10-D-001..040 + classes (39 JA new rows,
   1 RU new row е́щё; NON-rows: とうきょとどけ×2 = M9-D-016/017, шире́ =
   M3 comparative-dispute), experience-review.md, residual-uncertainty.md
   (R-15 recovered 591>550, R-18 recovered, ja strip GREEN max_run 1,
   ru strip back to 2 = watch, R-6 5th quant 0.6%), gates.log, M11
   contract (state/notes/LEARNER-REVIEW-M11-001.md), task-state flip,
   validate_handoff, ledger commit, push, FIX cards + M11 board card,
   kanban_complete.
Key numbers already computed (all in committed sim/ artifacts): RU
textnew 591 (floor recovered), ja 527 troughs min 6, nonreview ru 9-10/
ja 10/30d zero starvation; offer strip ru 16u max_run 2
(personal-details-07), ja 29u max_run 1 GREEN; drills 30x class both;
orth.z 24x down from 27; repeat_items_gt2 ru 12 / ja 6; mech ru 92/150
ja 12/18 coverage 100%; keys-proof CLEAN ru 2248 / ja 1934.


## CLOSED (2026-12-03, takeover-2 t_0296c494, this commit)

All six acceptance bullets verified. Pass-2 150/150 (bc45a93a);
adjudication 40 rows M10-D-001..040 / FP 0/43 (defect-ledger.md, C1-C4);
experience-review + residual R-1..R-20 shipped; ASR tail verified
row-counts (ru 100.0% / ja 94.2%); M11 contract in
state/notes/LEARNER-REVIEW-M11-001.md + ROADMAP/task-state; gates.log
close section appended. Raw publish-text-diff copied to
sim/published-text-diff-raw.json. validate_handoff PASSED. FIX cards +
M11 board card ids in kanban_complete metadata / gates.log KANBAN row.
