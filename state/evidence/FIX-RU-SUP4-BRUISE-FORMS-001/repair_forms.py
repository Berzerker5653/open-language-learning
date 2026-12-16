#!/usr/bin/env python3
"""FIX-RU-SUP4-BRUISE-FORMS-001 — repair ru.lex.sup4.wb05.bruise forms[].

The row teaches the NOUN 'bruise' but its forms[] carried the verb paradigm of
the homograph infinitive 'to strike/bruise': scripts/derive-ru-forms.py took
the TOP parse of the primary surface, and pymorphy3 returns a 3-way score tie
(verb past masc / noun nom / noun acc, all 0.333333) with the verb first, so
the verb lexeme got appended to a noun row.

This repair replaces the row's non-primary surfaces with the dictionary-attested
NOUN lexeme paradigm (predictive parses refused, same doctrine as the
generator), keeping the primary entry untouched (so readings/audio are
untouched by construction). Only the target line is re-serialized; every other
line of the shard keeps its bytes.

Every Cyrillic token here is MEASURED from the row / pymorphy3 output, never a
literal typed into this file (transport-mangling class; see the lane skill).

Usage:
    .venv-py312/bin/python repair_forms.py            # dry run + assertions
    .venv-py312/bin/python repair_forms.py --apply     # write the shard
"""
from __future__ import annotations

import argparse
import json
import os
import sys

ACUTE = chr(0x301)
ROOT = "/home/hunter/game-dev/LTS"
SHARD = os.path.join(ROOT, "languages/ru-RU/lexicon/supply-2026-12-15-ru4.jsonl")
ROW_ID = "ru.lex.sup4.wb05.bruise"
LINE_NO = 16

PROVENANCE = (
    " | forms[] repaired 2026-12-16 by FIX-RU-SUP4-BRUISE-FORMS-001 (board "
    "t_3fec2078): the row previously carried the VERB paradigm of the homograph "
    "infinitive (transliterated ushibit' 'to strike, to bruise') because "
    "scripts/derive-ru-forms.py derived forms from the TOP parse of the primary "
    "surface, and pymorphy3 2.0.6 ties that surface 3-way at score 0.333333 "
    "(verb past masc / noun nom / noun acc) with the verb first by tie-break "
    "order. Replaced with the dictionary-attested noun lexeme paradigm of the "
    "taught lemma (the noun head the vendored Zalizniak-2010 table prints for "
    "this word, masculine accent class 1a; see "
    "state/evidence/FIX-RU-STRESS-SUP4-BRUISE-001/adjudication.md); predictive "
    "parses refused. Primary form and readings untouched: drill clip and media "
    "manifest unaffected."
)


def norm(text: str) -> str:
    return "".join(c for c in text if not c.isspace() and c != ACUTE).lower()


def main() -> int:
    from pymorphy3 import MorphAnalyzer

    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    morph = MorphAnalyzer()
    with open(SHARD, encoding="utf-8") as fh:
        lines = fh.readlines()

    entry = json.loads(lines[LINE_NO - 1])
    assert entry["id"] == ROW_ID, entry["id"]
    assert entry["part_of_speech"] == "noun", entry["part_of_speech"]
    glosses = (entry.get("glosses") or {}).get("en-US") or []
    assert any("bruise" in g for g in glosses), glosses
    forms = entry["forms"]
    primary = next(f for f in forms if f.get("is_primary") is True)
    key = primary["text"].replace(ACUTE, "")

    # --- measure what the dictionary attests for the noun lemma ---
    parses = morph.parse(key)
    noun_parses = [
        p
        for p in parses
        if getattr(p.tag, "POS", None) == "NOUN"
        and type(p.methods_stack[0][0]).__name__ == "DictionaryAnalyzer"
    ]
    assert noun_parses, [f"{p.tag} {p.score}" for p in parses]
    nom_sg = [p for p in noun_parses if p.tag.number == "sing" and p.tag.case == "nomn"]
    assert nom_sg, [str(p.tag) for p in noun_parses]
    lemma = nom_sg[0].normal_form
    lexeme_surfaces: list[str] = []
    seen: set[str] = set()
    for p in nom_sg[0].lexeme:
        if norm(p.word) in seen:
            continue
        seen.add(norm(p.word))
        lexeme_surfaces.append(p.word)

    # --- build the repaired list: primary first, rest sorted (generator order) ---
    rest = sorted(s for s in lexeme_surfaces if norm(s) != norm(primary["text"]))

    # --- assertions: noun-paradigm only, dictionary-attested, no verb-only ---
    for s in [primary["text"], *rest]:
        ps = [
            p
            for p in morph.parse(s.replace(ACUTE, ""))
            if type(p.methods_stack[0][0]).__name__ == "DictionaryAnalyzer"
        ]
        assert ps, f"no dictionary parse for {s!r}"
        poses = {str(p.tag.POS) for p in ps if p.tag.POS is not None}
        assert "NOUN" in poses, f"{s!r} is not noun-attested: {sorted(poses)}"

    old_non_primary = [f["text"] for f in forms if not f.get("is_primary")]
    removed = [s for s in old_non_primary if s not in rest]
    added = [s for s in rest if s not in old_non_primary]
    for s in removed:
        ps = [
            p
            for p in morph.parse(s)
            if type(p.methods_stack[0][0]).__name__ == "DictionaryAnalyzer"
        ]
        poses = {str(p.tag.POS) for p in ps if p.tag.POS is not None}
        assert poses and poses <= {"VERB", "INFN", "PRTF", "PRTS", "GRND"}, (
            f"refusing to drop {s!r}: not a verb-only surface ({sorted(poses)})"
        )

    new_forms = [dict(primary), *[{"text": s} for s in rest]]
    new_entry = dict(entry)
    new_entry["forms"] = new_forms
    notes = new_entry.get("notes", "")
    assert PROVENANCE not in notes, "already repaired"
    new_entry["notes"] = notes + PROVENANCE

    new_line = json.dumps(new_entry, ensure_ascii=False)
    # formatting must match the shard's existing convention
    assert json.loads(lines[LINE_NO - 1]) == entry
    line_rt = json.dumps(entry, ensure_ascii=False) == lines[LINE_NO - 1].rstrip(chr(10))
    report = {
        "row_id": ROW_ID,
        "shard": os.path.relpath(SHARD, ROOT),
        "line": LINE_NO,
        "lemma": lemma,
        "noun_lexeme_surfaces": lexeme_surfaces,
        "old_n_forms": len(forms),
        "new_n_forms": len(new_forms),
        "new_forms": [f["text"] for f in new_forms],
        "removed_n": len(removed),
        "removed": removed,
        "added_n": len(added),
        "added": added,
        "pymorphy_tie_evidence": [
            {
                "surface": key,
                "tag": str(p.tag),
                "score": p.score,
                "analyzer": type(p.methods_stack[0][0]).__name__,
                "normal_form": p.normal_form,
            }
            for p in parses
        ],
        "line_formatting_roundtrips": line_rt,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))

    if args.apply:
        assert new_line != lines[LINE_NO - 1].rstrip(chr(10))
        out = list(lines)
        out[LINE_NO - 1] = new_line + chr(10)
        assert len(out) == len(lines)
        with open(SHARD, "w", encoding="utf-8") as fh:
            fh.writelines(out)
        print("APPLIED", os.path.relpath(SHARD, ROOT), file=sys.stderr)
    else:
        print("DRY RUN (pass --apply)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
