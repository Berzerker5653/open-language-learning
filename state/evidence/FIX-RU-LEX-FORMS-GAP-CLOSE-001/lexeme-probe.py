#!/usr/bin/env python3
"""FIX-RU-LEX-FORMS-GAP-CLOSE-001 — the evidence probe behind the skip explanation.

Reproduces, per surface, WHY scripts/derive-ru-forms.py --check is green while
the six learner surfaces sit outside forms[]. No tree mutation: it imports the
shipped derive() and prints its skip reason, then dumps the pymorphy3 lexeme
structure that explainsthe skip. Banked output: lexeme-probe.txt.

Run with the repo venv from anywhere:
    /home/hunter/game-dev/LTS/.venv-py312/bin/python lexeme-probe.py
"""
import glob
import importlib.util
import json
import os
import sys
from pymorphy3 import MorphAnalyzer

ROOT = "/home/hunter/game-dev/LTS"
ACUTE = "\u0301"
_spec = importlib.util.spec_from_file_location(
    "drv", os.path.join(ROOT, "scripts", "derive-ru-forms.py"))
drv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(drv)

morph = MorphAnalyzer()

GAPS = [("пахла", "пахнуть", "ru.lex.stories202611.pahnut"),
        ("пахло", "пахнуть", "ru.lex.stories202611.pahnut"),
        ("правду", "правда", "ru.lex.messages.pravda"),
        ("рабочую", "рабочий", "ru.lex.study3.rabochiy"),
        ("стоил", "стоит", "ru.lex.shopping.stoit"),
        ("чего", "что", "ru.lex.personal.chto")]


def load_row(row_id):
    for path in sorted(glob.glob(os.path.join(ROOT, "languages", "ru-RU", "lexicon", "*.jsonl"))):
        for line in open(path, encoding="utf-8"):
            if not line.strip():
                continue
            e = json.loads(line)
            if e.get("id") == row_id:
                return e
    raise KeyError(row_id)


def dumps(parses):
    return [(p.word, str(p.tag), p.normal_form, round(p.score, 4),
             type(p.methods_stack[0][0]).__name__) for p in parses]


print("### 1. shipped derive() skip reason per row (the counterintuitive 'green')")
for surface, primary, rid in GAPS:
    e = load_row(rid)
    added, reason = drv.derive(morph, e)
    print(json.dumps({"surface": surface, "row": rid, "declared_pos": e.get("part_of_speech"),
                      "n_forms": len(e.get("forms", [])), "derive_added": len(added),
                      "derive_skip_reason": reason or "no-new-forms"}, ensure_ascii=False))

print()
print("### 2. lexeme structure behind each skip")
for surface, primary, rid in GAPS:
    key = primary.replace(ACUTE, "")
    print(f"--- {surface} <- {primary} ({rid})")
    pp = morph.parse(key)
    print("    all parses of the row primary surface:", dumps(pp))
    top = pp[0]
    lex = sorted({p.word for p in top.lexeme})
    print(f"    top-parse lexeme ({len(lex)} surfaces, THE ONE derive walks): {' '.join(lex)}")
    sp = morph.parse(surface)
    print("    all parses of the learner surface:", dumps(sp))
    dp = [p for p in sp if type(p.methods_stack[0][0]).__name__ == "DictionaryAnalyzer"]
    if dp:
        lex2 = sorted({p.word for p in dp[0].lexeme})
        print(f"    learner surface's own lexeme ({len(lex2)} surfaces): {' '.join(lex2)}")
        print(f"    surface inside the walked lexeme? {surface in lex}")
    print()

print("### 3. register grammemes on the surfaces this lane withheld (hand-adjudication)")
for key, POSlike in [("что", "NPRO"), ("пахнуть", "PRTF"), ("пахнуть", "VERB")]:
    src = [p for p in morph.parse(key) if str(p.tag.POS) == POSlike
           or (POSlike == "INFN" and str(p.tag.POS) == "INFN")]
    if not src:
        continue
    for p in src[:1]:
        held = {}
        for m in p.lexeme:
            tag = str(m.tag)
            if any(g in tag for g in ("Infr", "Slng", "Dist")):
                held.setdefault(m.word, tag)
        if held:
            print(f"    lexeme[{key} / {POSlike}] register-tagged surfaces:")
            for w, tag in sorted(held.items()):
                print(f"      {w:<12} {tag}")
    print()

print("### 4. why the generator layer must NOT be widened (contamination measurements)")
print("    a) pymorphy3 stores the verb 'чтить' (to honour) under the lemma string 'честь':")
for p in morph.parse("честь"):
    verbish = sorted({q.word for q in p.lexeme if q.word.startswith("чт") or q.word in ("чёл", "чла", "чли", "чло", "чти", "чтя")})
    if verbish:
        print(f"       parse[{str(p.tag)} normal_form={p.normal_form} score={round(p.score,4)}] lexeme carries {len(verbish)} VERB surfaces: {' '.join(verbish[:10])} ...")
print("       -> a same-lemma lexeme walk would import them into the noun row ru.lex.future2.chest (honor).")
print("    b) the cost row's surface tops-parses across two different lexemes:")
print("      ", dumps(morph.parse("стоит")))
print("       the standing verb стоять parse would import стоял/стоящий/стой into a 'costs, is worth' row;")
print("       FIX-RU-STRESS-STOIT-COST-001 already drew that lexeme line for this very row.")
print("    c) repo-wide blast radius of widening (probe3_census.py, banked in blast-radius.json):")
print("       same-lemma walk would touch 52 rows / +811 surfaces; POS-compatible-parse walk")
print("       would touch 162 further rows / +1051 surfaces — none of it adjudicated.")
