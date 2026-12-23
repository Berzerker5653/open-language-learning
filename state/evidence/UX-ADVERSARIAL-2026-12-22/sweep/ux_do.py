#!/usr/bin/env python3
"""Drive + capture one step of a running Xvfb LTS session.

usage: ux_do.py <tag> <shot-stem> [action ...]
  actions: focus  click:X,Y  mdown:X,Y  mup  move:X,Y  wheel:4|5
           key:Escape  type:Some text  sleep:1.0  drag:X1,Y1,X2,Y2
           size:WxH
Prints the before/after frame md5s and pixel mean (blankness + liveness).
A shot name of '-' skips the capture.
"""
import hashlib
import json
import os
import subprocess
import sys
import time

TAG = sys.argv[1]
SHOT = sys.argv[2]
ACTIONS = sys.argv[3:]
SCRATCH = "/home/hunter/.hermes/cache/scratch/ux"
work = os.path.join(SCRATCH, TAG)
shots = os.path.join(work, "shots")
os.makedirs(shots, exist_ok=True)
meta = json.load(open(os.path.join(work, "meta.json")))
os.environ["DISPLAY"] = meta["display"]
WID = meta["wid"]


def xdo(*args):
    return subprocess.run(["xdotool", *[str(a) for a in args]], env=os.environ,
                          capture_output=True, text=True)


def cap(name):
    # frames named with a leading underscore are liveness probes, not evidence
    folder = os.path.join(work, "probes") if name.startswith("_") else shots
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, name + ".png")
    r = subprocess.run(["import", "-window", WID, path], env=os.environ,
                       capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(path) or os.path.getsize(path) < 1000:
        subprocess.run(["import", "-window", "root", path], env=os.environ,
                       capture_output=True, text=True)
    if not os.path.exists(path):
        return {"path": path, "md5": None, "mean": None, "err": "no capture"}
    md5 = hashlib.md5(open(path, "rb").read()).hexdigest()[:12]
    mean = subprocess.run(["magick", path, "-colorspace", "Gray", "-format", "%[fx:mean]", "info:"],
                          capture_output=True, text=True).stdout.strip()
    size = subprocess.run(["magick", path, "-format", "%wx%h", "info:"],
                          capture_output=True, text=True).stdout.strip()
    return {"path": path, "md5": md5, "mean": mean, "px": size,
            "bytes": os.path.getsize(path)}


def do(action):
    if action == "focus":
        xdo("windowfocus", "--sync", WID)
    elif action.startswith("click:"):
        x, y = action[6:].split(",")
        xdo("windowfocus", "--sync", WID)
        xdo("mousemove", x, y)
        time.sleep(0.30)
        xdo("mousedown", 1)
        time.sleep(0.10)
        xdo("mouseup", 1)
    elif action.startswith("mdown:"):
        x, y = action[6:].split(",")
        xdo("windowfocus", "--sync", WID)
        xdo("mousemove", x, y)
        time.sleep(0.2)
        xdo("mousedown", 1)
    elif action == "mup":
        xdo("mouseup", 1)
    elif action.startswith("move:"):
        x, y = action[5:].split(",")
        xdo("mousemove", x, y)
    elif action.startswith("wheel:"):
        xdo("windowfocus", "--sync", WID)
        xdo("click", action[6:])
    elif action.startswith("key:"):
        xdo("windowfocus", "--sync", WID)
        time.sleep(0.15)
        xdo("key", "--clearmodifiers", action[4:])
    elif action.startswith("type:"):
        xdo("windowfocus", "--sync", WID)
        time.sleep(0.15)
        xdo("type", "--clearmodifiers", "--delay", "45", action[5:])
    elif action.startswith("sleep:"):
        time.sleep(float(action[6:]))
    elif action.startswith("size:"):
        w, h = action[5:].split("x")
        xdo("windowsize", WID, w, h)
        xdo("windowmove", WID, "0", "0")
    return None


before = cap("_probe_before")
for a in ACTIONS:
    do(a)
if any(a.startswith(("click:", "key:", "type:", "wheel:", "size:", "mdown:", "mup")) for a in ACTIONS):
    time.sleep(1.1)
after = cap(SHOT if SHOT != "-" else "_probe_after")
same = before["md5"] == after["md5"]
print(json.dumps({"step": SHOT, "before": before["md5"], "after": after["md5"],
                  "changed": not same, "mean": after["mean"], "px": after["px"],
                  "bytes": after["bytes"], "path": after["path"]}))
