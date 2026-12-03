#!/usr/bin/env python3
"""LEARNER-REVIEW-M10-001 — orth-tile attribution proof for the zero-exposure
re-confirmations (M8/M10 method, days 301-330).

The exact strings ぎゃ/にょ/ちゅ appear in served bytes ONLY as lesson/drill
payloads of the legitimate ja.orth.hira.* lesson tiles — not as the shipped
defect surfaces of FIX-M5/FIX-M6 or as the M8 defect tile (M8-D-014).
Attributes every exact-hit occurrence to (cmd, lesson/item id). Writes
sim/exposure-orth-attribution.json.
"""
import json
import glob
import collections
from pathlib import Path

EVID = Path(__file__).resolve().parent.parent
RAW = EVID / "sim" / "raw"
TOKENS = ["ぎゃ", "にょ", "ちゅ"]


def texts(obj):
    if isinstance(obj, dict):
        for v in obj.values():
            if isinstance(v, str):
                yield v
            else:
                yield from texts(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from texts(v)
    elif isinstance(obj, str):
        yield obj


def main():
    counts = collections.defaultdict(collections.Counter)  # token -> (cmd, id)
    for f in sorted(glob.glob(str(RAW / "ja-day*.json"))):
        rec = json.load(open(f))
        for call in rec["calls"]:
            resp = call.get("resp")
            if resp is None:
                continue
            args = call.get("args") or {}
            cid = args.get("contentId") or args.get("content_id") or ""
            if call["cmd"] == "lesson_plan" and cid:
                key = f"lesson_plan:{cid}"
            elif isinstance(resp, dict):
                key = f"{call['cmd']}:{resp.get('item_id') or '-'}"
            else:
                key = call["cmd"]
            for t in texts(resp):
                ts = t.strip()
                if ts in TOKENS:
                    counts[ts][key] += 1
    out = {}
    for tok in TOKENS:
        out[tok] = {
            "total_exact_hits": sum(counts[tok].values()),
            "by_cmd_lesson_or_item": dict(counts[tok]),
            "all_under_orth_tiles": all(
                "ja.orth.hira" in k for k in counts[tok]
            ),
        }
    (EVID / "sim" / "exposure-orth-attribution.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1))
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()