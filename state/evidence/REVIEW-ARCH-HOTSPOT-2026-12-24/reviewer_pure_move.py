#!/usr/bin/env python3
"""REVIEW-ARCH-HOTSPOT-2026-12-24 - reviewer pure-move proof (AXIS A2).

Independent of the lane's verify_disentangle.py:
  * closure extraction uses my own boundary rules - upward to a line whose
    strip() equals '/**' (the docblock start), downward a BRACE-BALANCE walk
    from the modalityLabel signature line (depth counter over the raw text,
    not a 'first standalone }' line match);
  * byte-identity is asserted by SHA256 over the extracted blocks (plus
    line/char counts for cross-check against the lane's 41 lines/1711 chars);
  * the compat promise is counted as EXACT occurrence counts, not presence;
  * App.tsx / app/home-wiring.ts byte-invariance is asserted by GIT BLOB
    HASH equality base-vs-tip, plus an empty per-path git diff.

Usage: python3 reviewer_pure_move.py <base-sha> <tip-sha>
Exit 0 = every check PASS.
"""
import hashlib
import subprocess
import sys

REPO = "/home/hunter/game-dev/LTS"
BASE, TIP = sys.argv[1], sys.argv[2]
SRC = "apps/desktop/src"
HOME = SRC + "/home.tsx"
LEAF = SRC + "/modality-labels.ts"
GOAL = SRC + "/goal-map.tsx"
fails = []

def git(*args):
    return subprocess.run(["git", "-C", REPO] + list(args),
                          capture_output=True, check=True).stdout.decode(
                              "utf-8", "replace")

def blob(sha, path):
    return git("show", sha + ":" + path)

def closure_block(text):
    decl = "export const RUNNABLE_MODALITIES: Record<string, string> = {"
    fn = "export function modalityLabel(modality: string): string {"
    lines = text.splitlines()
    di = next(i for i, l in enumerate(lines) if l == decl)
    si = next(i for i in range(di, -1, -1) if lines[i].strip() == "/**")
    fi = next(i for i, l in enumerate(lines) if l == fn)
    depth = 0
    end = None
    for i in range(fi, len(lines)):
        depth += lines[i].count("{") - lines[i].count("}")
        if depth == 0 and i >= fi:
            end = i
            break
    return chr(10).join(lines[si:end + 1]), si + 1, end + 1

base_home = blob(BASE, HOME)
tip_home = blob(TIP, HOME)
tip_leaf = blob(TIP, LEAF)
tip_goal = blob(TIP, GOAL)

b1, s1, e1 = closure_block(base_home)
b2, s2, e2 = closure_block(tip_leaf)
h1 = hashlib.sha256(b1.encode()).hexdigest()
h2 = hashlib.sha256(b2.encode()).hexdigest()
print("base block lines %d-%d (%d lines, %d chars) sha256 %s"
      % (s1, e1, len(b1.splitlines()), len(b1), h1))
print("leaf block lines %d-%d (%d lines, %d chars) sha256 %s"
      % (s2, e2, len(b2.splitlines()), len(b2), h2))
if h1 == h2:
    print("PASS (a) closure BYTE-IDENTICAL (sha256 match, no dedent needed)")
else:
    fails.append("(a) sha256 mismatch")
    print("FAIL (a)")

# leaf must have ZERO imports of its own (zero-import leaf module claim)
imports = [l for l in tip_leaf.splitlines()
           if ("from \"" in l or "from '" in l) and not l.strip().startswith(("//", "*"))]
if imports:
    fails.append("(b) leaf has own imports: " + str(imports))
    print("FAIL (b)", imports)
else:
    print("PASS (b) modality-labels.ts is a zero-import leaf module")

# compat promise: EXACT counts in tip home.tsx
reexport = tip_home.count('export { RUNNABLE_MODALITIES } from "./modality-labels";')
leafrefs = [l for l in tip_home.splitlines() if "./modality-labels" in l]
residual_defs = [p for p in ("RUNNABLE_MODALITIES: Record",
                             "MODALITY_LABELS: Record",
                             "function modalityLabel") if p in tip_home]
print("tip home.tsx: compat re-export count=%d; lines referencing ./modality-labels=%d; residual closure definitions=%d"
      % (reexport, len(leafrefs), len(residual_defs)))
for l in leafrefs:
    print("   home.tsx:", l)
if reexport == 1 and len(leafrefs) == 2 and not residual_defs:
    print("PASS (c) exactly ONE compat re-export line + one internal import line, zero residual definitions")
else:
    fails.append("(c) compat/re-export census wrong")
    print("FAIL (c)")

if 'from "./modality-labels"' in tip_goal and 'from "./home"' not in tip_goal:
    print('PASS (d) goal-map imports the leaf and no "./home"')
else:
    fails.append("(d) goal-map edges wrong")
    print("FAIL (d)")

for path in (SRC + "/App.tsx", SRC + "/app/home-wiring.ts"):
    hb = git("rev-parse", BASE + ":" + path).strip()
    ht = git("rev-parse", TIP + ":" + path).strip()
    d = git("diff", BASE, TIP, "--", path)
    if hb == ht and d == "":
        print("PASS (e) byte-unchanged base..tip: %s blob %s" % (path, hb[:8]))
    else:
        fails.append("(e) changed: " + path)
        print("FAIL (e)", path, hb, ht, len(d))

# the full code-commit file census: exactly the three named files
files = git("diff", "--name-only", BASE, TIP, "--", SRC).splitlines()
if sorted(files) == sorted([HOME, LEAF, GOAL]):
    print("PASS (f) base..tip touches EXACTLY the three named src files:", files)
else:
    fails.append("(f) file census: " + str(files))
    print("FAIL (f)", files)

print("TOTAL", "PASS" if not fails else "FAIL(%d): %s" % (len(fails), fails))
sys.exit(0 if not fails else 1)
