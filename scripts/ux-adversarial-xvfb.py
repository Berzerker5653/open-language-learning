#!/usr/bin/env python3
"""ADVERSARIAL-UX-2026-11-29 live-window driver (dev-only evidence tooling).

Opens the built release lts-desktop on a PRIVATE Xvfb display and performs a
step-choreographed first-timer/abuser walk, capturing the game window itself
every step. WebKitGTK rules from xvfb-headful-playtesting: filtered env (no
WAYLAND_DISPLAY/XDG_SESSION_TYPE leak), windowfocus+XTEST global keys, real
mousedown/mouseup clicks (never double-clicks), fresh XDG_DATA_HOME per pass,
md5 per frame to prove state changes.

Steps come from a JSON file: [{label, act, arg}, act in:
  sleep <sec> | key <keysym> | type <text> | click "x,y" | shot | focus
].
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
OUT = os.path.join(REPO, "state/evidence/ADVERSARIAL-UX-2026-11-29")
WINDOW_SIZE = os.environ.get("ADV_SIZE", "1920x1080")
XDGO = os.environ["ADV_XDG"]  # fresh XDG_DATA_HOME per pass, required
STEPS = sys.argv[1]
NAME_PREFIX = sys.argv[2]

steps = json.load(open(STEPS))


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=60, **kw)


def log(msg):
    print(f"{time.strftime('%H:%M:%S')} {msg}", flush=True)


def pick_window():
    """Poll for a mapped window with WIDTH>100; lowest XID among candidates."""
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


def capture(path):
    run(["import", "-window", WID, path])
    if not os.path.exists(path):
        return "missing"
    return hashlib.md5(open(path, "rb").read()).hexdigest()[:12]


WID = None
XVFB = None
GAME = None
try:
    os.makedirs(OUT, exist_ok=True)
    other = subprocess.run(
        ["pgrep", "-a", "lts-desktop"], capture_output=True, text=True
    ).stdout.strip()
    running = [ln for ln in other.splitlines() if "target/release/lts-desktop" in ln or "/lts-desktop" in ln]
    if running:
        log(f"FATAL a lts-desktop instance is already running (single-instance plugin would hijack it): {running}")
        sys.exit(3)
    for f in (f"/tmp/.X{DISPLAY[1:]}-lock", f"/tmp/.X11-unix/X{DISPLAY[1:]}"):
        if os.path.exists(f):
            os.remove(f)
    XVFB = subprocess.Popen(
        ["Xvfb", DISPLAY, "-screen", "0", f"{WINDOW_SIZE}x24", "-ac", "+extension", "GLX", "+render", "-noreset"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    time.sleep(2)
    env = {k: v for k, v in os.environ.items() if k not in ("WAYLAND_DISPLAY", "XDG_SESSION_TYPE", "MOZ_HEADLESS")}
    env["DISPLAY"] = DISPLAY
    env["XDG_DATA_HOME"] = XDGO
    env["XDG_STATE_HOME"] = XDGO + "-state"
    env["XDG_CONFIG_HOME"] = XDGO + "-config"
    os.makedirs(XDGO, exist_ok=True)
    game_log = open(os.path.join(OUT, f"{NAME_PREFIX}-game.log"), "wb")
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
    prev = None
    idx = 0
    for st in steps:
        idx += 1
        act, arg = st["act"], st.get("arg")
        label = st["label"]
        if act == "sleep":
            time.sleep(float(arg))
        elif act == "focus":
            focus(WID)
        elif act == "key":
            focus(WID)
            run(["xdotool", "key", "--clearmodifiers", arg])
        elif act == "type":
            focus(WID)
            run(["xdotool", "type", "--delay", "45", "--clearmodifiers", arg], timeout=120)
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
        elif act == "shot":
            pass
        time.sleep(0.7)
        if act != "shot":
            continue
        idx_shot = idx
        name = f"{NAME_PREFIX}-{idx_shot:02d}-{label}"
        md5 = capture(os.path.join(OUT, name + ".png"))
        changed = "" if prev is None else ("CHANGED" if md5 != prev else "same")
        log(f"STEP {idx:02d} {label} [{act}] md5={md5} {changed}")
        prev = md5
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
