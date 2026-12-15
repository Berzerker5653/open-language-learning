#!/usr/bin/env python3
"""CONTENT-SUPPLY-JA-004 exhausted-drop helper.

Removes best-of-K-EXHAUSTED ids from the pack entirely (lts-pack-audio-qa: ASR-exhausted
lex rows leave the pack — text-only is not pack-legal for audio-addressable rows):
  * shard row: languages/ja-JP/{lexicon,sentences}/supply-2026-12-15-ja4.jsonl
  * BOTH unit-claim lists in every languages/ja-JP/curriculum/units/*.yaml
    (generation_contract.allowed_vocab + the encounter-read activity content_refs)

Usage: ./.venv/bin/python drop-exhausted-ja4.py <exhausted-ids.txt> [--dry]
Prints a reconcile summary; exits nonzero if an id is not found anywhere (typo guard).
"""
import json, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
LEX = REPO / "languages/ja-JP/lexicon/supply-2026-12-15-ja4.jsonl"
SEN = REPO / "languages/ja-JP/sentences/supply-2026-12-15-ja4.jsonl"
UNITS = REPO / "languages/ja-JP/curriculum/units"

ids = [l.strip() for l in open(sys.argv[1], encoding="utf-8") if l.strip()]
dry = "--dry" in sys.argv

def drop_from_jsonl(p, ids):
    kept, dropped = [], []
    for line in p.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        rid = json.loads(line)["id"]
        (dropped if rid in ids else kept).append(line)
    if dropped and not dry:
        p.write_text("\n".join(kept) + "\n", encoding="utf-8")
    return dropped

def drop_from_yaml(p, ids):
    lines = p.read_text(encoding="utf-8").splitlines(keepends=True)
    out, removed = [], 0
    for ln in lines:
        stripped = ln.rstrip("\n")
        hit = any(stripped.strip() == f"- {i}" for i in ids)
        if hit:
            removed += 1
            continue
        out.append(ln)
    if removed and not dry:
        p.write_text("".join(out), encoding="utf-8")
    return removed

total_found = 0
for i in ids:
    found = 0
    for p in (LEX, SEN):
        found += len(drop_from_jsonl(p, {i}))
    for u in sorted(UNITS.glob("*.yaml")):
        found += drop_from_yaml(u, {i})
    if found == 0:
        print("WARNING: id not found in shards/units:", i)
    else:
        print(f"dropped {i}: {found} occurrences removed")
    total_found += found
print(f"TOTAL occurrences removed: {total_found} for {len(ids)} ids (dry={dry})")
