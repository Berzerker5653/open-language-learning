# FIX-M4-SUPPLY-JA-001 — JA pool wall: exactly-6/day floor and total novelty loss by month 4

Found by LEARNER-REVIEW-M4-001 (M4-D-001, blocker). Month-4 walk (days
91-120, chained from month 3): JA non-review new items were **exactly 6/day
on all 30 days** (180 total) and chained first-seen TEXTS were **32 total,
zero on 27/30 days** (only d107/111/116 had any: 10/10/12). RU held
9-10/day. This is the M2 starvation lesson returning on the JA side, one
month after M3's 10→9→6 taper warning.

## Scope

1. RCA the exactly-6/day mechanics: is 6 a hard introduction cap, or the
   pool exhaust plateau? Where does the JA frontier sit after 120 days
   (units introduced vs pool size, band ladder)? Sim corpus + pack census.
2. Pool depth work: expand the JA introduction pool (path units + lesson
   content) so month 5+ has real new content at the learner's band; provenance
   per AGENTS.md research discipline. Mirror the FIX-M2-SUPPLY-RU-001 recipe
   (engine fix + supply verification walk 30/30 days at target/day).
3. 30-day verification walk chained from the M4 state
   (`~/.hermes/sim-chains/lts-m4/ja-data` — profile
   `prof-eb071f16-c8aa-4fea-b49f-ab4c6c7736f0`, `--from-day 121
   --profile-id`, practice>0 sanity mandatory): new non-review/day back to
   the 8-10 band AND textnew > 0 on >=25/30 days.
4. RU watch (from M4 §1): RU tail-week textnew decay 14→4→5→5→3→15 — report
   the RU pool horizon in the RCA even if RU needs no fix yet.

## Boundaries

Pack/content + sim evidence; engine touch only if the cap itself is the
defect (then ADR + tests re-pinned not weakened). No product regressions;
gates under state/evidence/FIX-M4-SUPPLY-JA-001/.

Evidence: `state/evidence/LEARNER-REVIEW-M4-001/` (exp-metrics.json,
experience-review.md §1, defect-ledger.md M4-D-001, raw logs).

## STATUS BLOCK — CLEARED (run 2, 2026-11-29): CARD CLOSED

Walk `lts-m4supplyja-walk` completed 30/30 days; measurement, gates, and
evidence all landed (see state/evidence/FIX-M4-SUPPLY-JA-001/: gates.log,
rca.md, sim/exp-metrics.json). ACCEPTANCE PASS: non-review new 10/day on
30/30 days (8-10 band), textnew 576 total with 30/30 days >0, modality
shape {(4,10)}, locked path 747->561 at d121. Nothing to resume.

## RCA findings (run 1, all measured, fidelity gate PASSED first)

1. Parser fidelity: `m4_helpers.py selfcheck` reproduced M3 official
   window_61_90 EXACTLY (ru 452/293, ja 246/262) before any number trusted.
2. The exactly-6/day is the planner modality-cap floor: new-plan items per
   day <= `max_per_modality(3) x distinct modalities in the progression
   stream`. JA's stream carries EXACTLY 2 modalities (recall-meaning +
   comprehension-listening) on 30/30 days (shape set {(2,6)}); RU carries 4
   (+production-writing, orthographic-encoding from the SENTENCE stream) and
   time-binds at 9-10. Not a hard cap constant; a structural clamp.
3. JA's sentence/orth progression streams are EMPTY because the unit
   frontier is frozen: locked path units 747/819 since d63 (RU: 158/823
   since d33). The 6/day items are cross-modal restatements of old words —
   hence textnew 0 on 27/30 days while new-item counts keep ticking.
4. Ladder audit (m2probe replay of the REAL M4 JA evidence DB against the
   engine's derive + goal_derived_state): 46 hard goal->goal edges;
   ONLY 3 satisfied at d120; ALL 43 unsatisfied are Unseen bottlenecks —
   zero-evidence concepts (m2probe dump: scratch/m4ja/m2probe-ja-d120.txt;
   zero edges "evidenced but below threshold"). The climb froze at depth
   ~2-3 of a serial ~46-rung chain inside 120 days: JA required_concepts
   are band-exclusive deep words, so every rung needs its own deep words
   drilled INDEPENDENT after its units unlock (paced promotion) — weeks per
   rung, and the pool wall hits first. The ladder is statically climbable
   (scripts/check-goal-ladder-reachability.py PASSes the pre-fix tree — it
   has a zero-evidence-path check for the strictly-dead variant) but
   EMPIRICALLY unclimbable: RU's shipped ladder sidesteps this by
   anchoring ALL on-ramp/a1/a2/b1 hard-edge targets to 4 shared everyday
   words (measured: RU edges ('a1','recall-meaning','shared')=26,
   ('a2',*)=20, ('b1',*)=36; b2 targets stay deep per 630c685e).
5. JA anchors chosen by measurement (d120 evidence DB): the most-drilled
   words claimed by UNLOCKED units, each already Independent/Retained on
   recall-meaning AND comprehension-listening with >=2 prompt families:
   `ja.lex.time.ashita` (11 unit refs), `ja.lex.objects.basu` (7),
   `ja.lex.greetings.ohayou-gozaimasu` (6), `ja.lex.greetings.konbanwa` (3).
   (Listening edges need listening-capable anchors — all four have
   35-48 listening events.) Mirrors the RU anchor pattern exactly.
6. RU pool horizon (scope 4): RU reservoir = 665 unlocked units; its
   tail-week textnew decay 14,4,5,5,3,15 (d114-119) + M3 tail shows the
   unlocked-band reservoir depleting around month 5-6; RU b2+ band (158
   locked units incl. capstones) is gated deep, same as JA keeps b2 deep.
   Quantified horizon table deferred to the evidence commit (step R5).

## Fix (this card, pack data + tooling only — engine untouched)

- `languages/ja-JP/curriculum/goals.yaml`: required_concepts of the
  unsatisfied hard-edge TARGET goals in bands on-ramp/a1/a2/b1 re-anchored
  to the 4 anchor words (RU pattern; b2+ targets stay band-appropriate per
  630c685e). Rewrite report: `state/evidence/FIX-M4-SUPPLY-JA-001/`
  (goal-band-rewrite shape of FIX-M2-SUPPLY-RU-001).
- `languages/ja-JP/manifest.yaml` 0.4.6 -> 0.4.7.
- `scripts/check-goal-ladder-reachability.py` NEW: static least-fixed-point
  guard for the strictly-dead rung class (self-test + ru/ja green);
  follow-up candidate: chain-depth heuristic for the empirical-freeze class.

## Numbered resume recipe (next run)

R1. Check walk: `systemctl --user is-active lts-m4supplyja-walk`; journal
    per-day lines `day N (...) {...} Xs`. Walk data dir:
    `~/.hermes/cache/scratch/m4ja/walk/ja-data` (COPY of the M4 chain —
    snapshot `packs/org.openlanguage.ja-jp.reference/0.4.7` hardlinked from
    M4 0.4.6 with goals.yaml+manifest refreshed; profiles.db install +
    selection rows moved 0.4.6->0.4.7; `current` file = 0.4.7). M4 dir
    never mutated. Answer keys: copied from M4 sim dir.
R2. Walk = `PATH=/usr/sbin:$PATH python3 scripts/sim_month1.py --pack ja
    --days 150 --from-day 121 --profile-id
    prof-eb071f16-c8aa-4fea-b49f-ab4c6c7736f0 --out
    state/evidence/FIX-M4-SUPPLY-JA-001/sim` with `LTS_SIM_DATA=<walk data>`;
    resumable (per-day logs skip existing).
R3. Sanity (MANDATORY): practice>0 all 30 days; 0 errored calls; day121
    unlocked-count jump (path locked should drop by ~700).
R4. Measure with m4_helpers functions (parser identity! import them) over
    chain raw-seed(1-120 from M4 dir, copied) + raw(121-150): first
    reproduce M4 official 91-120 numbers through the new chain layout, then
    report window 121-150. ACCEPTANCE: non-review new/day in the 8-10 band
    AND textnew>0 on >=25/30 days. Also unlock transitions + modality
    shape (expect {(4,9),(4,10)}).
R5. Gates + evidence: rca.md (this file's findings + RU horizon table),
    goal-band-rewrite-report.json, guard runs (self-test/ru/ja), m2probe
    before dump (regenerate per §STATUS if gone), gates.log. No ASR needed:
    zero media rows touched (state that in gates.log).
R6. Ledger: task-state flip + one ledger commit
    `validate_handoff --require-explicit-ledger-records` green, board
    complete with shas + acceptance numbers.
