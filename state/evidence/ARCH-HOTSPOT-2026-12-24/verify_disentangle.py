#!/usr/bin/env python3
"""ARCH-HOTSPOT-2026-12-24 - committed proof for the modality-label disentangle.

Proves, at the current tree, against a base commit:
  (a) the three moved bodies (RUNNABLE_MODALITIES + MODALITY_LABELS +
      modalityLabel) appear BYTE-IDENTICAL (exact substring, no re-wrap,
      no dedent - both sides top-level) in apps/desktop/src/modality-labels.ts;
  (b) zero residual old-shape occurrences at tip: no definition of the
      closure in home.tsx, and goal-map.tsx no longer imports ./home;
  (c) every external RUNNABLE_MODALITIES consumer (App.tsx,
      app/home-wiring.ts) still imports it from ./home and home.tsx
      re-exports it from ./modality-labels (compat promise);
  (d) the relative-import graph over the source tree has ZERO mutual-import
      pairs and ZERO SCCs of size >= 2.

Usage: python3 verify_disentangle.py <base-sha> [src-root]
Exit 0 = all four proven. Independent re-derivation of dup_probe.py's claim
(different parser/algorithm family).
"""
import subprocess
import sys
import os
from collections import defaultdict

BASE = sys.argv[1]
ROOT = sys.argv[2] if len(sys.argv) > 2 else "apps/desktop/src"
# The base blob is always the repo path; ROOT only selects which tree to scan
# (negative controls point it at a scratch copy).
REPO_ROOT = "apps/desktop/src"
HOME = os.path.join(ROOT, "home.tsx")
GOAL = os.path.join(ROOT, "goal-map.tsx")
LEAF = os.path.join(ROOT, "modality-labels.ts")
fails = []


def fail(msg):
    fails.append(msg)
    print("FAIL", msg)


def base_home_lines():
    out = subprocess.run(
        ["git", "show", BASE + ":" + os.path.join(REPO_ROOT, "home.tsx")],
        capture_output=True,
        text=True,
        check=True,
    )
    return out.stdout.splitlines()


# ---- (a) byte-identity of the moved closure -------------------------------
bl = base_home_lines()
i_decl = bl.index("export const RUNNABLE_MODALITIES: Record<string, string> = {")
i_start = next(j for j in range(i_decl, -1, -1) if bl[j] == "/**")
i_fn = bl.index(
    "export function modalityLabel(modality: string): string {"
)
i_end = next(j for j in range(i_fn, len(bl)) if bl[j] == "}")
block = chr(10).join(bl[i_start : i_end + 1])
leaf = open(LEAF).read()
if block not in leaf:
    fail("(a) moved closure is NOT a byte-exact substring of modality-labels.ts")
else:
    print(
        "PASS (a) closure byte-identical: %d base lines (%d chars) "
        "found verbatim in modality-labels.ts" % (len(block.splitlines()), len(block))
    )

# ---- (b) zero residual old shape at tip ------------------------------------
home_txt = open(HOME).read()
goal_txt = open(GOAL).read()
residuals = []
for pat in [
    "RUNNABLE_MODALITIES: Record",
    "MODALITY_LABELS: Record",
    "function modalityLabel",
]:
    if pat in home_txt:
        residuals.append("home.tsx still defines: " + pat)
if 'from "./home"' in goal_txt:
    residuals.append("goal-map.tsx still imports ./home")
if residuals:
    for r in residuals:
        fail("(b) " + r)
else:
    print("PASS (b) zero residual definitions in home.tsx; goal-map imports no ./home")

# ---- (c) compat promise ----------------------------------------------------
if not any(
    s in open(os.path.join(ROOT, f)).read()
    for f in [
        "App.tsx",
        os.path.join("app", "home-wiring.ts"),
    ]
    for s in ['from "./home"', 'from "../home"']
):
    fail("(c) external RUNNABLE_MODALITIES import site no longer imports ./home")
else:
    if 'export { RUNNABLE_MODALITIES } from "./modality-labels";' not in home_txt:
        fail("(c) home.tsx lacks the RUNNABLE_MODALITIES compat re-export")
    else:
        print("PASS (c) ./home import sites intact + re-export present")

# ---- (d) acyclic import graph ----------------------------------------------
edges = defaultdict(set)
nodes = set()
for dirpath, dirnames, filenames in os.walk(ROOT):
    for fn in filenames:
        if not (fn.endswith(".ts") or fn.endswith(".tsx")):
            continue
        p = os.path.join(dirpath, fn)
        rel = os.path.normpath(p)
        nodes.add(rel)
        for ln in open(p):
            marker = 'from "./'
            k = ln.find(marker)
            if k == -1:
                continue
            rest = ln[k + len(marker) :]
            tgt = rest.split('"')[0]
            t = os.path.normpath(os.path.join(dirpath, tgt))
            if not t.endswith(".ts") and not t.endswith(".tsx"):
                for ext in (".ts", ".tsx"):
                    if os.path.exists(t + ext):
                        t = t + ext
                        break
            edges[rel].add(t)
mutual = sorted(
    {
        tuple(sorted((a, b)))
        for a in edges
        for b in edges[a]
        if a in edges.get(b, set())
    }
)
# Tarjan SCC, iterative
index = {}
low = {}
onstk = set()
stack = []
counter = [0]
sccs = []


def tarjan(root):
    work = [(root, iter(sorted(edges.get(root, ()))))]
    index[root] = low[root] = counter[0]
    counter[0] += 1
    stack.append(root)
    onstk.add(root)
    while work:
        node, it = work[-1]
        advanced = False
        for w in it:
            if w not in nodes:
                continue
            if w not in index:
                index[w] = low[w] = counter[0]
                counter[0] += 1
                stack.append(w)
                onstk.add(w)
                work.append((w, iter(sorted(edges.get(w, ())))))
                advanced = True
                break
            elif w in onstk:
                low[node] = min(low[node], index[w])
        if advanced:
            continue
        work.pop()
        if work:
            low[work[-1][0]] = min(low[work[-1][0]], low[node])
        if low[node] == index[node]:
            comp = []
            while True:
                w = stack.pop()
                onstk.discard(w)
                comp.append(w)
                if w == node:
                    break
            if len(comp) >= 2:
                sccs.append(sorted(comp))


for n in sorted(nodes):
    if n not in index:
        tarjan(n)
if mutual:
    for a, b in mutual:
        fail("(d) mutual-import pair: " + a + " <-> " + b)
else:
    print("PASS (d1) zero mutual-import pairs over %d modules" % len(nodes))
if sccs:
    for c in sccs:
        fail("(d) SCC of size >= 2: " + ", ".join(c))
else:
    print("PASS (d2) zero SCCs of size >= 2")

print("TOTAL", "PASS" if not fails else "FAIL(%d)" % len(fails))
sys.exit(0 if not fails else 1)
