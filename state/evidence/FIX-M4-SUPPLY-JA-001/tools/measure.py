#!/usr/bin/env python3
"""FIX-M4-SUPPLY-JA-001 verification measurement (R3 + R4).

Chain = sim/raw-seed/ (days 1-120, copied from the M4 walk dirs) + sim/raw/
(days 121-150, the 0.4.7 verification walk). Parser identity: imports the
LEARNER-REVIEW-M4-001 helpers so counts are computed by the SAME code that
produced the official M4 numbers.

Order of gates (all must pass before acceptance is read):
  A. m4_helpers selfcheck (parser vs M3 official window_61_90) — run
     separately; see gates.log.
  B. Fidelity on THIS chain layout: re-parsing days 91-120 through the new
     chain must reproduce the official M4 ja window_91_120 per-day arrays
     exactly (raw-seed copy integrity).
  C. R3 sanity: practice>0 on all 30 walk days; 0 errored calls;
     unit_path locked trajectory recorded.
  D. ACCEPTANCE: window 121-150 non-review plan-new/day in the 8-10 band
     AND textnew>0 on >=25/30 days.

Usage: python3 measure.py
"""
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent            # evidence dir
REPO = HERE.parents[2]                                    # repo root
TOOLS = REPO / "state/evidence/LEARNER-REVIEW-M4-001/tools"
sys.path.insert(0, str(TOOLS))
import m4_helpers as H  # noqa: E402  (parser identity — do not reimplement)

SIM = HERE / "sim"
OFFICIAL = json.loads(
    (REPO / "state/evidence/LEARNER-REVIEW-M4-001/sim/exp-metrics.json").read_text())
W_FIRST, W_LAST = 121, 150
M4_SIM = REPO / "state/evidence/LEARNER-REVIEW-M4-001/sim"


def load_days():
    """Chain days 1-150. sim/raw-seed/ (days 1-120) is a runtime-only copy
    of the already-committed LEARNER-REVIEW-M4-001 logs (byte-identical,
    proven at card close) and is NOT committed here — if absent, load the
    seed straight from the M4 evidence dir:
      cp LEARNER-REVIEW-M4-001/sim/raw-seed/ja-day*.json sim/raw-seed/
      cp LEARNER-REVIEW-M4-001/sim/raw/ja-day{091..120}.json sim/raw-seed/
    """
    days = H.load_chain("ja", sim_dir=SIM)
    if len(days) < 150:
        seed = H.load_chain("ja", sim_dir=M4_SIM)
        seed.update(days)
        days = seed
    return days


def plan_items_full(days, first, last):
    """day -> list of (item_id, kind, modality), wrapper-aware.

    Engine planner session-planner-0.2.0 wraps home_state.plan as
    {items, planner_version, seed, ...}; the frozen M4 helper only sees the
    old list shape (and the practice_plan mirror), so counts here are
    cross-checked against H.newitems_table. Introduction items use
    `cid:modality` ids, review items `cid#modality` — the explicit
    `modality` field is authoritative."""
    per = {}
    for day, rec in days.items():
        if not (first <= day <= last):
            continue
        items = []
        for call in rec["calls"]:
            resp = call.get("resp") or {}
            src = None
            if call["cmd"] == "home_state" and isinstance(resp, dict):
                plan = resp.get("plan")
                if isinstance(plan, list):
                    src = plan
                elif isinstance(plan, dict):
                    src = plan.get("items")
            elif call["cmd"] == "practice_plan" and isinstance(resp, dict):
                src = resp.get("items")
            if isinstance(src, list):
                items.extend(i for i in src if isinstance(i, dict))
        # home_state.plan.items is a mirror subset of practice_plan.items —
        # dedupe by item_id within the day or shared ids count twice
        byid = {}
        for i in items:
            byid.setdefault(i.get("item_id"), i)
        per[day] = [(i.get("item_id"), i.get("kind") or "",
                     i.get("modality") or "") for i in byid.values()]
    return per


def per_day_unit_path(days):
    """day -> (total_units, locked_units) from the daily unit_path call.
    NB: unit_path resp is a LIST (M4 helper handles dict-or-list)."""
    traj = {}
    for day, rec in days.items():
        for call in rec["calls"]:
            if call["cmd"] != "unit_path":
                continue
            resp = call.get("resp")
            units = resp.get("units") if isinstance(resp, dict) else resp
            if isinstance(units, list) and units:
                traj[day] = (len(units),
                             sum(1 for u in units if isinstance(u, dict) and u.get("locked")))
    return traj


def per_day_modality_shape(items_by_day):
    """day -> (distinct modalities among that day's NEW non-review plan
    items, count). Mirrors the RCA shape tuple {(mods, per_day_new)}."""
    seen = set()
    shape = {}
    for day in sorted(items_by_day):
        pairs = items_by_day[day]
        new = [(iid, mod) for (iid, kind, mod) in pairs
               if iid not in seen and kind != "review"]
        seen.update(iid for (iid, _k, _m) in pairs)
        mods = {m for (_iid, m) in new if m}
        shape[day] = (len(mods), len(new), sorted(mods))
    return shape


def main():
    days = load_days()
    assert sorted(days)[0] == 1 and len(days) == 150, \
        f"chain not contiguous 1-150: n={len(days)} first={min(days)} last={max(days)}"

    # --- B. fidelity: reproduce official M4 91-120 through this chain ------
    off = OFFICIAL["ja"]["window_91_120"]
    got_txt_91 = H.textnew_table(days, 91, 120)
    got_nr_91 = H.newitems_table(days, 91, 120)
    fid_txt = got_txt_91 == off["textnew_per_day"]
    fid_nr = got_nr_91 == off["newitems_nonreview_per_day"]
    print(f"FIDELITY(new-chain layout, ja 91-120): textnew exact={fid_txt} "
          f"sum={sum(got_txt_91)} want={off['textnew_total']} | "
          f"non-review newitems exact={fid_nr} sum={sum(got_nr_91)} "
          f"want={off['newitems_nonreview_total']}")
    if not (fid_txt and fid_nr):
        sys.exit("FIDELITY FAIL on this chain copy — do not trust window numbers")

    # --- C. R3 sanity -------------------------------------------------------
    bad_practice, errored = [], []
    for day in range(W_FIRST, W_LAST + 1):
        rec = days[day]
        pr = sum(1 for c in rec["calls"] if c["cmd"] == "practice_task")
        if pr == 0:
            bad_practice.append(day)
        if any(("error" in c) or (isinstance(c.get("resp"), dict) and "error" in c["resp"])
               for c in rec["calls"]):
            errored.append(day)
    print(f"SANITY practice>0 all days: {'PASS' if not bad_practice else 'FAIL ' + str(bad_practice)}")
    print(f"SANITY 0 errored calls: {'PASS' if not errored else 'FAIL ' + str(errored)}")

    traj = per_day_unit_path(days)
    m4_locked = OFFICIAL["ja"]["window_91_120"]["path_units_locked_last"][1]
    print(f"UNLOCKS: M4 last (total, locked) = {OFFICIAL['ja']['window_91_120']['path_units_locked_last']}")
    print(f"UNLOCKS: walk d{W_FIRST} = {traj.get(W_FIRST)}  d{W_LAST} = {traj.get(W_LAST)}")
    trans = []
    prev = None
    for day in range(W_FIRST, W_LAST + 1):
        cur = traj.get(day)
        if cur and prev and cur[1] != prev[1]:
            trans.append((day, prev[1], cur[1]))
        prev = cur or prev
    print(f"UNLOCKS: locked change days in window: {trans if trans else 'none'}")
    print(f"UNLOCKS: locked drop vs M4 d120: {m4_locked} -> {traj.get(W_LAST, (None, None))[1]}")

    # --- D. acceptance window 121-150 --------------------------------------
    txt = H.textnew_table(days, W_FIRST, W_LAST)
    nr = H.newitems_table(days, W_FIRST, W_LAST)
    days_txt = sum(1 for x in txt if x > 0)
    band_ok = all(8 <= x <= 10 for x in nr)
    txt_ok = days_txt >= 25
    print(f"\nWINDOW {W_FIRST}-{W_LAST}: non-review new/day per-day: {nr}")
    print(f"  min={min(nr)} max={max(nr)} total={sum(nr)} all-in-8-10-band={band_ok}")
    print(f"WINDOW {W_FIRST}-{W_LAST}: textnew per-day: {txt}")
    print(f"  total={sum(txt)} days_with_textnew={days_txt}/30 (>=25 required: {txt_ok})")
    shape_all = per_day_modality_shape(plan_items_full(days, 1, W_LAST))
    shape = {d: v for d, v in shape_all.items() if W_FIRST <= d <= W_LAST}
    shapes = Counter((m, c) for (m, c, _mods) in shape.values())
    print(f"MODALITY SHAPE set (mods, new/day): {dict(shapes)}")
    # cross-check: wrapper-aware new counts must equal the frozen helper's
    nr_wrap = [shape_all[d][1] for d in range(W_FIRST, W_LAST + 1)]
    print(f"CROSS-CHECK helper vs wrapper-aware new/day equal: {nr_wrap == nr}")
    mods_all = Counter()
    for _m, _c, ms in shape.values():
        for m in ms:
            mods_all[m] += 1
    print(f"modalities among new items (days present): {dict(mods_all)}")

    acc = band_ok and txt_ok
    print(f"\nACCEPTANCE: {'PASS' if acc else 'FAIL'} "
          f"(band {band_ok}, textnew>=25/30 {txt_ok})")

    out = {
        "chain": "raw-seed 1-120 (copy of M4 walk) + raw 121-150 (0.4.7 walk)",
        "fidelity_91_120": {"textnew_exact": fid_txt, "newitems_exact": fid_nr,
                            "textnew_total": sum(got_txt_91),
                            "newitems_total": sum(got_nr_91)},
        "sanity": {"practice_zero_days": bad_practice, "errored_days": errored},
        "unlock_trajectory": {str(k): v for k, v in sorted(traj.items())},
        "unlock_transitions_in_window": trans,
        "window_121_150": {
            "textnew_per_day": txt, "textnew_total": sum(txt),
            "days_with_textnew": days_txt,
            "newitems_nonreview_per_day": nr,
            "newitems_nonreview_total": sum(nr),
            "all_in_8_10_band": band_ok,
            "modality_shape_counts": {f"{m},{c}": n for (m, c), n in shapes.items()},
            "modality_days_present": dict(mods_all),
            "newitems_wrapper_aware_per_day": nr_wrap,
            "wrapper_aware_matches_frozen_helper": nr_wrap == nr,
        },
        "acceptance_pass": acc,
    }
    (SIM / "exp-metrics.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"written: {SIM / 'exp-metrics.json'}")
    sys.exit(0 if acc else 3)


if __name__ == "__main__":
    main()
