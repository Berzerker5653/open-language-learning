#!/usr/bin/env python3
"""Launch Xvfb + the LTS release binary on a private display, detached.

usage: ux_launch.py <display> <WxH> <tag>
Prints: WID=<id> once the window is mapped and sized.
The app is left RUNNING (a later kill script tears it down) so per-step
terminal() calls can drive it — no FIFO command driver (reader-EOF trap).
"""
import json
import os
import subprocess
import sys
import time

DISP = sys.argv[1]                      # e.g. ":97"
W, H = (int(v) for v in sys.argv[2].split("x"))
TAG = sys.argv[3]
SCRATCH = "/home/hunter/.hermes/cache/scratch/ux"
REPO = "/home/hunter/game-dev/LTS"
BIN = os.path.join(REPO, "target/release/lts-desktop")
SYSROOT = os.path.expanduser("~/.local/opt/tauri-sysroot")
TITLE = "Open Language Learning Platform"

# DISPLAY must be in THIS process env before any helper subprocess runs.
os.environ["DISPLAY"] = DISP

work = os.path.join(SCRATCH, TAG)
os.makedirs(work, exist_ok=True)
xdg = os.path.join(work, "xdg")
for sub in ("data", "config", "cache"):
    os.makedirs(os.path.join(xdg, sub), exist_ok=True)


def base_env():
    env = dict(os.environ)
    # WebKitGTK/ GTK prefers Wayland: a leaked WAYLAND_DISPLAY makes the window
    # land on the real desktop and xdotool on :N finds nothing.
    for k in ("WAYLAND_DISPLAY", "XDG_SESSION_TYPE", "MOZ_ENABLE_WAYLAND", "GDK_BACKEND"):
        env.pop(k, None)
    env["DISPLAY"] = DISP
    env["XDG_DATA_HOME"] = os.path.join(xdg, "data")
    env["XDG_CONFIG_HOME"] = os.path.join(xdg, "config")
    env["XDG_CACHE_HOME"] = os.path.join(xdg, "cache")
    env["LD_LIBRARY_PATH"] = f"{SYSROOT}/usr/lib:" + env.get("LD_LIBRARY_PATH", "")
    env["WEBKIT_EXEC_PATH"] = f"{SYSROOT}/usr/lib/webkit2gtk-4.1"
    env["GST_PLUGIN_PATH"] = f"{SYSROOT}/usr/lib/gstreamer-1.0"
    env["WEBKIT_DISABLE_DMABUF_RENDERER"] = "1"
    env["LIBGL_ALWAYS_SOFTWARE"] = "1"
    return env


def xdo(*args, check=False):
    return subprocess.run(
        ["xdotool", *args], env=os.environ, capture_output=True, text=True, check=check
    )


def pick_window():
    """Return (wid, geom) of the mapped app window; None until found.

    Filter candidates by width>100: engines map invisible helper windows with
    the same title, and picking one makes every capture come back blank.
    """
    r = xdo("search", "--name", TITLE)
    ids = [i for i in r.stdout.split() if i]
    best = None
    for wid in ids:
        g = xdo("getwindowgeometry", "--shell", wid)
        vals = dict(
            line.split("=", 1) for line in g.stdout.splitlines() if "=" in line
        )
        try:
            w = int(vals.get("WIDTH", 0))
            h = int(vals.get("HEIGHT", 0))
        except ValueError:
            continue
        if w > 100 and h > 100:
            # lowest XID = created first = top-level (children have higher)
            cand = (int(wid, 16), wid, vals)
            if best is None or cand[0] < best[0]:
                best = cand
    if not best:
        return None
    return best[1], best[2]


def main():
    xvfb_log = open(os.path.join(work, "xvfb.log"), "w")
    xvfb = subprocess.Popen(
        ["Xvfb", DISP, "-screen", "0", f"{W}x{H}x24", "-ac"],
        stdout=xvfb_log,
        stderr=subprocess.STDOUT,
        start_new_session=True,
    )
    with open(os.path.join(work, "xvfb.pid"), "w") as f:
        f.write(str(xvfb.pid))
    time.sleep(1.5)

    game_log = open(os.path.join(work, "app.log"), "w")
    app = subprocess.Popen(
        [BIN], env=base_env(), stdout=game_log, stderr=subprocess.STDOUT,
        start_new_session=True,
    )
    with open(os.path.join(work, "app.pid"), "w") as f:
        f.write(str(app.pid))

    wid = None
    for _ in range(40):
        if app.poll() is not None:
            print(f"APP_EXITED rc={app.returncode} see {work}/app.log")
            sys.exit(1)
        got = pick_window()
        if got:
            wid = got[0]
            break
        time.sleep(0.5)
    if not wid:
        print(f"NO_WINDOW after 20s; xvfb log tail:\n{open(os.path.join(work,'xvfb.log')).read()[-500:]}")
        sys.exit(1)

    # No WM on bare Xvfb: the window opens at the app default size (1100x720)
    # no matter how big the screen is. Pin it for viewport-accurate evidence.
    xdo("windowsize", wid, str(W), str(H))
    xdo("windowmove", wid, "0", "0")
    time.sleep(0.6)
    xdo("windowfocus", "--sync", wid)
    time.sleep(1.0)
    got = pick_window()
    geom = got[1] if got else {}
    meta = {"display": DISP, "wid": wid, "app_pid": app.pid, "xvfb_pid": xvfb.pid,
            "want": f"{W}x{H}", "geom": geom, "work": work}
    with open(os.path.join(work, "meta.json"), "w") as f:
        json.dump(meta, f, indent=1)
    print("WID=%s" % wid)
    print("META=%s" % json.dumps(meta))


main()
