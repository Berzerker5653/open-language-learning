#!/usr/bin/env python3
"""LEARNER-REVIEW-M10-001 pass-3 extra metrics (offer strip + drill repetition).

Rebuilds the M4 exp-extra shape from the 330-day chain for window 301-330:
offer-strip rotation (FIX-M3-REVIEW-QUEUE-001 re-verify: unique units,
max consecutive-days run on one unit, total_due series), plan mix
(review vs introduction), per-item drill repetition.

Usage: python3 m10_exp_extra.py
Writes sim/exp-extra.json (+ summary).
"""
import json
from collections import Counter, defaultdict
from pathlib import Path

EVID = Path(__file__).resolve().parent.parent
SIM = EVID / "sim"
FIRST, LAST = 301, 330


def load_chain(pack):
    days = {}
    for sub in ("raw-seed", "raw"):
        for f in sorted((SIM / sub).glob(f"{pack}-day*.json")):
            try:
                rec = json.loads(f.read_text())
            except json.JSONDecodeError:
                continue
            days[rec["day"]] = rec
    return days


def main():
    out = {"window": "301-330", "packs": {}}
    for pack in ("ru", "ja"):
        days = load_chain(pack)
        offers = {}       # day -> list of (unit_id, total_due)
        kinds = Counter()
        item_seen = Counter()          # item_id -> days served (window)
        item_seen_chain = set()        # whole chain for uniqueness
        for day, rec in sorted(days.items()):
            od = []
            for call in rec["calls"]:
                if call["cmd"] == "current_offer" and isinstance(call.get("resp"), dict):
                    r = call["resp"]
                    od.append((r.get("unit_id"), r.get("total_due")))
                if call["cmd"] == "practice_plan" and isinstance(call.get("resp"), dict):
                    for it in (call["resp"].get("items") or []):
                        if not isinstance(it, dict):
                            continue
                        cid = it.get("content_id") or it.get("contentId") or it.get("id")
                        mod = it.get("modality") or it.get("dimension")
                        iid = it.get("item_id") or (f"{cid}#{mod}" if cid and mod else None)
                        kind = it.get("kind") or ""
                        if iid:
                            item_seen_chain.add(iid)
                            if FIRST <= day <= LAST:
                                kinds[kind or "?"] += 1
                                item_seen[iid] += 1
                if call["cmd"] == "home_state" and isinstance(call.get("resp"), dict):
                    for it in (call["resp"].get("plan") or []):
                        if isinstance(it, dict) and FIRST <= day <= LAST:
                            kinds[(it.get("kind") or "?") + ":home"] += 1
            if od:
                offers[day] = od
        w_offers = {d: v for d, v in offers.items() if FIRST <= d <= LAST}
        units = sorted({u for v in w_offers.values() for (u, _) in v})
        # max consecutive-days run on the same unit
        run_unit = run_max = None
        prev_u = prev_d = None
        run = 0
        for d in range(FIRST, LAST + 1):
            v = w_offers.get(d)
            u = v[0][0] if v else None
            if u and u == prev_u and d == prev_d + 1:
                run += 1
            else:
                run = 1 if u else 0
            if run > (run_max or 0):
                run_max, run_unit = run, u
            prev_u, prev_d = u, d
        due_days = sorted(d for d in w_offers if w_offers[d][0][1] is not None)
        due_series = [[d, w_offers[d][0][1]] for d in due_days]
        top = item_seen.most_common(10)
        out["packs"][pack] = {
            "offer_days": len(w_offers),
            "unique_offer_units": len(units),
            "offer_unit_ids": units,
            "offer_max_consecutive_same_unit": run_max,
            "offer_max_run_unit": run_unit,
            "offer_total_due_first": w_offers[min(w_offers)][0][1] if w_offers else None,
            "offer_total_due_last": w_offers[max(w_offers)][0][1] if w_offers else None,
            "due_series_daily": due_series,
            "plan_serves": sum(kinds.values()),
            "plan_kinds": dict(kinds),
            "unique_practice_items_window": len(item_seen),
            "unique_items_chain_1_330": len(item_seen_chain),
            "top_repeated": top,
            "max_repeats": top[0][1] if top else 0,
            "repeat_items_gt2": sum(1 for _, c in item_seen.items() if c > 2),
            "days_with_repeat_gt2": None,
        }
    (SIM / "exp-extra.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    for pack, v in out["packs"].items():
        print(f"{pack}: offers {v['offer_days']}/30 | unique_units {v['unique_offer_units']} "
              f"max_run {v['offer_max_consecutive_same_unit']} on {v['offer_max_run_unit']} | "
              f"due {v['offer_total_due_first']}->{v['offer_total_due_last']} | "
              f"kinds {v['plan_kinds']} | max_repeats {v['max_repeats']} "
              f"items>2rep {v['repeat_items_gt2']}")


if __name__ == "__main__":
    main()