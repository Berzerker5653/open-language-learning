"""FIX-RU-VOCAB-COVERAGE-001: corrected vocab-coverage census of learner-facing
sentence text vs taught surfaces, in BOTH tokenizations.

Same doctrine as the parent card's vocab_coverage_census.py
(state/evidence/FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001/): taught surface = any
norm()d forms[].text of any languages/ru-RU/lexicon/*.jsonl row; learner text =
surface tokens of languages/ru-RU/sentences/*.jsonl text fields.

MEASURED CORRECTION (this card): the parent's WORD regex [а-яёА-ЯЁ]+ matches
BEFORE the combining acute U+0301 is stripped, so every stress-marked token
splits at its stressed vowel (апте́ка -> апте + ка). The parent's own sample
list is full of those fragments (апте, аэровокза, бадминто, б). This script
reports both tokenizations:
  parent   - match first, then strip acute (reproduces 2444/782/1698 at HEAD)
  corrected - strip acute FIRST, then match (true word types)

Run with the repo venv:
  env -u PYTHONPATH .venv-py312/bin/python vocab_coverage_census.py --out <file.json>
"""
import json, glob, collections, argparse, sys

ROOT = "/home/hunter/game-dev/LTS"
ACUTE = chr(0x301)
CWORD = "[а-яёА-ЯЁ]"


def norm(t):
    return "".join(c for c in t if not c.isspace() and c != ACUTE).lower()


def sentence_rows():
    for path in sorted(glob.glob(f"{ROOT}/languages/ru-RU/sentences/*.jsonl")):
        for line in open(path, encoding="utf-8"):
            if not line.strip():
                continue
            yield path, json.loads(line)


def learner_tokens_parent():
    import re
    word = re.compile(CWORD + "+")
    toks = collections.Counter()
    for _, r in sentence_rows():
        for m in word.findall(r.get("text", "")):
            toks[norm(m)] += 1
    return toks


def learner_tokens_corrected():
    import re
    word = re.compile(CWORD + "+")
    toks = collections.Counter()
    for _, r in sentence_rows():
        text = r["text"].replace(ACUTE, "")
        for m in word.findall(text):
            toks[m.lower()] += 1
    return toks


def taught_surfaces():
    taught = set()
    per_row = {}
    for path in sorted(glob.glob(f"{ROOT}/languages/ru-RU/lexicon/*.jsonl")):
        for line in open(path, encoding="utf-8"):
            if not line.strip():
                continue
            r = json.loads(line)
            s = set()
            for f in r.get("forms", []):
                n = norm(f["text"])
                taught.add(n)
                s.add(n)
            per_row[r["id"]] = s
    return taught, per_row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    taught, _ = taught_surfaces()
    res = {}
    for label, fn in (("parent_tokenization", learner_tokens_parent),
                      ("corrected_tokenization", learner_tokens_corrected)):
        toks = fn()
        untaught = {t: c for t, c in toks.items() if t not in taught}
        res[label] = {
            "learner_token_types": len(toks),
            "learner_token_occurrences": sum(toks.values()),
            "untaught_types": len(untaught),
            "untaught_tokens": sum(untaught.values()),
            "untaught": {t: untaught[t] for t in sorted(untaught, key=lambda x: (-untaught[x], x))},
        }
    # fragment reconciliation: parent tokens not derivable as whole words
    pt = set(res["parent_tokenization"]["untaught"])
    ct = set(res["corrected_tokenization"]["untaught"])
    res["reconciliation"] = {
        "parent_untaught_not_in_corrected_untaught": sorted(pt - ct),
        "note": ("types in parent-untaught that vanish under corrected tokenization are "
                 "acute-split fragments or become taught as whole words"),
    }
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)
    for label in ("parent_tokenization", "corrected_tokenization"):
        d = res[label]
        print(label, "types", d["learner_token_types"], "untaught_types", d["untaught_types"],
              "untaught_tokens", d["untaught_tokens"])
    print("reconcile removed types:", len(res["reconciliation"]["parent_untaught_not_in_corrected_untaught"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
