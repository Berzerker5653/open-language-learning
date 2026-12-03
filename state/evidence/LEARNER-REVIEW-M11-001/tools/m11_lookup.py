#!/usr/bin/env python3
"""LEARNER-REVIEW-M8-001 external-evidence lookups for pass-2 lanes.

Usage:
  python3 m10_lookup.py stress "хо́лодное"     # Zalizniak-table placement(s)
  python3 m10_lookup.py jmdict "回復"            # jmdict entries (word/kana/gloss)
  python3 m10_lookup.py jmdict "かふく"          # same, by reading

Adjudication rule (M4-D-012/M5-D-007 + M8 hardening): every RU stress claim
MUST cite the placement number printed by the stress mode; every JA word
claim MUST quote the jmdict entry (headword/gloss) or the compound kanji
form that the lookups print. Cite the OUTPUT verbatim in the fix line.
"""
import importlib.util
import json
import sys
from pathlib import Path

REPO = Path("/home/hunter/game-dev/LTS")


def stress(tok: str):
    spec = importlib.util.spec_from_file_location(
        "csp", REPO / "scripts/check-ru-stress-paradigm.py")
    csp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(csp)
    surface, heads, ph = csp.load_table()
    base, placements = csp.split_accent(tok)
    marks = sorted({tuple(p) for p in surface.get(base, set())})
    out = {"surface": tok, "base": base,
           "claimed_placements": sorted(placements),
           "table_placements_for_base": [list(m) for m in marks],
           "in_heads": base in heads}
    if not marks:
        out["note"] = ("base not in table — the table cannot corroborate; cite a "
                       "dictionary (gramota/ru.wiktionary) quote instead")
    return out


def jmdict(query: str):
    d = json.loads((REPO / "tmp/jmdict/jmdict-eng-3.6.2.json").read_text())
    hits = []
    for e in d["words"]:
        kanji = [k.get("text", "") for k in (e.get("kanji") or [])]
        kana = [k.get("text", "") for k in (e.get("kana") or [])]
        if query in kanji or query in kana:
            senses = []
            for s in (e.get("sense") or [])[:3]:
                senses.append({
                    "gloss": [g.get("text", "") for g in (s.get("gloss") or [])][:4],
                    "misc": s.get("misc", []), "dialect": s.get("dialect", []),
                    "field": s.get("field", []), "pos": s.get("partOfSpeech", []),
                })
            hits.append({"kanji": kanji, "kana": kana, "senses": senses})
        if len(hits) >= 12:
            break
    return {"query": query, "entries": len(hits), "hits": hits}


if __name__ == "__main__":
    mode, q = sys.argv[1], sys.argv[2]
    out = stress(q) if mode == "stress" else jmdict(q)
    print(json.dumps(out, ensure_ascii=False, indent=1))