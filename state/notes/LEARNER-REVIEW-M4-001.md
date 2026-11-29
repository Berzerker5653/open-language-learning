# LEARNER-REVIEW-M4-001 — audit the Month-4 learner experience (days 91-120, RU + JA)

Same frozen contract as LEARNER-REVIEW-M1/M2/M3-001 (read
state/notes/LEARNER-REVIEW-M1-001.md first; it is the contract). Chained from
the M3 card per the owner's per-month program.

## M3-informed focus (defect distribution carried forward, 2026-11-29)

- **JA supply taper is the first mechanical measurement**: JA new non-review
  per-day decayed 10→9→6 across month 3 (from day 86 at 6/day) and JA chained
  textnew was 0 on 14/30 days. If month 4 opens at sub-6/day, open a JA pool
  card before auditing quality (a starved month cannot show pool defects it
  never served — the M2 lesson, now on the JA side). RU held 9-10/day.
- **Re-verify the M3 fix cards before the content audit**: FIX-M3-CONTENT-RU-001
  (wrong RU stresses baked into lexicon readings + audio) and
  FIX-M3-REVIEW-QUEUE-001 (offer strip pinned to one review unit; due backlog
  RU 3635→4000 / JA 561→803). If either is still `ready`, ledger the carry
  honestly — do not count their absence as fixed.
- Carries still open: D-013/M3-D-006 marked/unmarked RU pairs (owner-intent
  decision), R-6/R-10 JA mixed-script + all-hiragana loanword style (owner
  surface policy), R-9 owner visual pass on the shipped path view.
- ASR posture unchanged (large-v3-turbo judge; ALWAYS `export
  CUDA_VISIBLE_DEVICES=''` when the local engine holds the GPU).

## Method

Sim days 91-120 from the month-3 state (`scripts/sim_month1.py
--from-day 91 --profile-id <id>` — the profile-id flag and the
practice>0 sanity check are mandatory, see sim-changelog 2026-11-29), raw
logs chained 1-120; worklist days 91-120 exactly; days 1-90 are seed.
Mechanical pass (tools/m3_helpers.py fidelity selfcheck first) before
reviewer lanes. Fresh-eyeball per-chunk verdicts, ja and ru separate.
Experience review from per-day metrics with novelty chained across the whole
120-day chain. Offer-strip metrics (unit rotation, total_due trend) are now
a standing part of pass 3.

## Acceptance

Same six bullets as M1/M2/M3 (sim logs 91-120 both packs; mech pass 100%;
per-chunk fresh-context verdicts; defect ledger with dispositions; residual
manifest + M5 card created; gates.log under
state/evidence/LEARNER-REVIEW-M4-001/).

## RUN 1 STATUS BLOCK (2026-11-29 ~07:00, board t_d893d7f1)

WALK UNITS RUNNING — do NOT start a second walk. Units `lts-m4-sim-ru` /
`lts-m4-sim-ja` (systemd --user), day logs land in
`state/evidence/LEARNER-REVIEW-M4-001/sim/raw/` (resumable; existing
day files are NEVER redone). Progress: `tail -3 .../walk-{ru,ja}-stdout.log`.
Chain data dirs (persistent, NOT scratch):
`~/.hermes/sim-chains/lts-m4/{ru,ja}-data` (copies of the M3 walk data;
the RU installed-pack snapshot 0.5.3 was rsync-refreshed to the current
tree so the FIX-M3-CONTENT-RU-001 stress fixes are what month 4 serves —
smoke days 91-92 on a throwaway copy: practice 40/day, 0 errors, served
text contains Накупи́м, no Наку́пим). Profiles: RU
`prof-1a922f83-a38e-4360-9936-05209a85d478`, JA
`prof-eb071f16-c8aa-4fea-b49f-ab4c6c7736f0` (walk cmd with
--profile-id already baked into the units).
Engine binary: `target/debug/lts-serve` Nov 29 04:12 — product code
identical to HEAD d85bba3b (no server/engine commits since).
PARSER FIDELITY: `state/evidence/LEARNER-REVIEW-M4-001/tools/m4_helpers.py
selfcheck` PASSED exact-vs-M3-official (ru textnew 452 / non-review 293,
ja 246 / 262, per-day arrays identical) BEFORE any M4 number.
M3 chain seed copied to `sim/raw-seed/` (180 day logs, days 1-90 both packs).

## RUN 2 STATUS BLOCK (2026-11-29 ~09:05-10:30, board t_d893d7f1) — CLOSED

All units terminal at takeover (walks done+committed by run 1;
`lts-m4-asr-{ru,ja}` finished full id lists 839/547 then the known
summary-print KeyError exit; jsonls complete). Leaked lts-serve from closed
22:11 lanes killed by PID. NO new walk/bake/ASR started — none needed.

RUN 2 did: pass-2 verdicts (9 fresh lanes, 68 files, rubric
`review/PASS2-RUBRIC.md`, gap-free merge + tally), controller stress-claim
adjudication (M4-D-012 rule; Zalizniak table + MAS/Ozhegov — 7 confirmed /
8 FP / 2 unresolved of 17 raw lane claims), pass-3 experience review, defect
ledger M4-D-001..015, residual manifest R-1..R-14, gates.log, ledger
ceremony (ROADMAP/task-state/KANBAN + FIX-M4-SUPPLY-JA-001 and
LEARNER-REVIEW-M5-001 notes+board cards). No product code touched.
