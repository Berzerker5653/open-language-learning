#!/usr/bin/env python3
"""FIX-JA-LEXICON-V1-CI-RED-001 evidence pass.

Verify every V1-flagged verb row in languages/ja-JP/lexicon against the repo's
local jmdict-simplified 3.6.2 cache (tmp/jmdict/jmdict-eng-3.6.2.json, the same
build cited by FIX-A2-SUPPLY-JA-DEFECTS-001 / FIX-SUPPLY-JA-BATCH-AUDIT-001).

For each flagged row record:
  * kana form vs kana reading (the corruption class the gate was written for);
  * whether the kana reading is a JMdict headword at all;
  * whether the kanji primary form is listed on that headword;
  * JMdict part-of-speech tags (resolved to names) and glosses.

Writes jalex/jmdict67.json and prints a compact per-row table.
"""
import json
import sys
from collections import Counter
from pathlib import Path

REPO = Path("/home/hunter/game-dev/LTS")
PACK = REPO / "languages/ja-JP"
SCRATCH = Path("/home/hunter/.hermes/cache/scratch/jalex")

sys.path.insert(0, str(REPO / "scripts"))
import check_ja_lexicon as chk  # noqa: E402

d = json.loads((REPO / "tmp/jmdict/jmdict-eng-3.6.2.json").read_text(encoding="utf-8"))
words = d["words"]
tags = d["tags"]  # code -> {"name": ...}


def tagname(c):
    t = tags.get(c)
    return t["name"] if isinstance(t, dict) and "name" in t else c


kana_idx = {}
kanji_idx = {}
for w in words:
    kanji = [k["text"] for k in w.get("kanji", [])]
    kana = [k["text"] for k in w.get("kana", [])]
    pos = sorted({p for s in w.get("sense", []) for p in s.get("partOfSpeech", [])})
    gloss = [g["text"] for s in w.get("sense", [])[:2] for g in s.get("gloss", [])][:3]
    rec = {"id": w["id"], "kanji": kanji, "kana": kana, "pos": pos, "gloss": gloss}
    for k in kana:
        kana_idx.setdefault(k, []).append(rec)
    for k in kanji:
        kanji_idx.setdefault(k, []).append(rec)

hard, allv, _ = chk.check(PACK)
flagged = [v.split()[0] for v in hard]
rows = {r["id"]: (p.name, ln, r) for p, ln, r in chk.iter_rows(PACK)}

out = []
for rid in flagged:
    fname, lineno, row = rows[rid]
    forms = row.get("forms", [])
    readings = row.get("readings", [])
    prim = next((f for f in forms if f.get("is_primary")), None)
    kana_form = next((f["text"] for f in forms if f.get("script") == "hiragana"), None)
    kana_read = next((x["text"] for x in readings if x.get("script") == "hiragana"), None)
    romaji = next((x["text"] for x in readings if x.get("transliteration_system")), None)
    gloss = row.get("glosses", {}).get("en-US", [""])[0]

    hits = kana_idx.get(kana_read, [])
    kanji_match = [h for h in hits if prim and prim["text"] in h["kanji"]]
    chosen = kanji_match or hits
    rec = {
        "id": rid, "file": fname, "line": lineno, "row_pos": row.get("part_of_speech"),
        "primary": prim["text"] if prim else None,
        "primary_script": prim.get("script") if prim else None,
        "forms": [f["text"] for f in forms],
        "kana_form": kana_form, "kana_reading": kana_read,
        "kana_form_eq_reading": (kana_form == kana_read),
        "romaji": romaji, "row_gloss": gloss,
        "jmdict_headword_for_reading": bool(hits),
        "jmdict_kanji_lists_primary": bool(kanji_match),
        "jmdict_ids": [h["id"] for h in chosen][:2],
        "jmdict_kanji": chosen[0]["kanji"] if chosen else None,
        "jmdict_kana": chosen[0]["kana"] if chosen else None,
        "jmdict_pos": chosen[0]["pos"] if chosen else None,
        "jmdict_pos_names": sorted({tagname(p) for p in chosen[0]["pos"]}) if chosen else None,
        "jmdict_gloss": chosen[0]["gloss"] if chosen else None,
    }
    out.append(rec)

(SCRATCH / "jmdict67.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

print("rows:", len(out))
print("kana form == kana reading:", sum(1 for r in out if r["kana_form_eq_reading"]), "/", len(out))
print("reading is a JMdict headword:", sum(1 for r in out if r["jmdict_headword_for_reading"]))
print("primary kanji listed on that headword:", sum(1 for r in out if r["jmdict_kanji_lists_primary"]))
print("\n-- rows where the reading is NOT a JMdict headword:")
for r in out:
    if not r["jmdict_headword_for_reading"]:
        print("   ", r["id"], r["primary"], r["kana_reading"], "| gloss:", r["row_gloss"][:50])
print("\n-- rows where reading exists but this kanji is not listed on it:")
for r in out:
    if r["jmdict_headword_for_reading"] and not r["jmdict_kanji_lists_primary"]:
        print("   ", r["id"], r["primary"], r["kana_reading"], "| jmdict kanji:", r["jmdict_kana"],
              "| gloss:", r["row_gloss"][:40], "| jd:", r["jmdict_gloss"])
print("\n-- POS classes of the matched headwords (verb = true verb, vs = suru, n-suffix etc):")
print(Counter(tuple(r["jmdict_pos"] or []) for r in out))
print("\n-- POS name classes:")
print(Counter(tuple(r["jmdict_pos_names"] or []) for r in out))
