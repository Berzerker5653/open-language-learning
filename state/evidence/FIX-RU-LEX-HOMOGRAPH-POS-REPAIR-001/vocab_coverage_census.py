"""Pack-wide vocab-coverage census of learner-facing sentence text vs taught surfaces.

' taught surface' = any forms[].text of any row in languages/ru-RU/lexicon/*.jsonl
(norm'd: acute stripped, lowercased). Learner text = surface tokens of
languages/ru-RU/sentences/*.jsonl text fields.

Run twice: with the working tree (this card's repaired rows) and with HEAD's
lexicon shards, to measure exactly how much exposure THIS card removed.
"""
import json, glob, subprocess, re, collections

ROOT = "/home/hunter/game-dev/LTS"
ACUTE = chr(0x301)
WORD = re.compile(r"[а-яёА-ЯЁ]+")

def norm(t):
    return "".join(c for c in t if not c.isspace() and c != ACUTE).lower()

def learner_tokens():
    toks = collections.Counter()
    for path in glob.glob(f"{ROOT}/languages/ru-RU/sentences/*.jsonl"):
        for line in open(path, encoding="utf-8"):
            if not line.strip():
                continue
            r = json.loads(line)
            for m in WORD.findall(r.get("text", "")):
                toks[norm(m)] += 1
    return toks

def taught_from_files(paths):
    taught = set()
    for p in paths:
        for line in open(p, encoding="utf-8"):
            if not line.strip():
                continue
            r = json.loads(line)
            for f in r.get("forms", []):
                taught.add(norm(f["text"]))
    return taught

lex_work = sorted(glob.glob(f"{ROOT}/languages/ru-RU/lexicon/*.jsonl"))
# HEAD copies of the same shards
import os
head_dir = "/home/hunter/.hermes/cache/scratch/headlex_613"
os.makedirs(head_dir, exist_ok=True)
head_paths = []
for p in lex_work:
    rel = os.path.relpath(p, ROOT)
    out = os.path.join(head_dir, os.path.basename(rel))
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(subprocess.run(["git", "-C", ROOT, "show", f"HEAD:{rel}"],
                                capture_output=True, text=True).stdout)
    head_paths.append(out)

toks = learner_tokens()
res = {}
for label, paths in (("working_tree", lex_work), ("head", head_paths)):
    taught = taught_from_files(paths)
    untaught = {t: c for t, c in toks.items() if t not in taught}
    res[label] = {"learner_token_types": len(toks),
                  "untaught_types": len(untaught),
                  "untaught_tokens": sum(untaught.values()),
                  "sample": sorted(untaught)[:15]}
delta = {t for t in res["head"]["sample"]}
newly = None
taught_w = taught_from_files(lex_work)
taught_h = taught_from_files(head_paths)
res["newly_untaught_by_this_card"] = sorted(
    t for t in learner_tokens() if t not in taught_w and t in taught_h)
print(json.dumps(res, ensure_ascii=False, indent=1))
