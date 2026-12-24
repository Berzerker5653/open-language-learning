#!/usr/bin/env python3
"""REVIEW-SPLIT-REACT-SURFACES-001-D reviewer probe R1: independent counts.

Different algorithm family from the lane's proof runner (which does
transform+containment+difflib). This probe does per-line grep/brace-scan
counts at two revisions via git show, asserting the claimed deltas.
"""
import re
import subprocess
import sys

BASE = "1a2f6c03"   # commit immediately before the code commit
CODE = "c22487a2"
PRE = "36b1cabe"    # card-stated base (pre-ceremony)
ROOT = "/home/hunter/game-dev/LTS"
APP = "apps/desktop/src/App.tsx"
SW = "apps/desktop/src/app/settings-wiring.tsx"
SLICE = "apps/desktop/src/app/profile-restore-slice.ts"

def git_show(rev, path):
    r = subprocess.run(["git", "show", f"{rev}:{path}"], cwd=ROOT,
                       capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None

results = []
def check(name, ok, detail=""):
    tag = "PASS" if ok else "FAIL"
    results.append(ok)
    print(f"{tag} {name}" + (f"  [{detail}]" if detail else ""))

def wc(s):
    return len(s.split("\n")) - (1 if s.endswith("\n") else 0)

app_base = git_show(BASE, APP)
app_code = git_show(CODE, APP)
app_pre = git_show(PRE, APP)
sw_base = git_show(BASE, SW)
sw_code = git_show(CODE, SW)
sw_pre = git_show(PRE, SW)

# apps tree at PRE must equal apps tree at BASE (ceremony commit touched only state/)
same = all(git_show(PRE, p) == git_show(BASE, p) for p in (APP, SW, SLICE))
check("R1.0 base equivalence: apps/ identical at 36b1cabe and 1a2f6c03", same)

# --- useState counts (declaration pattern) ---
USESTATE_DECL = re.compile(r"const \[[^\]]+\]\s*=\s*useState")
n_base = len(USESTATE_DECL.findall(app_base))
n_code = len(USESTATE_DECL.findall(app_code))
check("R1.1 App.tsx useState decls 138 -> 135", n_base == 138 and n_code == 135,
      f"{n_base} -> {n_code}")

# --- ownership by grep: the trio must have ZERO useState in App.tsx at code ---
for ident in ("restorePath", "restoreChecked", "restoreOutcome"):
    pat = re.compile(r"const \[" + ident)
    in_app_code = len(pat.findall(app_code))
    in_slice = len(pat.findall(git_show(CODE, SLICE) or ""))
    check(f"R1.2 {ident}: 0 useState in App.tsx at {CODE}, present in slice",
          in_app_code == 0 and in_slice == 1, f"app={in_app_code} slice={in_slice}")

slice_code = git_show(CODE, SLICE) or ""
n_slice_us = len(USESTATE_DECL.findall(slice_code))
check("R1.3 slice owns exactly 3 useState", n_slice_us == 3, f"count={n_slice_us}")

# --- line counts ---
sw_wc_base, sw_wc_code = wc(sw_base), wc(sw_code)
check("R1.4 settings-wiring base 239 (lane claim) + tip measured", sw_wc_base == 239,
      f"measured {sw_wc_base} -> {sw_wc_code}")
if sw_wc_code != 200:
    print(f"CLAIM-MISMATCH settings-wiring tip: task-state/notes/card claim 200, measured {sw_wc_code} (gates.log SS6 says 199)")
app_wc_base, app_wc_code = wc(app_base), wc(app_code)
check("R1.5 App.tsx base 3071 (lane claim) + tip measured", app_wc_base == 3071,
      f"measured {app_wc_base} -> {app_wc_code}")
if app_wc_code != 3071:
    print(f"CLAIM-MISMATCH App.tsx tip total: gates.log SS6 claims 3071->3071 (net zero), measured {app_wc_code} (net {app_wc_code - app_wc_base})")
check("R1.6 slice file 86 lines", wc(slice_code) == 86, f"measured {wc(slice_code)}")

# --- bundle literal entries (line-scan, brace depth) ---
def bundle_keys(src):
    i = src.index("const settingsWiringDeps: SettingsWiringDeps = {")
    depth = 0
    out, cur_block = [], None
    lines = src[i:].split("\n")
    depth = 0
    for ln in lines:
        if depth == 1:
            m = re.match(r"\s{4}([A-Za-z_$][\w$]*)\s*[:,]", ln)
            if m:
                out.append(m.group(1))
            elif ln.strip().startswith("}"):
                pass  # closing line of the literal
            elif ln.strip() and not ln.strip().startswith(("//", "/*")):
                out.append("UNPARSE:" + ln.strip()[:30])
        depth += ln.count("{") - ln.count("}")
        if depth == 0 and out:
            break
    return out

bk_base, bk_code = bundle_keys(app_base), bundle_keys(app_code)
RESTORE4 = {"restorePath", "restoreChecked", "setRestoreChecked", "setRestoreOutcome"}
check("R1.7 bundle 36 -> 32 entries", len(bk_base) == 36 and len(bk_code) == 32,
      f"{len(bk_base)} -> {len(bk_code)}")
d = set(bk_base) - set(bk_code)
check("R1.8 bundle diff = exactly the 4 restore fields",
      d == RESTORE4 and not (set(bk_code) - set(bk_base)), f"diff={sorted(d)}")

# --- interface fields (line-scan brace depth) ---
def iface_members(src, name):
    m = re.search(r"export interface " + name + r"(?: extends (\w+))? \{", src)
    if not m:
        return None, None
    parent = m.group(1)
    body = src[m.end():]
    depth, out = 1, []
    for ln in body.split("\n"):
        if depth == 1:
            mm = re.match(r"\s+([A-Za-z_$][\w$]*)\??\s*[:<(]", ln)
            if mm:
                out.append(mm.group(1))
            elif ln.startswith("}"):
                break
            elif ln.strip() and not ln.strip().startswith(("//", "/*", "*", "readonly")):
                out.append("UNPARSE:" + ln.strip()[:40])
        depth += ln.count("{") - ln.count("}")
        if depth <= 0:
            break
    return out, parent

own_base, par_base = iface_members(sw_base, "SettingsWiringDeps")
own_code, par_code = iface_members(sw_code, "SettingsWiringDeps")
prime_base, _ = iface_members(sw_base, "SettingsPrimeDeps")
prime_code, _ = iface_members(sw_code, "SettingsPrimeDeps")
check("R1.9 SettingsWiringDeps own 22 -> 18 (extends %s/%s)" % (par_base, par_code),
      len(own_base) == 22 and len(own_code) == 18,
      f"{len(own_base)} -> {len(own_code)}")
d2 = set(own_base) - set(own_code)
check("R1.10 interface diff = exactly the 4 restore fields",
      d2 == RESTORE4 and not (set(own_code) - set(own_base)), f"diff={sorted(d2)}")
check("R1.11 SettingsPrimeDeps untouched at 14",
      prime_base == prime_code and len(prime_base) == 14,
      f"{len(prime_base)} -> {len(prime_code)}")
tot_base = len(own_base) + len(prime_base)
tot_code = len(own_code) + len(prime_code)
check("R1.12 totals 36 -> 32", tot_base == 36 and tot_code == 32,
      f"{tot_base} -> {tot_code}")

# --- exhaustion half: export/delete/switch NOT silently moved at tip ---
for fn in ("runSettingsPrimes", "runProfileExport", "runProfileDelete", "runProfileSwitch"):
    present = re.search(r"export async function " + fn + r"\b", sw_code) is not None
    check(f"R1.13 {fn} still exported from settings-wiring at {CODE}", present)

# --- read-set re-measure (census reproducibility, from the destructure prologue) ---
def readset(src, fn):
    m = re.search(r"export async function " + fn + r"\(deps: SettingsWiringDeps\): Promise<void> \{", src)
    if not m:
        return None
    body = src[m.end():]
    # body slice: until the closing brace of the function at column 0
    end = body.index("\n}")
    body = body[:end]
    names = set()
    dm = re.search(r"const \{([^}]*)\} = deps;", body, re.S)
    if dm:
        names |= {x.strip() for x in dm.group(1).split(",") if x.strip()}
    names |= set(re.findall(r"\bdeps\.([A-Za-z_$][\w$]*)", body))
    return sorted(names) if names else None

claims = {"runProfileExport": 4, "runProfileDelete": 20, "runProfileSwitch": 23}
for fn, n in claims.items():
    rs = readset(sw_base, fn)
    ok = rs is not None and len(rs) == n
    check(f"R1.14 {fn} read-set = {n} (lane census)", bool(ok),
          f"measured {None if rs is None else len(rs)}")

# session-reset family ownership: every runProfileDelete read-set name is
# App state (useState tuple in App.tsx), an App fn/const, or a settings-slice return
rs_del = readset(sw_base, "runProfileDelete") or []
slice_src = git_show(BASE, "apps/desktop/src/app/settings-slice.ts") or ""
missing = []
for nm in rs_del:
    owned = (re.search(r"\[\s*(?:\w+)?,\s*" + re.escape(nm) + r"\s*\]", app_base) or
             re.search(r"(const|function) " + re.escape(nm) + r"\b", app_base) or
             re.search(r"\[\s*(?:\w+)?,\s*" + re.escape(nm) + r"\s*\]", slice_src) or
             re.search(r"(const|function) " + re.escape(nm) + r"\b", slice_src))
    if not owned:
        missing.append(nm)
check("R1.15 every runProfileDelete dep is owned by App state or settings-slice (no cohesive movable family)",
      not missing, f"unowned: {missing}")

# settingsSwitchArmed: App-owned state at tip AND setSettingsSwitchArmed still an interface member
ssa_state = re.search(r"const \[settingsSwitchArmed", app_code) is not None
ssa_iface = "setSettingsSwitchArmed" in own_code
check("R1.16 settingsSwitchArmed state lives in App.tsx at tip; setter still a wiring field (by census design)",
      ssa_state and ssa_iface, f"app_state={ssa_state} iface={ssa_iface}")

# --- restore identifiers: ZERO in CODE lines of settings-wiring at tip (doc-comment OK) ---
sw_code_lines = [l for l in sw_code.split("\n")
                 if not l.strip().startswith(("*", "/*", "//"))]
sw_leak = [l.strip()[:60] for l in sw_code_lines if re.search(r"[Rr]estore", l)]
check("R1.17 zero 'restore' tokens in settings-wiring CODE lines at tip (doc-block mention sanctioned)",
      not sw_leak, f"hits={sw_leak}")

# --- removed exports gone tree-wide ---
for old in ("runRestorePreview", "runRestoreConfirm"):
    r = subprocess.run(["git", "grep", "-l", old, CODE, "--", "apps/"], cwd=ROOT,
                       capture_output=True, text=True)
    files = [l for l in r.stdout.splitlines() if l]
    check(f"R1.18 {old}: zero refs in apps/ at {CODE}", not files, f"files={files}")

print(f"\nREVIEW R1 TOTAL: {sum(1 for x in results if x)}/{len(results)} PASS, {sum(1 for x in results if not x)} FAIL")
sys.exit(1 if not all(results) else 0)
