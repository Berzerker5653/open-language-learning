#!/usr/bin/env python3
"""FIX-M3-REVIEW-QUEUE-001 acceptance measurement.

Parses re-sim raw logs (scripts/sim_month1.py day files) and reports, per pack:
- offer unit sequence + max consecutive run of the SAME review unit (N<=3)
- total_due trend (first 5 / last 5, min/max, net over the last 10 days)
- per-day sanity: practice counts > 0 on every day
Exit 0 iff every pack satisfies max_run <= 3 AND every day has practice > 0.
"""
import collections
import glob
import json
import sys

N = 3

def analyze(raw_glob):
    days = []
    for f in sorted(glob.glob(raw_glob)):
        d = json.load(open(f))
        offer = None
        practice = 0
        for c in d["calls"]:
            if c["cmd"] == "current_offer":
                offer = c["resp"]
            if c["cmd"] == "practice_submit":
                practice += 1
        days.append((d.get("day"), offer, practice))
    kinds = collections.Counter((o or {}).get("kind") for _, o, _ in days)
    review_seq = [o.get("unit_id") for _, o, _ in days if o and o.get("kind") == "review"]
    totals = [o.get("total_due") for _, o, _ in days if o and "total_due" in o]
    best, cur, prev = (0, None), 0, None
    for u in review_seq:
        cur = cur + 1 if u == prev else 1
        if cur > best[0]:
            best = (cur, u)
        prev = u
    zero_practice = [day for day, _, p in days if p == 0]
    return {
        "days": len(days),
        "kinds": dict(kinds),
        "units": dict(collections.Counter(review_seq)),
        "max_run": best,
        "totals_first5": totals[:5],
        "totals_last5": totals[-5:],
        "totals_minmax": (min(totals), max(totals)) if totals else None,
        "net_last10": (totals[-1] - totals[-11]) if len(totals) >= 11 else None,
        "zero_practice_days": zero_practice,
    }

def main():
    ok = True
    for pack, raw in (("ru", sys.argv[1]), ("ja", sys.argv[2])):
        r = analyze(raw)
        print(f"== {pack} ==")
        print(json.dumps(r, indent=1))
        if r["max_run"][0] > N:
            print(f"FAIL {pack}: same review unit {r['max_run'][1]} offered {r['max_run'][0]} consecutive days (N={N})")
            ok = False
        if r["zero_practice_days"]:
            print(f"FAIL {pack}: zero-practice days {r['zero_practice_days']}")
            ok = False
    print("ACCEPT", "PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
