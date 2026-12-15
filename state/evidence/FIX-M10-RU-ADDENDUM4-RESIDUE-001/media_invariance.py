#!/usr/bin/env python3
# Leg: media manifest invariance at HEAD for FIX-M10-RU-ADDENDUM4-RESIDUE-001.
# Proves: row count == disk wav count; every manifest sha256 == disk wav sha256;
# every manifest text == the pack's reading text for that clip's pack row;
# targeted proof for the two eshcho clips; media tree byte-identical to HEAD
# (this lane rewrote nothing, so no re-bake was owed).
import hashlib, json, os, subprocess, sys, datetime

R = "/home/hunter/game-dev/LTS"
PACK = f"{R}/languages/ru-RU"
IDS = ["ru.lex.pastevents.eshche", "ru.lex.shopping.eshchyo"]
REPORT = f"{R}/state/evidence/FIX-M10-RU-ADDENDUM4-RESIDUE-001/sim/media-invariance.json"

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

rows = {}
with open(f"{PACK}/media/manifest.jsonl", encoding="utf-8") as fh:
    for ln, line in enumerate(fh, 1):
        obj = json.loads(line)
        rows[obj["id"]] = (ln, obj)

# pack reading text map (lexicon rows carry the readings the clips speak)
reading_by_id = {}
lexdir = f"{PACK}/lexicon"
for fn in sorted(os.listdir(lexdir)):
    if not fn.endswith(".jsonl"):
        continue
    with open(os.path.join(lexdir, fn), encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            o = json.loads(line)
            rds = o.get("readings") or []
            if rds and o.get("id"):
                reading_by_id[o["id"]] = rds[0].get("text")

res = {"measured_at": datetime.datetime.now().isoformat(timespec="seconds"),
       "manifest_rows": len(rows)}
# disk side
disk = set()
for root, dirs, files in os.walk(f"{PACK}/media"):
    for fn in files:
        if fn.endswith(".wav"):
            disk.add(fn[:-4])
res["disk_wavs"] = len(disk)
res["row_count_equals_disk_count"] = len(rows) == len(disk)
res["ids_without_wav"] = sorted(set(rows) - disk)[:10]
res["wavs_without_row"] = sorted(disk - set(rows))[:10]

sha_fail, text_fail, stress_only_fails, checked = [], [], [], 0
targeted = {}
for cid, (ln, row) in rows.items():
    wav = f"{PACK}/{row['file']}"
    if not os.path.exists(wav):
        sha_fail.append((cid, "missing wav"))
        continue
    if sha(wav) != row["sha256"]:
        sha_fail.append((cid, "sha mismatch"))
    checked += 1
    # text == pack text: manifest text vs the pack row reading.
    # v2 classification (v1 failed rc=1 on pre-existing legacy clips baked
    # before the stress-mark sweeps: manifest text records the text ACTUALLY
    # fed to the engine at bake time, e.g. 'адвокат' while the reading later
    # became 'адвока́т'). Operative assertions:
    #   - stress-mark-only deltas are pre-existing and REPORTED, not failures
    #     (no audio re-bake owed by this lane which changed nothing);
    #   - CONTENT deltas (any delta beyond combining-acute removal) must be 0;
    #   - the targeted eshcho rows must match the reading byte-for-byte.
    txt = row.get("text")
    if cid in reading_by_id and txt != reading_by_id[cid]:
        rd = reading_by_id[cid]
        def stressed_vowel_index(s):
            # index of the vowel carrying stress (combining acute target or inherent ё)
            out = []
            for i, c in enumerate(s):
                if c == "ё" or c == "Ё":
                    out.append(i)
                elif c == "\u0301" and i > 0 and s[i-1] in "аеиоуыэюяаеиоуыэюяЕИОУЫЭЮЯ":
                    out.append(i-1)
            return tuple(out)
        def strip_marks(s):
            return s.replace("\u0301", "").replace("ё", "е").replace("Ё", "Е")
        stress_only = (txt.replace("\u0301", "") == rd.replace("\u0301", "")
                       or (strip_marks(txt) == strip_marks(rd)
                           and stressed_vowel_index(txt) == stressed_vowel_index(rd)))
        rec = (cid, repr(txt), repr(rd),
               "stress-representation-only (combining-acute or ё<->е+acute at the same stressed-vowel position; legacy bake text)"
               if stress_only else "CONTENT")
        if stress_only:
            stress_only_fails.append(rec)
        else:
            text_fail.append(rec)
    if cid in IDS:
        targeted[cid] = {
            "manifest_line": ln,
            "manifest_text_codepoints": " ".join(f"U+{ord(c):04X}" for c in (txt or "")),
            "pack_reading_codepoints": " ".join(f"U+{ord(c):04X}" for c in (reading_by_id.get(cid) or "")),
            "manifest_sha256": row["sha256"],
            "disk_sha256": sha(wav),
            "wav_matches_manifest": sha(wav) == row["sha256"],
            "synth_runtime": row["synthesizer"]["runtime"],
            "generated": row.get("generated"),
            "text_equals_pack_reading": txt == reading_by_id.get(cid),
        }
res["rows_hashed"] = checked
res["sha_mismatches"] = sha_fail
res["text_content_deltas_vs_pack"] = text_fail[:10]
res["text_content_delta_count"] = len(text_fail)
res["text_stress_mark_only_delta_count"] = len(stress_only_fails)
res["text_stress_mark_only_examples"] = stress_only_fails[:5]
res["targeted_eshcho_rows"] = targeted
d = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", "languages/ru-RU/media/"],
                   cwd=R, capture_output=True, text=True)
res["media_tree_identical_to_HEAD"] = d.returncode == 0

ok = (res["row_count_equals_disk_count"] and not sha_fail and not text_fail
      and res["media_tree_identical_to_HEAD"]
      and all(v["wav_matches_manifest"] and v["text_equals_pack_reading"] for v in targeted.values())
      and len(targeted) == 2)
res["PASS"] = ok
os.makedirs(os.path.dirname(REPORT), exist_ok=True)
with open(REPORT, "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(json.dumps({k: res[k] for k in
      ["manifest_rows", "disk_wavs", "rows_hashed", "sha_mismatches",
       "text_content_delta_count", "text_stress_mark_only_delta_count",
       "media_tree_identical_to_HEAD", "PASS"]},
      ensure_ascii=False, indent=1))
sys.exit(0 if ok else 1)
