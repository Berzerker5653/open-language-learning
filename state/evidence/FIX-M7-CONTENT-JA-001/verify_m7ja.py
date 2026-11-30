#!/usr/bin/env python3
"""FIX-M7-CONTENT-JA-001 verification: the flagged surface かふく must be ZERO in served pack bytes.

Modelled on verify_m8ja.py. Excludes reviews.jsonl (immutable review prose) and
provenance notes carrying the FIX tag (they quote the old surface by design).
Field-level check additionally confirms the FIXED surface かいふく is present on
the target row's primary form + reading + media row (positive presence gate).
"""
import json, os

ROOT = "/home/hunter/game-dev/LTS/languages/ja-JP"
FIX_TAG = "FIX-M7-CONTENT-JA-001"
FLAG = ["かふく"]
TARGET = "ja.lex.body.fukkyuu"

hits = {}
for root, dirs, files in os.walk(ROOT):
    dirs[:] = [d for d in dirs if d != ".git"]
    for f in files:
        if not f.endswith((".jsonl", ".yaml")):
            continue
        p = os.path.join(root, f)
        if f == "reviews.jsonl":
            continue  # immutable review prose may quote old surfaces
        for i, line in enumerate(open(p, encoding="utf-8"), 1):
            if FIX_TAG in line:
                continue  # correction-provenance notes quote the old surface by design
            for s in FLAG:
                if s in line:
                    hits.setdefault(s, []).append(f"{p}:{i}")

print("LINE-LEVEL FLAGGED STRING HITS (served files, excl reviews.jsonl + provenance notes):")
for s, locs in sorted(hits.items()):
    print(f"  {s}: {locs[:8]}")
if not hits:
    print("  none")

def each(rel):
    p = os.path.join(ROOT, rel)
    return (json.loads(l) for l in open(p, encoding="utf-8") if l.strip()) if os.path.exists(p) else []

# field-level: no lexicon form/reading, media text, or karaoke word equals かふく
bad = []
lexdirs = os.path.join(ROOT, "lexicon")
for f in sorted(os.listdir(lexdirs)):
    if not f.endswith(".jsonl"):
        continue
    for d in each(os.path.join("lexicon", f)):
        for form in d.get("forms", []):
            if form["text"] in FLAG:
                bad.append((d["id"], "form " + form["text"]))
        for rd in d.get("readings", []):
            if rd["text"] in FLAG:
                bad.append((d["id"], "reading " + rd["text"]))
for d in each("media/manifest.jsonl"):
    if d.get("text", "") in FLAG:
        bad.append((d["id"], "media text " + d.get("text", "")))
for d in each("media/words.jsonl"):
    for w in d.get("words", []):
        if w["w"] in FLAG:
            bad.append((d["id"], "karaoke word " + w["w"]))
for sf in sorted(os.listdir(os.path.join(ROOT, "sentences"))):
    if not sf.endswith(".jsonl"):
        continue
    for d in each(os.path.join("sentences", sf)):
        for fld in ("text", "reading"):
            if any(s in d.get(fld, "").split() for s in FLAG):
                bad.append((d["id"], fld + " token " + " ".join(FLAG)))
print(f"\nFIELD-LEVEL BAD (served bytes): {bad if bad else 'NONE'}")

# positive presence: fixed surface on the target row everywhere it should live
pos = {}
for f in sorted(os.listdir(lexdirs)):
    if not f.endswith(".jsonl"):
        continue
    for d in each(os.path.join("lexicon", f)):
        if d["id"] == TARGET:
            pos["lex.form"] = d["forms"][0]["text"]
            pos["lex.reading"] = d["readings"][0]["text"]
for d in each("media/manifest.jsonl"):
    if d["id"] == TARGET:
        pos["media.text"] = d.get("text", "")
        pos["media.seconds"] = d.get("seconds")
for d in each("media/words.jsonl"):
    if d["id"] == TARGET:
        pos["karaoke"] = d["words"]
print(f"POSITIVE PRESENCE: {json.dumps(pos, ensure_ascii=False)}")
ok = (pos.get("lex.form") == "かいふく" and pos.get("lex.reading") == "かいふく"
      and pos.get("media.text") == "かいふく" and not bad and not hits)
print(f"\nVERDICT: {'PASS — zero served かふく hits, fixed surface live' if ok else 'FAIL'}")
raise SystemExit(0 if ok else 1)
