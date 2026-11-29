# FIX-M3-REVIEW-QUEUE-001 — run 2 step 1: 35-day diagnostic re-sim (mechanism 2 VERDICT: DISPROVEN)

Fresh-profile RU walk, 35 simulated days (2026-01-05 .. 2026-02-08), current
main (HEAD be50dc21), freshly-built `lts-serve --features serve`, via
`scripts/sim_month1.py` under libfaketime.

- Data dir: `sim-data-diag/` (gitignored, NOT committed — sqlite + unpacked packs)
- Raw day logs: `diag/raw/ru-day001..035.json`, stdout `diag/run.log`

## Persistence per simulated day — WRITES CONTINUE PAST DAY 30

`evidence_events` rows per simulated day (occurred_at date, all 35 days):

```
01-05:12  01-06:21  01-07:17  01-08:18  01-09:28  01-10:22  01-11:25  01-12:25
01-13:24  01-14:28  01-15:20  01-16:15  01-17:20  01-18:16  01-19:9   01-20:28
01-21:44  01-22:58  01-23:54  01-24:59  01-25:54  01-26:64  01-27:36  01-28:55
01-29:53  01-30:56  01-31:55  02-01:58  02-02:61  02-03:57  02-04:62  02-05:61
02-06:58  02-07:63  02-08:57
```

1393 events total; days 31-35 alone carry 301. `scheduler_state` (198 rows):
104 rows have `last_review` AFTER 2026-02-03 (the alleged halt day); `due_at`
spreads 2026-01-16 .. 2026-04-18 — FSRS intervals growing normally.

**VERDICT (decision, recorded per the frozen contract): mechanism 2 is
DISCARDED.** The write path is healthy on current main. The day-30 halt in
the old `.sim-data/{ru,ja}` DBs was an M1-era artifact (both dirs carried
exactly 30-day walks), as run 1's honest caveat allowed. No scheduler
write-path change ships.

## Consequences for the fix decision

1. Aggregation dedupe (`total_due` = distinct due CONTENT) — ships (run 1
   decision, mechanism 1 proven).
2. Rotation branch taken: since persistence is healthy, the pin is the
   "first review-due node in curriculum order" rule. New rule: offer the
   review-due unit with the MOST due rows; ties keep curriculum order.
   Still exactly one offer (PATH-WHATSNEXT-001 preserved). N = 3 stands.

## Old-binary baseline from this same walk (pre-fix engine, for reference)

Offer sequence over the 35 days: 3 introduction + 32 review offers; review
units {cyrillic-a-o-m-t: 15, classroom-01: 6, greetings-02: 11}; **longest
consecutive same-unit run 15 days**; days 30-35 pinned to
`ru.unit.on-ramp.greetings-02` with `total_due` 3298..3366 (a few hundred
real due rows, multiplied ~10-30x by shared refs). The acceptance re-sim of
the fixed engine must show max run <= 3 on both packs.
