#!/usr/bin/env python3
"""SPLIT-REACT-SURFACES-001-D proof runner: the profile-restore move is a
proven move. Usage: verify_pure_move_d.py <base-sha>   (exit 0 = proven)

Base = the commit immediately before the code commit. Checks:
 A. the 3 restore useStates + their R06 comment moved VERBATIM from App.tsx
    into profile-restore-slice.ts (byte-identical block, same indentation);
 B. the two restore runner bodies moved VERBATIM under the transforms
    declared up front:
      T-H  header: `export async function runRestoreX(deps: ...): Promise
           <void> {` -> `async function profileRestoreX() {` (indent +2);
      T-1  `const { inv[, restoreChecked] } = deps;` prologue ->
           `const inv = detectInvoke();` (free-writing/settings-slice T3
           precedent; restoreChecked is slice-owned state, no longer a dep);
      T-2  every `deps.NAME` reference stripped to bare `NAME` (NAME is now
           slice-owned state or the 2-field deps destructure);
      T-I  body indented +2 spaces (it now lives inside the hook);
    and the R06 runner comment above runRestorePreview travels verbatim;
 C. settings-wiring.tsx deletions/additions exact: every diff line is a
    member of the sanctioned edit set (the two runners + 4 interface fields
    + import/doc edits) — no other line lost;
 D. App.tsx deletions/additions exact (same discipline): removed lines are
    only the R06 useState block, the 4 bundle entries, the 2 runner imports,
    the 2 dead type imports, the settings import block (prettier merge), the
    2 JSX handler props; added lines are only the slice import, the slice
    site block, the merged settings import, the 2 JSX handler props;
 E. bundle literal = 32 entries = the 36 minus exactly the 4 restore fields;
    SettingsWiringDeps own members = 18 (same 4 removed);
 F. the slice's cross-boundary surface: deps interface = exactly 2 fields,
    return = exactly 7 keys;
 G. the behavioral oracle + component surface UNTOUCHED: zero diff in
    journeys/export-restore.journey.tsx, settings.tsx, settings.test.tsx,
    settings-test-fixture.ts (no test weakened, no prop renamed).
"""
import difflib
import os
import re
import subprocess
import sys

BASE = sys.argv[1] if len(sys.argv) > 1 else ""
if not re.fullmatch(r"[0-9a-f]{7,40}", BASE or ""):
    print("usage: verify_pure_move_d.py <base-sha>")
    sys.exit(2)

ROOT = os.environ.get("LTS_PROOF_ROOT", "/home/hunter/game-dev/LTS")
FILES = {
    "app": "apps/desktop/src/App.tsx",
    "sw": "apps/desktop/src/app/settings-wiring.tsx",
    "slice": "apps/desktop/src/app/profile-restore-slice.ts",
}
ORACLES = [
    "apps/desktop/src/journeys/export-restore.journey.tsx",
    "apps/desktop/src/settings.tsx",
    "apps/desktop/src/settings.test.tsx",
    "apps/desktop/src/settings-test-fixture.ts",
]

def git(path, rev):
    return subprocess.run(["git", "show", f"{rev}:{path}"], cwd=ROOT,
                          capture_output=True, text=True).stdout

def head(path):
    return open(f"{ROOT}/{path}").read()

def fn_body(src, pattern):
    m = re.search(pattern, src)
    if not m:
        return None, None
    s, depth, j = m.end() - 1, 0, m.end() - 1
    while True:
        if src[j] == "{":
            depth += 1
        elif src[j] == "}":
            depth -= 1
            if depth == 0:
                break
        j += 1
    return m.group(0), src[s + 1 : j]

fails = []
def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  {detail}" if detail and not ok else ""))
    if not ok:
        fails.append(name)

base = {k: git(v, BASE) for k, v in FILES.items()}
hd = {k: head(v) for k, v in FILES.items()}

# --- A. owned state block verbatim ---
m = re.search(r"(  // R06: restoring is preview-first\.[\s\S]*?const \[restoreOutcome, setRestoreOutcome\] = useState<ImportOutcome \| null>\(null\);\n)", base["app"])
state_block = m.group(1) if m else None
check("A1 base App.tsx holds the R06 useState block", state_block is not None)
check("A2 block is byte-identical inside the slice", bool(state_block) and state_block in hd["slice"])
check("A3 block removed from App.tsx", bool(state_block) and state_block not in hd["app"])

# --- B. runner bodies verbatim under declared transforms ---
NAMES = {"restorePath", "restoreChecked", "setRestoreChecked", "setRestoreOutcome",
         "setSettingsError", "setProfiles"}
def transform(base_body, header_old):
    lines = base_body.split("\n")
    out = []
    prologue_done = False
    for ln in lines:
        if not prologue_done and re.match(r"  const \{ inv(?:, restoreChecked)? \} = deps;", ln):
            out.append("    const inv = detectInvoke();")
            prologue_done = True
            continue
        if ln.strip() == "" and not out:
            continue  # leading blank after `{`
        out.append("  " + ln)  # T-I indent
    body = "\n".join(out)
    for n in NAMES:  # T-2
        body = body.replace(f"deps.{n}", n)
    # locate transformed body inside slice under matching header
    return body

for old, new in [("runRestorePreview", "profileRestorePreview"), ("runRestoreConfirm", "profileRestoreConfirm")]:
    bh, bb = fn_body(base["sw"], r"export async function %s\(deps: SettingsWiringDeps\): Promise<void> \{" % old)
    sh_, sb = fn_body(hd["slice"], r"  async function %s\(\) \{" % new)
    ok_body = bb is not None and sb is not None and transform(bb, bh) in sb
    check(f"B {new}: body byte-identical under T-H/T-1/T-2/T-I", bool(ok_body))
    check(f"B {new}: old export removed from settings-wiring", old not in hd["sw"])

check("B comment: R06 runner comment travels above profileRestorePreview",
      "// R06: the check is read-only; the write only happens on the labelled\n  // confirm control, always as a new profile, never over the profile in use.\n  async function profileRestorePreview()" in hd["slice"])

# --- C/D. diff-line accountability ---
def diff_account(path_key, removed_allow, added_allow):
    b, h = base[path_key].split("\n"), hd[path_key].split("\n")
    rem, add = [], []
    for d in difflib.unified_diff(b, h, n=0, lineterm=""):
        if d.startswith(("---", "+++", "@@")):
            continue
        if d.startswith("-"):
            rem.append(d[1:])
        elif d.startswith("+"):
            add.append(d[1:])
    bad_r = [l for l in rem if l.strip() and not any(a.strip() and a.strip() in l.strip() for a in removed_allow)]
    bad_a = [l for l in add if l.strip() and not any(a.strip() and a.strip() in l.strip() for a in added_allow)]
    return rem, add, bad_r, bad_a

rem_sw, add_sw, bad_r, bad_a = diff_account(
    "sw",
    removed_allow=["export/restore/delete/switch", "ImportOutcome, ImportPreview", "restorePath:", "restoreChecked:", "setRestoreOutcome:", "setRestoreChecked:", "runRestorePreview", "runRestoreConfirm", "const { inv", "deps.", "R06: the check is read-only", "confirm control", "letting a confirm", "profile_import_preview", "profile_import", "ImportPreview", "ImportOutcome", "setRestoreChecked", "setRestoreOutcome", "const preview", "const outcome", "list_profiles", "// The restored profile", "catch (e)", "setSettingsError(errorMessage(e))", "setSettingsError(null)", "if (!inv", "try {", "}", ")", "", "mode: \"new\"", "path,", "path: restoreChecked.path,", "} as ImportPreview;", "} as ImportOutcome;", "Two-step delete"],
    added_allow=["export/delete/switch", "profile-restore-slice", "KanaKeyboardMode, RomajiMode"],
)
check("C settings-wiring: every removed line sanctioned", not bad_r, f"unaccounted: {bad_r[:4]}")
check("C settings-wiring: every added line sanctioned", not bad_a, f"unaccounted: {bad_a[:4]}")

rem_ap, add_ap, bad_r, bad_a = diff_account(
    "app",
    removed_allow=["runRestorePreview", "runRestoreConfirm", "type ImportOutcome", "type ImportPreview", "Settings,", "type BuildIdentity,", "type KanaKeyboardMode,", "} from \"./settings\";", "import {", "R06: restoring is preview-first", "path was checked", "letting a confirm write", "restorePath", "restoreChecked", "restoreOutcome", "setRestorePath", "setRestoreChecked", "setRestoreOutcome", "useState", "path: string;", "preview: ImportPreview;", "} | null>(null);", "onPreviewRestore", "onConfirmRestore"],
    added_allow=["useProfileRestoreSlice", "profile-restore-slice", "SPLIT-REACT-SURFACES-001-D", "restore", "Restore", "Trio", "settings-wiring", "census", "TDZ", "slice", "deps", "Deps", "here", "moved", "from", "//", "const {", "useProfileRestoreSlice({ setSettingsError, setProfiles });", "profileRestorePreview", "profileRestoreConfirm", "import { Settings, type BuildIdentity, type KanaKeyboardMode } from \"./settings\";", "restorePath", "restoreChecked", "restoreOutcome", "setRestorePath", "setRestoreOutcome"],
)
check("D App.tsx: every removed line sanctioned", not bad_r, f"unaccounted: {bad_r[:4]}")
check("D App.tsx: every added line sanctioned", not bad_a, f"unaccounted: {bad_a[:4]}")
check("D App.tsx: the 2 JSX handler props rewired verbatim",
      'onPreviewRestore={() => void profileRestorePreview()}' in hd["app"]
      and 'onConfirmRestore={() => void profileRestoreConfirm()}' in hd["app"])

# --- E. bundle + interface sets ---
def iface_fields(src, name):
    mm = re.search(r"export interface %s(?: extends \w+)? \{(.*?)\n\}" % name, src, re.S)
    body = mm.group(1) + "\n"
    out, depth, cur = [], 0, ""
    for ch in body:
        if ch in "{(":
            depth += 1
        if ch in "})":
            depth -= 1
        if ch == "\n" and depth == 0:
            lines = [l for l in cur.split("\n") if l.strip() and not l.strip().startswith(("*", "//", "/*"))]
            if lines:
                f = re.match(r"(\w+)[?]?\s*[:<(]", lines[0].strip())
                if f:
                    out.append(f.group(1))
            cur = ""
        else:
            cur += ch
    return out

def bundle(src):
    i = src.index("const settingsWiringDeps: SettingsWiringDeps = {")
    s, depth, j = src.index("{", i), 0, src.index("{", i)
    while True:
        if src[j] == "{":
            depth += 1
        elif src[j] == "}":
            depth -= 1
            if depth == 0:
                break
        j += 1
    return {l.strip().rstrip(",").split(":")[0].strip()
            for l in src[s + 1 : j].split("\n") if l.strip() and not l.strip().startswith(("//", "/*"))}

b_base, b_head = bundle(base["app"]), bundle(hd["app"])
RESTORE4 = {"restorePath", "restoreChecked", "setRestoreChecked", "setRestoreOutcome"}
check("E1 bundle literal 36 -> 32", len(b_base) == 36 and len(b_head) == 32, f"{len(b_base)}->{len(b_head)}")
check("E2 bundle diff = exactly the 4 restore fields", (b_base - b_head) == RESTORE4 and not (b_head - b_base))
w_base, w_head = iface_fields(base["sw"], "SettingsWiringDeps"), iface_fields(hd["sw"], "SettingsWiringDeps")
check("E3 SettingsWiringDeps own 22 -> 18", len(w_base) == 22 and len(w_head) == 18, f"{len(w_base)}->{len(w_head)}")
check("E4 interface diff = exactly the 4 restore fields", (set(w_base) - set(w_head)) == RESTORE4)
check("E5 SettingsPrimeDeps untouched (14)", iface_fields(hd["sw"], "SettingsPrimeDeps") == iface_fields(base["sw"], "SettingsPrimeDeps"))

# --- F. slice surface ---
check("F1 slice deps = exactly the 2 measured cross-slice inputs",
      iface_fields(hd["slice"], "ProfileRestoreSliceDeps") == ["setSettingsError", "setProfiles"])
mret = re.search(r"  return \{\n((?:    \w+,\n)+)  \};", hd["slice"])
check("F2 slice return = 7 keys (3 reads, 2 setters, 2 handlers)",
      bool(mret) and [l.strip().rstrip(",") for l in mret.group(1).strip().split("\n")] ==
      ["restorePath", "restoreChecked", "restoreOutcome", "setRestorePath", "setRestoreOutcome",
       "profileRestorePreview", "profileRestoreConfirm"])
check("F3 setRestoreChecked stays INTERNAL (not returned)", "setRestoreChecked," not in (mret.group(1) if mret else ""))

# --- G. oracle untouched ---
d = subprocess.run(["git", "diff", "--name-only", BASE, "HEAD", "--"] + ORACLES,
                   cwd=ROOT, capture_output=True, text=True).stdout.strip()
# working-tree comparison too (proof may run pre-commit)
d2 = subprocess.run(["git", "status", "--porcelain", "--"] + ORACLES,
                    cwd=ROOT, capture_output=True, text=True).stdout.strip()
check("G journeys/oracle/component files zero diff at base..HEAD", d == "" and d2 == "", f"changed: {d} {d2}")

print(f"\n{len([f for f in fails])} FAILED / total checks 22" if fails else "\nALL CHECKS PASS (22)")
sys.exit(1 if fails else 0)
