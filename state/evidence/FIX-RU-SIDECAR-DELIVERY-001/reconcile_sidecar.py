#!/usr/bin/env python3
"""FIX-RU-SIDECAR-DELIVERY-001: reconcile karaoke spans for the 300 re-voiced ru clips.

For every id in state/evidence/RU-DELIVERY-REPAIR-001/applied-ids-all.txt the
sidecar row in languages/ru-RU/media/words.jsonl is brought to the sidecar's
own contract against the SHIPPED clip length (media/manifest.jsonl `seconds`,
which the delivery repair rewrote together with the wavs — verified against the
on-disk wav headers by validate_sidecar.py):

  * id absent from the sidecar            -> leave absent (plain-render fallback)
  * single-token clip (all 300 here)      -> span becomes [0.0, seconds]
    ("a single-word clip gets the whole aligned span" — WORD-TIMING-001
    contract in scripts/generate-word-timings.py), recomputed from the shipped
    wav duration, never from the old stretched clip.
  * multi-token clip (none here)          -> row REMOVED so the clip renders
    plain (the app-supported fallback; never guess proportional spans).

Rows for ids OUTSIDE the applied list are never touched. Every touched line is
rewritten in place (line order preserved). Emits disposition.csv next to this
script: id,disposition,clip_seconds,old_spans,new_spans.

Usage: python3 state/evidence/FIX-RU-SIDECAR-DELIVERY-001/reconcile_sidecar.py [--dry-run]
"""
from __future__ import annotations

import csv
import json
import math
import sys
import wave
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
PACK = REPO / "languages/ru-RU"
APPLIED = REPO / "state/evidence/RU-DELIVERY-REPAIR-001/applied-ids-all.txt"
DISPOSITION = Path(__file__).resolve().parent / "disposition.csv"


def shipped_seconds(ident: str, manifest: dict[str, dict]) -> float:
    """True duration of the SHIPPED clip from the wav header (frames/rate).

    media/manifest.jsonl `seconds` is rounded and can slightly exceed the real
    clip; the sidecar invariant is against the actual audio. Cross-checked by
    validate_sidecar.py (|wav header - manifest| <= 10 ms)."""
    m = manifest[ident]
    with wave.open(str(PACK / m["file"])) as wf:
        return wf.getnframes() / wf.getframerate()


def trunc_ms(x: float) -> float:
    """Floor to whole milliseconds so a serialized span can never overshoot
    the true clip length (manifest rounding is up to a tenth of a ms)."""
    return math.floor(x * 1000) / 1000.0


def spans_within(row: dict, seconds: float) -> bool:
    """Card invariant: spans within clip duration, monotonic, e >= s, s >= 0."""
    prev_s = -1.0
    for w in row["words"]:
        if w["s"] < 0 or w["e"] > seconds or w["e"] < w["s"] or w["s"] < prev_s:
            return False
        prev_s = w["s"]
    return True


def main() -> int:
    dry = "--dry-run" in sys.argv
    manifest: dict[str, dict] = {}
    for l in (PACK / "media/manifest.jsonl").read_text(encoding="utf-8").splitlines():
        if l.strip():
            r = json.loads(l)
            manifest[r["id"]] = r
    applied = [x.strip() for x in APPLIED.read_text(encoding="utf-8").splitlines() if x.strip()]
    assert len(applied) == len(set(applied)) == 300, "applied list must be 300 unique ids"

    raw = (PACK / "media/words.jsonl").read_text(encoding="utf-8")
    trailing_newline = raw.endswith("\n")
    lines = raw.split("\n")
    if trailing_newline:
        lines = lines[:-1]  # drop the phantom empty tail element

    line_of: dict[str, int] = {}
    for i, l in enumerate(lines):
        if l.strip():
            line_of[json.loads(l)["id"]] = i

    counts = {"absent": 0, "recomputed": 0, "removed": 0}
    table: list[dict] = []
    for ident in applied:
        m = manifest[ident]
        seconds = trunc_ms(shipped_seconds(ident, manifest))
        idx = line_of.get(ident)
        old = json.loads(lines[idx]) if idx is not None else None
        old_spans = "" if old is None or old.get("words") is None else \
            json.dumps([[w["s"], w["e"]] for w in old["words"]])
        tokens = m["text"].split()
        if old is None or old.get("words") is None:
            disposition, new_spans = "absent-ok", ""
            counts["absent"] += 1
        elif len(tokens) == 1:
            new = {"id": ident, "words": [{"w": tokens[0], "s": 0.0, "e": seconds}]}
            new_spans = "[[0.0, %s]]" % new["words"][0]["e"]
            within_before = old["words"] is not None and spans_within(old, seconds)
            disposition = "recomputed-already-within" if within_before else "recomputed-stale"
            counts["recomputed"] += 1
            if idx is not None and not dry:
                lines[idx] = json.dumps(new, ensure_ascii=False)
        else:  # multi-token: honest fallback — remove the row, clip renders plain
            disposition, new_spans = "removed-multi-token", ""
            counts["removed"] += 1
            if idx is not None and not dry:
                lines[idx] = ""  # drop the line entirely
        table.append({"id": ident, "disposition": disposition,
                      "clip_seconds": seconds, "manifest_seconds": m["seconds"],
                      "old_spans": old_spans, "new_spans": new_spans})

    if not dry:
        lines = [l for l in lines if l != ""]  # only removals match empty
        out = "\n".join(lines)
        if trailing_newline:
            out += "\n"
        (PACK / "media/words.jsonl").write_text(out, encoding="utf-8")
        with DISPOSITION.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, ["id", "disposition", "clip_seconds", "manifest_seconds",
                                   "old_spans", "new_spans"])
            w.writeheader()
            w.writerows(table)
    by_disp: dict[str, int] = {}
    for row in table:
        by_disp[row["disposition"]] = by_disp.get(row["disposition"], 0) + 1
    print(f"applied={len(applied)} dispositions={by_disp} "
          f"sidecar_rows_before={sum(1 for l in raw.splitlines() if l.strip())} "
          f"after={sum(1 for l in lines if l != '')} dry_run={dry}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
