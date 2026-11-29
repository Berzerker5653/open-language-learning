#!/usr/bin/env python3
"""LEARNER-REVIEW-M3-001 helpers — months 1-3 chained experience metrics.

Window = days 61-90. Chain = sim/raw-seed/ (days 1-60) + sim/raw/ (days 61-90)
so novelty is computed across the WHOLE 90-day chain (M3 contract: the M2
window-local first-seen counting flattered RU; the chained count is honest).

Two metrics, both fidelity-checked against the official
LEARNER-REVIEW-M2-001/sim/exp-metrics.json before any M3 number is trusted:
  newitems  — RUN5/FIX-M2-SUPPLY-RU-001 definition: first-seen over SERVED
              PLAN ITEMS (home_state.plan + practice_plan.items), NON-REVIEW
              kinds only, chained from day 1.
  textnew   — exp-metrics definition: first-seen over all served TEXTS.

Usage:
  python3 tools/m3_helpers.py selfcheck     # fidelity gate (exits nonzero on FAIL)
  python3 tools/m3_helpers.py metrics       # sim/exp-metrics.json (+ summary)
  python3 tools/m3_helpers.py asr-ids       # sim/asr-ids-{ru,ja}.txt (days 61-90)
"""
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

EVID = Path(__file__).resolve().parent.parent
SIM = EVID / "sim"
REPO = Path(os.environ.get("LTS_REPO", "/home/hunter/game-dev/LTS"))
M2 = REPO / "state/evidence/LEARNER-REVIEW-M2-001"
PACKS = {"ru": "ru-RU", "ja": "ja-JP"}
TEXT_KEYS = {
    "text", "surface", "reading", "gloss", "prompt", "label", "title",
    "sentence", "question", "answer", "body", "line", "meaning", "hint",
    "transcript", "translation", "romanization", "cue", "reason", "heading",
}


def iter_texts(obj, _d=0):
    if _d > 12:
        return
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "args":
                continue
            if isinstance(v, str) and k in TEXT_KEYS:
                yield k, v
            else:
                yield from iter_texts(v, _d + 1)
    elif isinstance(obj, list):
        for v in obj:
            yield from iter_texts(v, _d + 1)


def load_chain(pack, sim_dir=SIM):
    days = {}
    for sub in ("raw-seed", "raw"):
        for f in sorted((sim_dir / sub).glob(f"{pack}-day*.json")):
            try:
                rec = json.loads(f.read_text())
            except json.JSONDecodeError:
                continue
            days[rec["day"]] = rec
    return days


def plan_items(rec):
    out = []
    for call in rec["calls"]:
        resp = call.get("resp") or {}
        if call["cmd"] == "home_state" and isinstance(resp, dict):
            for it in (resp.get("plan") or []):
                if isinstance(it, dict):
                    out.append(it)
        if call["cmd"] == "practice_plan" and isinstance(resp, dict):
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


def newitems_table(days, first, last, review_excluded=True):
    seen = set()
    per_day = []
    for day in sorted(days):
        if day > last:
            break
        new = [k for (iid, k) in plan_items(days[day]) if iid not in seen]
        seen.update(iid for (iid, _) in plan_items(days[day]))
        if review_excluded:
            new = [k for k in new if k != "review"]
        if first <= day <= last:
            per_day.append(len(new))
    return per_day


def summarize(t):
    days_with_new = sum(1 for x in t if x > 0)
    run = mx = 0
    for x in t:
        run = 0 if x else run + 1
        mx = max(mx, run)
    return {"per_day_new_items": t, "days_with_new": days_with_new,
            "total_new": sum(t), "max_starvation_run": mx}


def textnew_table(days, first, last):
    seen = set()
    per_day = []
    for day in sorted(days):
        if day > last:
            break
        texts = set()
        for call in days[day]["calls"]:
            for _k, t in iter_texts(call.get("resp")):
                t = t.strip()
                if len(t) >= 2:
                    texts.add(t)
        new = [t for t in texts if t not in seen]
        seen.update(texts)
        if first <= day <= last:
            per_day.append(len(new))
    return per_day


def selfcheck():
    """Fidelity gate: on M2's OWN walk logs, reproduce the official
    exp-metrics per-day new_items for RU and JA days 31-60 exactly."""
    want = {}
    exp = json.loads((M2 / "sim/exp-metrics.json").read_text())
    for pack in ("ru", "ja"):
        want[pack] = [exp[pack]["per_day"][str(d)]["new_items"] for d in range(31, 61)]
    ok = True
    for pack in ("ru", "ja"):
        days = load_chain(pack, sim_dir=M2 / "sim")
        got_txt = textnew_table(days, 31, 60)
        got_nr = newitems_table(days, 31, 60)
        t_ok = got_txt == want[pack]
        n_ok = got_nr == want[pack]
        print(f"{pack}: textnew exact={t_ok} sum={sum(got_txt)} | "
              f"newitems-nonreview exact={n_ok} sum={sum(got_nr)} | want sum={sum(want[pack])}")
        ok = ok and (t_ok or n_ok)
    if not ok:
        sys.exit("PARSER FIDELITY FAIL — do not trust any M3 number")
    print("FIDELITY GATE PASS")


def metrics():
    out = {}
    for pack in PACKS:
        days = load_chain(pack)
        if not days:
            out[pack] = {"error": "no day logs yet"}
            continue
        txt = textnew_table(days, 61, 90)
        nr = newitems_table(days, 61, 90)
        seed_txt = textnew_table(days, 1, 60)
        offer_days = practice_opens = 0
        first_seen_mod = {}
        path_first = path_last = None
        for day, rec in sorted(days.items()):
            mods = set()
            po = 0
            off = 0
            pu = pl = None
            for call in rec["calls"]:
                resp = call.get("resp")
                if call["cmd"] == "current_offer" and resp:
                    off += 1
                if call["cmd"] == "practice_task" and isinstance(resp, dict):
                    po += 1
                    mods.add((resp.get("item_id") or "").split("#")[-1])
                if call["cmd"] == "unit_path":
                    units = resp.get("units") if isinstance(resp, dict) else resp
                    if isinstance(units, list) and units:
                        pu = len(units)
                        pl = sum(1 for u in units if isinstance(u, dict) and u.get("locked"))
            for m in mods:
                first_seen_mod.setdefault(m, day)
            if 61 <= day <= 90:
                offer_days += 1 if off else 0
                practice_opens += po
                if path_first is None:
                    path_first = (pu, pl)
                path_last = (pu, pl)
        out[pack] = {
            "chain_days": sorted(days)[0] == 1 and len(days),
            "window_61_90": {
                "textnew_total": sum(txt), "textnew_per_day": txt,
                "newitems_nonreview_total": sum(nr), "newitems_nonreview_per_day": nr,
                "days_with_new_nonreview": sum(1 for x in nr if x > 0),
                "max_starvation_run_nonreview": summarize(nr)["max_starvation_run"],
                "offer_days": offer_days, "practice_opens_total": practice_opens,
                "path_units_locked_first": path_first, "path_units_locked_last": path_last,
            },
            "seed_1_60": {"textnew_total": sum(seed_txt)},
            "first_modality_day": {k: v for k, v in sorted(first_seen_mod.items(), key=lambda x: x[1])},
        }
    (SIM / "exp-metrics.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    for pack, v in out.items():
        if "error" in v:
            print(pack, v)
            continue
        w = v["window_61_90"]
        print(f"{pack}: 90d-chain textnew 61-90={w['textnew_total']} | "
              f"non-review plan-new={w['newitems_nonreview_total']} "
              f"(days_with_new {w['days_with_new_nonreview']}/30, max_starve_run {w['max_starvation_run_nonreview']}) | "
              f"offers {w['offer_days']}/30 | seed(1-60) textnew={v['seed_1_60']['textnew_total']} | "
              f"path last {w['path_units_locked_last']}")


def asr_ids():
    for pack, loc in PACKS.items():
        days = load_chain(pack)
        texts, cids = set(), set()
        for day, rec in days.items():
            if not (61 <= day <= 90):
                continue
            for call in rec["calls"]:
                for _k, t in iter_texts(call.get("resp")):
                    t = t.strip()
                    if len(t) >= 2:
                        texts.add(t)
                if call["cmd"] == "practice_task" and isinstance(call.get("resp"), dict):
                    cid = (call["resp"].get("item_id") or "").split("#")[0]
                    if cid:
                        cids.add(cid)
        manifest = [json.loads(l) for l in
                    (REPO / f"languages/{loc}/media/manifest.jsonl").read_text().splitlines() if l.strip()]
        chosen, reason = set(), {}
        for r in manifest:
            t = (r.get("text") or "").strip()
            if t and t in texts:
                chosen.add(r["id"])
                reason[r["id"]] = "text"
            elif any(r["id"] == c or r["id"].startswith(c + "-") or c.startswith(r["id"]) for c in cids):
                chosen.add(r["id"])
                reason.setdefault(r["id"], "cid")
        ids = sorted(chosen)
        (SIM / f"asr-ids-{pack}.txt").write_text("\n".join(ids) + "\n")
        by_fam = defaultdict(int)
        for i in ids:
            by_fam[".".join(i.split(".")[:2])] += 1
        print(pack, len(ids), dict(by_fam))
        (SIM / f"asr-ids-{pack}.reason.json").write_text(json.dumps(reason, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    {"selfcheck": selfcheck, "metrics": metrics, "asr-ids": asr_ids}[sys.argv[1]]()
