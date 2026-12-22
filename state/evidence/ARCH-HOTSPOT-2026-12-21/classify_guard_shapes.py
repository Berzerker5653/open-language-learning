#!/usr/bin/env python3
"""ARCH-HOTSPOT-2026-12-21 — re-runnable guard-shape classifier.

Censuses every `if (!inv)` occurrence under apps/desktop/src and classifies
the guard's observable effect into one of:
  bare return | return null | set-state-then-return | throw | block:<snippet>

Run from the repo root: python3 state/evidence/ARCH-HOTSPOT-2026-12-21/classify_guard_shapes.py
"""
import re
import glob
from collections import Counter

sites = []
for path in sorted(
    glob.glob("apps/desktop/src/**/*.ts", recursive=True)
    + glob.glob("apps/desktop/src/**/*.tsx", recursive=True)
):
    if ".test." in path:
        continue
    lines = open(path).read().splitlines()
    for i, ln in enumerate(lines):
        if "if (!inv)" not in ln:
            continue
        tail = ln.split("if (!inv)", 1)[1].strip()
        if tail.startswith("{"):
            body = []
            j = i + 1
            depth = 1
            while depth > 0 and j < len(lines):
                seg = lines[j]
                depth += seg.count("{") - seg.count("}")
                if depth > 0:
                    body.append(seg.strip())
                j += 1
            btxt = " ".join(body)
            if "return" in btxt and re.search(r"set\w+\(", btxt):
                shape = "set-state-then-return"
            else:
                shape = "block:" + btxt[:50]
        elif tail.startswith("return null"):
            shape = "return null"
        elif tail.startswith("return"):
            shape = "bare return"
        elif tail.startswith("throw"):
            shape = "throw"
        else:
            shape = "?" + tail[:40]
        sites.append((path.replace("apps/desktop/src/", ""), i + 1, shape))

c = Counter(s for _, _, s in sites)
for k, v in c.items():
    print(f"{v:3d}  {k}")
print("TOTAL", len(sites))
print()
for p, n, s in sites:
    print(f"{p}:{n}  {s}")
