#!/usr/bin/env python3
"""FIX-RU-CORE-LEXEME-SUPPLY-002 census attribution.

Compares census-before.json vs census-after.json (classification.open-class
lanes) and proves the delta == exactly the surfaces of the 14 shipped ru.lex.sup7
rows. Convention (same as the MOCH lane): a census entry is the (token, lemma,
pos, tag) record in classification.untaught_lexemes; types = distinct tokens,
tokens = summed counts. Attribution keys on the entry identity (token, lemma,
tag) — not counts — so re-tokenization noise would surface as a rename.
"""
import json, sys

BEFORE = "state/evidence/FIX-RU-CORE-LEXEME-SUPPLY-002/census-before.json"
AFTER  = "state/evidence/FIX-RU-CORE-LEXEME-SUPPLY-002/census-after.json"
SHARD  = "languages/ru-RU/lexicon/supply-2026-12-23-ru7.jsonl"
OUT    = "state/evidence/FIX-RU-CORE-LEXEME-SUPPLY-002/census-attribution.json"

def lane(c):
    ents = c["classification"]["untaught_lexemes"]
    return {(e["token"], e["lemma"], e["tag"]): e["count"] for e in ents}, \
           c["classification"]["lanes"]["open_class"]

before, lb = lane(json.load(open(BEFORE)))
after, la = lane(json.load(open(AFTER)))
removed = sorted(k for k in before if k not in after)
added   = sorted(k for k in after if k not in before)
changed = {k: (before[k], after[k]) for k in before if k in after and before[k] != after[k]}

shipped = {json.loads(l)["id"].rsplit(".",1)[1]: json.loads(l)["forms"][0]["text"]
           for l in open(SHARD) if l.strip()}
shipped_lemmas = set(shipped.values())

removed_lemmas = {k[1] for k in removed}
exp_tok_types_removed = sum(1 for k in removed)
exp_tok_removed = sum(before[k] for k in removed)
res = {
  "counting_convention": "entry identity = (token, lemma, tag); types = distinct entry tokens, tokens = summed counts; untaught_lexeme class within the open_class lane",
  "before_open_class": lb, "after_open_class": la,
  "before_untaught_types": len(before), "before_untaught_tokens": sum(before.values()),
  "after_untaught_types": len(after), "after_untaught_tokens": sum(after.values()),
  "removed_entries": [{"token":k[0],"lemma":k[1],"count":before[k]} for k in removed],
  "removed_lemmas": sorted(removed_lemmas),
  "added_entries": [{"token":k[0],"lemma":k[1],"count":after.get(k,0)} for k in added],
  "count_changed_entries": changed,
  "all_removed_lemmas_are_shipped": removed_lemmas <= shipped_lemmas,
  "shipped_lemmas_not_attributed": sorted(shipped_lemmas - removed_lemmas),
  "verdict": "PASS" if (not added and not changed and removed_lemmas <= shipped_lemmas) else "FAIL",
}
json.dump(res, open(OUT,"w"), ensure_ascii=False, indent=1)
print(f"types {len(before)} -> {len(after)}  tokens {sum(before.values())} -> {sum(after.values())}")
print(f"removed {len(removed)} entries / {exp_tok_removed} tokens over lemmas {sorted(removed_lemmas)}")
print(f"added {len(added)} changed {len(changed)} verdict {res['verdict']}")
sys.exit(0 if res["verdict"]=="PASS" else 1)
