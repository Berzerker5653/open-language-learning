#!/usr/bin/env python3
"""RU-VOICE-SWEEP-001 P2: reference-confirmation summary (constraint 2b).

Classifies every turbo-HARD piper row against the reference large-v3 pass:
  CONFIRMED       reference also flags HARD  -> genuine garble candidate
                  (ear sampling before any re-bake, constraints 3/6)
  BORDER_ON_REF   reference tier BORDER      -> ear-sampling tier
  TURBO_ONLY      reference CLEAN            -> suspected turbo ASR jitter,
                  ear-sampling priority, NOT a confirmed defect
  REF_ERROR       reference row missing/errored
Writes piper-confirm-summary.json + confirmed-ids.txt.
"""
import importlib.util
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SWEEP = os.path.dirname(HERE)


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


pt = _load("population_tier", os.path.join(HERE, "population-tier.py"))


def main():
    inp = {}
    for line in open(os.path.join(SWEEP, "population-input-bosgame.jsonl"), encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            inp[r["key"]] = r
    tiered = {}
    for line in open(os.path.join(SWEEP, "s1s2-population-tiered.jsonl"), encoding="utf-8"):
        if line.strip():
            try:
                r = json.loads(line)
            except Exception:
                continue
            tiered[r["key"]] = r
    confirm = {}
    cpath = os.path.join(SWEEP, "s1s2-piper-confirm.jsonl")
    if os.path.exists(cpath):
        for line in open(cpath, encoding="utf-8"):
            if line.strip():
                try:
                    r = json.loads(line)
                except Exception:
                    continue
                confirm[r["key"]] = r

    classes = {"CONFIRMED": [], "BORDER_ON_REF": [], "TURBO_ONLY": [], "REF_ERROR": []}
    hard_piper = [k for k, r in tiered.items()
                  if r.get("status") == "ok" and r.get("tier") == "HARD"
                  and r.get("screen") == "B-piper"]
    for k in sorted(hard_piper):
        lv = confirm.get(k)
        text = inp.get(k, {}).get("text", "")
        entry = {"key": k, "text": text,
                 "turbo_minwr": tiered[k].get("minwr"),
                 "turbo_details": tiered[k].get("details")}
        if lv is None or lv.get("status") != "ok":
            entry["ref_status"] = (lv or {}).get("status", "missing")
            classes["REF_ERROR"].append(entry)
            continue
        a2 = pt.analyze(text, lv.get("heard", ""))
        t2 = pt.tier(a2, lv)
        entry.update({"ref_heard": lv.get("heard"), "ref_minwr": a2["minwr"],
                      "ref_tier": t2})
        if t2 == "HARD":
            classes["CONFIRMED"].append(entry)
        elif t2 == "BORDER":
            classes["BORDER_ON_REF"].append(entry)
        else:
            classes["TURBO_ONLY"].append(entry)

    summary = {"hard_piper_rows": len(hard_piper),
               "counts": {k: len(v) for k, v in classes.items()},
               "confirmed": classes["CONFIRMED"],
               "border_on_ref": classes["BORDER_ON_REF"],
               "turbo_only": classes["TURBO_ONLY"],
               "ref_error": classes["REF_ERROR"]}
    out = os.path.join(SWEEP, "piper-confirm-summary.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)
    with open(os.path.join(SWEEP, "confirmed-ids.txt"), "w", encoding="utf-8") as f:
        for e in classes["CONFIRMED"]:
            f.write(e["key"] + "\n")
    print(json.dumps({"hard_piper": len(hard_piper),
                      "counts": summary["counts"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()