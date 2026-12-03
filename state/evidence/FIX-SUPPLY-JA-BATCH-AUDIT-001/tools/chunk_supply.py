#!/usr/bin/env python3
"""FIX-SUPPLY-JA-BATCH-AUDIT-001 — chunk the supply file into worker audit chunks.

Chunk item numbering is LOCAL per chunk (matches pass-2 verdict shape); the
header names the global line range. All five learner-relevant fields ride the
chunk: text, reading, romaji, gloss, cloze_targets.
"""
import json
import sys
from pathlib import Path

src = Path(sys.argv[1])
outdir = Path(sys.argv[2])
size = int(sys.argv[3]) if len(sys.argv) > 3 else 24

rows = [json.loads(l) for l in src.open() if l.strip()]
outdir.mkdir(parents=True, exist_ok=True)
nchunks = (len(rows) + size - 1) // size
for ci in range(nchunks):
    part = rows[ci * size:(ci + 1) * size]
    lines = [f"# Supply audit chunk a2-{ci+1:02d} (global lines {ci*size+1}-{ci*size+len(part)})", ""]
    for li, r in enumerate(part, 1):
        lines.append(f"item {li}: [{r['id']}]")
        lines.append(f"  text:    {r['text']}")
        lines.append(f"  reading: {r['reading']}")
        lines.append(f"  romaji:  {r.get('romaji','')}")
        lines.append(f"  gloss:   {r.get('gloss','')}")
        lines.append(f"  cloze:   {json.dumps(r.get('cloze_targets',[]), ensure_ascii=False)}")
        lines.append("")
    (outdir / f"a2-{ci+1:02d}.md").write_text("\n".join(lines) + "\n")
print(f"chunks={nchunks} size<={size} rows={len(rows)} -> {outdir}")
