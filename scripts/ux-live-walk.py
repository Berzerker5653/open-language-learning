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
- v2.1 (2026-12-15 sweep): AT-SPI oracles. `atclick` resolves an accessible
  NAME to its screen extents and clicks the real center with XTEST mouse (so
  the click is still a real learner-grade click); `dump` appends every visible
  actionable element (role, name, extents, states) to <prefix>-tree.txt so
  copy + geometry are auditable evidence, not vision-model guesses.

Steps file: JSON [{label, act, arg, retry}]; act in:
  sleep <sec> | key <keysym> | type <text> | click "x,y" | backspace <n> |
  shot | focus | wheel <n> | atclick "<accessible name substring>" | dump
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
# ADV_BIN lets a pass walk the debug binary when the release build is stale
# (same frontend bytes; release rebuild is not required for a UX pass).
BIN = os.environ.get("ADV_BIN", os.path.join(REPO, "target/release/lts-desktop"))
OUT = os.environ["ADV_OUT"]
WINDOW_SIZE = os.environ.get("ADV_SIZE", "1920x1080")
XDGO = os.environ["ADV_XDG"]  # fresh XDG_DATA_HOME per pass, required
STEPS = sys.argv[1]
PREFIX = sys.argv[2]

steps = json.load(open(STEPS))


def run(cmd, **kw):
    kw.setdefault("timeout", 60)
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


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
    elif act == "waitfor":
        # poll the AT-SPI tree until SOME element's name/text contains the
        # needle (arg = "seconds|needle"). The inverse of waitgone. Use this
        # for a definitive completion oracle: e.g. waitfor "Installed: Russian"
        # waits until the RU pack row's button aria-label flips to the
        # installed form, which only happens once the ~1-min source build is
        # done. Never trust an md5 frame-change while an indeterminate
        # progress bar is animating — it returns on the first frame.
        secs, _, needle = arg.partition("|")
        deadline = time.time() + float(secs)
        needle = needle.lower()
        while time.time() < deadline:
            app = atspi_app()
            if app is not None:
                for role, name, ext, st, acc in at_walk(app):
                    if needle in (name or "").lower():
                        return True
            time.sleep(2)
        log(f"waitfor TIMEOUT: {needle!r} never appeared within {secs}s")
        return False
    elif act == "waitgone":
        # poll the AT-SPI tree until NO element's name/text contains the
        # needle (arg = "seconds|needle"). Added 2026-12-17: an
        # indeterminate progress bar animates every frame, so waitchange
        # md5 polling returns on the FIRST animated frame — the RU pack
        # build (~1 min) then still ran while the walk clicked ahead and
        # a colliding "Skip for now" (packs step vs mic step) abandoned
        # the install. Three nights of evidence recorded the mic step.
        secs, _, needle = arg.partition("|")
        deadline = time.time() + float(secs)
        needle = needle.lower()
        while time.time() < deadline:
            app = atspi_app()
            found = False
            if app is not None:
                for role, name, ext, st, acc in at_walk(app):
                    if needle in (name or "").lower():
                        found = True
                        break
            if not found:
                return True
            time.sleep(2)
        log(f"waitgone TIMEOUT: {needle!r} still present after {secs}s")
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
    elif act == "atclick":
        ctr = at_find(arg)
        if ctr is None:
            log(f"atclick MISS: no enabled actionable element matches {arg!r}")
            return False
        x, y = ctr
        log(f"atclick {arg!r} -> ({x},{y})")
        focus(WID)
        run(["xdotool", "mousemove", str(x), str(y)])
        time.sleep(0.3)
        run(["xdotool", "mousedown", "1"])
        time.sleep(0.12)
        run(["xdotool", "mouseup", "1"])
    elif act == "atdo":
        acc = at_find_acc(arg)
        if acc is None:
            log(f"atdo MISS: no enabled actionable element matches {arg!r}")
            return False
        ok = at_activate(acc)
        log(f"atdo {arg!r} -> {'OK' if ok else 'do_action FAILED'}")
        return ok
    elif act == "atfocus":
        acc = at_find_acc(arg)
        if acc is None:
            log(f"atfocus MISS: no actionable element matches {arg!r}")
            return False
        try:
            Atspi.Component.grab_focus(acc)
            return True
        except Exception as e:
            log(f"atfocus grab_focus failed: {e}")
            return False
    elif act == "dump":
        dump_tree(arg or "dump")
    return True


# ---------------------------------------------------------------- AT-SPI oracle
AT_APP = None
TREE_PATH = os.path.join(OUT, f"{PREFIX}-tree.txt")


def atspi_app():
    global AT_APP
    if AT_APP is not None:
        return AT_APP
    import gi

    gi.require_version("Atspi", "2.0")
    from gi.repository import Atspi

    globals()["Atspi"] = Atspi
    Atspi.init()
    for attempt in range(60):
        desktop = Atspi.get_desktop(0)
        for i in range(desktop.get_child_count()):
            app = desktop.get_child_at_index(i)
            try:
                nm = (app.get_name() or "").lower() if app else ""
            except Exception:
                continue
            if "lts-desktop" in nm or "openlang" in nm or "language" in nm:
                AT_APP = app
                return app
        time.sleep(0.5)
    names = [
        (Atspi.get_desktop(0).get_child_at_index(i).get_name() or "?")
        for i in range(Atspi.get_desktop(0).get_child_count())
    ]
    log(f"AT-SPI: no matching app on the bus; saw {names}")
    return None


ACTIONABLE = {
    "button", "push button", "toggle button", "link", "entry", "combo box",
    "check box", "radio button", "slider", "spin button", "tab", "menu item",
}


def at_walk(acc, depth=0, out=None):
    if out is None:
        out = []
    if depth > 24 or len(out) > 800:
        return out
    try:
        role = acc.get_role_name()
        name = acc.get_name() or ""
    except Exception:
        return out
    st = set()
    try:
        for s in acc.get_state_set().get_states():
            st.add(str(getattr(s, "name", s)).replace("STATE_TYPE_", "").lower())
    except Exception:
        pass
    if not {"hidden", "invisible"} & st:
        text = ""
        if not name and role not in ACTIONABLE:
            try:
                n = Atspi.Text.get_character_count(acc)
                if 0 < n <= 400:
                    text = Atspi.Text.get_text(acc, 0, n)
            except Exception:
                pass
        ext = None
        if role in ACTIONABLE or text:
            try:
                e = Atspi.Component.get_extents(acc, Atspi.CoordType.SCREEN)
                ext = (e.x, e.y, e.width, e.height)
            except Exception:
                pass
        out.append((role, name or text, ext, st, acc))
    for i in range(min(acc.get_child_count(), 80)):
        try:
            child = acc.get_child_at_index(i)
        except Exception:
            continue
        if child is not None:
            at_walk(child, depth + 1, out)
    return out


def at_find_acc(needle):
    """AT-SPI accessible of the first ENABLED actionable element whose name
    contains needle. PITFALL (2026-12-15): screen-transition layout settling
    makes extents lie (observed: button clicked 464px below its real spot);
    do_action/grab_focus take no coordinates and are immune — prefer atdo."""
    app = atspi_app()
    if app is None:
        return None
    needle = needle.lower()
    for _ in range(12):
        for role, name, ext, st, acc in at_walk(app):
            if role in ACTIONABLE and "disabled" not in st and needle in name.lower():
                return acc
        time.sleep(0.5)
    return None


def at_activate(acc):
    try:
        n = Atspi.Action.get_n_actions(acc)
        if n and n > 0:
            return Atspi.Action.do_action(acc, 0)
    except Exception:
        pass
    return False


def at_find(needle):
    """Screen center of the first ENABLED actionable element whose accessible
    name contains the needle (case-insensitive). Polls: tree can lag a render."""
    app = atspi_app()
    if app is None:
        return None
    needle = needle.lower()
    for _ in range(12):
        for role, name, ext, st, acc in at_walk(app):
            if role in ACTIONABLE and ext and "disabled" not in st and needle in name.lower():
                return ext[0] + ext[2] // 2, ext[1] + ext[3] // 2
        time.sleep(0.5)
    return None


def dump_tree(label):
    app = atspi_app()
    with open(TREE_PATH, "a") as f:
        f.write(f"\n===== {time.strftime('%H:%M:%S')} {label} =====\n")
        if app is None:
            f.write("AT-SPI unavailable\n")
            return
        for role, name, ext, st, acc in at_walk(app):
            if not name and not ext:
                continue
            pos = f" @({ext[0]},{ext[1]} {ext[2]}x{ext[3]})" if ext else ""
            fl = ",".join(sorted(st - {"visible", "showing", "enabled"})) or "-"
            f.write(f"{role}\t{fl}{pos}\t{name[:160]}\n")


WID = None
XVFB = None
GAME = None
try:
    os.makedirs(OUT, exist_ok=True)
    other = subprocess.run(["pgrep", "-a", "lts-desktop"], capture_output=True, text=True).stdout.strip()
    running = [ln for ln in other.splitlines() if BIN in ln]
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
    # PITFALL (2026-12-15 sweep): the app's Linux data dir is $HOME/.local/share/openlang
    # REGARDLESS of XDG_DATA_HOME (see resolve_data_dir in lib.rs) — XDG overrides alone
    # point the walk at the OWNER'S REAL profiles.db. LTS_DATA_DIR is the app's isolation
    # hook; it must be set or this driver refuses to run against live data.
    if os.environ.get("ADV_ALLOW_REAL_DATA") != "1":
        env["LTS_DATA_DIR"] = XDGO + "-appdata"
    else:
        log("WARN ADV_ALLOW_REAL_DATA=1 — walking the real user data dir (owner-approved use only)")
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
        # 2026-12-17: honor do_act's return value. Previously an atdo MISS /
        # do_action FAILED was logged "[act] ok" whenever the frame changed —
        # and an animating progress bar changes every frame — so the walk
        # advanced on a false premise (this is how three nights of passes
        # silently never left the mic step).
        ok = do_act(act, arg)
        time.sleep(0.8)
        if not expect:
            log(f"STEP {i+1:02d} {label} [{act}]" + ("" if ok else " ACTION-FAILED"))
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
            log(f"STEP {i+1:02d} {label} [{act}]" + (" ok" if ok else " ok-but-action-reported-fail"))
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
