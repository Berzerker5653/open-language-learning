#!/usr/bin/env python3
"""ADVERSARIAL-UX live-window driver v2 (dev-only evidence tooling).

Improvements over v1 (which died mid-pass on stale frames):
- every action step PROVES liveness: probe md5 after the action; on an
  unchanged frame, re-focus and retry the action once, then log STUCK loudly;
- shots are named directly in the step file (no index arithmetic);
- steps carry optional `expect_change` (default true) so deliberate
  no-op probes (disabled-control pokes) are recorded, not retried;
- same WebKitGTK discipline as v1: filtered env, fresh XDG_DATA_HOME per
  pass, windowfocus+XTEST keys, real mousedown/mouseup, lowest-XID pick.

Steps file: JSON [{label, act, arg, retry}]; act in:
  sleep <sec> | key <keysym> | type <text> | click "x,y" | backspace <n> |
  shot | focus | wheel <n>
"""
import hashlib
import json
import os
import subprocess
import sys
import time

DISPLAY = os.environ.get("ADV_DISPLAY", ":97")
os.environ["DISPLAY"] = DISPLAY  # BEFORE any helper — xdotool/import inherit this

REPO = "/home/hunter/game-dev/LTS"
BIN = os.path.join(REPO, "target/release/lts-desktop")
OUT = os.environ["ADV_OUT"]
WINDOW_SIZE = os.environ.get("ADV_SIZE", "1920x1080")
XDGO = os.environ["ADV_XDG"]  # fresh XDG_DATA_HOME per pass, required
STEPS = sys.argv[1]
PREFIX = sys.argv[2]

steps = json.load(open(STEPS))


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=60, **kw)


def log(msg):
    print(f"{time.strftime('%H:%M:%S')} {msg}", flush=True)


def pick_window():
    for _ in range(90):
        r = run(["xdotool", "search", "--name", "."])
        cands = []
        for wid in (r.stdout or "").split():
            g = run(["xdotool", "getwindowgeometry", "--shell", wid]).stdout
            w = h = 0
            for line in g.splitlines():
                if line.startswith("WIDTH="):
                    w = int(line.split("=")[1])
                if line.startswith("HEIGHT="):
                    h = int(line.split("=")[1])
            if w > 100 and h > 100:
                cands.append((int(wid, 16), wid, w, h))
        if cands:
            cands.sort()
            return cands[0][1], cands[0][2], cands[0][3]
        time.sleep(1)
    return None, 0, 0


def focus(wid):
    for _ in range(3):
        run(["xdotool", "windowfocus", "--sync", wid])
        time.sleep(0.2)
        r = run(["xdotool", "getwindowfocus"])
        if (r.stdout or "").strip() == str(int(wid, 16)):
            return True
    log("WARN focus not confirmed")
    return False


def grab(path=None):
    tmp = path or "/tmp/adv-probe.png"
    run(["import", "-window", WID, tmp])
    if not os.path.exists(tmp):
        return "missing"
    md5 = hashlib.md5(open(tmp, "rb").read()).hexdigest()[:12]
    if path is None:
        os.remove(tmp)
    return md5


def do_act(act, arg):
    if act == "sleep":
        time.sleep(float(arg))
    elif act == "waitchange":
        # poll for a frame change (install / async nav), up to arg seconds
        base = grab()
        deadline = time.time() + float(arg)
        while time.time() < deadline:
            time.sleep(2)
            if grab() != base:
                return True
        return False
    elif act == "focus":
        focus(WID)
    elif act == "key":
        focus(WID)
        run(["xdotool", "key", "--clearmodifiers", arg])
    elif act == "type":
        focus(WID)
        run(["xdotool", "type", "--delay", "45", "--clearmodifiers", arg], timeout=120)
    elif act == "backspace":
        focus(WID)
        for _ in range(int(arg)):
            run(["xdotool", "key", "--clearmodifiers", "BackSpace"])
    elif act == "click":
        x, y = [int(v) for v in arg.split(",")]
        focus(WID)
        run(["xdotool", "mousemove", str(x), str(y)])
        time.sleep(0.3)
        run(["xdotool", "mousedown", "1"])
        time.sleep(0.12)
        run(["xdotool", "mouseup", "1"])
    elif act == "wheel":
        focus(WID)
        run(["xdotool", "click", "--repeat", str(int(arg)), "5"])


WID = None
XVFB = None
GAME = None
try:
    os.makedirs(OUT, exist_ok=True)
    other = subprocess.run(["pgrep", "-a", "lts-desktop"], capture_output=True, text=True).stdout.strip()
    running = [ln for ln in other.splitlines() if "target/release/lts-desktop" in ln]
    if running:
        log(f"FATAL lts-desktop already running: {running}")
        sys.exit(3)
    for f in (f"/tmp/.X{DISPLAY[1:]}-lock", f"/tmp/.X11-unix/X{DISPLAY[1:]}"):
        if os.path.exists(f):
            os.remove(f)
    XVFB = subprocess.Popen(
        ["Xvfb", DISPLAY, "-screen", "0", f"{WINDOW_SIZE}x24", "-ac", "+extension", "GLX", "+render", "-noreset"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    time.sleep(2)
    env = {k: v for k, v in os.environ.items() if k not in ("WAYLAND_DISPLAY", "XDG_SESSION_TYPE")}
    env["DISPLAY"] = DISPLAY
    env["XDG_DATA_HOME"] = XDGO
    env["XDG_STATE_HOME"] = XDGO + "-state"
    env["XDG_CONFIG_HOME"] = XDGO + "-config"
    os.makedirs(XDGO, exist_ok=True)
    game_log = open(os.path.join(OUT, f"{PREFIX}-game.log"), "wb")
    GAME = subprocess.Popen([BIN], env=env, stdout=game_log, stderr=subprocess.STDOUT)
    WID, w, h = pick_window()
    if not WID:
        log("FATAL no window appeared")
        sys.exit(2)
    log(f"window {WID} geometry {w}x{h}")
    run(["xdotool", "windowsize", WID, *WINDOW_SIZE.split("x")])
    run(["xdotool", "windowmove", WID, "0", "0"])
    time.sleep(0.5)
    focus(WID)
    prev = grab()  # baseline frame
    log(f"baseline md5={prev}")
    stuck = 0
    for i, st in enumerate(steps):
        act, arg, label = st["act"], st.get("arg"), st["label"]
        if act == "shot":
            name = f"{PREFIX}-{i+1:02d}-{label}"
            md5 = grab(os.path.join(OUT, name + ".png"))
            log(f"STEP {i+1:02d} {label} shot md5={md5} {'CHANGED' if md5 != prev else 'same'}")
            prev = md5
            continue
        expect = st.get("expect_change", True)
        if act == "waitchange":
            ok = do_act(act, arg)
            log(f"STEP {i+1:02d} {label} waitchange -> {'changed' if ok else 'TIMEOUT'}")
            prev = grab()
            continue
        do_act(act, arg)
        time.sleep(0.8)
        if not expect:
            log(f"STEP {i+1:02d} {label} [{act}] (no-op probe)")
            continue
        m = grab()
        if m == prev:
            log(f"STEP {i+1:02d} {label} [{act}] NO-CHANGE, retrying once")
            do_act(act, arg)
            time.sleep(0.9)
            m = grab()
            if m == prev:
                stuck += 1
                log(f"STEP {i+1:02d} {label} [{act}] STUCK (no state change after retry)")
            else:
                prev = m
        else:
            log(f"STEP {i+1:02d} {label} [{act}] ok")
            prev = m
    log(f"pass done (stuck steps: {stuck})")
finally:
    for p in (GAME, XVFB):
        if p:
            p.terminate()
    try:
        if GAME:
            GAME.wait(timeout=10)
        if XVFB:
            XVFB.wait(timeout=10)
    except subprocess.TimeoutExpired:
        for p in (GAME, XVFB):
            if p:
                p.kill()
    for f in (f"/tmp/.X{DISPLAY[1:]}-lock", f"/tmp/.X11-unix/X{DISPLAY[1:]}"):
        if os.path.exists(f):
            os.remove(f)
    log("DRIVER DONE")
