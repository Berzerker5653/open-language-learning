#!/usr/bin/env python3
"""FIX-RU-LEX-FORMS-GAP-CLOSE-001 — how systematic is the lexeme under-collection?

The six surfaces in this card are individual instances. This probe measures the
CLASS at a given commit: how many lexicon rows have a primary surface whose
DICTIONARY parses span more than one pymorphy3 lexeme (so `Parse.lexeme` of the
top parse credits only part of the lemma), and what a blanket widening of the
generator would import - including the unsafe cases. Lexicon rows are read from
`git show <commit>:<file>` so the working tree never leaks into the numbers.

Usage:
    /home/hunter/game-dev/LTS/.venv-py312/bin/python under-collection-census.py <commit>
"""
import glob
import importlib.util
import json
import subprocess
import sys
from collections import Counter

ROOT = "/home/hunter/game-dev/LTS"
ACUTE = "\u0301"
_spec = importlib.util.spec_from_file_location(
    "drv", ROOT + "/scripts/derive-ru-forms.py")
drv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(drv)
POS_CLASS_COMPAT = drv.POS_CLASS_COMPAT
LEXEME_SCOPE = drv.LEXEME_SCOPE

commit = sys.argv[1] if len(sys.argv) > 1 else "HEAD"
from pymorphy3 import MorphAnalyzer
morph = MorphAnalyzer()

skip = Counter()
multi_lexeme_rows = []
variantA_rows = 0
variantA_surfaces = 0
variantA_pos_conflict_rows = 0
variantA_pos_conflict_surfaces = 0
pos_mismatch_rows = []
rows_total = 0

for rel in sorted(subprocess.run(["git", "-C", ROOT, "ls-tree", "--name-only", commit,
                                  "languages/ru-RU/lexicon/"],
                                 capture_output=True, text=True).stdout.split()):
    if not rel.endswith(".jsonl"):
        continue
    blob = subprocess.run(["git", "-C", ROOT, "show", f"{commit}:{rel}"],
                          capture_output=True, text=True, check=True).stdout
    for line in blob.splitlines():
        if not line.strip():
            continue
        e = json.loads(line)
        rows_total += 1
        added, reason = drv.derive(morph, e)
        key = reason or "no-new-forms"
        if key.startswith("pos-mismatch"):
            key = "pos-mismatch"
            pos_mismatch_rows.append({"row": e["id"], "primary": drv.primary_text(e),
                                      "pos_declared": e.get("part_of_speech")})
        skip[key] += 1

        primary = drv.primary_text(e)
        if not primary:
            continue
        pk = primary.replace(ACUTE, "")
        if not drv.is_single_cyrillic_token(pk):
            continue
        dicts = [p for p in morph.parse(pk)
                 if type(p.methods_stack[0][0]).__name__ == "DictionaryAnalyzer"]
        if not dicts:
            continue
        top = dicts[0]
        # distinct lexemes reachable from the primary surface: keyed by (lemma, POS class)
        lex_keys = {(p.normal_form, str(getattr(p.tag, "POS", None))) for p in dicts}
        same_lemma = {(p.normal_form, str(getattr(p.tag, "POS", None))) for p in dicts
                      if p.normal_form == top.normal_form}
        if len(same_lemma) > 1:
            multi_lexeme_rows.append({"row": e["id"], "primary": primary,
                                      "pos_declared": e.get("part_of_speech"),
                                      "same_lemma_lexemes": sorted(
                                          f"{l}/{c}" for l, c in same_lemma)})
        # variant A: union of the lexemes of every SAME-LEMMA dictionary parse
        seen = {drv.norm(f.get("text", "")) for f in e.get("forms", [])}
        scope = LEXEME_SCOPE.get(e.get("part_of_speech") or "")
        allowed = POS_CLASS_COMPAT.get(e.get("part_of_speech") or "")
        new = set()
        conflict = set()
        for p in dicts:
            if p.normal_form != top.normal_form:
                continue
            for m in p.lexeme:
                if not m.word or not drv.is_single_cyrillic_token(m.word):
                    continue
                pos = str(getattr(m.tag, "POS", None))
                if scope is not None and pos not in scope:
                    continue
                n = drv.norm(m.word)
                if not n or n in seen:
                    continue
                new.add(n)
                if allowed is not None and pos not in allowed:
                    conflict.add(n)
        if new:
            variantA_rows += 1
            variantA_surfaces += len(new)
            if conflict:
                variantA_pos_conflict_rows += 1
                variantA_pos_conflict_surfaces += len(conflict)

out = {
    "commit": commit,
    "rows_total": rows_total,
    "derive_skip_reasons": dict(skip.most_common()),
    "pos_mismatch_refusals": pos_mismatch_rows,
    "rows_whose_primary_spans_multiple_same_lemma_lexemes": {
        "count": len(multi_lexeme_rows),
        "rows": multi_lexeme_rows,
    },
    "blanket_widening_measurement": {
        "definition": "variant A = union of Parse.lexeme over every dictionary parse "
                      "of the primary surface whose normal_form equals the top parse's",
        "rows_gaining_surfaces": variantA_rows,
        "surfaces_added": variantA_surfaces,
        "rows_where_the_union_crosses_the_row_POS_scope": variantA_pos_conflict_rows,
        "surfaces_outside_the_row_POS_scope": variantA_pos_conflict_surfaces,
    },
}
print(json.dumps(out, ensure_ascii=False, indent=1))
