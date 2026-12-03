#!/usr/bin/env python3
"""LEARNER-REVIEW-M11-001 helpers — months 1-10 chained experience metrics.

Window = days 301-330. Chain = sim/raw-seed/ (days 1-300, copied from the
LEARNER-REVIEW-M10-001 walk logs seed+raw) + sim/raw/ (days 301-330) so
novelty is computed across the WHOLE 330-day chain (M6 contract: chained
count is the honest one).

Same two metrics as m6-m10_helpers (newitems = non-review first-seen plan
items; textnew = first-seen served texts). FIDELITY: selfcheck re-parses M10's
OWN walk logs (chain 1-300) and must reproduce
LEARNER-REVIEW-M10-001/sim/exp-metrics.json window_271_300 exactly before any
M11 number is trusted.

Usage:
  python3 m11_helpers.py selfcheck   # fidelity gate (exits nonzero on FAIL)
  python3 m11_helpers.py metrics     # sim/exp-metrics.json (+ summary)
  python3 m11_helpers.py asr-ids     # sim/asr-ids-{ru,ja}.txt (days 301-330)
"""
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

EVID = Path(__file__).resolve().parent.parent
SIM = EVID / "sim"
REPO = Path(os.environ.get("LTS_REPO", "/home/hunter/game-dev/LTS"))
M10 = REPO / "state/evidence/LEARNER-REVIEW-M10-001"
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
    """Fidelity gate: on M10's OWN walk logs, reproduce the official
    window_271_300 per-day textnew AND non-review newitems for RU+JA exactly."""
    exp = json.loads((M10 / "sim/exp-metrics.json").read_text())
    want = {p: {"txt": exp[p]["window_271_300"]["textnew_per_day"],
                "nr": exp[p]["window_271_300"]["newitems_nonreview_per_day"]}
            for p in ("ru", "ja")}
    ok = True
    for pack in ("ru", "ja"):
        days = load_chain(pack, sim_dir=M10 / "sim")
        got_txt = textnew_table(days, 271, 300)
        got_nr = newitems_table(days, 271, 300)
        t_ok = got_txt == want[pack]["txt"]
        n_ok = got_nr == want[pack]["nr"]
        print(f"{pack}: textnew exact={t_ok} sum={sum(got_txt)} want={sum(want[pack]['txt'])} | "
              f"newitems-nonreview exact={n_ok} sum={sum(got_nr)} want={sum(want[pack]['nr'])}")
        ok = ok and t_ok and n_ok
    if not ok:
        sys.exit("PARSER FIDELITY FAIL — do not trust any M11 number")
    print("FIDELITY GATE PASS")


def metrics():
    out = {}
    for pack in PACKS:
        days = load_chain(pack)
        if not days:
            out[pack] = {"error": "no day logs yet"}
            continue
        txt = textnew_table(days, 301, 330)
        nr = newitems_table(days, 301, 330)
        seed_txt = textnew_table(days, 1, 300)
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
            if 301 <= day <= 330:
                offer_days += 1 if off else 0
                practice_opens += po
                if path_first is None:
                    path_first = (pu, pl)
                path_last = (pu, pl)
        out[pack] = {
            "chain_days": sorted(days)[0] == 1 and len(days),
            "window_301_330": {
                "textnew_total": sum(txt), "textnew_per_day": txt,
                "newitems_nonreview_total": sum(nr), "newitems_nonreview_per_day": nr,
                "days_with_new_nonreview": sum(1 for x in nr if x > 0),
                "max_starvation_run_nonreview": summarize(nr)["max_starvation_run"],
                "offer_days": offer_days, "practice_opens_total": practice_opens,
                "path_units_locked_first": path_first, "path_units_locked_last": path_last,
            },
            "seed_1_300": {"textnew_total": sum(seed_txt)},
            "first_modality_day": {k: v for k, v in sorted(first_seen_mod.items(), key=lambda x: x[1])},
        }
    (SIM / "exp-metrics.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    for pack, v in out.items():
        if "error" in v:
            print(pack, v)
            continue
        w = v["window_301_330"]
        print(f"{pack}: 330d-chain textnew 301-330={w['textnew_total']} | "
              f"non-review plan-new={w['newitems_nonreview_total']} "
              f"(days_with_new {w['days_with_new_nonreview']}/30, max_starve_run {w['max_starvation_run_nonreview']}) | "
              f"offers {w['offer_days']}/30 | seed(1-300) textnew={v['seed_1_300']['textnew_total']} | "
              f"path last {w['path_units_locked_last']}")


def asr_ids():
    for pack, loc in PACKS.items():
        days = load_chain(pack)
        texts, cids = set(), set()
        for day, rec in days.items():
            if not (301 <= day <= 330):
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