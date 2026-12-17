#!/usr/bin/env python3
"""FIX-RU-LEX-GENERATOR-LEXEME-WALK-001 — measure guarded-walk variants.

For every ru lexicon row, project what a same-lemma lexeme-walk widening of
derive-ru-forms.py would add, under guard stacks:

  V1 = same-lemma walk + POS_CLASS_COMPAT member filter + LEXEME_SCOPE
       (the card's stated constraint set)
  V2 = V1 + register filter (withhold Infr/Slng/Dist members — the
       adjudication register filter the parent card applied by hand)
  V3m = V2 + member-level cohesion (a member whose own best dictionary parse
       has normal_form != the top parse's normal_form is dropped)
  V3l = V2 + lexeme-level cohesion (a sibling lexeme with ANY foreign member
       is excluded wholesale — the stoit(tran) blob class)

Cohesion test: for member surface w, take w's own best DictionaryAnalyzer
parse; if its normal_form differs from the top parse's normal_form, w
belongs to a different lemma's paradigm (e.g. стоят -> стоять inside the
стоить(tran) blob).

Lexemes are keyed by IDENTITY (frozenset of member surfaces), not by
(normal_form, POS) the way the parent census keyed them — the stoit row's
two same-lemma lexemes share (стоить, VERB) and the census definition
therefore missed it.
"""
import glob
import importlib.util
import json
from collections import Counter

ROOT = "/home/hunter/game-dev/LTS"
ACUTE = "\u0301"
REGISTER_GRMEMES = ("Infr", "Slng", "Dist")

_spec = importlib.util.spec_from_file_location(
    "drv", ROOT + "/scripts/derive-ru-forms.py")
drv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(drv)

from pymorphy3 import MorphAnalyzer
morph = MorphAnalyzer()

_parse_cache: dict[str, list] = {}


def parsed(word: str) -> list:
    if word not in _parse_cache:
        _parse_cache[word] = morph.parse(word)
    return _parse_cache[word]


def best_dict_parse(word: str):
    for p in parsed(word):
        if type(p.methods_stack[0][0]).__name__ == "DictionaryAnalyzer":
            return p
    return None


def is_register(tag) -> bool:
    s = str(tag)
    return any(g in s for g in REGISTER_GRMEMES)


def member_pos(p):
    pos = getattr(p.tag, "POS", None)
    return str(pos) if pos is not None else None


def sorted_uniq(seq):
    out = []
    for s in seq:
        if s not in out:
            out.append(s)
    return sorted(out)


rows = []
for path in sorted(glob.glob(ROOT + "/languages/ru-RU/lexicon/*.jsonl")):
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                rows.append(json.loads(line))

summary = Counter()
identity_only_rows = []
flagged = []

for e in rows:
    summary["rows_total"] += 1
    primary = drv.primary_text(e)
    if not primary:
        continue
    key = primary.replace(ACUTE, "")
    if not drv.is_single_cyrillic_token(key):
        summary["rows_unparsable_key"] += 1
        continue
    dicts = [p for p in parsed(key)
             if type(p.methods_stack[0][0]).__name__ == "DictionaryAnalyzer"]
    if not dicts:
        summary["rows_no_dict_parse"] += 1
        continue
    top = dicts[0]
    declared = e.get("part_of_speech") or ""
    allowed = drv.POS_CLASS_COMPAT.get(declared)
    scope = drv.LEXEME_SCOPE.get(declared)
    top_pos = member_pos(top)
    top_accepted = (allowed is None or top_pos is None or top_pos in allowed)
    _added, reason = drv.derive(morph, e)
    cur_reason = reason or "no-new-forms"

    # group same-normal_form dictionary parses by lexeme IDENTITY
    groups: dict[frozenset, list] = {}
    for p in dicts:
        if p.normal_form != top.normal_form:
            continue
        lid = frozenset(m.word for m in p.lexeme)
        groups.setdefault(lid, []).append(p)
    top_lid = frozenset(m.word for m in top.lexeme)

    if len(groups) <= 1:
        summary["rows_single_same_lemma_lexeme"] += 1
        continue
    summary["rows_multi_same_lemma_lexemes"] += 1
    nfpos = {(top.normal_form, member_pos(p)) for p in dicts
             if p.normal_form == top.normal_form}
    census_keyed = len(nfpos) > 1

    seen = {drv.norm(f.get("text", "")) for f in e.get("forms", [])}
    lex_reports = []
    v1_all, v2_all, v3m_all, v3l_all = [], [], [], []
    register_withheld = []
    blob_lexemes = []
    for lid, member_parses in sorted(groups.items(), key=lambda kv: sorted(kv[0])):
        rep = member_parses[0]
        lex_v1, lex_v2, lex_foreign = [], [], []
        for m in rep.lexeme:
            w = m.word
            if not w or not drv.is_single_cyrillic_token(w):
                continue
            pos = member_pos(m)
            n = drv.norm(w)
            if not n or n in seen:
                continue
            if allowed is not None and (pos is None or pos not in allowed):
                continue
            if scope is not None and (pos is None or pos not in scope):
                continue
            lex_v1.append(n)
            if is_register(m.tag):
                register_withheld.append({"surface": w, "pos": pos,
                                          "lexeme_is_top": lid == top_lid})
                continue
            lex_v2.append(n)
            bp = best_dict_parse(w)
            if bp is not None and bp.normal_form != top.normal_form:
                lex_foreign.append({"surface": w, "normal_form": bp.normal_form})
        foreign_set = {drv.norm(f["surface"]) for f in lex_foreign}
        lex_reports.append({
            "is_top": lid == top_lid,
            "size": len(lid),
            "v2_surfaces": sorted_uniq(lex_v2),
            "foreign_members": lex_foreign,
        })
        v1_all.extend(lex_v1)
        v2_all.extend(lex_v2)
        v3m_all.extend([s for s in lex_v2 if s not in foreign_set])
        if not lex_foreign:
            v3l_all.extend(lex_v2)
        else:
            blob_lexemes.append({"lexeme_is_top": lid == top_lid,
                                 "size": len(lid),
                                 "foreign_count": len(lex_foreign),
                                 "foreign_members": lex_foreign})

    v1u, v2u, v3mu, v3lu = (sorted_uniq(v1_all), sorted_uniq(v2_all),
                            sorted_uniq(v3m_all), sorted_uniq(v3l_all))
    rec = {
        "row": e["id"],
        "primary": primary,
        "pos_declared": declared,
        "glosses_en": (e.get("glosses") or {}).get("en-US"),
        "current_derive_reason": cur_reason,
        "top_parse": {"word": top.word, "tag": str(top.tag),
                      "normal_form": top.normal_form,
                      "lexeme_size": len(top_lid),
                      "pos_accepted": top_accepted},
        "n_same_lemma_lexemes_identity": len(groups),
        "census_nfpos_keyed_multi": census_keyed,
        "sibling_lexemes": lex_reports,
        "v1_adds": v1u,
        "v2_adds": v2u,
        "v3m_adds": v3mu,
        "v3l_adds": v3lu,
        "register_withheld": register_withheld,
        "blob_lexemes": blob_lexemes,
        "rescue_candidate": (not top_accepted) and bool(v2u),
    }
    flagged.append(rec)
    summary["flagged_v1"] += 1 if v1u else 0
    summary["flagged_v2"] += 1 if v2u else 0
    summary["flagged_v3m"] += 1 if v3mu else 0
    summary["flagged_v3l"] += 1 if v3lu else 0
    summary["v1_surfaces"] += len(v1u)
    summary["v2_surfaces"] += len(v2u)
    summary["v3m_surfaces"] += len(v3mu)
    summary["v3l_surfaces"] += len(v3lu)
    summary["rows_with_blob_lexemes"] += 1 if blob_lexemes else 0
    summary["rescue_candidates"] += 1 if rec["rescue_candidate"] else 0
    summary["register_withheld_surfaces"] += len(register_withheld)
    if not census_keyed:
        summary["identity_multi_missed_by_census_nfpos_key"] += 1
        identity_only_rows.append(e["id"])

out = {"summary": dict(summary), "identity_only_rows": identity_only_rows,
       "rows": flagged}
print(json.dumps(out, ensure_ascii=False, indent=1))