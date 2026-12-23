#!/usr/bin/env python3
"""ARCH-HOTSPOT-2026-12-23 — re-runnable near-duplicate + entanglement probes.

Part 1: near-duplicate code families across apps/desktop/src (**/*.ts, *.tsx).
  Normalizes each line (strip whitespace, drop blank lines), builds rolling
  WINDOW-line windows per file, and merges consecutive shared windows into
  maximal shared regions per unordered file pair. A region is 'interesting'
  when it is >= MIN_RUN lines and the majority of its lines carry real tokens
  (letters/digits), so pure JSX/brace boilerplate does not flood the report.

Part 2: import entanglement — mutual-import pairs and strongly-connected
  components over relative imports among apps/desktop/src modules.

Run from the repo root: python3 state/evidence/ARCH-HOTSPOT-2026-12-23/dup_probe.py
"""
import glob
import os
import re
from collections import defaultdict

WINDOW = 6
MIN_RUN = 8

def norm(line):
    return line.strip()

def interesting(text):
    real = 0
    for ln in text.split(chr(10)):
        if re.search(r"[A-Za-z0-9]", ln):
            # a line that is only closers like }) ; or </div> boilerplate counts weak
            if not re.fullmatch(r"[})\];, ]*", ln):
                real += 1
    return real >= MIN_RUN // 2

files = sorted(set(glob.glob("apps/desktop/src/**/*.ts", recursive=True)
                   + glob.glob("apps/desktop/src/**/*.tsx", recursive=True)))
print("files scanned:", len(files))

windows = defaultdict(list)  # window text -> [(file, start index in normalized list)]
normed = {}
for path in files:
    lines = [norm(l) for l in open(path).read().splitlines() if norm(l)]
    normed[path] = lines
    for i in range(len(lines) - WINDOW + 1):
        w = chr(10).join(lines[i:i + WINDOW])
        windows[w].append((path, i))

# shared windows -> pairwise runs
pair_runs = defaultdict(list)  # (f1,f2) -> list of (i1, i2) aligned starts
for w, occ in windows.items():
    if len(occ) < 2:
        continue
    seen = set(p for p, _ in occ)
    if len(seen) < 2:
        continue
    for a in range(len(occ)):
        for b in range(a + 1, len(occ)):
            (f1, i1), (f2, i2) = occ[a], occ[b]
            if f1 == f2:
                continue
            if i1 > i2:
                f1, i1, f2, i2 = f2, i2, f1, i1
            pair_runs[(f1, f2)].append((i1, i2))

regions = []
for (f1, f2), starts in pair_runs.items():
    starts.sort()
    # merge into maximal runs where both indices advance by 1
    run = []
    for (i1, i2) in starts:
        if run and (i1 == run[-1][0] + 1 and i2 == run[-1][1] + 1):
            run.append((i1, i2))
        else:
            if run:
                regions.append((f1, f2, run))
            run = [(i1, i2)]
    if run:
        regions.append((f1, f2, run))

out = []
for f1, f2, run in regions:
    i1s, i2s = run[0]
    length = len(run) + WINDOW - 1
    if length < MIN_RUN:
        continue
    text = chr(10).join(normed[f1][i1s:i1s + length])
    if not interesting(text):
        continue
    out.append((length, f1, i1s + 1, f2, i2s + 1, text))

out.sort(reverse=True)
print("=== TOP near-duplicate regions (>= %d shared normalized lines) ===" % MIN_RUN)
shown = 0
for length, f1, l1, f2, l2, text in out:
    # suppress regions fully contained in an already-shown longer region
    covered = False
    for L2, g1, m1, g2, m2, _ in out:
        if (L2 > length and g1 == f1 and g2 == f2
                and m1 <= l1 and l1 + length <= m1 + L2):
            covered = True
            break
    if covered:
        continue
    shown += 1
    if shown > 25:
        break
    print(chr(10) + "### %d lines  %s:%d  <->  %s:%d" % (length, f1, l1, f2, l2))
    for ln in text.split(chr(10))[:14]:
        print("    " + ln)
    if length > 14:
        print("    ... (%d more lines)" % (length - 14))

# ---------------- Part 2: entanglement ----------------
print(chr(10) + "=== import graph ===")
adj = defaultdict(set)
for path in files:
    src = open(path).read()
    d = os.path.dirname(path)
    for m in re.finditer(r"from\s+\"(\./[^\"]+|\.\./[^\"]+)\"", src):
        tgt = m.group(1)
        base = os.path.normpath(os.path.join(d, tgt))
        for cand in (base + ".ts", base + ".tsx", base + "/index.ts", base + "/index.tsx"):
            if cand in files:
                adj[path].add(cand)
                break
    for m in re.finditer(r"import\s+\"(\./[^\"]+|\.\./[^\"]+)\"", src):
        tgt = m.group(1)
        base = os.path.normpath(os.path.join(d, tgt))
        for cand in (base + ".ts", base + ".tsx", base + "/index.ts", base + "/index.tsx"):
            if cand in files:
                adj[path].add(cand)
                break

mutual = sorted({tuple(sorted((a, b))) for a in adj for b in adj[a] if a in adj.get(b, ())})
print("mutual-import pairs: %d" % len(mutual))
for a, b in mutual:
    print("  %s  <->  %s" % (a, b))

# Tarjan SCC for cycles of length >= 3
index_counter = [0]
indices, lowstack, onstack, S = {}, {}, set(), []
sccs = []
def strongconnect(v):
    indices[v] = lowstack[v] = index_counter[0]
    index_counter[0] += 1
    S.append(v); onstack.add(v)
    for w in adj.get(v, ()):
        if w not in indices:
            strongconnect(w)
            lowstack[v] = min(lowstack[v], lowstack[w])
        elif w in onstack:
            lowstack[v] = min(lowstack[v], indices[w])
    if lowstack[v] == indices[v]:
        comp = []
        while True:
            w = S.pop(); onstack.discard(w)
            comp.append(w)
            if w == v:
                break
        if len(comp) > 1:
            sccs.append(sorted(comp))
import sys
sys.setrecursionlimit(10000)
for v in files:
    if v not in indices:
        strongconnect(v)
print("SCCs of size >= 2: %d" % len(sccs))
for comp in sccs:
    print("  cycle: " + ", ".join(comp))
