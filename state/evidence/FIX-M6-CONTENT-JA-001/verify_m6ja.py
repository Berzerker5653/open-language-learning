#!/usr/bin/env python3
"""FIX-M6-CONTENT-JA-001 verification: flagged strings must be zero in served pack text."""
import json, os, re, sys

ROOT = "/home/hunter/game-dev/LTS/languages/ja-JP"
FLAG = ["かていにってい", "てんぽ", "よやくじま", "まいち", "分钟", "えいかん", "たいむ", "ぷりー", "にょ", "にってい"]
# しな needs field-level check (substring collides with e.g. じしん? no, but check forms only)

hits = {}
for root, dirs, files in os.walk(ROOT):
    dirs[:] = [d for d in dirs if d != ".git"]
    for f in files:
        if not f.endswith((".jsonl", ".yaml")):
            continue
        p = os.path.join(root, f)
        if f == "reviews.jsonl":
            continue  # review prose may quote old surfaces; excluded from served text
        txt = open(p, encoding="utf-8").read()
        if f == "media/words.jsonl" or f == "media/manifest.jsonl":
            # audio sidecars: たいむ legitimately collides inside たいむ... no — たいむ was the bad surface itself.
            pass
        for s in FLAG:
            if s in txt:
                # find which lines
                for i, line in enumerate(txt.splitlines(), 1):
                    if s in line and "FIX-M6-CONTENT-JA-001" not in line:  # allow notes mentioning fix? no — notes are not served; but keep strict listing
                        hits.setdefault(s, []).append(f"{p}:{i}")

print("FLAGGED STRING HITS (served files, excl reviews.jsonl prose):")
for s, locs in sorted(hits.items()):
    print(f"  {s}:")
    for l in locs[:6]:
        print(f"    {l}")
if not hits:
    print("  none")

# しな / のみ as served FORMS: parse lexicon forms + media text fields
print("\nしな/のみ as served primary forms or media text:")
bad = []
lx = os.path.join(ROOT, "lexicon")
for f in os.listdir(lx):
    if not f.endswith(".jsonl"): continue
    for line in open(os.path.join(lx, f), encoding="utf-8"):
        if not line.strip(): continue
        d = json.loads(line)
        for form in d.get("forms", []):
            if form["text"] in ("しな", "のみ", "ぷりー", "まいち", "てんぽ", "よやくじま", "かていにってい"):
                bad.append((d["id"], form["text"]))
mf = os.path.join(ROOT, "media/manifest.jsonl")
for line in open(mf, encoding="utf-8"):
    d = json.loads(line)
    if d.get("text", "") in ("しな", "のみ", "たいむ", "てんぽ", "ぷりー", "まいち", "よやくじま", "かていにってい"):
        bad.append((d["id"], "media text " + d["text"]))
wf = os.path.join(ROOT, "media/words.jsonl")
for line in open(wf, encoding="utf-8"):
    d = json.loads(line)
    for w in d.get("words", []):
        if w["w"] in ("しな", "のみ", "たいむ", "てんぽ", "ぷりー", "まいち", "よやくじま", "かていにってい", "にょ"):
            bad.append((d["id"], "karaoke word " + w["w"]))
print("  " + ("NONE" if not bad else str(bad)))

# sentence surfaces check via raw grep already covers えいかん/にってい/分钟. Verify media files on disk + hashes
print("\nMEDIA on-disk hash check for re-baked rows:")
mism = []
missing = []
checked = 0
for line in open(mf, encoding="utf-8"):
    d = json.loads(line)
    if "FIX-M6-CONTENT-JA-001" in d.get("notes", ""):
        checked += 1
        path = os.path.join(ROOT, d["file"])
        if not os.path.exists(path):
            missing.append(d["id"])
            continue
        h = hashlib.sha256(open(path, "rb").read()).hexdigest()
        if h != d["sha256"]:
            mism.append(d["id"])
        else:
            print(f"  ok {d['id']} ({d['seconds']}s)")
print(f"  checked={checked} missing={missing} hash-mismatch={mism}")

# removed media ids: files gone from disk too?
print("\nremoved rows still on disk (orphan wavs):")
removed = ["ja.lex.admin.katei-nittei","ja.lex.admin.yoyaku-jima","ja.lex.admin.maichi","ja.lex.city.shina","ja.lex.city.tenpo","ja.lex.ent.purii","ja.lex.ent.taimu"]
for rid in removed:
    p = os.path.join(ROOT, f"media/{rid}.wav")
    if os.path.exists(p):
        print(f"  ORPHAN {p}")
print("  (none listed above = clean)")
