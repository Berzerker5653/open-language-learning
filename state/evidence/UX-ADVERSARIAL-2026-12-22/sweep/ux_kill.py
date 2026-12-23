#!/usr/bin/env python3
"""Tear down one Xvfb LTS pass by explicit PIDs and clear the X display stubs."""
import json
import os
import signal
import sys

TAG = sys.argv[1]
work = f"/home/hunter/.hermes/cache/scratch/ux/{TAG}"
meta = json.load(open(os.path.join(work, "meta.json")))
for key in ("app_pid", "xvfb_pid"):
    pid = meta.get(key)
    try:
        os.kill(pid, signal.SIGTERM)
        print(f"term {key}={pid}")
    except ProcessLookupError:
        print(f"already gone {key}={pid}")
disp = meta["display"]
num = disp.lstrip(":")
for path in (f"/tmp/.X{num}-lock", f"/tmp/.X11-unix/X{num}"):
    if os.path.exists(path):
        os.remove(path)
        print(f"removed {path}")
