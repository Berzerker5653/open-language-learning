#!/usr/bin/env python3
"""SPLIT-REACT-SURFACES-001-D measurement battery (reproducible census).

Run:  python3 state/evidence/SPLIT-REACT-SURFACES-001-D/measure_surface_d.py
Prints the mechanical census the D-card decision rests on, at the CURRENT
tree: interface field counts, the App bundle literal, per-runner read-sets,
field ownership sources, and the restore-trio closure proof. Convention:
interface field counts use the 001-C contract (top-level interface fields
only; nested object types not counted)."""
import re
import sys

REPO = "/home/hunter/game-dev/LTS"
SW = f"{REPO}/apps/desktop/src/app/settings-wiring.tsx"
APP = f"{REPO}/apps/desktop/src/App.tsx"


def interface_fields(src, name):
    m = re.search(r"export interface %s(?: extends \w+)? \{(.*?)\n\}" % name, src, re.S)
    body = m.group(1) + "\n"
    fields, depth, cur = [], 0, ""
    for ch in body:
        if ch in "{(":
            depth += 1
        if ch in "})":
            depth -= 1
        if ch == "\n" and depth == 0:
            fields.append(cur)
            cur = ""
        else:
            cur += ch
    out = []
    for f in fields:
        lines = [l for l in f.split("\n") if l.strip() and not l.strip().startswith(("*", "//", "/*"))]
        if not lines:
            continue
        mm = re.match(r"(readonly )?(\w+)[?]?\s*[:<(]", lines[0].strip())
        if mm:
            out.append(mm.group(2))
    return out


def fn_body(src, name):
    m = re.search(r"export async function %s\(deps: \w+\): Promise<void> \{" % name, src)
    s, depth, j = m.end() - 1, 0, m.end() - 1
    while True:
        if src[j] == "{":
            depth += 1
        elif src[j] == "}":
            depth -= 1
            if depth == 0:
                break
        j += 1
    return src[s : j + 1]


def main():
    sw = open(SW).read()
    app = open(APP).read()
    print("== line counts ==")
    for p in (SW, APP, f"{REPO}/apps/desktop/src/app/settings-slice.ts"):
        print(p.split("src/")[-1], sum(1 for _ in open(p)))
    print("App useState declarations:", len(re.findall(r"const \[[^\]]*\] = useState", app)))
    print("App useRef declarations:", len(re.findall(r"= useRef<", app)))

    primed = interface_fields(sw, "SettingsPrimeDeps")
    wiring = interface_fields(sw, "SettingsWiringDeps")
    print("\n== interface field counts (001-C convention) ==")
    print("SettingsPrimeDeps:", len(primed))
    print("SettingsWiringDeps own:", len(wiring), "(total incl inherited:", len(primed) + len(wiring), ")")

    i = app.index("const settingsWiringDeps: SettingsWiringDeps = {")
    start, depth, j = app.index("{", i), 0, app.index("{", i)
    while True:
        if app[j] == "{":
            depth += 1
        elif app[j] == "}":
            depth -= 1
            if depth == 0:
                break
        j += 1
    entries = [
        l.strip().rstrip(",").split(":")[0].strip()
        for l in app[start + 1 : j].split("\n")
        if l.strip() and not l.strip().startswith(("//", "/*"))
    ]
    print("settingsWiringDeps literal entries:", len(entries))
    assert set(entries) == set(primed + wiring), "bundle literal != interface fields"

    runners = ["runSettingsPrimes", "runProfileExport", "runRestorePreview",
               "runRestoreConfirm", "runProfileDelete", "runProfileSwitch"]
    print("\n== per-runner read-sets (deps.X + destructure) ==")
    reads = {}
    for name in runners:
        body = fn_body(sw, name)
        d = re.search(r"const \{([^}]*)\} = deps;", body)
        dest = [x.strip() for x in d.group(1).split(",") if x.strip()] if d else []
        reads[name] = sorted(set(re.findall(r"deps\.(\w+)", body)) | set(dest))
        print(f"{name}: {len(reads[name])} fields -> {reads[name]}")

    five = set().union(*(reads[n] for n in runners[1:]))
    print("\nlifecycle-five union:", len(five))
    dead = set(primed + wiring) - five - set(reads["runSettingsPrimes"])
    print("bundle entries read by NO runner (dead):", sorted(dead) or "none")

    print("\n== restore-trio closure (who touches each restore-owned name, whole tree) ==")
    import subprocess
    for sym in ["restorePath", "setRestorePath", "restoreChecked", "setRestoreChecked",
                "restoreOutcome", "setRestoreOutcome"]:
        out = subprocess.run(
            ["grep", "-rn", "--include=*.tsx", "--include=*.ts", sym,
             f"{REPO}/apps/desktop/src", "--exclude=App.tsx"],
            capture_output=True, text=True).stdout.splitlines()
        ext = [l for l in out if f"src/App.tsx" not in l]
        print(f"{sym}: external files:", sorted({l.split(":")[0].split("/src/")[-1] for l in ext}) or "none")


if __name__ == "__main__":
    sys.exit(main())
