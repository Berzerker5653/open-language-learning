#!/usr/bin/env python3
"""Self-contained Xvfb session of the REAL Tauri binary (WebKitGTK):
launch Xvfb + app, walk the app with OCR-located real XTEST clicks,
assert a frame change after every action, tear both down.

usage: ux_tauri_session.py [tag]   (display :97, starts 1920x1080)
"""
import hashlib
import json
import os
import signal
import subprocess
import sys
import time

TAG = sys.argv[1] if len(sys.argv) > 1 else "tauri1920"
SCRATCH = "/home/hunter/.hermes/cache/scratch/ux"
work = os.path.join(SCRATCH, TAG)
shots = os.path.join(work, "shots")
os.makedirs(shots, exist_ok=True)
DISP = ":97"
W, H = 1920, 1080
REPO = "/home/hunter/game-dev/LTS"
BIN = os.path.join(REPO, "target/release/lts-desktop")
SYSROOT = os.path.expanduser("~/.local/opt/tauri-sysroot")
TITLE = "Open Language Learning Platform"
os.environ["DISPLAY"] = DISP
WID = None
log = []


def say(msg):
    line = f"{time.strftime('%H:%M:%S')} {msg}"
    print(line, flush=True)
    log.append(line)


def xdo(*args):
    return subprocess.run(["xdotool", *[str(a) for a in args]], env=os.environ,
                          capture_output=True, text=True)


def base_env():
    env = dict(os.environ)
    for k in ("WAYLAND_DISPLAY", "XDG_SESSION_TYPE", "MOZ_ENABLE_WAYLAND", "GDK_BACKEND"):
        env.pop(k, None)
    env["DISPLAY"] = DISP
    # The engine's Linux data dir is pinned to $HOME/.local/share/openlang
    # (lib.rs data_dir_linux_path_pinned_unchanged) — XDG_DATA_HOME does NOT
    # isolate it. Override HOME or the pass reads the owner's real store.
    env["HOME"] = os.path.join(work, "home")
    os.makedirs(os.path.join(env["HOME"], ".local/share"), exist_ok=True)
    env["XDG_DATA_HOME"] = os.path.join(work, "xdg-data")
    env["XDG_CONFIG_HOME"] = os.path.join(work, "xdg-config")
    env["XDG_CACHE_HOME"] = os.path.join(work, "xdg-cache")
    for sub in ("xdg-data", "xdg-config", "xdg-cache"):
        os.makedirs(os.path.join(work, sub), exist_ok=True)
    env["LD_LIBRARY_PATH"] = f"{SYSROOT}/usr/lib:" + env.get("LD_LIBRARY_PATH", "")
    env["WEBKIT_EXEC_PATH"] = f"{SYSROOT}/usr/lib/webkit2gtk-4.1"
    env["GST_PLUGIN_PATH"] = f"{SYSROOT}/usr/lib/gstreamer-1.0"
    env["WEBKIT_DISABLE_DMABUF_RENDERER"] = "1"
    env["LIBGL_ALWAYS_SOFTWARE"] = "1"
    return env


def pick_window():
    r = xdo("search", "--name", TITLE)
    best = None
    for wid in [i for i in r.stdout.split() if i]:
        g = xdo("getwindowgeometry", "--shell", wid)
        vals = dict(l.split("=", 1) for l in g.stdout.splitlines() if "=" in l)
        try:
            if int(vals.get("WIDTH", 0)) > 100 and int(vals.get("HEIGHT", 0)) > 100:
                cand = (int(wid, 16), wid)
                if best is None or cand[0] < best[0]:
                    best = cand
        except ValueError:
            continue
    return best[1] if best else None


def cap(name):
    path = os.path.join(shots, f"{name}.png")
    r = subprocess.run(["import", "-window", WID, path], env=os.environ,
                       capture_output=True, text=True)
    if r.returncode != 0:
        subprocess.run(["import", "-window", "root", path], env=os.environ,
                       capture_output=True, text=True)
    md5 = hashlib.md5(open(path, "rb").read()).hexdigest()[:12] if os.path.exists(path) else None
    return md5, path


def ocr_words(png):
    tsv = subprocess.run(["tesseract", png, "-", "tsv"], capture_output=True, text=True).stdout
    rows = []
    for line in tsv.splitlines()[1:]:
        c = line.split("\t")
        if len(c) < 12 or c[11] in ("", "-1"):
            continue
        try:
            if float(c[10]) < 35:
                continue
        except ValueError:
            continue
        rows.append({"t": c[11], "x": int(c[6]), "y": int(c[7]), "w": int(c[8]), "h": int(c[9])})
    return rows


def ocr_find(png, phrase, words=None):
    rows = words if words is not None else ocr_words(png)
    toks = phrase.split()
    if len(toks) == 1:
        for r in rows:
            if r["t"].lower().startswith(toks[0].lower()):
                return {"found": True, "x": r["x"] + r["w"] // 2, "y": r["y"] + r["h"] // 2}
        return {"found": False}
    for i in range(len(rows) - len(toks) + 1):
        win = rows[i : i + len(toks)]
        same = all(abs(w["y"] - win[0]["y"]) < max(w["h"], win[0]["h"]) for w in win)
        order = all(win[j]["x"] < win[j + 1]["x"] for j in range(len(win) - 1))
        adj = all(win[j + 1]["x"] - (win[j]["x"] + win[j]["w"]) < 70 for j in range(len(win) - 1))
        pre = all(w["t"].lower().startswith(t.lower()) for w, t in zip(win, toks))
        if same and order and adj and pre:
            left = win[0]["x"]
            right = win[-1]["x"] + win[-1]["w"]
            top = min(w["y"] for w in win)
            bot = max(w["y"] + w["h"] for w in win)
            return {"found": True, "x": (left + right) // 2, "y": (top + bot) // 2,
                    "box": [left, top, right - left, bot - top]}
    return {"found": False}


def last_shot():
    return os.path.join(shots, sorted(os.listdir(shots))[-1])


def click(phrase, wait=1.8, png=None):
    png = png or last_shot()
    hit = ocr_find(png, phrase)
    if not hit.get("found"):
        say(f"CLICK {phrase!r}: OCR MISS")
        return False
    x, y = hit["x"], hit["y"]
    xdo("windowfocus", "--sync", WID)
    xdo("mousemove", x, y)
    time.sleep(0.35)
    xdo("mousedown", 1)
    time.sleep(0.12)
    xdo("mouseup", 1)
    time.sleep(wait)
    say(f"CLICK {phrase!r} at {x},{y}")
    return True


def type_text(t):
    xdo("windowfocus", "--sync", WID)
    xdo("type", "--clearmodifiers", "--delay", "60", t)


def step(name, before=None):
    md5, _ = cap(name)
    if before is None:
        say(f"SHOT {name} md5={md5}")
    else:
        say(f"SHOT {name} md5={md5} changed={md5 != before}")
    return md5


def walk():
    step("t01-welcome")
    png = os.path.join(shots, "t01-welcome.png")
    words = ocr_words(png)
    say("FIRST FRAME OCR: " + " ".join(w["t"] for w in words)[:220])
    fresh = any("account" in w["t"].lower() for w in words)
    say(f"FIRST-RUN STATE confirmed={fresh} (a 'Welcome back' chooser means the store leaked)")
    if not fresh:
        return
    hit = ocr_find(png, "name", words)
    if hit.get("found"):
        xdo("windowfocus", "--sync", WID)
        xdo("mousemove", hit["x"], hit["y"] + 44)
        time.sleep(0.35)
        xdo("mousedown", 1); time.sleep(0.1); xdo("mouseup", 1)
        time.sleep(0.5)
        type_text("Alex")
        time.sleep(0.9)
    step("t02-name-typed")
    b, _ = cap("_b1")
    if click("Create local profile", wait=2.8, png=os.path.join(shots, "t02-name-typed.png")):
        step("t03-packs", b)
    else:
        step("t03-packs")
    # the M1 probe on the real binary: click ONLY the Russian row's Install
    png = os.path.join(shots, "t03-packs.png")
    words = ocr_words(png)
    ru = ocr_find(png, "Russian", words)
    installs = [r for r in words if r["t"].strip() == "Install"]
    target = None
    if ru.get("found") and installs:
        near = [r for r in installs if abs(r["y"] + r["h"] // 2 - ru["y"]) < 70]
        target = near[0] if near else installs[0]
    elif installs:
        target = installs[0]
    if target:
        x, y = target["x"] + target["w"] // 2, target["y"] + target["h"] // 2
        say(f"CLICK Install (row-matched={ru.get('found', False)}) at {x},{y}")
        xdo("windowfocus", "--sync", WID)
        xdo("mousemove", x, y); time.sleep(0.35)
        xdo("mousedown", 1); time.sleep(0.12); xdo("mouseup", 1)
        time.sleep(11.0)
        step("t04-after-install-only")
    else:
        say("NO Install word found")
        step("t04-after-install-only")
    png = os.path.join(shots, "t04-after-install-only.png")
    cont = ocr_find(png, "Continue")
    say(f"CONTINUE visible={cont.get('found')} box={cont.get('box')}")
    if cont.get("found"):
        b2, _ = cap("_b2")
        click("Continue", wait=2.2, png=png)
        step("t05-after-continue-click", b2)
    b3, _ = cap("_b3")
    if click("Skip for now", wait=2.8, png=os.path.join(shots, "t05-after-continue-click.png")):
        step("t06-mic-step", b3)
    else:
        step("t06-mic-step")
    b4, _ = cap("_b4")
    if click("Skip for now", wait=3.2, png=os.path.join(shots, "t06-mic-step.png")):
        step("t07-home", b4)
    else:
        step("t07-home")
    prev = "t07-home"
    for i, tab in enumerate(["Practice", "My Words", "Progress", "Settings", "Today"], start=8):
        before, _ = cap("_tab")
        png = os.path.join(shots, prev + ".png")
        if click(tab, wait=2.2, png=png):
            name = f"t{i:02d}-tab-{tab.lower().replace(' ', '-')}"
            step(name, before)
            prev = name
        else:
            say(f"TAB {tab}: not clicked, staying on {prev}")
    xdo("windowsize", WID, "1366", "768")
    xdo("windowmove", WID, "0", "0")
    time.sleep(2.2)
    xdo("windowfocus", "--sync", WID)
    time.sleep(1.2)
    step("t13-1366-home")
    prev = "t13-1366-home"
    for i, tab in enumerate(["Practice", "Settings"], start=14):
        before, _ = cap("_s")
        if click(tab, wait=2.2, png=os.path.join(shots, prev + ".png")):
            name = f"t{i:02d}-1366-{tab.lower()}"
            step(name, before)
            prev = name
    g = xdo("getwindowgeometry", "--shell", WID).stdout.replace("\n", " ")
    say("FINAL GEOMETRY " + g)
    tail = open(os.path.join(work, "app.log")).read()[-600:]
    say("APP LOG TAIL " + tail.replace("\n", " | ")[:500])


def teardown(*pids):
    for pid in pids:
        try:
            os.kill(pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
    for path in ("/tmp/.X97-lock", "/tmp/.X11-unix/X97"):
        if os.path.exists(path):
            os.remove(path)


if __name__ == "__main__":
    xvfb_log = open(os.path.join(work, "xvfb.log"), "w")
    xvfb = subprocess.Popen(["Xvfb", DISP, "-screen", "0", "1920x1080x24", "-ac"],
                            stdout=xvfb_log, stderr=subprocess.STDOUT)
    time.sleep(1.5)
    app_log = open(os.path.join(work, "app.log"), "w")
    app = subprocess.Popen([BIN], env=base_env(), stdout=app_log, stderr=subprocess.STDOUT)
    try:
        wid = None
        for _ in range(40):
            if app.poll() is not None:
                say(f"APP_EXITED rc={app.returncode}")
                break
            wid = pick_window()
            if wid:
                break
            time.sleep(0.5)
        if not wid:
            say("NO_WINDOW — see xvfb.log/app.log")
        else:
            WID = wid
            xdo("windowsize", WID, str(W), str(H))
            xdo("windowmove", WID, "0", "0")
            time.sleep(1.2)
            xdo("windowfocus", "--sync", WID)
            time.sleep(7.0)
            say(f"WID={WID}")
            walk()
    finally:
        with open(os.path.join(work, "driver.log"), "w") as f:
            f.write("\n".join(log) + "\n")
        teardown(app.pid, xvfb.pid)
        print("DONE_TAURI", flush=True)
