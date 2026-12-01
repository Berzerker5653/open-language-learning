# LEARNER-REVIEW-M7-001 — audit the Month-7 learner experience (days 181-210, RU + JA)

Same frozen contract as LEARNER-REVIEW-M1..M6-001 (read
state/notes/LEARNER-REVIEW-M1-001.md first; it is the contract). Chained from
the M6 card per the owner's per-month program.

## M6-informed focus (defect distribution carried forward, 2026-11-29)

- **Fix-queue pressure is the story**: FIX-M3-CONTENT-RU-002 (now carrying
  12 M5 rows + 8 new M6 stress/register rows, запчасть RETIRED as norm-correct)
  and FIX-M5-CONTENT-JA-001 (9 rows) + FIX-M6-CONTENT-JA-001 (14 rows, incl.
  P1-register しな) are all still `ready`/unshipped. Before the content audit:
  for each shipped card, prove its exact strings gone from served text; for
  each unshipped card, re-count served-day exposure (M6: JA 9/9 strings still
  served; RU new stress rows 8 served lesson_plan-only, zero audio overlap).
- **RU pool horizon (R-15) rebaselined**: textnew recovered 507→729 via 146
  new contentIds (shopping/sent.a2/b1/timeplans/nature/stories202611). Watch
  whether M7 stays >= ~600 without a new supply batch; escalate to pool-depth
  audit if it drops back under ~550 or any zero-ish day runs appear. Path
  locks static 823/158 (ru) / 819/561 (ja) since M3 — carried known-limit.
- **JA sawtooth (R-18)**: troughs stable 2-4/day (supply flat 10/day);
  escalate only if troughs deepen.
- Re-confirm FIX-M3-REVIEW-QUEUE-001 (5th window, cheap — 4 green windows
  already) and drill ceilings (RU 30x, JA 15x).
- **R-6/R-10 owner decision is now quantified**: 20/738 served ja text units
  (2.7%) carry all-hiragana loanword surfaces; lane verdicts park ~67
  known-limit items/month on this question. If the owner rules katakana, an
  M7 addendum batch is required; if hiragana, the M6 JA cluster of 414-class
  items stays parked.
- MANDATORY adjudication rule unchanged (M4-D-012 hardened by M5-D-007,
  re-proven M6: raw-lane FP 5/31=16%): served-string grep + external
  dictionaries before the ledger; rebuilt stress table is corroboration.
  FP class to guard: lane quotes a string that contradicts the raw served
  bytes (M6: 2/5 FPs).
- Carries: R-1..R-18 manifest updates, R-12 owner review-budget judgment,
  R-16 on-ramp labels, owner-intent pairs (D-013/M3-D-006/M4-D-007).
- ASR posture unchanged (large-v3-turbo judge, ALWAYS `CUDA_VISIBLE_DEVICES=''`;
  omarchy CPU lane ~/lts-qa; md5-gate qa-asr.py vs repo HEAD; pilot-20;
  sync tmp/jmdict/ alongside or 1 ja row check-errors).

## Method

Sim days 181-210 chained from `~/.hermes/sim-chains/lts-m6/{ru,ja}-data`
(copy to fresh lts-m7 dir, never mutate lts-m6; `scripts/sim_month1.py
--from-day 181 --profile-id <id>` MANDATORY flags; practice>0 sanity).
Profiles: RU `prof-1a922f83-a38e-4360-9936-05209a85d478`, JA
`prof-eb071f16-c8aa-4fea-b49f-ab4c6c7736f0`. Fidelity selfcheck of the month's
helper on the M6 official logs (state/evidence/LEARNER-REVIEW-M6-001/sim/raw,
window_151_180 per-day arrays) before trusting any number. Mech pass 100%,
per-chunk fresh-context verdicts (ja/ru disjoint lanes), keys_proof
granularity (day, contentId, modality), offer-strip + drill metrics pass-3.

## Acceptance

Same six bullets as M1-M6 (sim logs 181-210 both packs; mech pass 100%;
per-chunk verdicts; defect ledger with dispositions; residual manifest +
LEARNER-REVIEW-M8-001 created with this contract; gates.log under
state/evidence/LEARNER-REVIEW-M7-001/).


## Run log

### Run 2 — 2026-11-29/30 (board t_c7e3cf45, attempt 2) — WALK+MECH+PASS-2+ADJUDICATION BANKED, ASR in flight
- Run-1 (compression death) banked: walk 181-210 both packs (raw logs + sim chain ~/.hermes/sim-chains/lts-m7), mech pass 100% coverage (ru 196/81, ja 96/28 classes = paired tooling noise), keys-proof, exposure/R-6 artifacts, 121 chunks. Fidelity selfcheck re-run THIS run: PASS (ru textnew 729 == M6 official, ja 476).
- Pass-2: 121 gap-free verdict files (12 fresh-context lanes, ru/ja disjoint): ru 1634 + ja 1238 = 2872 items; ok 2412 / fix 36 raw / known-limit 424.
- Controller adjudication COMPLETE: state/evidence/LEARNER-REVIEW-M7-001/review/EXTERNAL-SPOTCHECK.md + tally.json. 10 valid + 2 controller-found (холо́дное, ве́чером) / 14 FP (39%; stress claims contradicting the Zalizniak table = 7) / 10 known-limit. FIX-M6-CONTENT-JA-001 row `てんぽ` REJECTED as norm-correct 店舗 (jmdict) — that card's body must retire the row.
- Exposure (M7 served days): FIX-M5-CONTENT-JA-001 ALL 9 rows GONE (card shipped 490471f9; served-text proof; one residue: media/manifest row `ja.lex.film.appu` text `あっぷ` — repair note). FIX-M6-CONTENT-JA-001 (ready): 13/14 strings still served (しな P1-register 5 days). FIX-M3-CONTENT-RU-002: addendum-2 7/8 served; 6/12 M5 rows served; запчасть/короче́/шире́/слаще́ tokens served (R-7 class).
- Metrics: RU pool horizon textnew 703 (floor 550 HOLD, min-day 12, no zero runs — no escalation); JA sawtooth troughs min 3 (stable vs M6, no escalation); strip 5th window GREEN (ru 15 units/ja 27, max-consec 1); drills: ru 30x ceiling persists, JA max 6 (was 15) — JA-ONRAMP-KANA-DRILL-AGING-001 shipped mid-window.
- ASR: omarchy ~/lts-qa/lts-m7 md5-gated (qa-asr.py 9b02b51c… both sides), jmdict synced, PILOT 20/20 ok 0 check-errors, FULL CHAIN LAUNCHED (ru 1167 ids -> ja 1351 ids sequential, `run-full.sh`, setsid nohup, logs asr-ru-full.log / asr-ja-full.log; completion marker `CHAIN_DONE` in run-full.log).

### RESUME RECIPE (run 3)
1. `ssh omarchy "bash -lc 'tail -3 ~/lts-qa/lts-m7/run-full.log'"` — wait for `CHAIN_DONE` (ru ~1h, ja ~1.5h from 2026-11-30 00:2x MST). scp asr-ru.jsonl + asr-ja.jsonl into state/evidence/LEARNER-REVIEW-M7-001/sim/.
2. Double-audit any ru flags (re-gate the flagged ids into asr-ru-recheck.jsonl; stable = repair candidate, feed RU-ASR-REPAIR-001 if new stable garbles; advisory classes for ja per R-11).
3. Write defect-ledger.md (M7-D-001..N) from: adjudication (10+2 RU/JA content defects -> FIX cards or FIX-M3-CONTENT-RU-002 addendum-3; the かふく row + cold/вечер stresses join it), exposure table (above), metrics rows (pool 703 no-escalation, sawtooth stable, strip 5th green, drill ceilings), ASR rows, R-6/R-10 quantification (sim/r6-quantification.json), запчасть-class re-confirmations, lane-FP row.
4. residual-uncertainty.md R-1..R-18 updates; experience-review.md; LEARNER-REVIEW-M8-001.md contract + board card + ROADMAP/task-state entries (validator: optional_tasks pairing, active_task rules); gates.log.
5. `python3 tools/validate_handoff.py --require-explicit-ledger-records`, commit evidence (data-free), ledger commit, push, kanban_complete with tallies.

### Run 3 — 2026-11-30 (board t_c7e3cf45, attempt 3) — ASR RELAUNCHED + CONTROLLER ARTIFACTS BANKED
- Planner found run 2's ASR launch had FAILED at 00:03 (`run-full.sh` vs on-disk `m7_run_full.sh` — run-full.log held only 'No such file'; no whisper procs). Relaunched 03:41 with md5-gate re-verified (qa-asr.py 9b02b51c… both sides), `CUDA_VISIBLE_DEVICES=''`, pilot carried (20/20); LANDED-ROW verified immediately (32 rows/60s, 104/28min, 8 workers ~350% CPU). Throughput ~280/h matches M6. ETA ru ~08:20, ja ~15:15 MST.
- Banked THIS run (commit alongside): defect-ledger.md M7-D-001..015 (ASR rows M7-D-014/015 pending chain), residual-uncertainty.md R-1..R-18, experience-review.md, gates.log (launch-failure record + landed-row proof).
- Post-ship exposure RE-VERIFIED live: FIX-M6-CONTENT-JA-001 shipped mid-audit (13495364) — all 14 surfaces 0 live pack hits; てんぽ retirement comment posted (t_2c243164); addendum-3 rows posted to FIX-M3-CONTENT-RU-002 (t_fe3fdea1 comment 179).
- Ceremony: LEARNER-REVIEW-M8-001 contract (this file's successor) + board t_dd0f9cb6; FIX-M7-CONTENT-JA-001 (かふく/回復) board t_233bedf4; ROADMAP/task-state/optional_tasks inserts; validate_handoff --require-explicit-ledger-records PASSED.

### RESUME RECIPE (run 4 — ASR collect + close)
1. `ssh omarchy "bash -lc 'tail -3 ~/lts-qa/lts-m7/run-full.log; wc -l ~/lts-qa/lts-m7/asr-ru.jsonl ~/lts-qa/lts-m7/asr-ja.jsonl'"` — expect `RU_DONE <n>` (ETA ~08:20 MST) then `CHAIN_DONE` (ETA ~15:15). If a leg stalled (row count unchanged >30min, no whisper-cli procs): re-run the SAME qa-asr.py command leg (it RESUMES from the existing --out; settled rows skipped).
2. scp ~/lts-qa/lts-m7/asr-ru.jsonl + asr-ja.jsonl (+ pilot) into state/evidence/LEARNER-REVIEW-M7-001/sim/; sha256 both sides before/after.
3. Double-audit any RU flags (re-gate flagged ids -> asr-ru-recheck.jsonl; stable ratios = real garble candidates; new stable garbles -> RU-ASR-REPAIR-001-style follow-up card; advisory classes for ja per R-11). Recompute verdicts from stored {text,heard} before believing the flags.
4. Fill M7-D-014/015 rows in defect-ledger.md with real counts + sha256s; update the ledger totals header + gates.log ASR block (remove the deferred marker).
5. task-state: LEARNER-REVIEW-M7-001 -> done (attempts 3, notes with run summary, evidence = defect-ledger.md, residual-uncertainty.md, experience-review.md, gates.log, review/EXTERNAL-SPOTCHECK.md, sim/keys-proof.json); active_task stays null. Commit the task-state flip as a SEPARATE `ledger(LEARNER-REVIEW-M7-001)` commit; validate first.
6. Push (standing push-after-commit rule; gh auth via keyring caveat), kanban_complete t_c7e3cf45 with tallies + created_cards [t_dd0f9cb6, t_233bedf4].

### Run 4 — 2026-11-30 (board t_c7e3cf45, attempt 4) — CARD CLOSED
- ASR chain verified CHAIN_DONE live (RU_DONE 1167 / JA_DONE 1351); collected asr-ru/asr-ja/pilot jsonl+logs with sha256 byte-identity both sides; md5 gate re-verified (qa-asr.py 9b02b51c… == HEAD).
- Double-audit 6/6 RU flags STABLE (asr-ru-recheck.jsonl). Byte-identity proof: p18/p20/p21 omarchy wavs == manifest rows at ee01f4b5^ (chain snapshot predates RU-ASR-REPAIR-001 ship) -> explained recurrences (M7-D-016 verified-resolution), est prior disposition stands. NEW work: ru.sent.b1.u247 (garble 0.71 x2 — month-7's only new stable garble) + podarok-dlya-mamy.u002 (duration, same bytes M8 flagged) -> **RU-ASR-REPAIR-002** (t_791032be, board ready).
- JA advisory band 7.2% (97/1351, 0 check-errors) recorded M7-D-015 per owner JA-audio policy; ledger totals 0 blocker / 7 fix / 4 verified-resolution / 7 known-limit-or-watch.
- Ceremony: task-state flip done (attempts 3), RU-ASR-REPAIR-002 ROADMAP/task-state/optional_tasks + board card; validator --require-explicit-ledger-records PASSED; no publish, no tag.
