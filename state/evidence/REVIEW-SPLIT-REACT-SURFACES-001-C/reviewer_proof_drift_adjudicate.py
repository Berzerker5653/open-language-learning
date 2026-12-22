#!/usr/bin/env python3
"""AXIS A probe-4 (final adjudication): body equality modulo the sanctioned
001-C transform. strip comments -> fold multi-line signatures -> plumb
(T1 drop deps param, T2 drop '= deps' destructures, T3 inv via detectInvoke(),
T4 runX(deps) -> X()) -> SequenceMatcher. Only non-equal ops print."""
import difflib, json, re, subprocess, sys

SCRATCH = "/home/hunter/.hermes/cache/scratch/review-split-react-c"
r = subprocess.run(["node", f"{SCRATCH}/wt/apps/desktop/_drift2.cjs"], capture_output=True, text=True)
if r.returncode: sys.exit("NODE FAIL " + r.stderr[:400])
pairs = json.loads(r.stdout)

def strip_comments(text):
    out = []
    for l in text.split("\n"):
        s = l.strip()
        if not s or s.startswith(("//", "/*", "*", "*/")): continue
        l2 = re.sub(r"//.*$", "", l).strip()
        if l2: out.append(l2)
    return out

def fold(lines):
    out, buf = [], None
    for l in lines:
        if buf is not None:
            buf += " " + l
            if l.rstrip().endswith("{"): out.append(buf); buf = None
            continue
        if re.match(r"^(export )?(async )?function \w+\(", l) and not l.rstrip().endswith("{"):
            buf = l; continue
        out.append(l)
    if buf: out.append(buf)
    return out

def collapse_sig(l):
    l = re.sub(r"\s+", " ", l).strip()
    l = re.sub(r"^export ", "", l)
    l = re.sub(r"\(\s*deps:\s*\w+Deps\s*,\s*", "(", l)
    l = re.sub(r"\(\s*deps:\s*\w+Deps\s*\)", "()", l)
    l = re.sub(r",\s*\)", ")", l)
    l = re.sub(r"\)\s*:\s*Promise<\w+>\s*\{$", ") {", l)
    l = re.sub(r"\s*:\s*Promise<\w+>\s*\{$", ") {", l)
    l = re.sub(r"function run([A-Z])", lambda m: "function " + m.group(1).lower(), l)
    return l

def plumb(lines):
    keep = []
    for l in lines:
        for pat in (r"\brun([A-Z]\w*)\(deps\s*,\s*", r"\brun([A-Z]\w*)\(deps,\s*"):
            l = re.sub(pat, lambda m: m.group(1)[0].lower() + m.group(1)[1:] + "(", l)
        l = re.sub(r"\brun([A-Z]\w*)\(deps\s*\)", lambda m: m.group(1)[0].lower() + m.group(1)[1:] + "()", l)
        if l in ("const inv = detectInvoke();", "deps,", "inv,"): continue
        if re.match(r"^const \{.*\} = deps;$", l): continue
        keep.append(l)
    final, i = [], 0
    while i < len(keep):
        if keep[i].startswith("const {") and not keep[i].endswith(";"):
            j = i + 1
            while j < len(keep) and keep[j] != "} = deps;": j += 1
            if j < len(keep): i = j + 1; continue
        final.append(keep[i]); i += 1
    return final

def canon(text): return [collapse_sig(l) for l in plumb(fold(strip_comments(text)))]

flagged = 0
for p in pairs:
    if p.get("verdict") == "NO-BASE": continue
    bl, hl = canon(p["base"]), canon(p["head"])
    if bl == hl: continue
    ops = [o for o in difflib.SequenceMatcher(None, bl, hl).get_opcodes() if o[0] != "equal"]
    if not ops: continue
    flagged += 1
    print(f"\n### {p['f']} :: {p['name']}  (base {p['baseFile']}:{p['baseName']}) len {len(bl)}->{len(hl)}")
    for tag, i1, i2, j1, j2 in ops[:8]:
        for x in bl[i1:i2][:5]: print(f"  BASE- {x[:130]}")
        for y in hl[j1:j2][:5]: print(f"  HEAD+ {y[:130]}")
        print("  ---")
print(f"\nFLAGGED after fold+plumbing canonicalization: {flagged} of {len(pairs)} compared")
