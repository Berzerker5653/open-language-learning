#!/usr/bin/env python3
"""FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001 — per-row measurement before adjudication.

For each of the 5 rows this card owns, print (a) every dictionary-attested parse
of the primary surface with score/analyzer/lemma (the homograph tie, measured),
(b) the paradigm pymorphy3's lexeme yields for the POS-compatible dictionary
parse, (c) what the row actually stores now, (d) the repo's own Wiktionary-derived
auxdata/lexicon/ru.jsonl form list for the same word, and (e) the vendored
Zalizniak-2010 table's placements for the primary surface and its headwords.

Every Cyrillic token here is MEASURED from the row / dictionary output, never a
literal typed into this file (transport-mangling class; see the lane skill).

Usage:
    .venv-py312/bin/python measure_rows.py > measure.json
"""
from __future__ import annotations

import gzip
import json
import os
import sys

ACUTE = chr(0x301)
ROOT = "/home/hunter/game-dev/LTS"
TABLE = os.path.join(ROOT, "scripts/data/ru-stress-paradigm.json.gz")
AUX = os.path.join(ROOT, "auxdata/lexicon/ru.jsonl")

# row_id -> (shard, line_no, target part_of_speech for the adjudication)
ROWS = [
    ("ru.lex.synthesis4.zamer", "languages/ru-RU/lexicon/synthesis4.jsonl", 5, "noun"),
    ("ru.lex.shopping.dorogoy", "languages/ru-RU/lexicon/shopping.jsonl", 9, "adjective"),
    ("ru.lex.critical3.ustav", "languages/ru-RU/lexicon/critical3.jsonl", 40, "noun"),
    ("ru.lex.sci.otliv", "languages/ru-RU/lexicon/sci3.jsonl", 45, "noun"),
    ("ru.lex.study2.petlya", "languages/ru-RU/lexicon/study2.jsonl", 21, "noun"),
]

# POS classes compatible with the adjudicated declared POS (mirrors
# scripts/derive-ru-forms.py POS_CLASS_COMPAT, which the guard uses).
COMPAT = {
    "noun": {"NOUN"},
    "adjective": {"ADJF", "ADJS", "COMP", "PRTF", "GRND"},
}


def norm(text: str) -> str:
    return "".join(c for c in text if not c.isspace() and c != ACUTE).lower()


def main() -> int:
    from pymorphy3 import MorphAnalyzer

    morph = MorphAnalyzer()

    with gzip.open(TABLE, "rt", encoding="utf-8") as fh:
        table = json.load(fh)

    out = {"rows": [], "table_source": table["source"]}

    # auxdata is a big file; index it once for the five headwords + their lemmas
    keys: set[str] = set()
    for _, shard, line_no, _pos in ROWS:
        with open(os.path.join(ROOT, shard), encoding="utf-8") as fh:
            entry = json.loads(fh.readlines()[line_no - 1])
        keys.add(norm(entry["forms"][0]["text"]))
    aux = {}
    with open(AUX, encoding="utf-8") as fh:
        for ln, line in enumerate(fh, 1):
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            w = rec.get("word")
            if w and norm(w) in keys:
                aux.setdefault(norm(w), []).append(
                    {"line": ln, "word": w, "pos": rec.get("pos"),
                     "glosses": (rec.get("glosses") or [])[:4],
                     "forms": rec.get("forms")}
                )

    for row_id, shard, line_no, target_pos in ROWS:
        with open(os.path.join(ROOT, shard), encoding="utf-8") as fh:
            entry = json.loads(fh.readlines()[line_no - 1])
        assert entry["id"] == row_id, (entry["id"], row_id)
        forms = entry["forms"]
        primary = next((f for f in forms if f.get("is_primary") is True), forms[0])
        key = primary["text"].replace(ACUTE, "")

        parses = []
        for p in morph.parse(key):
            parses.append({
                "tag": str(p.tag),
                "pos": str(getattr(p.tag, "POS", None)),
                "score": round(p.score, 6),
                "analyzer": type(p.methods_stack[0][0]).__name__,
                "normal_form": p.normal_form,
                "lexeme_n": len(p.lexeme),
            })

        compat = COMPAT[target_pos]
        chosen = [
            p for p in morph.parse(key)
            if type(p.methods_stack[0][0]).__name__ == "DictionaryAnalyzer"
            and str(getattr(p.tag, "POS", None)) in compat
        ]
        lexeme_surfaces: list[str] = []
        seen: set[str] = set()
        chosen_tag = None
        if chosen:
            # prefer the nominative singular parse as the paradigm donor
            nom = [p for p in chosen if p.tag.number == "sing" and p.tag.case == "nomn"]
            donor = (nom or chosen)[0]
            chosen_tag = str(donor.tag)
            for p in donor.lexeme:
                if norm(p.word) in seen:
                    continue
                seen.add(norm(p.word))
                lexeme_surfaces.append(p.word)
        # every lexeme surface must itself carry a dictionary-attested parse in
        # the target POS class (the doctrine this lane inherited)
        surface_poses = {}
        for s in lexeme_surfaces:
            poses = sorted({
                str(getattr(p.tag, "POS", None))
                for p in morph.parse(norm(s))
                if type(p.methods_stack[0][0]).__name__ == "DictionaryAnalyzer"
                and getattr(p.tag, "POS", None) is not None
            })
            surface_poses[s] = poses

        stored = [f["text"] for f in forms]
        stored_non_primary = [f["text"] for f in forms if not f.get("is_primary")]
        foreign = []
        for s in stored_non_primary:
            poses = sorted({
                str(getattr(p.tag, "POS", None))
                for p in morph.parse(norm(s))
                if type(p.methods_stack[0][0]).__name__ == "DictionaryAnalyzer"
                and getattr(p.tag, "POS", None) is not None
            })
            if not (set(poses) & compat):
                foreign.append({"surface": s, "poses": poses})

        out["rows"].append({
            "row_id": row_id,
            "shard": shard,
            "line": line_no,
            "declared_pos_now": entry.get("part_of_speech"),
            "gender_now": entry.get("gender"),
            "target_pos": target_pos,
            "glosses": entry.get("glosses"),
            "readings_now": entry.get("readings"),
            "status": entry.get("status"),
            "primary": primary["text"],
            "n_forms_now": len(forms),
            "stored_forms": stored,
            "parses_of_primary": parses,
            "chosen_parse_tag": chosen_tag,
            "lexeme_paradigm": sorted(lexeme_surfaces, key=lambda s: s),
            "lexeme_surface_poses": surface_poses,
            "stored_surfaces_not_attested_in_target_pos": foreign,
            "auxdata": aux.get(norm(key), []),
            "table_positions": table["positions"].get(key),
            "table_placement_heads": table["placement_heads"].get(key),
        })

    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
