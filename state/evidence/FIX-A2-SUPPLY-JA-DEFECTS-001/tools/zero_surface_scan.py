#!/usr/bin/env python3
"""FIX-A2-SUPPLY-JA-DEFECTS-001 — zero-surface scanner.

Usage: python3 zero_surface_scan.py <pack_root> <strings.json> <out.json>

strings.json: {"tier_name": {"<row-id>": "<defect string>", ...}, ...}
Learner-facing fields only: any string reachable from a parsed JSON row EXCEPT
values under a key named notes/provenance/sources/generation (documentation).
YAML files are scanned as raw text (they carry no learner prose for these ids).
Counting convention: each physical occurrence counted ONCE per (file,row,field);
parsed-JSONL rows are matched on FIELD VALUES only, never on the re-serialized
line, so a hit is one learner-facing surface (no 2x double count).
"""
import json, os, sys, re

DOC_KEYS = {"notes", "provenance", "sources", "generation", "synthesizer"}

def walk_strings(obj, path, out):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in DOC_KEYS:
                continue
            walk_strings(v, path + "." + str(k), out)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            walk_strings(v, path + f"[{i}]", out)
    elif isinstance(obj, str):
        out.append((path, obj))

def main():
    root, sfile, ofile = sys.argv[1], sys.argv[2], sys.argv[3]
    tiers = json.load(open(sfile, encoding="utf-8"))
    needles = []
    for tier, m in tiers.items():
        for rid, s in m.items():
            if s:
                needles.append((tier, rid, s))
    hits = {}
    files = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in (".git", "node_modules")]
        for fn in sorted(filenames):
            p = os.path.join(dirpath, fn)
            if fn.endswith((".jsonl", ".json")):
                files += 1
                with open(p, encoding="utf-8") as fh:
                    for lineno, line in enumerate(fh, 1):
                        line = line.strip()
                        if not line:
                            continue
                        try:
                            row = json.loads(line)
                        except json.JSONDecodeError:
                            row = None
                        rid = row.get("id") if isinstance(row, dict) else None
                        fields = []
                        if row is not None:
                            walk_strings(row, "", fields)
                        for tier, did, s in needles:
                            for fpath, val in fields:
                                n = val.count(s)
                                if n:
                                    hits.setdefault(tier, []).append(
                                        {"row": did, "file": p, "line": lineno,
                                         "record_id": rid, "field": fpath, "count": n,
                                         "value": val})
            elif fn.endswith((".yaml", ".yml")):
                files += 1
                with open(p, encoding="utf-8") as fh:
                    txt = fh.read()
                for tier, did, s in needles:
                    n = txt.count(s)
                    if n:
                        hits.setdefault(tier, []).append(
                            {"row": did, "file": p, "line": None, "record_id": None,
                             "field": "<raw text>", "count": n, "value": ""})
    summary = {t: {"rows_with_hits": sorted({h["row"] for h in hits.get(t, [])}),
                   "surfaces": sum(h["count"] for h in hits.get(t, [])),
                   "files": sorted({h["file"] for h in hits.get(t, [])})}
               for t in tiers}
    json.dump({"files_scanned": files, "needles": {t: len(v) for t, v in tiers.items()},
               "summary": summary, "hits": hits},
              open(ofile, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps({"files_scanned": files, "summary": summary}, ensure_ascii=False, indent=2))

main()
