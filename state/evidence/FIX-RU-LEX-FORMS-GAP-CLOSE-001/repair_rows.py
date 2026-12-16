#!/usr/bin/env python3
"""FIX-RU-LEX-FORMS-GAP-CLOSE-001 — per-row adjudicated forms[] repair.

Six learner surfaces are forms of lexemes the pack already teaches yet sit in no
row's forms[]. This script closes them at the content layer (per-row
adjudication, the layer the derive-ru-forms.py docstring itself designates for
this class), with every added surface taken from a DICTIONARY-ATTESSED pymorphy3
lexeme (DictionaryAnalyzer parses only) and every added surface's POS inside
POS_CLASS_COMPAT of the row's declared POS.

Why per-row and not a generator change: the measurements banked in
state/evidence/FIX-RU-LEX-FORMS-GAP-CLOSE-001/blast-radius.json show that a
generator-layer "walk more parses" rule is unsafe as a blanket: pymorphy3 2.0.6
stores the verb чтить under the lemma string 'честь', so a same-lemma walk would
import a 41-surface VERB paradigm into the noun row 'cheest' (honor), and a
POS-compatible-parse walk would import the standing verb stojat' paradigm into
the cost row stoit (the exact lexeme line FIX-RU-STRESS-STOIT-COST-001 drew).
Only 7+ rows repo-wide are refused by the pos-mismatch guard; the honest fix is
per-row, exactly as FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001 did for five rows.

Register filter (hand-adjudication policy, recorded per surface): surfaces whose
OpenCorpora grammemes carry Infr (informal), Slng (slang) or Dist (distinct) are
not credited on a neutral learner card.

Usage (repo venv, from the repo root):
    .venv-py312/bin/python scripts_tmp_forms_gap_close.py            # dry run
    .venv-py312/bin/python scripts_tmp_forms_gap_close.py --write
"""
from __future__ import annotations

import argparse
import glob
import importlib.util
import json
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
ACUTE = "\u0301"
LEX = os.path.join(ROOT, "languages", "ru-RU", "lexicon")

_spec = importlib.util.spec_from_file_location("drv", os.path.join(ROOT, "scripts", "derive-ru-forms.py"))
drv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(drv)
POS_CLASS_COMPAT = drv.POS_CLASS_COMPAT
LEXEME_SCOPE = drv.LEXEME_SCOPE
norm = drv.norm

STYLE_HOLD = ("Infr", "Slng", "Dist")  # register grammemes withheld on a neutral card
NOTES = {
    "ru.lex.stories202611.pahnut": (
        " FIX-RU-LEX-FORMS-GAP-CLOSE-001 (board t_6109697b): the row held only the PERFECTIVE "
        "lexeme of pachnut' (derive-ru-forms.py walks Parse.lexeme of the TOP parse, which "
        "tie-breaks to 'INFN,perf,intr'); the learner sentences use the IMPERFECTIVE lexeme, so "
        "the past fem/neut surfaces (pahla/pahlo) credited nothing. Appended the dictionary-attested "
        "imperfective-lexeme surfaces (pymorphy3 2.0.6 + pymorphy3-dicts-ru 2.4.417150.4580142, "
        "VERB,impf,intr lexeme; POS inside POS_CLASS_COMPAT['verb']), minus the informal "
        "past-participle series whose grammemes carry Infr. status stays draft; surfaces unmarked "
        "(no per-form stress claimed)."
    ),
    "ru.lex.messages.pravda": (
        " FIX-RU-LEX-FORMS-GAP-CLOSE-001 (board t_6109697b): derive-ru-forms.py REFUSED this row "
        "(skip pos-mismatch:PRCL) because pravda tops-parses as the particle ('really') in a "
        "3-way 0.3333 score tie, and the bruiseguard refuses a paradigm whose POS contradicts the "
        "row. The row teaches the noun, so the dictionary noun paradigm is appended by hand "
        "(pymorphy3 DictionaryAnalyzer 'NOUN,inan,femn' lexeme of pravda; POS inside "
        "POS_CLASS_COMPAT['noun']). status stays draft; surfaces unmarked."
    ),
    "ru.lex.study3.rabochiy": (
        " FIX-RU-LEX-FORMS-GAP-CLOSE-001 (board t_6109697b): the row glosses 'working (adj)' and the "
        "pack sentence uses the adjective (raboCHUJU pochtu), but part_of_speech said noun and "
        "forms[] held only the substantive masculine subset (pymorphy3 tops 'rabochij' as "
        "NOUN,anim,masc 0.444). Relabelled noun->adjective and appended the dictionary ADJF/ADJS/COMP "
        "paradigm (LEXEME_SCOPE['adjective']); gender kept masculine - the citation-form gender, the "
        "same shape the adjudicated adjective row ru.lex.shopping.dorogoy carries. Every surface "
        "taught before stays taught (the 8 noun surfaces are all valid ADJF surfaces), so the change "
        "removes nothing. status stays draft."
    ),
    "ru.lex.shopping.stoit": (
        " FIX-RU-LEX-FORMS-GAP-CLOSE-001 (board t_6109697b): derive-ru-forms.py walked the "
        "impersonal lexeme of stoit ('VERB,impf,intr,Impe': stoit/stoilo/stit') and credited "
        "nothing new, while the pack sentence uses the transitive/cost lexeme past (bileT STOIL "
        "nedorogo). Appended that lexeme's past-tense series only (pymorphy3 DictionaryAnalyzer "
        "'VERB,impf,tran' lexeme, TENS=past members; POS inside POS_CLASS_COMPAT['verb']). Its "
        "present/participle/imperative surfaces (stoju, stojashchij, stoj!) are withheld: they are "
        "homograph-shared with the standing verb stojat', the lexeme line "
        "FIX-RU-STRESS-STOIT-COST-001 already drew for this row. status stays draft."
    ),
    "ru.lex.personal.chto": (
        " FIX-RU-LEX-FORMS-GAP-CLOSE-001 (board t_6109697b): the row glosses 'what' (pronoun) but "
        "part_of_speech said conjunction (pymorphy3 scores the surface 'chto' 0.922 CONJ), so "
        "derive-ru-forms.py walked the conjunction lexeme {chto, shto} and credited no case forms - "
        "the pack sentence needs the genitive CHEGO ('chego net na karte'). Relabelled "
        "conjunction->pronoun and appended the dictionary pronominal case forms (pymorphy3 "
        "DictionaryAnalyzer 'NPRO,neut' lexeme of chto; POS inside POS_CLASS_COMPAT['pronoun']), "
        "minus the Infr/Dist/Slng-register variants the same lexeme carries (chyot, cho, chavo, sho). "
        "Removed 'shto': the pinned dictionary parses it ONLY as 'CONJ Dist' (no NPRO parse), so it "
        "contradicts the adjudicated POS - same foreign-POS class FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001 "
        "retired; it is not referenced by any sentence, media or words row in languages/ru-RU. "
        "The conjunction sense of chto is now untaught by design (sibling card "
        "FIX-RU-FUNCTION-WORD-COVERAGE-001, board t_9f375d13, owns function words). status stays draft."
    ),
}


def members(lexeme_parse):
    return [p for p in lexeme_parse.lexeme if p.word]


def style_hits(parse):
    tag = str(parse.tag)
    return [g for g in STYLE_HOLD if g in tag]


def plan(morph, entry):
    """Return (add_surfaces, drop_norms, pos_new, drop_gender, sources_log)."""
    rid = entry["id"]
    pos_decl = entry.get("part_of_speech") or ""
    existing = {norm(f.get("text", "")) for f in entry.get("forms", [])}
    log = {}
    if rid == "ru.lex.stories202611.pahnut":
        src = [p for p in morph.parse("пахнуть")
               if str(p.tag.POS) == "INFN" and "impf" in str(p.tag)][0]
        scope = POS_CLASS_COMPAT["verb"]
        want = lambda p: str(p.tag.POS) in scope
        key = "impf-lexeme"
    elif rid == "ru.lex.messages.pravda":
        src = [p for p in morph.parse("правда") if str(p.tag.POS) == "NOUN"][0]
        scope = POS_CLASS_COMPAT["noun"]
        want = lambda p: str(p.tag.POS) in scope
        key = "noun-lexeme"
    elif rid == "ru.lex.study3.rabochiy":
        src = [p for p in morph.parse("рабочий") if str(p.tag.POS) == "ADJF"][0]
        scope = LEXEME_SCOPE["adjective"]
        want = lambda p: str(p.tag.POS) in scope
        key = "adjf-lexeme"
    elif rid == "ru.lex.shopping.stoit":
        src = [p for p in morph.parse("стоит")
               if p.normal_form == "стоить" and str(p.tag.POS) == "VERB" and "tran" in str(p.tag)][0]
        scope = POS_CLASS_COMPAT["verb"]
        want = lambda p: str(p.tag.POS) in scope and "past" in str(p.tag)
        key = "tran-lexeme/past-only"
    elif rid == "ru.lex.personal.chto":
        src = [p for p in morph.parse("что") if str(p.tag.POS) == "NPRO"][0]
        scope = POS_CLASS_COMPAT["pronoun"]
        want = lambda p: str(p.tag.POS) in scope
        key = "npro-lexeme"
    else:
        raise AssertionError(rid)

    add, held, offscope = [], [], []
    seen = set()
    for p in members(src):
        t = p.word
        if not t or not drv.is_single_cyrillic_token(t):
            continue
        if not want(p):
            continue
        h = style_hits(p)
        if h:
            held.append({"surface": t, "tag": str(p.tag), "style": h})
            continue
        n = norm(t)
        if not n or n in existing or n in seen:
            continue
        seen.add(n)
        add.append({"text": t, "tag": str(p.tag), "lemma": p.normal_form})
    add.sort(key=lambda a: a["text"])

    drop_norms, pos_new, drop_gender = set(), pos_decl, False
    if rid == "ru.lex.study3.rabochiy":
        pos_new = "adjective"  # gender kept: citation-form masculine, dorogoy precedent
    elif rid == "ru.lex.personal.chto":
        pos_new = "pronoun"
        # any listed form whose dictionary parses are all outside the new POS scope
        allowed = POS_CLASS_COMPAT[pos_new]
        for f in entry.get("forms", []):
            txt = f.get("text", "")
            ps = [q for q in morph.parse(norm(txt)) if drv.dict_attested(q)] if hasattr(drv, "dict_attested") else \
                 [q for q in morph.parse(norm(txt)) if type(q.methods_stack[0][0]).__name__ == "DictionaryAnalyzer"]
            if not any(str(getattr(q.tag, "POS", None)) in allowed for q in ps):
                drop_norms.add(norm(txt))
    log[key] = {"lexeme_source_tag": str(src.tag), "lexeme_source_lemma": src.normal_form,
                "lexeme_size": len(members(src)), "scope": sorted(scope)}
    return add, drop_norms, pos_new, drop_gender, {"log": log, "held_style": held}


TARGETS = {"пахла": "ru.lex.stories202611.pahnut", "пахло": "ru.lex.stories202611.pahnut",
           "правду": "ru.lex.messages.pravda", "рабочую": "ru.lex.study3.rabochiy",
           "стоил": "ru.lex.shopping.stoit", "чего": "ru.lex.personal.chto"}


def dict_parses(morph, text):
    return [q for q in morph.parse(text)
            if type(q.methods_stack[0][0]).__name__ == "DictionaryAnalyzer"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    from pymorphy3 import MorphAnalyzer
    morph = MorphAnalyzer()

    report = {"rows": {}, "gate_assertions": {}}

    # ---- 1. plan every row (no I/O) ----
    planned = {}          # row id -> new entry
    old_rows = {}         # row id -> original entry (HEAD content on disk)
    for path in sorted(glob.glob(os.path.join(LEX, "*.jsonl"))):
        for line in open(path, encoding="utf-8"):
            if not line.strip():
                continue
            e = json.loads(line)
            if e.get("id") not in NOTES:
                continue
            add, drop, pos_new, drop_gender, extra = plan(morph, e)
            old_rows[e["id"]] = e
            new = dict(e)
            new["part_of_speech"] = pos_new
            if drop_gender:
                new.pop("gender", None)
            kept = [f for f in e.get("forms", []) if norm(f.get("text", "")) not in drop]
            new["forms"] = kept + [{"text": a["text"]} for a in add]
            new["notes"] = (e.get("notes") or "") + NOTES[e["id"]]
            planned[e["id"]] = new
            report["rows"][e["id"]] = {
                "file": os.path.relpath(path, ROOT),
                "pos_before": e.get("part_of_speech"), "pos_after": pos_new,
                "gender_dropped": drop_gender,
                "n_forms_before": len(e.get("forms", [])), "n_forms_after": len(new["forms"]),
                "added": [{"surface": a["text"], "codepoints": [hex(ord(c)) for c in a["text"]],
                           "tag": a["tag"], "lemma": a["lemma"]} for a in add],
                "dropped": [{"surface": f.get("text"), "tag_of_only_parses": str(
                    [str(q.tag) for q in dict_parses(morph, norm(f.get("text", "")))])}
                    for f in e.get("forms", []) if norm(f.get("text", "")) in drop],
                "held_for_register": extra["held_style"],
                "lexeme_evidence": extra["log"],
                "added_norm": sorted(norm(a["text"]) for a in add),
            }
    assert set(planned) == set(NOTES), f"missing rows: {set(NOTES) - set(planned)}"

    # ---- 2. verify the PLANNED rows before anything is written ----
    cov = {}
    for surf, rid in TARGETS.items():
        new = planned[rid]
        forms = [norm(f.get("text", "")) for f in new["forms"]]
        ok = norm(surf) in forms
        pos = new["part_of_speech"]
        allowed = POS_CLASS_COMPAT.get(pos)
        parses = dict_parses(morph, surf)
        pos_ok = any(str(getattr(q.tag, "POS", None)) in allowed for q in parses) if allowed else True
        cov[surf] = {"row": rid, "row_pos": pos, "in_forms": ok,
                     "surface_pos_in_row_compat": pos_ok,
                     "surface_tags": [str(q.tag) for q in parses][:3]}
        assert ok, f"{surf} not covered by {rid}"
        assert pos_ok, f"{surf} POS outside POS_CLASS_COMPAT[{pos}]"
        # every newly credited surface must itself be POS-legal for the row
    for rid, new in planned.items():
        allowed = POS_CLASS_COMPAT.get(new["part_of_speech"])
        if allowed is None:
            continue
        before = {norm(g.get("text", "")) for g in old_rows[rid]["forms"]}
        for f in new["forms"]:
            t = norm(f.get("text", ""))
            if t in before:
                continue
            ps = dict_parses(morph, t)
            assert any(str(getattr(q.tag, "POS", None)) in allowed for q in ps), \
                f"{rid}: added surface {t} has no dictionary parse inside {sorted(allowed)}"
    report["gate_assertions"]["six_surfaces_covered_and_pos_legal"] = cov

    # derive-ru-forms doctrine: the generator must still want nothing from these rows
    for rid, new in planned.items():
        added, reason = drv.derive(morph, new)
        report["gate_assertions"].setdefault(
            "generator_wants_nothing", {})[rid] = {"added": len(added),
                                                   "skip": reason or "no-new-forms"}
        assert not added, f"derive-ru-forms.py would still append to {rid}: {added}"

    # ---- 3. write ----
    if args.write:
        for path in sorted(glob.glob(os.path.join(LEX, "*.jsonl"))):
            lines = open(path, encoding="utf-8").readlines()
            touched = False
            for i, line in enumerate(lines):
                if not line.strip():
                    continue
                e = json.loads(line)
                if e.get("id") in planned:
                    lines[i] = json.dumps(planned[e["id"]], ensure_ascii=False) + "\n"
                    touched = True
            if touched:
                with open(path, "w", encoding="utf-8") as fh:
                    fh.writelines(lines)

    # ---- 4. after write: prove only the intended records/fields changed ----
    if args.write:
        diffproof = {}
        for rid, new in planned.items():
            rel = report["rows"][rid]["file"]
            head = subprocess.run(["git", "-C", ROOT, "show", f"HEAD:{rel}"],
                                  capture_output=True, text=True, check=True).stdout
            head_rows = [json.loads(l) for l in head.splitlines() if l.strip()]
            new_rows = [json.loads(l) for l in
                        open(os.path.join(ROOT, rel), encoding="utf-8").read().splitlines() if l.strip()]
            assert len(head_rows) == len(new_rows), f"{rel}: record count changed"
            changed = [(a, b) for a, b in zip(head_rows, new_rows) if a != b]
            assert len(changed) == 1 and changed[0][0]["id"] == rid, \
                f"{rel}: expected exactly one changed record ({rid}), got {[c[0]['id'] for c in changed]}"
            old, cur = changed[0]
            keys = sorted(set(old) ^ set(cur)) + sorted(k for k in set(old) & set(cur) if old[k] != cur[k])
            diffproof[rid] = {"file": rel, "changed_records": 1, "changed_fields": sorted(keys)}
            assert set(keys) <= {"forms", "notes", "part_of_speech", "gender"}, \
                f"{rid}: unexpected changed fields {keys}"
        report["gate_assertions"]["head_to_tree_diff"] = diffproof

    out = os.path.join(ROOT, "state", "evidence", "FIX-RU-LEX-FORMS-GAP-CLOSE-001")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "adjudication-report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    print(json.dumps({rid: {"added": [a["surface"] for a in v["added"]],
                            "dropped": [d["surface"] for d in v["dropped"]],
                            "pos": f'{v["pos_before"]} -> {v["pos_after"]}',
                            "held_register": len(v["held_for_register"])}
                      for rid, v in report["rows"].items()}, ensure_ascii=False, indent=1))
    print("wrote" if args.write else "DRY RUN (no files written)", "- report:",
          os.path.relpath(os.path.join(out, "adjudication-report.json"), ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
