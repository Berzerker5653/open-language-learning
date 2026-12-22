#!/usr/bin/env python3
"""AXIS A probe-2: plumbing-normalized body equality for the drifted handlers.

The documented 001-C transform on each handler is EXACTLY:
  T1 drop `export ` + the `(deps: XDeps, ...)` parameter -> closure over the
     slice's owned state;
  T2 drop the `const { ... } = deps;` / `const { ... } = hooks;` prologue lines;
  T3 inv arrives via `const inv = detectInvoke();` and an `if (!inv...) return`
     guard (the free-writing precedent) instead of arriving in deps;
  T4 intra-module calls `runX(deps...)` -> `X(...)`.
This probe verifies that AFTER those four transforms (each justified in the
lane contract) the remaining line stream of every handler body is IDENTICAL.
Anything left is real behavior drift and must be adjudicated individually.
"""
import json, re, subprocess, sys

SCRATCH = "/home/hunter/.hermes/cache/scratch/review-split-react-c"
BASE = f"{SCRATCH}/apps/desktop/src"
HEAD = f"{SCRATCH}/wt/apps/desktop/src"
TS6 = "/home/hunter/game-dev/LTS/node_modules/.pnpm/typescript@6.0.3/node_modules/typescript/lib/typescript.js"

JS = r"""
const ts = require("TS6PATH");
const fs = require("fs");
const BASE = "BASEPATH";
const HEAD = "HEADPATH";
function funcs(file) {
  const sf = ts.createSourceFile(file, fs.readFileSync(file,"utf8"), ts.ScriptTarget.ESNext, true);
  const out = {};
  (function walk(n){ if (ts.isFunctionDeclaration(n)&&n.name) out[n.name.text]=n.getText(sf); ts.forEachChild(n,walk); })(sf);
  return out;
}
const H = ["app/free-writing-slice.ts","app/capture-wiring.ts","app/onboarding-slice.ts","app/settings-slice.ts"];
const B = ["app/capture-wiring.ts","app/onboarding-wiring.ts","app/settings-audio-wiring.ts","App.tsx"];
const cacheB = {};
function baseFn(name) {
  const cands = ["run"+name.charAt(0).toUpperCase()+name.slice(1), name];
  for (const c of cands) {
    for (const f of B) {
      if (!cacheB[f]) { try { cacheB[f]=funcs(BASE+"/"+f); } catch { cacheB[f]={}; } }
      if (cacheB[f][c]) return {file:f, name:c, text:cacheB[f][c]};
    }
  }
  return null;
}
const out = [];
for (const f of H) {
  const hf = funcs(HEAD+"/"+f);
  for (const [name, text] of Object.entries(hf)) {
    if (/^use[A-Z].*(Slice|Wiring)$/.test(name)) continue;
    const b = baseFn(name);
    if (!b) { out.push({f, name, verdict:"NO-BASE"}); continue; }
    out.push({f, name, baseFile:b.file, baseName:b.name, base:b.text, head:text});
  }
}
console.log(JSON.stringify(out));
""".replace("TS6PATH", TS6).replace("BASEPATH", BASE).replace("HEADPATH", HEAD)
jsf = f"{SCRATCH}/wt/apps/desktop/_drift2.cjs"
open(jsf, "w").write(JS)
r = subprocess.run(["node", jsf], capture_output=True, text=True)
if r.returncode: print("NODE FAIL", r.stderr[:800]); sys.exit(2)
pairs = json.loads(r.stdout)

def norm_lines(text):
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    # T1: signature line normalization — drop 'export ' and any deps param
    outl = []
    for l in lines:
        l = re.sub(r"^export ", "", l)
        l = re.sub(r"\(\s*deps:\s*\w+Deps\s*,\s*", "(", l)
        l = re.sub(r"\(\s*deps:\s*\w+Deps\s*\)", "()", l)
        # T4: runX(deps[,args]) -> X(args); drop the deps arg
        l = re.sub(r"\brun([A-Z]\w*)\(deps\s*,\s*", lambda m: m.group(1)[0].lower()+m.group(1)[1:]+"(", l)
        l = re.sub(r"\brun([A-Z]\w*)\(deps\)", lambda m: m.group(1)[0].lower()+m.group(1)[1:]+"()", l)
        l = re.sub(r"\brun([A-Z]\w*)\(deps,\s*", lambda m: m.group(1)[0].lower()+m.group(1)[1:]+"(", l)
        outl.append(l)
    # T2/T3: drop prologue lines that only destructure deps or wire inv
    keep, dropped = [], []
    for l in outl:
        if re.match(r"^const \{[\s\S]*\} = deps;$", l.rstrip(",")) or l == "const inv = detectInvoke();":
            dropped.append(l); continue
        if re.match(r"^(if \(!inv[^)]*\) return;|\}, )$", l) or l in ("inv,", "} = deps;", "deps,"):
            dropped.append(l); continue
        keep.append(l)
    # collapse multi-line destructure of deps (T2 remainder): skip the exact
    # span only when it provably closes with '} = deps;' (lookahead)
    final = []
    i = 0
    while i < len(keep):
        l = keep[i]
        if l.startswith("const {") and not l.rstrip().endswith(";"):
            j = i + 1
            while j < len(keep) and not re.match(r"^\} = deps;$", keep[j]): j += 1
            if j < len(keep):
                i = j + 1
                continue
        final.append(l)
        i += 1
    return final, dropped

same = drifted = novalue = 0
for p in pairs:
    if p.get("verdict") == "NO-BASE": novalue += 1; continue
    bl, bd = norm_lines(p["base"]); hl, hd = norm_lines(p["head"])
    if bl == hl:
        same += 1; continue
    drifted += 1
    diffs = []
    for i in range(max(len(bl), len(hl))):
        x = bl[i] if i < len(bl) else "<none>"; y = hl[i] if i < len(hl) else "<none>"
        if x != y: diffs.append((i, x, y))
        if len(diffs) >= 4: break
    print(f"\nDRIFT {p['f']} :: {p['name']} (base {p['baseFile']}:{p['baseName']}) len {len(bl)}->{len(hl)}")
    for i, x, y in diffs: print(f"   [{i}] BASE {x[:110]}\n   [{i}] HEAD {y[:110]}")
print(f"\nSUMMARY: same-after-plumbing-normalization={same}  still-drifted={drifted}  no-base-counterpart={novalue}")
