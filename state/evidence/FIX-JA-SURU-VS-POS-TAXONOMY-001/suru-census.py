#!/usr/bin/env python3
"""FIX-JA-SURU-VS-POS-TAXONOMY-001 measurement pass.

Classify every ja-JP lexicon row against jmdict-simplified 3.6.2:
 - match the row's kana reading as a JMdict headword (prefer the entry that
   lists the row's kanji form, like the parent card's jmdict-verify.py);
 - record whether the matched entry carries the `vs` tag
   (JMdict tag definition: "noun or participle which takes the aux. verb suru");
 - cross-tab JMdict vs-class x pack part_of_speech.
Writes /home/hunter/.hermes/cache/scratch/ja/vs-census.json and prints summary.
"""
import json
from collections import Counter
from pathlib import Path

REPO = Path("/home/hunter/game-dev/LTS")
PACK = REPO / "languages/ja-JP"
OUT = Path("/home/hunter/.hermes/cache/scratch/ja")
OUT.mkdir(parents=True, exist_ok=True)

d = json.loads((REPO / "tmp/jmdict/jmdict-eng-3.6.2.json").read_text(encoding="utf-8"))
words = d["words"]

kana_idx = {}
for w in words:
    kanji = [k["text"] for k in w.get("kanji", [])]
    kana = [k["text"] for k in w.get("kana", [])]
    pos = sorted({p for s in w.get("sense", []) for p in s.get("partOfSpeech", [])})
    gloss = [g["text"] for s in w.get("sense", [])[:2] for g in s.get("gloss", [])][:3]
    rec = {"id": w["id"], "kanji": kanji, "kana": kana, "pos": pos, "gloss": gloss}
    for k in kana:
        kana_idx.setdefault(k, []).append(rec)

rows = []
for path in sorted((PACK / "lexicon").glob("*.jsonl")):
    for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        rows.append((path.name, lineno, json.loads(raw)))

print("total lexicon rows:", len(rows))

census = []
for fname, lineno, r in rows:
    forms = [f["text"] for f in r.get("forms", [])]
    prim = next((f["text"] for f in r.get("forms", []) if f.get("is_primary")), None)
    prim_script = next((f.get("script") for f in r.get("forms", []) if f.get("is_primary")), None)
    kana_read = next((x["text"] for x in r.get("readings", []) if x.get("script") == "hiragana"), None)
    pos = r.get("part_of_speech", "")
    gloss = r.get("glosses", {}).get("en-US", [""])[0]
    hits = kana_idx.get(kana_read, []) if kana_read else []
    kanji_forms = [f["text"] for f in r.get("forms", []) if f.get("script") == "kanji"]
    exact = [h for h in hits if any(k in h["kanji"] for k in kanji_forms)] or hits
    chosen = exact[0] if exact else (hits[0] if hits else None)
    jpos = chosen["pos"] if chosen else None
    is_vs = bool(chosen and "vs" in jpos)
    census.append({
        "id": r["id"], "file": fname, "line": lineno, "pos": pos,
        "primary": prim, "primary_script": prim_script,
        "forms": forms, "kana_reading": kana_read, "gloss": gloss,
        "jmdict_id": chosen["id"] if chosen else None,
        "jmdict_pos": jpos, "vs": is_vs,
        "jmdict_headword": (chosen["kanji"] + chosen["kana"])[:4] if chosen else None,
        "jmdict_gloss": chosen["gloss"] if chosen else None,
        "status": r.get("status"),
    })

vs_rows = [c for c in census if c["vs"]]
print("rows whose matched JMdict headword carries `vs`:", len(vs_rows))
print("  x pack POS:")
for k, v in Counter(c["pos"] for c in vs_rows).most_common():
    print(f"    {v:5d}  {k!r}")
print("  vs-class rows taught POS verb|verb-masu, by file:")
for k, v in sorted(Counter(c["file"] for c in vs_rows if c["pos"].startswith("verb")).items()):
    print(f"    {v:5d}  {k}")
print("  vs-class rows taught POS noun, by file (top 12):")
for k, v in Counter(c["file"] for c in vs_rows if c["pos"] == "noun").most_common(12):
    print(f"    {v:5d}  {k}")

print("\n-- ALL vs-class rows taught as verb (the disposition list):")
for c in sorted(vs_rows, key=lambda c: (c["file"], c["line"])):
    if c["pos"].startswith("verb"):
        print(f"  {c['id']:45s} {c['file']:28s} {c['primary']:6s} {c['kana_reading']:12s} "
              f"jmdict={c['jmdict_id']} pos={','.join(c['jmdict_pos']):14s} gloss={c['gloss'][:38]!r}")

# rows taught as verb whose JMdict match has NO vs tag (true verbs) — sanity split
verb_true = [c for c in census if c["pos"].startswith("verb") and not c["vs"]]
print("\nrows taught verb with a JMdict match lacking vs:", len(verb_true))
print("rows taught verb with NO JMdict headword match:",
      sum(1 for c in census if c["pos"].startswith("verb") and not c["jmdict_id"]))

# noun-rows drift health (what V1 would flag if the check were POS-agnostic)
noun_drift = []
for fname, lineno, r in rows:
    pos = r.get("part_of_speech", "")
    if pos.startswith("verb"):
        continue
    kana_read = next((x["text"] for x in r.get("readings", []) if x.get("script") == "hiragana"), None)
    if not kana_read:
        continue
    kana_forms = [f["text"] for f in r.get("forms", []) if f.get("script") == "hiragana"]
    if kana_forms and any(f != kana_read for f in kana_forms):
        noun_drift.append((r["id"], kana_forms, kana_read))
    if not kana_forms:
        noun_drift.append((r["id"], [], kana_read))
print("\nnon-verb rows with a hiragana reading but (a) no hiragana form or (b) form != reading:",
      len(noun_drift))
for t in noun_drift[:10]:
    print("   ", t)

(OUT / "vs-census.json").write_text(json.dumps(census, ensure_ascii=False), encoding="utf-8")
(OUT / "vs-class.json").write_text(json.dumps(vs_rows, ensure_ascii=False, indent=1), encoding="utf-8")
print("\nwrote", OUT / "vs-census.json", "and", OUT / "vs-class.json")
