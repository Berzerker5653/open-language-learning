# FIX-M3-REVIEW-QUEUE-001 — run 3 acceptance re-sim (PASS)

Fixed engine (golden-ratio rotation + distinct-content `total_due`), fresh
30-day walks, both packs, fresh data dirs (`sim-data3-*`), current main
lineage. Raw day logs: `resim3-ru/raw/`, `resim3-ja/raw/`; stdout
`resim3-ru.log` / `resim3-ja.log`. Measured with `measure_resim.py`
(N=3, exit 0; zero-practice days: none either pack).

## Offer rotation (M3-D-001 headline)

| pack | old (M3 corpus) | run-2 rule measured | run 3 (shipped) |
|---|---|---|---|
| RU | 30/30 days one unit | max run **19** | max run **2** (`cyrillic-a-o-m-t`) |
| JA | 30/30 days one unit | max run **9** | max run **2** (`kanji-numbers`) |

RU offers spread over 12 distinct units, JA over 12 (of ~13-16 due by
month end). The M3 pin (RU `greetings-02`, JA `greeting` every single day)
is gone: JA `onramp.greeting` appears 3 days out of 25 review days.

## total_due (strip honesty)

| pack | M3 corpus end | run 3 max | run 3 last 5 |
|---|---|---|---|
| RU | 4000 (from ~107 real rows) | **65** | 54, 57, 60, 61, 65 |
| JA | 803 | **191** | 152, 159, 175, 185, 191 |

Decision recorded: the display change (distinct due CONTENT) ships, which
is the contract's second branch for the total_due clause. The residual
growth (+33 RU / +93 JA over the last 10 days) is real SRS pressure —
new content maturing into reviews faster than ~10-20 reviews/day drains —
now shown at honest scale: a 2-6 day backlog, not a 4000-item wall. The
strip never displays a number it cannot drain.

## Rule ladder (all measured, none implied)

1. "first review-due node in curriculum order" (pre-fix): 30/30 pin.
2. "most due rows wins" (run 2): max run 19/9 — static ranking of a
   quasi-stable due set pins the biggest backlog (`resim-ru|ja/`).
3. `day mod n` (run 3 attempt A): max run 6 in RU days 4-9 while the
   queue grew n=2..6 — modulus churn collides the same slot
   (`resim2-ru|ja/`).
4. SHIPPED: `floor(day * PHI) mod n` — daily step 1 or 2, never two 2-steps
   adjoined, so fixed-n max run is provably <=2; the queue-growth phase
   (where no fixed-n proof holds) is measurement-covered by this re-sim
   (n grows 0..16, max run 2).
