#!/usr/bin/env python3
"""Permanent two-lane vocab-coverage census for learner-facing sentence text.

Doctrine (FIX-RU-FUNCTION-WORD-COVERAGE-001, pinned 2026-12-16):
closed-class tokens in learner text — function words — are GRAMMAR GLUE, out
of lexicon-coverage doctrine scope. They are NOT taught as lexicon rows and
NOT folded into "taught"; this tool reports them in a separate CLOSED-CLASS
lane and coverage metrics count the OPEN-CLASS lane only. Full decision
record with measured rationale: state/notes/
FIX-RU-FUNCTION-WORD-COVERAGE-001.md. Doctrine bullet:
docs/04_LANGUAGE_PACK_SPEC.md (Lexicon section).

Promoted from the FIX-RU-VOCAB-COVERAGE-001 evidence scripts
(state/evidence/FIX-RU-VOCAB-COVERAGE-001/vocab_coverage_census.py +
vocab_coverage_classify.py), logic preserved; the two-lane partition is new
here. Measured correction kept: the parent-ancestor census tokenized BEFORE
stripping the combining acute U+0301, splitting stress-marked tokens
(апте́ка -> апте + ка); both tokenizations are reported, `corrected` is the
authoritative one.

Classes (parent classifier's attested rule, preserved verbatim):
  form-of-taught-lemma : dictionary-attested parse whose lemma a lexicon row
                         teaches, surface missing from that row's forms[]
  untaught-lexeme      : dictionary-attested parse, lemma taught by no row,
                         top POS open-class
  function-word        : dictionary-attested parse, lemma taught by no row,
                         top POS in CLOSED = {PR, PREP, CONJ, PRCL, INTJ,
                         ZNCN}  -> the closed-class lane
  artifact             : no dictionary-attested parse at all (predictive-only
                         parses are refused per the derive-ru-forms doctrine)

The two lanes partition the untaught set exactly: closed_class =
{function-word}; open_class = {form-of-taught-lemma, untaught-lexeme,
artifact}. The tool asserts the partition loses no types.

Authorities: pymorphy3 2.0.6 + pymorphy3-dicts-ru (repo venv),
DictionaryAnalyzer-only parses, POS_CLASS_COMPAT imported from
scripts/derive-ru-forms.py — the same pins the pack generator trusts.

Usage (repo venv; NOT CI-wired — measurement aid, posture of
tools/measure_language_coverage.py; gating CI on open-class coverage would
be red at the current untaught-lexeme count, the supply pipeline owns that):
  env -u PYTHONPATH .venv-py312/bin/python tools/vocab_coverage_census.py \
      --out <file.json> [--pack languages/ru-RU]
Deterministic ordering everywhere; no network; exit 0 on success.
"""

import argparse
import collections
import glob
import importlib.util
import json
import os
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ACUTE = chr(0x301)
CWORD = "[а-яёА-ЯЁ]"
CLOSED = {"PR", "PREP", "CONJ", "PRCL", "INTJ", "ZNCN"}

DOCTRINE = ("FIX-RU-FUNCTION-WORD-COVERAGE-001: closed-class tokens "
            "(function words) are grammar glue, out of lexicon-coverage "
            "doctrine scope; reported in the closed_class lane, never "
            "folded into taught. Decision record: "
            "state/notes/FIX-RU-FUNCTION-WORD-COVERAGE-001.md")


def norm(t):
    return "".join(c for c in t if not c.isspace() and c != ACUTE).lower()


def sentence_rows(pack_dir):
    for path in sorted(glob.glob(os.path.join(pack_dir, "sentences", "*.jsonl"))):
        for line in open(path, encoding="utf-8"):
            if not line.strip():
                continue
            yield path, json.loads(line)


def learner_tokens_parent(pack_dir):
    import re
    word = re.compile(CWORD + "+")
    toks = collections.Counter()
    for _, r in sentence_rows(pack_dir):
        for m in word.findall(r.get("text", "")):
            toks[norm(m)] += 1
    return toks


def learner_tokens_corrected(pack_dir):
    import re
    word = re.compile(CWORD + "+")
    toks = collections.Counter()
    for _, r in sentence_rows(pack_dir):
        text = r["text"].replace(ACUTE, "")
        for m in word.findall(text):
            toks[m.lower()] += 1
    return toks


def lexicon_rows(pack_dir):
    for path in sorted(glob.glob(os.path.join(pack_dir, "lexicon", "*.jsonl"))):
        for line in open(path, encoding="utf-8"):
            if not line.strip():
                continue
            yield path, json.loads(line)


def taught_surfaces(pack_dir):
    taught = set()
    for _, r in lexicon_rows(pack_dir):
        for f in r.get("forms", []):
            taught.add(norm(f["text"]))
    return taught


def dict_attested(parse):
    """Same dictionary-attestation gate as scripts/derive-ru-forms.py
    derive(): the parse's first method must be the DictionaryAnalyzer, not
    pymorphy's predictive suffix model."""
    return bool(parse.methods_stack) and \
        type(parse.methods_stack[0][0]).__name__ == "DictionaryAnalyzer"


def row_primaries(pack_dir):
    out = []
    for _, r in lexicon_rows(pack_dir):
        prim = None
        for f in r.get("forms", []):
            if f.get("is_primary") is True and f.get("text"):
                prim = f["text"]
                break
        if prim is None and r.get("forms"):
            prim = r["forms"][0].get("text")
        if prim:
            out.append((r["id"], prim, r.get("part_of_speech") or ""))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, help="output JSON path")
    ap.add_argument("--pack", default=os.path.join("languages", "ru-RU"),
                    help="pack directory relative to repo root "
                         "(default: languages/ru-RU)")
    args = ap.parse_args()
    pack_dir = args.pack if os.path.isabs(args.pack) else \
        os.path.join(REPO_ROOT, args.pack)

    from pymorphy3 import MorphAnalyzer
    morph = MorphAnalyzer()

    # POS guard authority — the same map derive-ru-forms.py applies.
    spec = importlib.util.spec_from_file_location(
        "derive_ru_forms", os.path.join(REPO_ROOT, "scripts", "derive-ru-forms.py"))
    drv = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(drv)
    POS_CLASS_COMPAT = drv.POS_CLASS_COMPAT

    # Taught-lemma basis: the LEXEME each row claims = normal_form of its
    # primary surface under the row's declared POS (parent classifier's
    # doctrine: without the POS guard homographs leak).
    taught_lemmas = {}
    unattested_primaries = []
    for rid, prim, pos_decl in row_primaries(pack_dir):
        parses = morph.parse(prim.replace(ACUTE, ""))
        cands = [p for p in parses if dict_attested(p)]
        allowed = POS_CLASS_COMPAT.get(pos_decl)
        if allowed is not None:
            cands = [p for p in cands
                     if str(getattr(p.tag, "POS", None)) in allowed]
        if not cands:
            unattested_primaries.append(
                {"row": rid, "primary": prim, "pos": pos_decl})
            continue
        taught_lemmas.setdefault(cands[0].normal_form, set()).add(rid)

    taught = taught_surfaces(pack_dir)

    # ---- Phase 1: census, both tokenizations -----------------------------
    res = {"tool": "tools/vocab_coverage_census.py", "doctrine": DOCTRINE,
           "pack": os.path.relpath(pack_dir, REPO_ROOT)}
    for label, fn in (("parent_tokenization", learner_tokens_parent),
                      ("corrected_tokenization", learner_tokens_corrected)):
        toks = fn(pack_dir)
        untaught = {t: c for t, c in toks.items() if t not in taught}
        res[label] = {
            "learner_token_types": len(toks),
            "learner_token_occurrences": sum(toks.values()),
            "untaught_types": len(untaught),
            "untaught_tokens": sum(untaught.values()),
            "untaught": {t: untaught[t]
                         for t in sorted(untaught, key=lambda x: (-untaught[x], x))},
        }
    pt = set(res["parent_tokenization"]["untaught"])
    ct = set(res["corrected_tokenization"]["untaught"])
    res["reconciliation"] = {
        "parent_untaught_not_in_corrected_untaught": sorted(pt - ct),
        "note": ("types in parent-untaught that vanish under corrected "
                 "tokenization are acute-split fragments or become taught "
                 "as whole words"),
    }

    # ---- Phase 2: classification (parent classifier, verbatim rule) ------
    untaught = res["corrected_tokenization"]["untaught"]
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

    total_types = sum(len(v) for v in classes.values())
    assert total_types == res["corrected_tokenization"]["untaught_types"], \
        (f"classification lost types: {total_types} != "
         f"{res['corrected_tokenization']['untaught_types']}")

    def lane(names):
        types = sum(len(classes[n]) for n in names)
        tokens = sum(x["count"] for n in names for x in classes[n])
        return {"classes": sorted(names), "types": types, "tokens": tokens}

    closed_lane = lane(["function-word"])
    open_lane = lane(["form-of-taught-lemma", "untaught-lexeme", "artifact"])
    assert closed_lane["types"] + open_lane["types"] == total_types, \
        "lane partition lost types"
    assert closed_lane["tokens"] + open_lane["tokens"] == \
        res["corrected_tokenization"]["untaught_tokens"], \
        "lane partition lost tokens"

    res["classification"] = {
        "lanes": {
            "closed_class": {
                "scope": ("out of lexicon-coverage doctrine scope — grammar "
                          "glue; never folded into taught"),
                **closed_lane},
            "open_class": {
                "scope": ("in lexicon-coverage doctrine scope — the supply "
                          "pipeline's working gap"),
                **open_lane},
        },
        "classes": {name: {"types": len(rows),
                           "tokens": sum(x["count"] for x in rows)}
                    for name, rows in sorted(classes.items())},
        "pos_distribution": dict(pos_dist.most_common()),
        "predictive_only_tokens": len(predictive_only_tokens),
        "unattested_primary_rows": unattested_primaries,
        "function_word_surfaces": sorted(classes["function-word"],
                                         key=lambda x: (-x["count"], x["token"])),
        "form_of_taught_lemma_surfaces": sorted(classes["form-of-taught-lemma"],
                                                key=lambda x: (-x["count"], x["token"])),
        "untaught_lexemes": sorted(classes["untaught-lexeme"],
                                   key=lambda x: (-x["count"], x["token"])),
        "artifacts": sorted(classes["artifact"],
                            key=lambda x: (-x["count"], x["token"])),
        "basis": ("lexicon primary-form lexemes (normal_form via pymorphy3 "
                  "2.0.6 + pymorphy3-dicts-ru, DictionaryAnalyzer-only "
                  "parses), same pins as scripts/derive-ru-forms.py"),
    }

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)
        fh.write(chr(10))

    # ---- human summary ----------------------------------------------------
    for label in ("parent_tokenization", "corrected_tokenization"):
        d = res[label]
        print(label, "types", d["learner_token_types"],
              "untaught_types", d["untaught_types"],
              "untaught_tokens", d["untaught_tokens"])
    c = res["classification"]
    print("lane closed_class (out of coverage scope):",
          c["lanes"]["closed_class"]["types"], "types /",
          c["lanes"]["closed_class"]["tokens"], "tokens",
          c["lanes"]["closed_class"]["classes"])
    print("lane open_class   (coverage scope):",
          c["lanes"]["open_class"]["types"], "types /",
          c["lanes"]["open_class"]["tokens"], "tokens",
          c["lanes"]["open_class"]["classes"])
    print("classes:", json.dumps(c["classes"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())