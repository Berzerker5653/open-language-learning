# FIX-M3-REVIEW-QUEUE-001 — run 1: reproduce + classify (2026-11-29)

Verdict: **NOT intended SRS pressure — a defect at two independent layers**,
one fully proven from committed corpus data, one needing a 35-day re-sim to
confirm on current main. No engine change made in run 1 (classification-first
per the frozen contract).

## A. Reproduction (committed corpus, proven)

Parsed `state/evidence/LEARNER-REVIEW-M3-001/sim/raw/*-day0{61..90}.json`,
`current_offer` calls (the log shape: each day's offer is its own call with
`{kind, unit_id, title, minutes, total_due}`):

- RU days 61-90: 30/30 offers `kind:review` on `ru.unit.on-ramp.greetings-02`
  ("Farewells and polite responses"), minutes 5.
  total_due: 3635, 3659, 2962, 2806, 3699, ... -> 4000 (last five:
  3939, 3949, 3957, 3975, 4000).
- JA days 61-90: 30/30 offers `kind:review` on `ja.unit.onramp.greeting`
  ("Meeting and greeting"), total_due 561 -> 803 near-monotonic.
- Month-3 RU plan actually SERVED ~30 review items/day (910 plan items of
  `kind:review` over the 30 days; the card's "~10/day" understates the sim's
  25-min walk). The pool never drains and the offer number never drops
  permanently.

## B. Mechanism 1 — total_due double-counts shared content across units (PROVEN)

`current_offer_at` sums `due_count` over ALL path nodes
(`apps/desktop/src-tauri/src/lib.rs:4678`), and each node's `due_here` sums
per-row due counts over the unit's `content_refs`
(`lib.rs:4170`, built at `lib.rs:4086-4095`). Content referenced by many units
is counted once PER UNIT in `total_due`.

Measured on the installed RU pack 0.4.9 (818 units with refs):

- `ru.lex.everyday.eto` is a content_ref of **786/818 units**;
- `ru.lex.everyday.dom` — **701 units**; `ru.lex.everyday.mama` — 83;
  `ru.grammar.on-ramp.zero-present-copula` — 782.
- Replaying the engine's exact summation over the scheduler rows found in
  `.sim-data/ru/profiles.db` reproduces **1764** from only **107 due rows**;
  the corpus end-state was 4000 (same mechanism, later snapshot: rows whose
  due dates land as the fake clock advances).

The RU oscillation is this mechanism made visible: the day-63 dip is **−697**
(≈ `dom`'s 701-unit multiplier leaving the due set), the day-65 rebound is
**+893** (shared refs re-entering). The number can never reach a drainable
value while a single due row can add hundreds to it.

Consequence for the offer strip: `total_due` is not "reviews you could do
today" — it is rows x unit-memberships. This alone makes the strip dishonest
("must not display a number it cannot drain").

## C. Mechanism 2 — reviews never reschedule after ~simulated day 30 (STRONG, needs re-sim confirmation)

From the on-disk sim DBs (`.sim-data/{ru,ja}/profiles.db`, both gitignored,
both packs):

- `evidence_events`: RU 760, JA 1462 — **every event dated 2026-01-05 ..
  2026-02-03** (simulated days 1-30). Zero events after day 30.
- `scheduler_state` (108 RU / 315 JA rows): every row's `last_review` <=
  2026-02-03; rows churn in place, never rescheduled after day 30.
- Meanwhile the corpus month-3 logs show ~73 graded submits/day, ALL returning
  `correct:true` JSON from the server (counted from
  `practice_submit` responses for days 61 and 90, both packs; zero error
  responses). The sim learner did its practice loop and the engine graded it —
  with no visible evidence/scheduler persistence.
- Stale-row example: `ru.orth.cyrillic.p#orthography-recognition`
  `last_review` 2026-01-11, `due_at` 2026-01-16 — due and untouched for 2.5
  simulated months, still served in month-3 plans (91 `orthography-recognition`
  plan items in month 3 alone).

HONEST CAVEAT: these DBs carry exactly 30 days of walks while M3's RU chain
seed was RUN5 days 1-60 and JA was a fresh 1-90 walk; the run data dirs were
disposable scratch (`scratch/m2supply-run5/...`, `sim5-data`) and are gone, so
these directories are either (a) both-chain DBs whose writes systematically
halted at simulated day 30, or (b) M1 leftovers. Both packs halting at exactly
simulated day 30 favors (a), but this must be re-measured on current main
before an engine write-path change ships: a fresh-profile 35-day walk counting
`evidence_events` and `scheduler_state` writes per simulated day. If writes
continue past day 30 on main, mechanism 2 is DISCARDED and the whole defect is
mechanism 1 + due-date arrivals, full stop.

## D. Classification and decision (recorded, per the card)

- Classification: **scheduler defect** (persistence/aging, mechanism 2 if the
  re-sim confirms) **plus an aggregation defect** (mechanism 1, proven). Not
  intended SRS pressure: a stuck-forever pin + a number that grows via
  multiplication is not a pressure feature, and no docs claim it is.
- Fix layer decision for run 2 (both parts ship; decision recorded here, not
  implied by code):
  1. **Engine (proven part):** `total_due` must count DISTINCT due contents
     for the profile, not per-unit row sums. One row for `eto` counts once.
  2. **Offer rotation:** the pin rule "first review-due node in curriculum
     order" (`lib.rs:4679-4688`) pins unit #2 forever when its due set never
     drains. With (1) shipped and mechanism 2 confirmed, the drain fix makes
     rotation self-resolving (a drained unit leaves `review_due`); the rule
     itself stays (one offer, no second priority system — PATH-WHATSNEXT-001).
     If the re-sim disproves mechanism 2, add rotation instead: offer the
     review-due unit with the most due rows, tie-break curriculum order.
  3. **N for acceptance:** the strip must not repeat the same review unit for
     more than **N = 3 consecutive days** in the 30-day re-sim of both packs.
     (3 = a section's honest review span; 1 would force churn for its own sake.)
- Tests: `current_offer_flips_to_review_first_when_a_review_is_due`
  (`lib.rs:18529`) and the due-count pins at `lib.rs:18410` must be RE-PINNED
  to the deduped contract (shared refs counted once) — re-pinned, not weakened.
- Re-sim + gates.log land here (`state/evidence/FIX-M3-REVIEW-QUEUE-001/`).

## Reproduction recipe (all commands run from repo root)

```
# corpus offer trend
python3 - <<'EOF'
import json,glob,collections
for pack in ('ru','ja'):
    u=collections.Counter(); t=[]
    for f in sorted(glob.glob(f'state/evidence/LEARNER-REVIEW-M3-001/sim/raw/{pack}-day*.json')):
        for c in json.load(open(f))['calls']:
            if c['cmd']=='current_offer':
                u[c['resp']['unit_id']]+=1; t.append(c['resp']['total_due'])
    print(pack, dict(u), t[:5], '->', t[-5:])
EOF
# double-count multipliers (needs .sim-data/ru/packs unpacked, gitignored)
# see this file's section B; summation replica = lib.rs:4086-4095 + 4170 + 4678
# persistence halt check (run 2):
# LTS_SIM_DATA=$PWD/state/evidence/FIX-M3-REVIEW-QUEUE-001/sim-data \
#   python3 scripts/sim_month1.py --pack ru --days 35 --out .../sim
# then per-sim-day counts of evidence_events.occurred_at and scheduler_state.
```
