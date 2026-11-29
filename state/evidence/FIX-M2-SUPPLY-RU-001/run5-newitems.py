#!/usr/bin/env python3
"""RUN 5 new-item metric for the month-2 walk (FIX-M2-SUPPLY-RU-001).

Definition (validated against LEARNER-REVIEW-M2-001/sim/exp-metrics.json):
chain first-seen over served plan items (home_state.plan + practice_plan.items)
from day 1; a day's new_items = items seen for the first time that day; the
ACCEPTANCE metric counts only NON-REVIEW items (plan kind != 'review'), the
verbatim card contract: "new non-review items".
"""
import argparse, glob, json, os, sys


def served_items(rec):
    """(item_id, kind) pairs the plan served on this day."""
    out = []
    for call in rec["calls"]:
        resp = call.get("resp") or {}
        if call.get("cmd") == "home_state" and isinstance(resp, dict):
            for it in (resp.get("plan") or []):
                if isinstance(it, dict):
                    out.append(it)
        if call.get("cmd") == "practice_plan" and isinstance(resp, dict):
            for it in (resp.get("items") or []):
                if isinstance(it, dict):
                    out.append(it)
    pairs = []
    for it in out:
        cid = it.get("content_id") or it.get("contentId") or it.get("id")
        mod = it.get("modality") or it.get("dimension")
        iid = it.get("item_id") or (f"{cid}#{mod}" if cid and mod else None)
        if iid:
            pairs.append((iid, it.get("kind") or ""))
    return pairs


def table(raw_dir, first=31, last=60, review_excluded=True):
    seen = set()
    per_day = []
    for day in range(1, last + 1):
        p = os.path.join(raw_dir, f"ru-day{day:03d}.json")
        if not os.path.exists(p):
            per_day.append(None)
            continue
        rec = json.load(open(p))
        items = served_items(rec)
        new = [k for (iid, k) in items if iid not in seen]
        seen.update(iid for (iid, _) in items)
        if review_excluded:
            new = [k for k in new if k != "review"]
        if first <= day <= last:
            per_day.append(len(new))
    return per_day


def summarize(t):
    days_with_new = sum(1 for x in t if x and x > 0)
    run = mx = 0
    for x in t:
        run = 0 if x else run + 1
        mx = max(mx, run)
    return {
        "per_day_31_60_new_items": t,
        "days_with_new": days_with_new,
        "total_new": sum(x for x in t if x),
        "max_starvation_run": mx,
    }


def selfcheck():
    exp = json.load(open("/home/hunter/game-dev/LTS/state/evidence/LEARNER-REVIEW-M2-001/sim/exp-metrics.json"))
    want = [exp["ru"]["per_day"][str(d)]["new_items"] for d in range(31, 61)]
    got = table("/home/hunter/.hermes/cache/scratch/m2run5-selfcheck/all")
    # the M2 walk logs count ALL new (the exp-metrics script's exact filter is
    # unknown/lost); require the metric to reproduce it under BOTH readings and
    # report which matches.
    all_read = table("/home/hunter/.hermes/cache/scratch/m2run5-selfcheck/all", review_excluded=False)
    print("want (exp-metrics):", want[:8], "... sum", sum(want))
    print("non-review read  :", got[:8], "... sum", sum(x for x in got if x))
    print("all-new read     :", all_read[:8], "... sum", sum(x for x in all_read if x))
    ok_nr = got == want
    ok_all = all_read == want
    print("non-review read exact:", ok_nr, "| all-new read exact:", ok_all)
    if not (ok_nr or ok_all):
        sys.exit("PARSER FIDELITY FAIL — do not trust any measurement")
    return "non-review" if ok_nr else "all-new"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("raw_dir", nargs="?")
    ap.add_argument("--selfcheck", action="store_true")
    ap.add_argument("--json")
    a = ap.parse_args()
    mode = selfcheck() if a.selfcheck else None
    if a.raw_dir:
        s = summarize(table(a.raw_dir, review_excluded=(mode != "all-new")))
        print(a.raw_dir, "->", s)
        if a.json:
            json.dump(s, open(a.json, "w"), indent=1)
