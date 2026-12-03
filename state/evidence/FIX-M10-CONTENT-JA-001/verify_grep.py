#!/usr/bin/env python3
"""FIX-M10-CONTENT-JA-001 verification: flagged month-10 defect surfaces must be
ZERO in served pack text (line-level), field-level for lexicon surfaces, media
manifest text, and karaoke sidecar words. Modelled on verify_m8ja.py.
Excludes reviews.jsonl and provenance-note lines (FIX-M10-CONTENT-JA-001 tag)."""
import json, os

ROOT = "/home/hunter/game-dev/LTS/languages/ja-JP"
FIX_TAG = "FIX-M10-CONTENT-JA-001"

# corrupted kana surfaces / non-word tiles quoted verbatim from the M10 ledger
FLAG = [
 "あつまりのにっていをちょうせいなかです", "いいわけはやめてじじつをはしてください",
 "きょうはうんこうがおそれている", "よきんがはいっていません", "はがましの",
 "かいわがつうじませんでした", "てつたいをたの", "うけつけでやめられました",
 "もんしんはかんごしさんがいいました", "しめきりがのびるしゅう",
 "たいのうするととくそくがくます", "とりきゅうぎ", "えびました", "ひききおとし",
 "こうしんときき", "あいだちがい", "おりへんし", "かくにんのれんらくがはりました",
 "いためるぐざい", "こぜるやさい", "こぜます", "かぞくがたい", "あたいしたげ",
 "めだかしょうひん", "とりへんして", "ういました", "預金がはいっていません",
]
FIELD = ["ぎいんかい", "ちょうあん", "ちょうしょう", "しょうこうな", "たんそううんどう", "招請"]

hits = {}
for root, dirs, files in os.walk(ROOT):
    dirs[:] = [d for d in dirs if d != ".git"]
    for f in files:
        if not f.endswith((".jsonl", ".yaml")):
            continue
        p = os.path.join(root, f)
        if f == "reviews.jsonl":
            continue
        for i, line in enumerate(open(p, encoding="utf-8"), 1):
            if FIX_TAG in line:
                continue
            for s in FLAG:
                if s in line:
                    hits.setdefault(s, []).append(f"{p}:{i}")

print("LINE-LEVEL FLAGGED SURFACE HITS (served files, excl reviews.jsonl + provenance notes):")
for s, locs in sorted(hits.items()):
    print(f"  {s}: {locs[:6]}")
if not hits:
    print("  none")

bad = []
def each(rel):
    p = os.path.join(ROOT, rel)
    return (json.loads(l) for l in open(p, encoding="utf-8") if l.strip()) if os.path.exists(p) else []

lexdir = os.path.join(ROOT, "lexicon")
for f in sorted(os.listdir(lexdir)):
    if not f.endswith(".jsonl"):
        continue
    for d in each(os.path.join("lexicon", f)):
        tag = FIX_TAG in d.get("notes", "")
        for form in d.get("forms", []):
            if form["text"] in FIELD:
                bad.append((d["id"], "form " + form["text"], tag))
        for rd in d.get("readings", []):
            if rd["text"] in FIELD:
                bad.append((d["id"], "reading " + rd["text"], tag))

# FIELD terms are checked field-level only (line-level collides with authoring
# notes that legitimately list jmdict kanji candidates, e.g. health2.shoujou).
import glob as _g
for f in _g.glob(os.path.join(ROOT, "sentences", "*.jsonl")):
    for d in each(os.path.join("sentences", os.path.basename(f))):
        for fld in ("text", "reading"):
            if d.get(fld, "") and any(t in d[fld] for t in FIELD):
                bad.append((d["id"], "sentence " + fld + " " + d[fld], False))

for d in each("media/manifest.jsonl"):
    if d.get("text", "") in FIELD or any(s in d.get("text", "") for s in FLAG):
        bad.append((d["id"], "media text " + d.get("text", ""), FIX_TAG in d.get("notes", "")))

for d in each("media/words.jsonl"):
    for w in d.get("words", []):
        if w["w"] in FIELD or any(s in w["w"] for s in FLAG):
            bad.append((d["id"], "karaoke word " + w["w"], False))

print(f"\nFIELD-LEVEL: {bad if bad else 'NONE'}")
