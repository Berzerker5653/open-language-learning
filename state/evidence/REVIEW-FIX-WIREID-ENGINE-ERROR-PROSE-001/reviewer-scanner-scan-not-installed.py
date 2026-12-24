#!/usr/bin/env python3
"""REVIEW-FIX-WIREID-ENGINE-ERROR-PROSE-001 — reviewer-authored static scanner.

Algorithm family: static lexical scan of string literals (NOT a runtime test —
the lane's family is runtime pins). For every Rust source in the repo it finds
string literals containing the class phrase "not installed" and classifies each:
  INTERPOLATED  = the literal contains `{…}` value interpolation (can embed a
                  raw pack id at runtime) — the defect shape
  BARE          = no interpolation (e.g. the canonical ctx token, or pinned
                  literal copy inside tests)
Also sweeps TS/TSX app sources for the same phrase with ${…} interpolation.

Usage: scan_not_installed.py <tree-root> — prints per-file findings + summary.
"""
import os, re, sys

RUST_SKIP = {".git", "target", "node_modules", "dist", ".venv", ".venv-py312",
             "tmp", ".codegraph"}
TS_ROOTS = ["apps/desktop/src"]
PHRASE = "not installed"
# Rust string literals: simple non-raw double-quoted literals (the engine's
# messages are plain literals incl. format! templates; raw/concat literals are
# reported as UNKNOWN so nothing hides).
LIT = re.compile(r'"((?:[^"\\\n]|\\.)*)"')
INTERP = re.compile(r"\{")
TS_TPL = re.compile(r"`([^`\\]*(?:\\.[^`\\]*)*)`")
TS_STR = re.compile(r'"((?:[^"\\\n]|\\.)*)"|\'((?:[^\'\\\n]|\\.)*)\'')
TS_INTERP = re.compile(r"\$\{")

def scan(root):
    hits = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in RUST_SKIP]
        for fn in filenames:
            if fn.endswith(".rs"):
                p = os.path.join(dirpath, fn)
                rel = os.path.relpath(p, root)
                try:
                    with open(p, encoding="utf-8", errors="replace") as f:
                        for i, line in enumerate(f, 1):
                            for m in LIT.finditer(line):
                                s = m.group(1)
                                if PHRASE in s:
                                    kind = "INTERPOLATED" if INTERP.search(s) else "BARE"
                                    hits.append((kind, rel, i, s))
                except OSError:
                    pass
    for sub in TS_ROOTS:
        base = os.path.join(root, sub)
        if not os.path.isdir(base):
            continue
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = [d for d in dirnames if d not in RUST_SKIP]
            for fn in filenames:
                if not fn.endswith((".ts", ".tsx")) or fn.endswith((".test.ts", ".test.tsx")) or ".journeys" in dirpath:
                    tag = "(test)"
                else:
                    tag = ""
                if not fn.endswith((".ts", ".tsx")):
                    continue
                p = os.path.join(dirpath, fn)
                rel = os.path.relpath(p, root)
                try:
                    with open(p, encoding="utf-8", errors="replace") as f:
                        src = f.read()
                except OSError:
                    continue
                # whole-file template/string scan with line numbers
                for i, line in enumerate(src.splitlines(), 1):
                    for m in TS_TPL.finditer(line):
                        s = m.group(1)
                        if PHRASE in s:
                            kind = "INTERPOLATED" if TS_INTERP.search(s) else "BARE"
                            hits.append(("TS-" + kind, rel, i, s))
                    for m in TS_STR.finditer(line):
                        s = m.group(1) or m.group(2) or ""
                        if PHRASE in s:
                            hits.append(("TS-BARE" + tag, rel, i, s))
    return hits

if __name__ == "__main__":
    root = sys.argv[1]
    hits = scan(root)
    n_int = 0
    for kind, rel, i, s in sorted(hits):
        if kind.endswith("INTERPOLATED") and "(test)" not in kind:
            n_int += 1
        print(f"{kind:16s} {rel}:{i}: {s[:100]}")
    rust_int = [h for h in hits if h[0] == "INTERPOLATED"]
    ts_int = [h for h in hits if h[0] == "TS-INTERPOLATED"]
    print(f"SUMMARY root={root} rust_interpolated={len(rust_int)} ts_interpolated={len(ts_int)} total_findings={len(hits)}")
    sys.exit(0)
