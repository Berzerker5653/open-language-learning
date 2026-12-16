"""FIX-RU-VOCAB-COVERAGE-001: classify the corrected untaught learner-token set.

Classes (card body): conjugated/declared form of a taught lemma that just is
not in forms[] vs genuinely untaught lexeme vs stopword/artifact.

  form-of-taught-lemma : pymorphy3 dictionary parse exists and its lemma is a
                         lemma taught by some lexicon row (surface of a taught
                         lexeme missing from forms[])
  untaught-lexeme      : dictionary parse exists, lemma taught by no row
  function-word        : dictionary parse exists, top tag is closed-class
                         (PR PREP CONJ PRCL INTJ ZNCN)
  artifact             : no dictionary-attested parse at all (predictive-only
                         parses are refused per the derive-ru-forms doctrine
                         and reported via `predictive_only`)

Taught-lemma basis: normal_form of every taught surface, computed with the
same pinned authorities the repo generator trusts (pymorphy3 2.0.6 +
pymorphy3-dicts-ru), NOT a predictive source beyond what derive-ru-forms.py
already accepts.

Run with the repo venv:
  env -u PYTHONPATH .venv-py312/bin/python vocab_coverage_classify.py \
      --census <census.json> --out-prefix <dir>/classify
"""
import json, glob, argparse, sys, collections

ROOT = "/home/hunter/game-dev/LTS"
ACUTE = chr(0x301)
CLOSED = {"PR", "PREP", "CONJ", "PRCL", "INTJ", "ZNCN"}


def norm(t):
    return "".join(c for c in t if not c.isspace() and c != ACUTE).lower()


def dict_attested(parse):
    """Same dictionary-attestation gate as scripts/derive-ru-forms.py derive():
    the parse's first method must be the DictionaryAnalyzer, not pymorphy's
    predictive suffix model."""
    return bool(parse.methods_stack) and \
        type(parse.methods_stack[0][0]).__name__ == "DictionaryAnalyzer"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--census", required=True)
    ap.add_argument("--out-prefix", required=True)
    args = ap.parse_args()
    from pymorphy3 import MorphAnalyzer
    morph = MorphAnalyzer()

    taught_lemmas = {}
    unattested_primaries = []
    row_primaries = []
    import importlib.util
    _spec = importlib.util.spec_from_file_location(
        "derive_ru_forms", f"{ROOT}/scripts/derive-ru-forms.py")
    _drv = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_drv)
    POS_CLASS_COMPAT = _drv.POS_CLASS_COMPAT
    for path in sorted(glob.glob(f"{ROOT}/languages/ru-RU/lexicon/*.jsonl")):
        for line in open(path, encoding="utf-8"):
            if not line.strip():
                continue
            r = json.loads(line)
            prim = None
            for f in r.get("forms", []):
                if f.get("is_primary") is True and f.get("text"):
                    prim = f["text"]
                    break
            if prim is None and r.get("forms"):
                prim = r["forms"][0].get("text")
            if prim:
                row_primaries.append((r["id"], prim, r.get("part_of_speech") or ""))
    # Basis: the LEXEME each row claims = normal_form of its primary surface
    # under the row's declared POS (POS_CLASS_COMPAT from derive-ru-forms.py —
    # the same doctrine that produced the forms lists). Without the POS guard
    # homographs leak: the noun row ru.lex.critical3.ustav has primary 'устав',
    # which pymorphy top-parses as the GERUND of VERB устать, wrongly crediting
    # 'устать' as taught (exactly the ушиб class of FIX-RU-SUP4-BRUISE-FORMS-001).
    for rid, prim, pos_decl in row_primaries:
        parses = morph.parse(prim.replace(ACUTE, ""))
        cands = [p for p in parses if dict_attested(p)]
        allowed = POS_CLASS_COMPAT.get(pos_decl)
        if allowed is not None:
            cands = [p for p in cands if str(getattr(p.tag, "POS", None)) in allowed]
        if not cands:
            unattested_primaries.append({"row": rid, "primary": prim, "pos": pos_decl})
            continue
        taught_lemmas.setdefault(cands[0].normal_form, set()).add(rid)

    census = json.load(open(args.census, encoding="utf-8"))
    untaught = census["corrected_tokenization"]["untaught"]

    classes = collections.defaultdict(list)
    pos_dist = collections.Counter()
    predictive_only_tokens = set()
    for tok in sorted(untaught):
        count = untaught[tok]
        parses = morph.parse(tok)
        if not parses:
            classes["artifact"].append({"token": tok, "count": count})
            continue
        dict_parses = [p for p in parses if dict_attested(p)]
        if not dict_parses:
            predictive_only_tokens.add(tok)
            classes["artifact"].append({"token": tok, "count": count,
                                        "reason": "predictive-only parse"})
            continue
        top = dict_parses[0]
        cls = str(getattr(top.tag, "POS", None))
        pos_dist[cls] += count
        lemma = top.normal_form
        row_ids = sorted(taught_lemmas.get(lemma, ()))
        item = {"token": tok, "count": count, "lemma": lemma, "pos": cls,
                "tag": str(top.tag)}
        if row_ids:
            item["taught_by_rows"] = row_ids
            classes["form-of-taught-lemma"].append(item)
        elif cls in CLOSED:
            classes["function-word"].append(item)
        else:
            classes["untaught-lexeme"].append(item)

    summary = {"classes": {}, "pos_distribution": dict(pos_dist.most_common()),
               "predictive_only_tokens": len(predictive_only_tokens),
               "unattested_primary_rows": unattested_primaries,
               "basis": "lexicon primary-form lexemes (normal_form via pymorphy3 2.0.6 + "
                        "pymorphy3-dicts-ru, DictionaryAnalyzer-only parses), same pins as scripts/derive-ru-forms.py"}
    for name, rows in sorted(classes.items()):
        summary["classes"][name] = {"types": len(rows),
                                    "tokens": sum(x["count"] for x in rows)}
        with open(f"{args.out_prefix}-{name}.jsonl", "w", encoding="utf-8") as fh:
            for x in rows:
                fh.write(json.dumps(x, ensure_ascii=False) + chr(10))
    total_types = sum(v["types"] for v in summary["classes"].values())
    summary["total_untaught_types"] = census["corrected_tokenization"]["untaught_types"]
    summary["classified_types"] = total_types
    assert total_types == census["corrected_tokenization"]["untaught_types"], \
        f"classification lost types: {total_types} != {census['corrected_tokenization']['untaught_types']}"
    with open(f"{args.out_prefix}-summary.json", "w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=1)
    print(json.dumps(summary["classes"], ensure_ascii=False, indent=1))
    print("pos top:", pos_dist.most_common(12))
    return 0


if __name__ == "__main__":
    sys.exit(main())
