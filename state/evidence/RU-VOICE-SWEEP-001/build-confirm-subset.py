#!/usr/bin/env python3
"""RU-VOICE-SWEEP-001 P2: build the piper large-v3 confirmation subset
(constraint 2b: espeak-G2P garble confirmed against reference large-v3).

Subset = every turbo-HARD piper row + every piper row whose text contains a
validated positive-control stem (бисер / мазоль / бадминтон / отгруз — proven
genuine espeak-G2P defects in R2-decision.md, included regardless of tier).
Writes piper-confirm-input.jsonl + confirm-subset.json.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SWEEP = os.path.dirname(HERE)
CONTROLS = ["бисер", "мазоль", "бадминтон", "отгруз"]


def main():
    census = {}
    for line in open(os.path.join(SWEEP, "census-rows.jsonl"), encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            census[r["id"]] = r
    inp = {}
    for line in open(os.path.join(SWEEP, "population-input-bosgame.jsonl"), encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            inp[r["key"]] = r

    hard, control_keys = [], []
    for line in open(os.path.join(SWEEP, "s1s2-population-tiered.jsonl"), encoding="utf-8"):
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except Exception:
            continue
        if r.get("status") != "ok":
            continue
        key = r["key"]
        c = census.get(key, {})
        screen = {"qwen3-tts": "A-qwen3", "piper": "B-piper",
                  "silero": "C-silero"}.get(c.get("runtime"), "?")
        if screen != "B-piper":
            continue
        if r.get("tier") == "HARD":
            hard.append(key)
        text = inp.get(key, {}).get("text", "").replace("\u0301", "").lower()
        if any(stem in text for stem in CONTROLS):
            control_keys.append(key)

    subset = sorted(set(hard) | set(control_keys))
    with open(os.path.join(SWEEP, "piper-confirm-input.jsonl"), "w", encoding="utf-8") as f:
        for k in subset:
            row = {"key": k, "wav": inp[k]["wav"], "text": inp[k].get("text", "")}
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    summary = {"n_hard": len(hard), "n_control_hits": len(control_keys),
               "control_keys": control_keys,
               "controls_already_hard": sorted(set(hard) & set(control_keys)),
               "n_subset": len(subset)}
    with open(os.path.join(SWEEP, "confirm-subset.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()