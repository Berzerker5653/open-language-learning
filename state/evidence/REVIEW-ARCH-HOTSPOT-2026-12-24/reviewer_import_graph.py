#!/usr/bin/env python3
"""REVIEW-ARCH-HOTSPOT-2026-12-24 - reviewer import-graph scanner (AXIS A1).

Independent re-derivation of the disentangle claim. DIFFERENT family from the
lane's verify_disentangle.py (working-tree os.walk + first-from-match line
parser + iterative Tarjan) and from dup_probe.py:

  * modules come from GIT OBJECTS at a commit (git ls-tree + git cat-file),
    never from a working directory, so the scan is provably of the commit;
  * the parser is a whole-content clause scan: every occurrence of the quote
    prefixes from-quoted / import-quoted / import-paren-quoted, kept only when
    the captured specifier is RELATIVE ('.'-prefixed) AND the character after
    the closing quote (skipping spaces) is ';' or ')' or ',' (module clauses
    terminate that way; prose 'from "x"' inside JSX text does not);
  * resolution tries exact, +.ts, +.tsx, /index.ts, /index.tsx against the
    tracked tree of the SAME commit (unresolved relatives are reported,
    never silently dropped);
  * SCCs via Kosaraju's algorithm (two-pass DFS over graph + reverse graph),
    a different algorithm family than Tarjan.

Usage: python3 reviewer_import_graph.py <commit-sha> [path-prefix-filter]
Exit 0 always (this is a measurement, not a gate); stdout is the census.
"""
import subprocess
import sys
from collections import defaultdict

REPO = "/home/hunter/game-dev/LTS"
sha = sys.argv[1]
prefix = sys.argv[2] if len(sys.argv) > 2 else None

def git(*args):
    return subprocess.run(["git", "-C", REPO] + list(args),
                          capture_output=True, check=True).stdout

listing = git("ls-tree", "-r", "--name-only", sha).decode().splitlines()
mods = [p for p in listing if p.endswith(".ts") or p.endswith(".tsx")]
if prefix:
    mods = [p for p in mods if p.startswith(prefix)]
modset = set(mods)

PREF_QUOTE = ['from "', "from '", "from\t\"", "from\t'", "import \"", "import '"]
DYN = ["import(\"", "import('", "require(\"", "require('"]

def specs(text):
    out = []
    for pref in PREF_QUOTE:
        i = 0
        while True:
            k = text.find(pref, i)
            if k == -1:
                break
            q = pref[-1]
            j = text.find(q, k + len(pref))
            if j != -1:
                out.append((text[k + len(pref) : j].strip(), text[j + 1 : j + 6]))
            i = k + 1
    for pref in DYN:
        i = 0
        while True:
            k = text.find(pref, i)
            if k == -1:
                break
            q = pref[-1]
            j = text.find(q, k + len(pref))
            if j != -1:
                out.append((text[k + len(pref) : j].strip(), text[j + 1 : j + 6]))
            i = k + 1
    return out

def resolve(src, spec):
    if "?" in spec:  # vite query suffix (?raw etc.) - not a TS module
        spec = spec.split("?", 1)[0]
    base = src.rsplit("/", 1)[0] if "/" in src else ""
    raw = base + "/" + spec if base else spec
    segs = []
    for seg in raw.split("/"):
        if seg == "." or seg == "":
            continue
        if seg == "..":
            if segs:
                segs.pop()
            continue
        segs.append(seg)
    cand = "/".join(segs)
    exts = [cand, cand + ".ts", cand + ".tsx",
            cand + "/index.ts", cand + "/index.tsx"]
    if cand.endswith(".js"):  # tsc bundler-style ./X.js -> X.ts(x)
        s = cand[: -3]
        exts += [s, s + ".ts", s + ".tsx", s + "/index.ts", s + "/index.tsx"]
    for c in exts:
        if c in modset:
            return c
    return None

adj = defaultdict(set)
rev = defaultdict(set)
unresolved = []
edges = 0
for p in mods:
    text = git("cat-file", "blob", sha + ":" + p).decode("utf-8", "replace")
    for spec, after in specs(text):
        if not spec.startswith("."):
            continue  # external/alias specifier, out of the relative graph
        if after.strip(" \t")[:1] not in (";", ")", ","):
            continue  # not a module clause terminator (prose occurrence)
        t = resolve(p, spec)
        if t is None:
            unresolved.append((p, spec))
            continue
        if t != p and t not in adj[p]:
            adj[p].add(t)
            rev[t].add(p)
            edges += 1

mutual = sorted({tuple(sorted((a, b)))
                 for a in adj for b in adj[a] if a in adj.get(b, ())})

# Kosaraju pass 1: finishing order over the graph (iterative DFS)
order = []
seen = set()
for s in mods:
    if s in seen:
        continue
    stack = [(s, iter(sorted(adj.get(s, ()))))]
    seen.add(s)
    while stack:
        v, it = stack[-1]
        adv = False
        for w in it:
            if w not in seen:
                seen.add(w)
                stack.append((w, iter(sorted(adj.get(w, ())))))
                adv = True
                break
        if not adv:
            stack.pop()
            order.append(v)

# pass 2: components over the reverse graph
comp_id = {}
comps = []
for s in reversed(order):
    if s in comp_id:
        continue
    cid = len(comps)
    comp = []
    stack = [s]
    comp_id[s] = cid
    while stack:
        v = stack.pop()
        comp.append(v)
        for w in rev.get(v, ()):
            if w not in comp_id:
                comp_id[w] = cid
                stack.append(w)
    comps.append(comp)

big = sorted([sorted(c) for c in comps if len(c) >= 2])

print("commit", sha)
print("modules", len(mods), "edges", edges)
print("mutual-pairs", len(mutual))
for a, b in mutual:
    print("  MUTUAL", a, "<->", b)
print("SCCs-size>=2", len(big))
for c in big:
    print("  SCC", c)
print("unresolved-relative-specs", len(unresolved))
for p, s in unresolved[:10]:
    print("  UNRESOLVED", p, "->", s)
