#!/usr/bin/env python3
"""FIX-M8-CONTENT-JA-001 verification: flagged month-8 surfaces must be ZERO in served pack text.

Modelled on verify_m6ja.py. Excludes reviews.jsonl (immutable review prose) and
line-level provenance notes (not served). Field-level checks for strings that
collide with legitimate words (きお/とうか/ちゅ)."""
import json, os

ROOT = "/home/hunter/game-dev/LTS/languages/ja-JP"
FIX_TAG = "FIX-M8-CONTENT-JA-001"

# line-level flagged strings (defect surfaces quoted verbatim from the ledger/tally)
FLAG = ["ほけんじょう", "のうほうしょ", "とらいおん", "ぱてん", "ますーじ",
        "きょうふきん", "きを ちゅうし", "さいてい きお ", "こーひーはこくがありますか",
        "コーヒーは国がありますか", "らいげつとうか"]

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
    print(f"  {s}: {locs[:6]}")
if not hits:
    print("  none")

# field-level checks: short surfaces that collide with legitimate words
bad = []
def each(f):
    p = os.path.join(ROOT, f)
    return (json.loads(l) for l in open(p, encoding="utf-8") if l.strip()) if os.path.exists(p) else []

lexdirs = os.path.join(ROOT, "lexicon")
for f in sorted(os.listdir(lexdirs)):
    if not f.endswith(".jsonl"):
        continue
    for d in each(os.path.join("lexicon", f)):
        for form in d.get("forms", []):
            if form["text"] in ("きお", "ちゅ", "とうか", "さげん"):
                bad.append((d["id"], "form " + form["text"]))
        for rd in d.get("readings", []):
            if rd["text"] in ("きお", "ちゅ"):
                bad.append((d["id"], "reading " + rd["text"]))

for sf in ("sentences/entries.jsonl", "sentences/a2-transactions.jsonl"):
    for d in each(sf):
        for fld in ("text", "reading"):
            toks = d.get(fld, "").split()
            if "きお" in toks or "さげん" in toks:
                bad.append((d["id"], fld + " token きお/さげん"))

for d in each("media/manifest.jsonl"):
    if d.get("text", "") in ("きお", "とうか", "ほけんじょう", "のうほうしょ", "とらいおん",
                             "ぱてん", "ますーじ", "きょうふきん") or "気を ちゅうし" in d.get("text","") \
       or d.get("text","").startswith("こーひーはこく") or "さいてい きお " in d.get("text",""):
        bad.append((d["id"], "media text " + d.get("text", "")))

for d in each("media/words.jsonl"):
    for w in d.get("words", []):
        if w["w"] in ("きお", "とうか", "ほけんじょう", "のうほうしょ", "とらいおん",
                      "ぱてん", "ますーじ", "きょうふきん", "さげん") or w["w"] == "気を" and False:
            bad.append((d["id"], "karaoke word " + w["w"]))

# ちゅ exemption (contract note): ja.orth.hira.chu is a legitimate youon kana
# drill tile (M8-D-014 misadjudication, see gates.log); orthography symbols are
# not vocabulary surfaces. Vocabulary-level ちゅ must be zero (checked above).
orth = [d["id"] for d in each("orthography/hiragana.jsonl") if d.get("symbol") == "ちゅ"]
print(f"\nFIELD-LEVEL: {bad if bad else 'NONE'}")
print(f"orthography-tile ちゅ occurrences (exempt, drill rows): {orth}")
