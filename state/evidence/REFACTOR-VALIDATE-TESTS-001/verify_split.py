#!/usr/bin/env python3
"""verify_split.py <before-sha> — REFACTOR-VALIDATE-TESTS-001 proof runner.

Proves the split of crates/langpack/tests/validate.rs was a VERBATIM move:
1. segments (top-level tests/helpers/consts with their comment headers) extracted
   from the before blob by the same state machine the splitter used;
2. the same state machine re-run over the after test files (pub-aware: the shared
   helpers/consts re-exported through common/mod.rs carry `pub`);
3. the 74 segment texts must match as multisets under ONE documented normalization:
   byte-exact, or modulo a single leading `pub ` keyword added to the
   item-declaration line (the documented test-module visibility change).
   CORRECTION 2026-12-22 FIX-REFACTOR-VALIDATE-EVIDENCE-001: the original matcher
   never segmented `pub fn`/`pub const` items and the original close claim
   "74/74 byte-identical" overstated; the honest claim is 61 byte-exact + 13
   modulo the added `pub ` keyword.
   The 52 test-name sets must also be identical (union over all after files == before list).
Exit 0 = identity proven under the documented rule.
"""
import subprocess, sys, collections, re, glob, os

ROOT = subprocess.run(["git","rev-parse","--show-toplevel"],capture_output=True,text=True).stdout.strip()
before_sha = sys.argv[1] if len(sys.argv) > 1 else "dede8884"

def segments(text):
    lines = text.splitlines(keepends=True)
    starts = [i for i,l in enumerate(lines) if l.startswith(("#[test]", "fn ", "const ", "pub fn ", "pub const "))]
    def owned_by_attr(i):
        c = i - 1
        while c >= 0 and (lines[c].lstrip().startswith("//")): c -= 1
        return c >= 0 and lines[c].startswith("#[test]")
    starts = [i for i in starts if not (lines[i].startswith(("fn ", "pub fn ")) and owned_by_attr(i))]
    cstarts = []
    for st in starts:
        c = st - 1
        while c >= 0 and lines[c].lstrip().startswith("//"): c -= 1
        cstart = c + 1
        if c >= 0 and lines[c].strip() == "" and c-1 >= 0 and lines[c-1].lstrip().startswith("//"):
            c2 = c - 1
            while c2 >= 0 and (lines[c2].lstrip().startswith("//") or lines[c2].strip()==""):
                c2 -= 1
            cstart = c2 + 1
        cstarts.append(cstart)
    out = []
    for i in range(len(starts)):
        end = cstarts[i+1] if i+1 < len(starts) else len(lines)
        seg = "".join(lines[cstarts[i]:end]).rstrip("\n").lstrip("\n")  # normalize leading/trailing blank runs only
        out.append((starts[i], seg))
    # names
    names = []
    for st, seg in out:
        if seg.lstrip().startswith("#[test]") or "#[test]" in seg:
            m = re.search(r'#\[test\]\s*(?://[^\n]*\n\s*)*(?:pub\s+)?fn (\w+)', seg)
            if m: names.append(m.group(1))
    return [seg for _, seg in out], names

before_text = subprocess.run(["git","show",f"{before_sha}:crates/langpack/tests/validate.rs"],
                             capture_output=True,text=True,cwd=ROOT).stdout
bsegs, bnames = segments(before_text)
bsegs = [s for s in bsegs]  # every top-level unit

after_files = sorted(glob.glob(f"{ROOT}/crates/langpack/tests/validate_*.rs")) + [f"{ROOT}/crates/langpack/tests/common/mod.rs"]
asegs, anames = [], []
for f in after_files:
    s, n = segments(open(f).read())
    asegs += s; anames += n

def strip_pub(seg):
    # ONE documented normalization: strip a single leading `pub ` from the
    # item-declaration line (first non-comment non-blank line) of a segment.
    sl = seg.splitlines(keepends=True)
    for j,l in enumerate(sl):
        t = l.strip()
        if not t or t.startswith("//"): continue
        if l.startswith("pub fn ") or l.startswith("pub const "):
            return "".join(sl[:j] + [l[4:]] + sl[j+1:]), True
        return seg, False
    return seg, False

def norm(segs):
    out, npub = [], 0
    for s in segs:
        s2, p = strip_pub(s)
        out.append(s2); npub += p
    return out, npub

bnorm, b_pub = norm(bsegs)
anorm, a_pub = norm(asegs)
bm, am = collections.Counter(bnorm), collections.Counter(anorm)
print(f"segments before: {len(bsegs)}  after: {len(asegs)} (after byte-exact vs base: {len(asegs)-a_pub}, after modulo a single added pub keyword: {a_pub})")
print(f"pub items before: {b_pub} (expected 0 - the base blob predates the test-module visibility change)")
print(f"tests before:    {len(bnames)}  after: {len(anames)}")
ok = True
if bm != am:
    ok = False
    print("SEGMENT DIFF (before-only):")
    for s in list((bm - am).elements()): print("---\n" + s[:200])
    print("SEGMENT DIFF (after-only):")
    for s in list((am - bm).elements()): print("---\n" + s[:200])
bdiff = set(bnames) ^ set(anames)
print(f"test-name set diff: {sorted(bdiff) if bdiff else 'EMPTY'}")
ok = ok and b_pub == 0 and not bdiff and sorted(bnames) == sorted(anames)
print("VERDICT:", f"PASS — segment multiset reconciles: {len(asegs)-a_pub} byte-exact + {a_pub} modulo the single added pub visibility keyword (documented) + test-name set identity" if ok else "FAIL")
sys.exit(0 if ok else 1)
