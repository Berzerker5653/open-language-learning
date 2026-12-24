#!/usr/bin/env python3
"""REVIEW-SPLIT-REACT-SURFACES-001-D reviewer probe R2: byte-identity by a
DIFFERENT algorithm family than the lane's proof runner.

Lane family: transform the base body (dedent/destructure-prologue swap/
deps.-strip/indent+2) then CONTAINMENT-check the transformed string inside
the slice function.

Reviewer family (this file): (R2.a) behaviour-token census - multiset of all
string/number literals per moved body must match exactly (a behavior change
alters a literal); (R2.b) ORDER-FREE line multiset - every stripped line of
the base body (after only the two declared textual normalizations: drop the
`const {inv...} = deps;` prologue, delete the `deps.` prefix) must appear
exactly once among the stripped lines of the slice body (whose only extra
line is the `const inv = detectInvoke();` prologue), and vice versa;
(R2.c) the owned-state block by line multiset; (R2.d) the moved comment.

Non-vacuity: run with REVIEW_TIP=<base> (tip==base) -> every move check must
FAIL. Run with a mutated copy of the slice -> R2.a/R2.b must fail.
"""
import collections
import os
import re
import subprocess
import sys

BASE = "1a2f6c03"
TIP = os.environ.get("REVIEW_TIP", "c22487a2")
SLICE_MUT = os.environ.get("REVIEW_SLICE_MUT")  # path to a mutated slice copy
ROOT = "/home/hunter/game-dev/LTS"
APP = "apps/desktop/src/App.tsx"
SW = "apps/desktop/src/app/settings-wiring.tsx"
SLICE = "apps/desktop/src/app/profile-restore-slice.ts"

def git_show(rev, path):
    return subprocess.run(["git", "show", f"{rev}:{path}"], cwd=ROOT,
                          capture_output=True, text=True).stdout

fails = []
def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))
    if not ok:
        fails.append(name)

def fn_body(src, pattern):
    m = re.search(pattern, src)
    if not m:
        return None
    depth, j = 0, m.end() - 1
    start = j
    while True:
        if src[j] == "{":
            depth += 1
        elif src[j] == "}":
            depth -= 1
            if depth == 0:
                break
        j += 1
        if j >= len(src):
            return None
    return src[start + 1 : j]

app_base = git_show(BASE, APP)
sw_base = git_show(BASE, SW)
if SLICE_MUT:
    slice_tip = open(SLICE_MUT).read()
else:
    slice_tip = git_show(TIP, SLICE)

LITS = re.compile(r'"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\'|\b\d+\b')
def lits(b):
    return collections.Counter(LITS.findall(b or ""))

PROLOGUE_BASE = re.compile(r"^const \{ inv(?:, restoreChecked)? \} = deps;$")
def norm_lines(body):
    out = []
    for ln in (body or "").split("\n"):
        s = ln.strip()
        if not s:
            continue
        if PROLOGUE_BASE.match(s):
            continue
        out.append(re.sub(r"\bdeps\.", "", s))
    return collections.Counter(out)

for old, new in [("runRestorePreview", "profileRestorePreview"),
                 ("runRestoreConfirm", "profileRestoreConfirm")]:
    bb = fn_body(sw_base, r"export async function " + old + r"\(deps: SettingsWiringDeps\): Promise<void> \{")
    tb = fn_body(slice_tip, r"async function " + new + r"\(\) \{")
    if bb is None or tb is None:
        check(f"R2 {new}: both bodies located", False, f"base={bb is not None} tip={tb is not None}")
        continue
    check(f"R2.a {new}: behaviour-token census equal (strings+numbers)",
          lits(bb) == lits(tb), f"base={sorted(lits(bb))[:6]} tip={sorted(lits(tb))[:6]}")
    lb = norm_lines(bb)
    lt = norm_lines(tb)
    # tip's only legitimate extra line is the local detectInvoke prologue
    lt2 = lt - collections.Counter(["const inv = detectInvoke();"])
    extra_tip = lt2 - lb
    extra_base = lb - lt2
    check(f"R2.b {new}: line-multiset identity (only declared normalizations)",
          not extra_tip and not extra_base,
          f"extra_in_tip={list(extra_tip.elements())[:4]} extra_in_base={list(extra_base.elements())[:4]}")

# R2.c owned-state block: line multiset base App -> slice
m = re.search(r"(  // R06: restoring is preview-first\.[\s\S]*?useState<ImportOutcome \| null>\(null\);)", app_base)
block_base_lines = [l.strip() for l in (m.group(1).split("\n") if m else []) if l.strip()]
check("R2.c1 base App.tsx holds the R06 useState block", bool(m))
sm = re.search(r"(  // R06: restoring is preview-first\.[\s\S]*?useState<ImportOutcome \| null>\(null\);)", slice_tip)
block_tip_lines = [l.strip() for l in (sm.group(1).split("\n") if sm else []) if l.strip()]
check("R2.c2 state block line-multiset identical in slice",
      bool(m) and collections.Counter(block_base_lines) == collections.Counter(block_tip_lines),
      f"base={len(block_base_lines)} lines tip={len(block_tip_lines)} lines")

# R2.d moved runner comment above profileRestorePreview
cmt = "// R06: the check is read-only; the write only happens on the labelled\n  // confirm control, always as a new profile, never over the profile in use."
check("R2.d R06 runner comment present verbatim above the moved preview body",
      cmt in slice_tip)

# R2.e zero diff on the oracle set BASE..TIP (explicit rev range)
ORACLES = ["apps/desktop/src/journeys/export-restore.journey.tsx",
           "apps/desktop/src/settings.tsx",
           "apps/desktop/src/settings.test.tsx",
           "apps/desktop/src/settings-test-fixture.ts"]
d = subprocess.run(["git", "diff", "--name-only", BASE, TIP, "--"] + ORACLES,
                   cwd=ROOT, capture_output=True, text=True).stdout.strip()
check(f"R2.e oracle set (journey/settings/fixture) zero diff {BASE}..{TIP}", d == "", f"changed: {d}")

print(f"\nR2 TOTAL: {len(fails)} FAILED")
sys.exit(1 if fails else 0)
