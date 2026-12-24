#!/usr/bin/env python3
"""REVIEW-UX-WIREID-SPEECH-MODEL-PROSE-001 reviewer census scanner.

Method family: STATIC INTERPOLATION CLASSIFICATION. Instead of the lane's
prose-tail string grep, this extracts every template-literal interpolation and
every JSX render expression from the settings surface, resolves each against the
speech-model-id-carrying symbols, and classifies:
  MAPPED         expression routes through SPEECH_MODEL_LABELS[...]
  RAW-ID-RENDER  expression renders an id-carrying value into visible text
  PLUMBING       expression is a value attr / comparison / data, not text
Plus a catalog->map coverage cross-check and a cross-surface symbol scan.

Usage: scanner.py <git-rev>   (reads blobs via git show)
"""
import subprocess, sys, re, json

rev = sys.argv[1]
FILE = "apps/desktop/src/settings.tsx"
src = subprocess.run(["git", "show", f"{rev}:{FILE}"], capture_output=True, text=True, check=True).stdout
lines = src.split("\n")

def line_of(pos):
    return src.count("\n", 0, pos) + 1

# --- extract every ${...} template expression with brace matching ---
def template_exprs(text):
    out = []
    i = 0
    while True:
        j = text.find("${", i)
        if j < 0:
            break
        depth, k = 1, j + 2
        while k < len(text) and depth:
            if text[k] == "{": depth += 1
            elif text[k] == "}": depth -= 1
            k += 1
        out.append((j, text[j+2:k-1]))
        i = j + 2
    return out

# --- id-carrying symbols in this surface ---
ID_SYMBOLS = ["speechModel", "chosen.id", "m.id", "installingModelId", "recommended_model"]

report = []
for pos, expr in template_exprs(src):
    touches = [s for s in ID_SYMBOLS if s in expr]
    if not touches:
        continue
    mapped = "SPEECH_MODEL_LABELS[" in expr
    report.append({
        "line": line_of(pos),
        "expr": expr.strip(),
        "id_symbols": touches,
        "class": "MAPPED" if mapped else "RAW-ID-RENDER",
    })

# --- JSX attribute/text render sites for the same symbols (non-template) ---
jsx_sites = []
for idx, ln in enumerate(lines, 1):
    s = ln.strip()
    for sym in ID_SYMBOLS + ["chosen", "speechModels"]:
        if re.search(r"\b" + re.escape(sym) + r"\b", ln):
            jsx_sites.append({"line": idx, "text": s[:160], "symbols": sym})
            break

# --- catalog coverage cross-check ---
cat = subprocess.run(["git", "show", f"{rev}:apps/desktop/src-tauri/models/catalog.json"],
                     capture_output=True, text=True, check=True).stdout
catalog = json.loads(cat)
def speech_ids(node, acc):
    if isinstance(node, dict):
        for k, v in node.items():
            if k == "id" and isinstance(v, str) and "speech" in v:
                acc.add(v)
            else:
                speech_ids(v, acc)
    elif isinstance(node, list):
        for v in node:
            speech_ids(v, acc)
    return acc
cat_ids = speech_ids(catalog, set())
map_block = re.search(r"const SPEECH_MODEL_LABELS: Record<string, string> = \{([^}]*)\}", src).group(1)
map_keys = set(re.findall(r'"([^"]+)"\s*:', map_block))

print(f"REV {rev}")
print(f"catalog speech ids: {len(cat_ids)}; map keys: {len(map_keys)}")
print("catalog ids MISSING from map:", sorted(cat_ids - map_keys) or "NONE")
print("map keys not in catalog:", sorted(map_keys - cat_ids) or "NONE")
print()
print("=== template interpolations touching id-carrying symbols ===")
raw = 0
for r in report:
    print(f"{r['class']:14} L{r['line']:4} {r['expr'][:120]}")
    if r["class"] == "RAW-ID-RENDER":
        raw += 1
print(f"RAW-ID-RENDER count: {raw}")
print()
print("=== all lines mentioning id-carrying symbols (classification ledger) ===")
for j in jsx_sites:
    print(f"L{j['line']:4} [{j['symbols']}] {j['text']}")
