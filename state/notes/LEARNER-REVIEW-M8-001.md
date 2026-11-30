# LEARNER-REVIEW-M8-001 — audit the Month-8 learner experience (days 211-240, RU + JA)

Same frozen contract as LEARNER-REVIEW-M1..M7-001 (read
state/notes/LEARNER-REVIEW-M1-001.md first; it is the contract). Chained from
the M7 card per the owner's per-month program.

## M7-informed focus (defect distribution carried forward, 2026-11-30)

- **Fix-queue exposure is the story again**: FIX-M3-CONTENT-RU-002 is now in
  its 4th month `ready` with the M7 addendum-3 joining (8 new stress/form
  rows — холодное/яблоко/гостья-as-гость/пьём/иначе/ещё/зависит/поможет/
  помешает/вечером; see state/evidence/LEARNER-REVIEW-M7-001/defect-ledger.md
  M7-D-001). Before the content audit: if shipped, prove exact strings gone
  from served text; if not, re-count served-day exposure (M7: addendum-2 7/8
  rows served, worst в ку́хне 56 hits/23 days; R-7 dispute tokens короче́/
  слаще́ served 25 hits each — first nonzero month). FIX-M5/M6-JA-001 both
  SHIPPED — re-confirm 0 exposure at the republish window (catalog re-pin
  owner-gated via RU-REPUBLISH-055-001/JA-REPUBLISH-0410-001).
- **NEW JA content card from M7**: FIX-M7-CONTENT-JA-001 (かふく/回復 reading
  mismatch) — count its exposure like any other queue row.
- **RU pool horizon (R-15)**: 703 (M6 729, no new supply batch consumed);
  floor <550 or zero-ish day runs → escalate to pool-depth audit.
- **JA sawtooth (R-18)**: troughs stable (min 3), escalate only if deepening.
- Re-confirm FIX-M3-REVIEW-QUEUE-001 (6th window, cheap — 5 green) and drill
  ceilings (ru 30x class persists; ja ceiling 6 post-aging).
- **R-6/R-10 owner ruling still pending** — served-unit share now properly
  quantified: 25/3139 (0.8%) M7, 24/2712 (0.9%) M6 re-measure. If the owner
  rules katakana, an addendum batch is required; if hiragana, the known-limit
  class stays parked.
- **MANDATORY adjudication rule unchanged (M4-D-012/M5-D-007)**, M8 rubric
  hardened from M7's 39% FP rate: (1) every RU stress claim MUST cite the
  Zalizniak-table placement number for the served surface (table =
  corroboration, dictionaries = authority); (2) every JA word claim MUST
  quote the jmdict entry (headword/gloss) or the compound kanji form —
  compound-variant readings (のうほうしょ, とうきょとどけ, てんぽ/店舗,
  たいく/体育) were 4/14 FPs; (3) claims quoting strings absent from the raw
  served bytes are auto-FP (2 consecutive months of that class).
- Carries: R-1..R-18 manifest updates, R-12 owner review-budget judgment,
  R-16 strip-label aging question (drill aging shipped; strip unjudged),
  owner-intent pairs (D-013/M3-D-006/M4-D-007), R-7 dispute tokens now
  learner-visible.
- ASR posture unchanged (large-v3-turbo judge, ALWAYS `CUDA_VISIBLE_DEVICES=''`;
  omarchy CPU lane ~/lts-qa; md5-gate qa-asr.py vs repo HEAD; pilot-20;
  sync tmp/jmdict/ alongside). **Launch trap (M7 run 3): launch the actual
  script filename — run-full.log once held only 'No such file or directory'
  for 4 hours while the board waited on its CHAIN_DONE marker. Verify
  landed-row count within the first minutes, then wait.**

## Method

Sim days 211-240 chained from `~/.hermes/sim-chains/lts-m7/{ru,ja}-data`
(copy to fresh lts-m8 dir, never mutate lts-m7; `scripts/sim_month1.py
--from-day 211 --profile-id <id>` MANDATORY flags; practice>0 sanity).
Profiles: RU `prof-1a922f83-a38e-4360-9936-05209a85d478`, JA
`prof-eb071f16-c8aa-4fea-b49f-ab4c6c7736f0`. Fidelity selfcheck of the month's
helper on the M7 official logs (state/evidence/LEARNER-REVIEW-M7-001/sim/raw,
window_181_210 per-day arrays) before trusting any number. Mech pass 100%,
per-chunk fresh-context verdicts (ja/ru disjoint lanes), keys_proof
granularity (day, contentId, modality), offer-strip + drill metrics pass-3.

## Acceptance

Same six bullets as M1-M7 (sim logs 211-240 both packs; mech pass 100%;
per-chunk verdicts; defect ledger with dispositions; residual manifest +
LEARNER-REVIEW-M9-001 created with this contract; gates.log under
state/evidence/LEARNER-REVIEW-M8-001/).

## RUN 1 STATE (2026-11-30 ~05:00 MST, board t_dd0f9cb6)

DONE + banked this run:
- Chain `~/.hermes/sim-chains/lts-m8/{ru,ja}-data` (copy of lts-m7; lts-m7
  never mutated). Packs refreshed to HEAD dev packs ru **0.5.5** / ja **0.4.10**
  via install_pack with the HEAD-rebuilt `lts-serve` (`--features serve`).
- Walk days 211-240 both packs, 60 raw logs in sim/raw/ (practice=40/day
  sanity, 0 skipped). Profiles per contract pins, `--from-day 211
  --profile-id` used. Worklist: ru 3983 / ja 3472 items.
- FIDELITY GATE PASS before any number trusted: m8_helpers selfcheck
  reproduced M7 official window_181_210 per-day arrays EXACTLY (ru 703/282,
  ja 435/300).
- Mech pass 100% coverage both packs (ru 184 fail/81 warn, ja 98/28 — same
  paired-tooling classes as M5-M7). keys-proof CLEAN: ru 2223 / ja 2080
  graded submits, v1/v2/v3 all empty.
- Exposure (sim/exposure.json + exposure-orth-attribution.json):
  FIX-M3-CONTENT-RU-002 (5th month) add-2/3 served: в ку́хне 32/21d,
  Хорошее утро 26/16d, обе́д 20/8d, хо́лодное 94/30d, еще́ 8/3d, побе́да 4/2d,
  при́вычно/непри́вычно 4/2d, трина́дцать 4/2d, Добро́ 3/3d, плате́ж/сче́т/а́кция
  2/1d each; ZERO this month: короче́/слаще́ (were 25 each in M7), ябло́ко,
  за́висит, по́может, поме́шает, пи́ем, го́стья, иначе, Вечеро́м, я́иц, врачи́ха,
  вы́берите, добро́, тяжелее́. FIX-M5-CONTENT-JA-001: all defect surfaces ZERO
  (ぎゃ 69 hits are the legit `ja.orth.hira.gya` lesson tile — attribution
  proof in exposure-orth-attribution.json). FIX-M6-CONTENT-JA-001: all 13
  defect surfaces ZERO (`にょ` 70 tile hits + 1 kana-drill occurrence =
  `ja.orth.hira.nyo` drill; lexicon grep 0). FIX-M7-CONTENT-JA-001 かふく:
  **16 hits / 2 days (230, 231)** — count in ledger.
- Metrics: RU textnew **663** (M7 703, M6 729; floor 550 HOLD, min-day 7,
  max starvation run 0 → NO pool-depth escalation). JA textnew 596, troughs
  min **2** x2 days (M7 min 3; M5/M6 min 2 — back to the old band, not below).
  Offer strip 6th window GREEN: ru 14 unique/max_run 1, ja 25/max_run 1.
  Drill repetition: ru 30x class persists (brat/luk 30, muka 28); **ja
  ceiling 22** (city.shina comprehension-listening; was 6 post-M7 measurement
  on the OLD-pack walk — not directly comparable, no causal claim) + orth
  tiles still served (hira.rya 14 despite aging gate on binary — note).
  R-6/R-10 (r6-quantification.json): M8 **37/3472 = 1.1%** (M7 25/3139 = 0.8%)
  — owner ruling still pending.
- ASR chain QUEUED on omarchy `~/lts-qa/lts-m8/m8_run_full.sh` (waits for
  M7-chain CHAIN_DONE then pilot-20 gate + ru 1211 + ja 1552 ids; media trees
  rsynced from HEAD, tmp/jmdict synced, qa-asr.py md5 gate PASS both sides
  9b02b51c33bdcf0afedb3a929f30766f). Verified queued (set -x log live).
  M7 chain: ru DONE 1167 rows, ja running. Wake-cron `lts-m8-asr-ready`
  (every 2h) unblocks this card on CHAIN_DONE_M8 / failure markers.

REMAINING (RUN 2 recipe):
1. If this card was unblocked by the wake-cron: collect `asr-ru.jsonl`,
   `asr-ja.jsonl`, `asr-ru-pilot.jsonl(+.log)` from omarchy `~/lts-qa/lts-m8/`
   into sim/; append rows to the ledger (M8-D-014/015 shape); double-audit RU
   flags into asr-ru-recheck.jsonl; stable garbles -> RU-ASR-REPAIR-001-style
   follow-up comment/card. If PILOT_FAIL/QUEUE_TIMEOUT: read markers, relaunch
   per script comments, record in gates.log.
2. Pass-2: chunks exist under review/chunks/ (ru 75, ja 60). Lanes per
   review/PASS2-RUBRIC.md (M8 hardening). Controller adjudication per
   M4-D-012/M5-D-007 + rubric: RU stress claims must cite table placement
   (verify with tools/m8_lookup.py stress), JA claims must quote jmdict
   (tools/m8_lookup.py jmdict), string-not-in-raw-bytes = auto-FP.
3. Pass-3 experience review writeup (inputs: exp-metrics/exp-extra/
   exposure/attribution jsons + per-day logs).
4. defect-ledger.md + residual-uncertainty.md (carry R-1..R-18; R-15 no
   escalation this month; R-18 band note; R-6/R-10 0.8%->1.1% re-quantified
   for owner ruling; R-16 strip aging still unjudged — 6th green window;
   drill ceilings ru 30x class + ja 22x new measurement).
5. Create LEARNER-REVIEW-M9-001 (days 241-270): notes contract + ROADMAP
   surgical insert + optional_tasks + task-state + board card
   `hermes kanban --board lts create --idempotency-key lts-LEARNER-REVIEW-M9-001
   --workspace dir:/home/hunter/game-dev/LTS --priority 2 --body-file ...`.
6. gates.log (trust gates, mech, pass-2 tallies, ASR posture, validate_handoff
   --require-explicit-ledger-records), task-state flip, ledger commit, push,
   kanban_complete. No publish/tag. Republish window confirmations (O-05
   owner-gated): repo-side proofs already in this bank — cite them, do NOT
   publish.

