#!/usr/bin/env python3
"""SPLIT-REACT-SURFACES-001 slice 001A byte-identity proof.

Compares the COMMITTED path-view.tsx / goal-map.tsx / home.tsx against the
base home.tsx, independently of the carve script: extracts each cluster body
from the committed modules (stripping only the documented module header /
import block) and requires byte identity with the base ranges, modulo the
two sanctioned module-boundary export keywords.

Allowed deviations (state/notes/SPLIT-REACT-SURFACES-001.md phase 1):
  1. `const STATE_LABELS` -> `export const STATE_LABELS` (goal-map.tsx)
  2. `const BAND_HEADERS` -> `export const BAND_HEADERS` (goal-map.tsx)
Everything else must be byte-identical.

Checks:
  A. goal-map.tsx body == base[812-924] + blank + base[1862-2026]
     (after reversing the two export keywords)
  B. path-view.tsx body == base[926-1860]
  C. home.tsx: doc lines 1-8 byte-identical; core (PlannedItem..EOF) ==
     base[14-810]; base import lines 11 (PackText) + 13 (EmptyState) kept
     byte-identical; base lines 10 (react) + 12 (DimProgress) removed.
  D. removal exactness: no moved symbol's base declaration line survives in
     home.tsx.
  E. re-export surface: every symbol exported from base home.tsx is still
     exported from head home.tsx with the same kind (value vs type).

Usage: python3 verify_pure_move.py [base_sha]   (default 8e0f4201)
Exit 0 = proven. Exit 1 = deviation (printed).
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
SRC = os.path.join(REPO, "apps", "desktop", "src")

base_sha = sys.argv[1] if len(sys.argv) > 1 else "8e0f4201"


def git_base(path):
    return subprocess.run(
        ["git", "show", f"{base_sha}:{path}"],
        capture_output=True, text=True, cwd=REPO, check=True,
    ).stdout


def committed(path):
    with open(os.path.join(SRC, path), encoding="utf-8") as f:
        return f.read()


base_home = git_base("apps/desktop/src/home.tsx").split("\n")
goal_map = committed("goal-map.tsx")
path_view = committed("path-view.tsx")
home_new = committed("home.tsx")

failures = []


def check(name, ok, detail=""):
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {name}" + (f" — {detail}" if detail and not ok else ""))
    if not ok:
        failures.append(name)


def seg(lines, a, b):  # 1-indexed inclusive
    return "\n".join(lines[a - 1 : b])


def strip_header(text):
    """Remove the documented module header: everything through the last
    top-of-file import line plus the blank line after it."""
    lines = text.split("\n")
    last_import = max(i for i, ln in enumerate(lines) if ln.startswith("import "))
    assert lines[last_import + 1] == "", "blank line after last import expected"
    return "\n".join(lines[last_import + 2 :])


# --- A. goal-map.tsx body byte-identity -----------------------------------
body = strip_header(goal_map)
expected = seg(base_home, 812, 924) + "\n\n" + seg(base_home, 1862, 2026) + "\n"
reversed_body = body.replace(
    "export const STATE_LABELS: Record<string, string> = {",
    "const STATE_LABELS: Record<string, string> = {",
).replace("export const BAND_HEADERS: Record<", "const BAND_HEADERS: Record<")
check(
    "A. goal-map.tsx body == base 812-924 + 1862-2026 (modulo 2 export keywords)",
    reversed_body == expected,
    "first difference: "
    + next(
        (
            f"line {i+1}: {a!r} != {b!r}"
            for i, (a, b) in enumerate(
                zip(reversed_body.split("\n"), expected.split("\n"))
            )
            if a != b
        ),
        "length differs",
    ),
)
check(
    "A2. the two export keywords are the ONLY deviations",
    body.count("export const STATE_LABELS") == 1
    and body.count("export const BAND_HEADERS") == 1
    and reversed_body.count("export ") == expected.count("export "),
)

# --- B. path-view.tsx body byte-identity ----------------------------------
body_pv = strip_header(path_view)
check("B. path-view.tsx body == base 926-1860", body_pv == seg(base_home, 926, 1860) + "\n")

# --- C. home.tsx structure --------------------------------------------------
head_lines = home_new.split("\n")
check("C1. home.tsx doc lines 1-8 byte-identical", seg(head_lines, 1, 8) == seg(base_home, 1, 8))
core_idx = head_lines.index("export interface PlannedItem {")
check(
    "C2. home.tsx core (PlannedItem..EOF) == base 14-810",
    "\n".join(head_lines[core_idx:]) == seg(base_home, 14, 810) + "\n",
)
check(
    "C3. PackText + EmptyState import lines kept byte-identical",
    base_home[10] in head_lines and base_home[12] in head_lines,
)
check(
    "C4. react + DimProgress import lines removed from home.tsx",
    base_home[9] not in head_lines and base_home[11] not in head_lines,
)

# --- D. removal exactness ---------------------------------------------------
moved_ranges = [(812, 924), (926, 1860), (1862, 2026)]
decl_re = re.compile(r"^(?:export )?(?:interface|function|const|type) (\w+)")
moved_decls = []
for a, b in moved_ranges:
    for i in range(a - 1, b):
        m = decl_re.match(base_home[i])
        if m and not base_home[i].startswith((" ", "\t")):
            moved_decls.append((m.group(1), base_home[i]))
survivors = [(n, ln) for n, ln in moved_decls if ln in head_lines]
check(
    f"D. no moved declaration line survives in home.tsx ({len(moved_decls)} checked)",
    not survivors,
    f"survivors: {survivors}",
)

# --- E. re-export surface ----------------------------------------------------
base_exports = {}  # name -> kind
for ln in base_home:
    m = re.match(r"^export (interface|type|function|const) (\w+)", ln)
    if m:
        kind = "type" if m.group(1) in ("interface", "type") else "value"
        base_exports[m.group(2)] = kind

head_exports = {}
for ln in head_lines:
    m = re.match(r"^export (interface|type|function|const) (\w+)", ln)
    if m:
        kind = "type" if m.group(1) in ("interface", "type") else "value"
        head_exports[m.group(2)] = kind
# re-export blocks: export { ... } from "..." / export type { ... } from "..."
block_re = re.compile(r"^export (type )?\{([^}]*)\} from", re.S | re.M)
for m in block_re.finditer(home_new):
    kind = "type" if m.group(1) else "value"
    for name in m.group(2).split(","):
        name = name.strip().replace("type ", "").strip()
        if name:
            head_exports[name] = kind

missing = {n: k for n, k in base_exports.items() if head_exports.get(n) != k}
check(
    f"E. re-export surface complete ({len(base_exports)} base exports, same kinds)",
    not missing,
    f"missing/mismatched: {missing}",
)

print()
if failures:
    print(f"PROOF FAILED: {len(failures)} check(s): {failures}")
    sys.exit(1)
print(f"PROOF PASSED: pure move proven at base {base_sha} — exit 0")
sys.exit(0)