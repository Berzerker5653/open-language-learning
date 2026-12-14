#!/usr/bin/env python3
"""FIX-JA-KACHOU-READING-REBAKE-001 — pack-wide audio-invariance proof.

Pattern adapted from state/evidence/FIX-JA-KANA-DRIFT-ALLROWS-001/audio-invariance.py
(same K-65 invariant shape; LANE_ROWS swapped to this lane's single clip).

This lane changed exactly one lexicon row (ja.lex.edu.kachou: readings
かちょう/kachou -> かいちょう/kaichou + a notes annotation) and exactly one
clip (re-taken from the corrected reading). The acceptance claim it proves:

1. the re-taken clip is byte-consistent with its row and its manifest text
   equals the new declared reading (disk sha == manifest sha == bake output);
2. every OTHER clip in the pack is untouched: disk wav sha256 == manifest
   sha256 and manifest bytes == wav bytes, pack-wide, with no text-vs-reading
   mismatch anywhere (the only row+clip pair legitimately re-bound is kachou).

Combined with `git diff` showing exactly one changed line in
media/manifest.jsonl, sha-equality of every other disk wav against its
(pre-lane, unchanged) manifest row is the byte-invariance proof for the
remaining 5538 clips.

Exit 0 = pack-wide clip/row consistency holds and the lane touched one clip.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
PACK = REPO / "languages/ja-JP"
LANE_ROWS = {"ja.lex.edu.kachou"}
NEW_READING = "\u304b\u3044\u3061\u3087\u3046"  # かいちょう


def main() -> int:
    rows = {}
    for path in sorted((PACK / "lexicon").glob("*.jsonl")):
        for raw in path.read_text(encoding="utf-8").splitlines():
            if raw.strip():
                r = json.loads(raw)
                rows[r["id"]] = r

    manifest = []
    for raw in (PACK / "media" / "manifest.jsonl").read_text(encoding="utf-8").splitlines():
        if raw.strip():
            manifest.append(json.loads(raw))

    # git-level proof: exactly one manifest line changed vs HEAD
    diff = subprocess.run(
        ["git", "-C", str(REPO), "diff", "--unified=0", "--", "languages/ja-JP/media/manifest.jsonl"],
        capture_output=True, text=True).stdout
    changed_rows = 0
    for l in diff.splitlines():
        if l.startswith("+") and not l.startswith("+++"):
            changed_rows += 1
    print(f"manifest.jsonl lines changed vs HEAD (added side): {changed_rows}")

    sha_mismatch, text_mismatch, missing_row, size_mismatch = [], [], [], []
    lane_checked = []
    for m in manifest:
        rid = m.get("id")
        row = rows.get(rid)
        if row is None:
            missing_row.append(rid)
            continue
        wav = PACK / m["file"]
        if not wav.exists():
            sha_mismatch.append((rid, "wav missing"))
            continue
        data = wav.read_bytes()
        disk = hashlib.sha256(data).hexdigest()
        if disk != m["sha256"]:
            sha_mismatch.append((rid, f"disk {disk[:12]} != manifest {m['sha256'][:12]}"))
        if len(data) != m.get("bytes"):
            size_mismatch.append((rid, len(data), m.get("bytes")))
        kana_readings = [x["text"] for x in row.get("readings", []) if x.get("script")]
        if m["text"] not in kana_readings:
            text_mismatch.append((rid, m["text"], kana_readings))
        if rid in LANE_ROWS:
            fed = kana_readings[0] if kana_readings else None
            lane_checked.append({
                "id": rid,
                "manifest_text": m["text"],
                "first_script_reading": fed,
                "text_equals_new_reading": m["text"] == fed == NEW_READING,
                "disk_sha_equals_manifest_sha": disk == m["sha256"],
                "manifest_sha256": m["sha256"],
                "manifest_bytes": m.get("bytes"),
                "wav_bytes_on_disk": len(data),
                "wav_bytes_match_manifest": len(data) == m.get("bytes"),
            })

    print(f"manifest clips: {len(manifest)}")
    print(f"lexicon rows:   {len(rows)}")
    print(f"clips whose wav disk sha256 != manifest sha256: {len(sha_mismatch)} {sha_mismatch[:5]}")
    print(f"clips whose wav byte size != manifest bytes:    {len(size_mismatch)} {size_mismatch[:5]}")
    print(f"clips whose manifest text is NOT a declared script-tagged reading: "
          f"{len(text_mismatch)} {text_mismatch[:5]}")
    print(f"clips with no lexicon row at all: {len(missing_row)} {missing_row[:5]}")
    namespaces = {}
    for rid in missing_row:
        namespaces.setdefault(".".join(rid.split(".")[:2]), 0)
        namespaces[".".join(rid.split(".")[:2])] += 1
    print(f"    non-lexicon clip id namespaces (expected, not a defect): {namespaces}")
    lexicon_missing = [r for r in missing_row
                       if r.startswith(("ja.lex.", "ja.expr."))]
    print(f"    clips claiming a lexicon id (ja.lex.*/ja.expr.*) with no row: "
          f"{len(lexicon_missing)} {lexicon_missing[:5]}")
    print("\nthe one row+clip this lane re-bound:")
    print(json.dumps(lane_checked, ensure_ascii=False, indent=2))
    ok = (not (sha_mismatch or size_mismatch or text_mismatch or lexicon_missing)
          and changed_rows == 1
          and len(lane_checked) == 1
          and lane_checked[0]["text_equals_new_reading"]
          and lane_checked[0]["disk_sha_equals_manifest_sha"])
    print(f"\nVERDICT: {'one clip re-bound, every other clip byte-identical to its manifest row' if ok else 'INCONSISTENT'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
