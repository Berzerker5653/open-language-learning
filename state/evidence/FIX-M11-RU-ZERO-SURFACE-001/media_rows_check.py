#!/usr/bin/env python3
# Leg 5: targeted media integrity for the two residue clip ids + proof the media tree is
# byte-identical to HEAD (no manifest row rewritten by this lane).
import hashlib, json, subprocess, sys, datetime

R = "/home/hunter/game-dev/LTS"
IDS = ["ru.lex.instructions.akkuratno", "ru.lex.routines.vykhodnye"]
REPORT = f"{R}/state/evidence/FIX-M11-RU-ZERO-SURFACE-001/sim/media-rows-check.json"

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

rows = {}
with open(f"{R}/languages/ru-RU/media/manifest.jsonl", encoding="utf-8") as fh:
    for ln, line in enumerate(fh, 1):
        obj = json.loads(line)
        if obj.get("id") in IDS:
            rows[obj["id"]] = (ln, obj)

res = {"measured_at": datetime.datetime.now().isoformat(timespec="seconds"), "rows": {}}
ok = True
for cid in IDS:
    ln, row = rows[cid]
    wav = f"{R}/languages/ru-RU/{row['file']}"
    actual_sha, actual_bytes = sha(wav), __import__("os").path.getsize(wav)
    match = actual_sha == row["sha256"] and actual_bytes == row["bytes"]
    ok &= match
    res["rows"][cid] = {
        "manifest_line": ln,
        "manifest_sha256": row["sha256"],
        "disk_sha256": actual_sha,
        "manifest_bytes": row["bytes"],
        "disk_bytes": actual_bytes,
        "text_field": row["text"],
        "generated": row.get("generated"),
        "wav_matches_manifest": match,
    }
d = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", "languages/ru-RU/media/"],
                   cwd=R, capture_output=True, text=True)
res["media_tree_identical_to_HEAD"] = d.returncode == 0
ok &= d.returncode == 0
with open(REPORT, "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
sys.exit(0 if ok else 1)
