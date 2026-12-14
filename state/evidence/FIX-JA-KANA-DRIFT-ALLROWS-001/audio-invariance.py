#!/usr/bin/env python3
"""FIX-JA-KANA-DRIFT-ALLROWS-001 — audio-invariance proof for the lane's data edit.

The only pack data this card touched is the two missing form `script` tags on
ja.lex.greeting.konnichiwa and ja.expr.introduction.hajimemashite. Nothing the
audio bake is fed comes from `forms` (scripts/generate-pack-audio.py feeds the
first `readings` entry carrying a `script` tag), and no `text` changed, so no
clip may need a re-take. This proves it against the shipped bytes instead of
arguing it: for every lexicon row that has a manifest clip, the on-disk wav
sha256 must equal the manifest sha256 and the manifest `text` must equal the
row's declared kana reading (the K-65 invariant), pack-wide.

Exit 0 = every clip in the pack is byte-consistent with its row.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
PACK = REPO / "languages/ja-JP"
LANE_ROWS = {"ja.lex.greeting.konnichiwa", "ja.expr.introduction.hajimemashite"}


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
                "text_equals_first_script_reading": m["text"] == fed,
                "form_texts": [f["text"] for f in row.get("forms", [])],
                "disk_sha_equals_manifest_sha": disk == m["sha256"],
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
    # A manifest clip is not always a lexeme: contrast/sentence/story assets are
    # keyed to their own content ids. Classify the non-lexicon ones so this
    # proof says what it actually measured instead of crying wolf.
    namespaces = {}
    for rid in missing_row:
        namespaces.setdefault(".".join(rid.split(".")[:2]), 0)
        namespaces[".".join(rid.split(".")[:2])] += 1
    print(f"    non-lexicon clip id namespaces (expected, not a defect): {namespaces}")
    lexicon_missing = [r for r in missing_row
                       if r.startswith(("ja.lex.", "ja.expr."))]
    print(f"    clips claiming a lexicon id (ja.lex.*/ja.expr.*) with no row: "
          f"{len(lexicon_missing)} {lexicon_missing[:5]}")
    print("\nthe two rows this lane edited:")
    print(json.dumps(lane_checked, ensure_ascii=False, indent=2))
    ok = not (sha_mismatch or size_mismatch or text_mismatch or lexicon_missing)
    print(f"\nVERDICT: {'pack-wide clip/row consistency holds — no re-bake required' if ok else 'INCONSISTENT'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
