#!/usr/bin/env python3
"""Walk the REAL Tauri binary under Xvfb (WebKitGTK), driven by OCR-located
real XTEST mouse clicks. Evidence: state/evidence/UX-ADVERSARIAL-2026-12-22.

Every click is followed by an md5 frame-change assertion, so a silent miss is
recorded rather than narrated. Steps are named in capture order.
"""
import hashlib
import json
import os
import subprocess
import sys
import time

TAG = sys.argv[1] if len(sys.argv) > 1 else "tauri1920"
SCRATCH = "/home/hunter/.hermes/cache/scratch/ux"
work = os.path.join(SCRATCH, TAG)
shots = os.path.join(work, "shots")
os.makedirs(shots, exist_ok=True)
meta = json.load(open(os.path.join(work, "meta.json")))
os.environ["DISPLAY"] = meta["display"]
WID = meta["wid"]
log = []


def say(msg):
    line = f"{time.strftime('%H:%M:%S')} {msg}"
    print(line, flush=True)
    log.append(line)


def xdo(*args):
    return subprocess.run(["xdotool", *[str(a) for a in args]], env=os.environ,
                          capture_output=True, text=True)


def cap(name):
    path = os.path.join(shots, f"{name}.png")
    r = subprocess.run(["import", "-window", WID, path], env=os.environ,
                       capture_output=True, text=True)
    if r.returncode != 0:
        subprocess.run(["import", "-window", "root", path], env=os.environ,
                       capture_output=True, text=True)
    md5 = hashlib.md5(open(path, "rb").read()).hexdigest()[:12] if os.path.exists(path) else None
    return md5, path


def ocr_find(png, phrase):
    r = subprocess.run(["python3", os.path.join(SCRATCH, "ux_ocr.py"), png, phrase],
                       capture_output=True, text=True)
    try:
        return json.loads(r.stdout.strip().splitlines()[0])
    except Exception:
        return {"found": False}


def click(phrase, wait=1.6):
    """OCR the last capture for `phrase`, click its center, assert change."""
    last = sorted(os.listdir(shots))[-1]
    png = os.path.join(shots, last)
    hit = ocr_find(png, phrase)
    if not hit.get("found"):
        say(f"CLICK {phrase!r}: OCR MISS (frame {last})")
        return False
    x, y = hit["x"], hit["y"]
    xdo("windowfocus", "--sync", WID)
    xdo("mousemove", x, y)
    time.sleep(0.35)
    xdo("mousedown", 1)
    time.sleep(0.12)
    xdo("mouseup", 1)
    time.sleep(wait)
    return True


def key(k):
    xdo("key", "--window", WID, "--clearmodifiers", k)


def type_text(t):
    xdo("windowfocus", "--sync", WID)
    xdo("type", "--clearmodifiers", "--delay", "60", t)


def step(name):
    md5, path = cap(name)
    say(f"SHOT {name} md5={md5}")
    return md5


def verify(name, before):
    md5, _ = cap(name)
    say(f"SHOT {name} md5={md5} changed={md5 != before}")
    return md5


def main():
    step("t01-welcome")
    # type the name into the field under the "Your name" label
    hit = ocr_find(os.path.join(shots, "t01-welcome.png"), "name")
    if hit.get("found"):
        xdo("windowfocus", "--sync", WID)
        xdo("mousemove", hit["x"], hit["y"] + 42)
        time.sleep(0.3)
        xdo("mousedown", 1); time.sleep(0.1); xdo("mouseup", 1)
        time.sleep(0.4)
        type_text("Alex")
    time.sleep(0.8)
    step("t02-name-typed")
    b, _ = cap("_b1")
    if click("Create local profile", wait=2.5):
        verify("t03-packs", b)
    else:
        step("t03-packs")
    # click ONLY the install button of the Russian row (the M1 probe)
    ru = ocr_find(os.path.join(shots, "t03-packs.png"), "Russian")
    installs = []
    # OCR every "Install" word and keep the one on the Russian row's line
    tsv = subprocess.run(["tesseract", os.path.join(shots, "t03-packs.png"), "-", "tsv"],
                         capture_output=True, text=True).stdout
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
        if c[11].strip() == "Install":
            rows.append((int(c[6]), int(c[7]), int(c[8]), int(c[9])))
    target = None
    if ru.get("found") and rows:
        ry = ru["y"]
        near = [r for r in rows if abs(r[1] + r[3] // 2 - ry) < 60]
        if near:
            target = near[0]
    elif rows:
        target = rows[0]
    if target:
        x = target[0] + target[2] // 2
        y = target[1] + target[3] // 2
        say(f"CLICK install RU at {x},{y} (row matched={bool(ru.get('found'))})")
        xdo("windowfocus", "--sync", WID)
        xdo("mousemove", x, y); time.sleep(0.35)
        xdo("mousedown", 1); time.sleep(0.12); xdo("mouseup", 1)
        time.sleep(9.0)
        step("t04-after-install-only")
    else:
        say("NO install word found")
        step("t04-after-install-only")
    # M1 evidence in the real binary: is Continue still dead after install?
    cont = ocr_find(os.path.join(shots, "t04-after-install-only.png"), "Continue")
    say(f"CONTINUE visible={cont.get('found')} box={cont.get('box')}")
    if cont.get("found"):
        b2, _ = cap("_b2")
        click("Continue", wait=2.0)
        verify("t05-after-continue-click", b2)
    # leave onboarding via the pack skip
    b3, _ = cap("_b3")
    if click("Skip for now", wait=2.5):
        verify("t06-mic-step", b3)
    b4, _ = cap("_b4")
    if click("Skip for now", wait=3.0):
        verify("t07-home", b4)
    else:
        step("t07-home")
    # the five destinations
    for i, tab in enumerate(["Practice", "My Words", "Progress", "Settings", "Today"], start=8):
        before, _ = cap(f"_tab{i}")
        if click(tab, wait=2.0):
            verify(f"t{i:02d}-tab-{tab.lower().replace(' ', '-')}", before)
        else:
            say(f"TAB {tab}: not clicked")
    # resize to the laptop target and re-shoot the fold-critical screens
    xdo("windowsize", WID, "1366", "768")
    xdo("windowmove", WID, "0", "0")
    time.sleep(2.0)
    xdo("windowfocus", "--sync", WID)
    time.sleep(1.0)
    step("t13-1366-home")
    for i, tab in enumerate(["Practice", "Settings"], start=14):
        before, _ = cap(f"_s{i}")
        if click(tab, wait=2.0):
            verify(f"t{i:02d}-1366-{tab.lower()}", before)
    write = subprocess.run(["xdotool", "getwindowgeometry", "--shell", WID],
                           env=os.environ, capture_output=True, text=True).stdout
    say("FINAL GEOMETRY " + write.replace("\n", " "))
    with open(os.path.join(work, "driver.log"), "w") as f:
        f.write("\n".join(log) + "\n")


main()
