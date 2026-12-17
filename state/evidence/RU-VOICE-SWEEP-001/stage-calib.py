#!/usr/bin/env python3
"""Stage calibration wavs for the BOSGAME run: one flat dir with key-safe names,
plus calib-input-bosgame.jsonl with rewritten wav paths. Run on GamingPC."""
import json, os, re, shutil, hashlib

REPO = "/home/hunter/game-dev/LTS"
EV = os.path.join(REPO, "state/evidence/RU-VOICE-SWEEP-001")
STAGE = os.path.join(EV, "bosgame-stage", "wavs")
REMOTE_DIR = "/home/aih/lts-qa/sweep"

def safe(k):
    return re.sub(r"[^A-Za-z0-9._-]", "__", k)

os.makedirs(STAGE, exist_ok=True)
rows = [json.loads(l) for l in open(os.path.join(EV, "calib-input.jsonl"), encoding="utf-8") if l.strip()]
out = []
for r in rows:
    dst = os.path.join(STAGE, safe(r["key"]) + ".wav")
    if not os.path.exists(r["wav"]):
        print("MISSING", r["key"], r["wav"]); continue
    if not os.path.exists(dst) or os.path.getsize(dst) != os.path.getsize(r["wav"]):
        shutil.copyfile(r["wav"], dst)
    r2 = dict(r)
    r2["wav"] = os.path.join(REMOTE_DIR, "wavs", safe(r["key"]) + ".wav")
    r2["local_wav"] = r["wav"]
    out.append(r2)

with open(os.path.join(EV, "calib-input-bosgame.jsonl"), "w", encoding="utf-8") as f:
    for r in out:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print("staged:", len(out), "->", STAGE)