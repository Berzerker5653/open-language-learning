#!/usr/bin/env python3
"""Per-lemma remaining-surface analysis for the FIX-RU-CORE-LEXEME-SUPPLY-001
batch-1 remaining-count ledger. Compares census-head.json (pre) against
census-post-batch1.json (post) for the batch-1 lemma family + blocked/deferred.
"""
import json, os

ROOT = "/home/hunter/game-dev/LTS"
EV = os.path.join(ROOT, "state/evidence/FIX-RU-CORE-LEXEME-SUPPLY-001")
PRE = os.path.join(ROOT, "state/evidence/FIX-RU-FUNCTION-WORD-COVERAGE-001/census-head.json")
POST = os.path.join(EV, "census-post-batch1.json")


def load_untaught(path):
    d = json.load(open(path, encoding="utf-8"))
    ul = d["classification"]["untaught_lexemes"]
    # ul: list of {token, count, lemma, pos, tag} entries (per parent handoff)
    out = {}
    for e in ul:
        lem = e.get("lemma") or "?"
        out.setdefault(lem, {})[e["token"]] = e.get("count", 1)
    return out, d


pre, pre_doc = load_untaught(PRE)
post, post_doc = load_untaught(POST)

# batch-1 lemma family (19 taught) + blocked/deferred, keyed by pymorphy lemma
TAUGHT = ["очень", "каждый", "который", "пройти", "однажды", "теперь", "стоять",
          "второй", "принести", "начаться", "сидеть", "предложить", "мочь",
          "первый", "громкий", "лежать", "другой", "долгий", "настоящий", "много"]

print("=== per-lemma pre -> post (batch-1 family + blocked/deferred) ===")
tot_pre_t = tot_post_t = tot_pre_k = tot_post_k = 0
rows = []
for lem in TAUGHT:
    p = pre.get(lem, {})
    q = post.get(lem, {})
    pt, qt = sum(p.values()), sum(q.values())
    tot_pre_t += len(p); tot_post_t += len(q)
    tot_pre_k += pt; tot_post_k += qt
    gone = sorted(set(p) - set(q))
    remain = sorted(set(q))
    rows.append((lem, len(p), pt, len(q), qt, gone, remain))
    print(f"{lem}: types {len(p)}->{len(q)} tokens {pt}->{qt} | gone={gone} | remaining={remain}")

print(f"\nFAMILY TOTALS: types {tot_pre_t}->{tot_post_t}  tokens {tot_pre_k}->{tot_post_k}")

# whole open_class lane reconciliation
pc = pre_doc["classification"]["classes"]["untaught-lexeme"]
qc = post_doc["classification"]["classes"]["untaught-lexeme"]
print(f"UNTAUGHT-LEXEME lane: types {pc['types']}->{qc['types']}  tokens {pc['tokens']}->{qc['tokens']}")

# any lemma OUTSIDE the batch-1 family that changed? (should be none; forms-gap
# sibling lane explains form-of-taught-lemma class going 6->0)
changed_other = []
for lem in set(pre) | set(post):
    if lem in TAUGHT:
        continue
    p, q = pre.get(lem, {}), post.get(lem, {})
    if p != q:
        changed_other.append((lem, p, q))
print(f"\nNON-BATCH1 lemmas that changed: {len(changed_other)}")
for lem, p, q in changed_other[:25]:
    print(f"  {lem}: pre={p} post={q}")

# save the machine-readable ledger
ledger = {
    "card": "FIX-RU-CORE-LEXEME-SUPPLY-001",
    "board_task": "t_60469cdb",
    "batch": "supply-2026-12-16-ru5 (batch 1)",
    "pre_census": "state/evidence/FIX-RU-FUNCTION-WORD-COVERAGE-001/census-head.json",
    "post_census": "state/evidence/FIX-RU-CORE-LEXEME-SUPPLY-001/census-post-batch1.json",
    "open_class_lane": {
        "pre": {"types": 319, "tokens": 419},
        "post": {"types": qc["types"], "tokens": qc["tokens"]},
        "drop": {"types": 319 - qc["types"], "tokens": 419 - qc["tokens"]},
    },
    "per_lemma": [
        {"lemma": r[0], "pre_types": r[1], "pre_tokens": r[2],
         "post_types": r[3], "post_tokens": r[4],
         "surfaces_taught": r[5], "surfaces_remaining": r[6]}
        for r in rows
    ],
    "non_batch1_changes": [
        {"lemma": c[0], "pre": c[1], "post": c[2]} for c in changed_other
    ],
}
out = os.path.join(EV, "remaining-count-ledger-batch1.json")
json.dump(ledger, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(f"\nLEDGER WRITTEN: {out}")