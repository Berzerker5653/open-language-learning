#!/usr/bin/env python3
"""verify_split.py <before-sha> — REFACTOR-VALIDATE-TESTS-001 proof runner.

Proves the split of crates/langpack/tests/validate.rs was a VERBATIM move:
1. segments (top-level tests/helpers/consts with their comment headers) extracted
   from the before blob by the same state machine the splitter used;
2. the same state machine re-run over the after test files;
3. the 74 segment texts must match as byte-exact multisets, and the 52 test-name
   sets must be identical (union over all after files == before list).
Exit 0 = identity proven.
"""
import subprocess, sys, collections, re, glob, os

ROOT = subprocess.run(["git","rev-parse","--show-toplevel"],capture_output=True,text=True).stdout.strip()
before_sha = sys.argv[1] if len(sys.argv) > 1 else "dede8884"

def segments(text):
    lines = text.splitlines(keepends=True)
    starts = [i for i,l in enumerate(lines) if l.startswith(("#[test]", "fn ", "const "))]
    def owned_by_attr(i):
        c = i - 1
        while c >= 0 and (lines[c].lstrip().startswith("//")): c -= 1
        return c >= 0 and lines[c].startswith("#[test]")
    starts = [i for i in starts if not (lines[i].startswith("fn ") and owned_by_attr(i))]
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
            m = re.search(r'#\[test\]\s*(?://[^\n]*\n\s*)*fn (\w+)', seg)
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

bm, am = collections.Counter(bsegs), collections.Counter(asegs)
print(f"segments before: {len(bsegs)}  after: {len(asegs)}")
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
ok = ok and not bdiff and sorted(bnames) == sorted(anames)
print("VERDICT:", "PASS — byte-exact segment multiset + test-name set identity" if ok else "FAIL")
sys.exit(0 if ok else 1)
