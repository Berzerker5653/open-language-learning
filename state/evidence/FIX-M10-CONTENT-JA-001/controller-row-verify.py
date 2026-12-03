#!/usr/bin/env python3
"""Controller verification for FIX-M10-CONTENT-JA-001 lane."""
import subprocess, json, hashlib, sys

REPO = "/home/hunter/game-dev/LTS"

def head(path):
    r = subprocess.run(["git", "-C", REPO, "show", f"HEAD:{path}"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[:200]
    return [l for l in r.stdout.splitlines() if l.strip()]

def tree(path):
    return [l for l in open(f"{REPO}/{path}", encoding="utf-8").read().splitlines() if l.strip()]

def jrows(lines):
    return [json.loads(l) for l in lines]

def by_id(rows, key="id"):
    d = {}
    for r in rows:
        k = r.get(key)
        if k is None:
            print(f"WARN row without {key}: {str(r)[:120]}")
            continue
        if k in d:
            print(f"WARN duplicate id {k}")
        d[k] = r
    return d

B = "languages/ja-JP"
problems = []

# --- expected 32 changed ids (27 sentence + 5 lexicon from fix-records) ---
sentence_ids = ["ja.sent.a2sup.rel.20","ja.sent.a2sup.rel.12","ja.sent.a2sup.city.09",
"ja.sent.a2sup.city.13","ja.sent.a2sup.rel.13","ja.sent.a2sup.city.12",
"ja.sent.a2sup.rel.10","ja.sent.protest-movements","ja.sent.a2sup.health.15",
"ja.sent.a2sup.health.08","ja.sent.a2sup.admin.04","ja.sent.a2sup.admin.12",
"ja.sent.a2sup.admin.21","ja.sent.a2sup.admin.18","ja.sent.a2sup.admin.01",
"ja.sent.a2sup.admin.07","ja.sent.a2sup.comm.07","ja.sent.a2sup.comm.02",
"ja.sent.a2sup.comm.13","ja.sent.a2sup.food.11","ja.sent.a2sup.food.02",
"ja.sent.a2sup.food.09","ja.sent.a2sup.shop.01","ja.sent.a2sup.shop.15",
"ja.sent.a2sup.shop.11","ja.sent.a2sup.sport.07","ja.sent.a2sup.sport.22",
"ja.lex.politics2.giinkai","ja.lex.politics2.chouan","ja.lex.politics2.choushou",
"ja.lex.body.shoukouna","ja.lex.sports.tanso-undo"]
assert len(sentence_ids) == 32, len(sentence_ids)

# --- 1. media/manifest.jsonl: which rows changed? ---
print("=== media/manifest.jsonl ===")
h = jrows(head(f"{B}/media/manifest.jsonl"))
t = jrows(tree(f"{B}/media/manifest.jsonl"))
hi, ti = by_id(h), by_id(t)
print(f"rows HEAD={len(h)} tree={len(t)} ids HEAD={len(hi)} tree={len(ti)}")
added = set(ti) - set(hi); removed = set(hi) - set(ti)
print(f"ids added={sorted(added)} removed={sorted(removed)}")
changed_ids = [k for k in hi if k in ti and json.dumps(hi[k], sort_keys=True, ensure_ascii=False) != json.dumps(ti[k], sort_keys=True, ensure_ascii=False)]
print(f"ids with row changes: {len(changed_ids)}")
unexpected = set(changed_ids) - set(sentence_ids)
missing = set(sentence_ids) - set(changed_ids)
print(f"changed-but-unexpected: {sorted(unexpected)}")
print(f"expected-but-not-changed: {sorted(missing)}")

# what fields changed in manifest rows (sample + field-name tally)
fieldcount = {}
for k in changed_ids[:40]:
    for f in set(hi[k]) | set(ti[k]):
        if hi[k].get(f) != ti[k].get(f):
            fieldcount[f] = fieldcount.get(f, 0) + 1
print("changed manifest fields:", fieldcount)

# --- 2. wav sha256 vs manifest for the 32 ids ---
print("\n=== wav integrity (manifest sha vs on-disk file) ===")
bad = 0
for k in sentence_ids:
    row = ti.get(k)
    if not row:
        print(f"  {k}: NO MANIFEST ROW"); bad += 1; continue
    # find hash-ish fields
    hf = {f: v for f, v in row.items() if isinstance(v, str) and len(v) == 64 and all(c in "0123456789abcdef" for c in v)}
    pf = {f: v for f, v in row.items() if isinstance(v, str) and v.endswith(".wav")}
    if not hf or not pf:
        print(f"  {k}: fields={sorted(row.keys())}"); bad += 1; continue
    hfield, pfield = next(iter(hf)), next(iter(pf))
    p = f"{REPO}/{B}/{row[pfield]}"
    import os
    if not os.path.exists(p):
        alt = f"{REPO}/{row[pfield]}"
        p = alt if os.path.exists(alt) else p
    if not os.path.exists(p):
        print(f"  {k}: MISSING WAV {row[pfield]}"); bad += 1; continue
    actual = hashlib.sha256(open(p, "rb").read()).hexdigest()
    if actual != row[hfield]:
        print(f"  {k}: HASH MISMATCH manifest={row[hfield][:12]} disk={actual[:12]}"); bad += 1
if bad == 0:
    print("  all 32 manifest hashes match on-disk wavs")
else:
    problems.append(f"wav integrity: {bad} problems")

# --- 3. media/words.jsonl sidecar rows ---
print("\n=== media/words.jsonl ===")
hw, tw = jrows(head(f"{B}/media/words.jsonl")), jrows(tree(f"{B}/media/words.jsonl"))
def wkey(r): return r.get("id") or r.get("content_id") or json.dumps(r, sort_keys=True)[:40]
hwi, twi = {}, {}
for r in hw: hwi.setdefault(wkey(r), r)
for r in tw: twi.setdefault(wkey(r), r)
wchanged = [k for k in hwi if k in twi and json.dumps(hwi[k], sort_keys=True, ensure_ascii=False) != json.dumps(twi[k], sort_keys=True, ensure_ascii=False)]
print(f"HEAD rows={len(hw)} tree rows={len(tw)} changed keys={len(wchanged)} added={len(set(twi)-set(hwi))} removed={len(set(hwi)-set(twi))}")
for k in sorted(wchanged): print("  changed:", k)

# --- 4. sentence + lexicon row-level diffs ---
for path in ["languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl",
             "languages/ja-JP/sentences/entries.jsonl",
             "languages/ja-JP/lexicon/body.jsonl",
             "languages/ja-JP/lexicon/politics2.jsonl",
             "languages/ja-JP/lexicon/sports.jsonl"]:
    print(f"\n=== {path} ===")
    hh, tt = jrows(head(path)), jrows(tree(path))
    print(f"rows HEAD={len(hh)} tree={len(tt)}")
    hmap, tmap = {}, {}
    for r in hh: hmap[r.get("id")] = r
    for r in tt: tmap[r.get("id")] = r
    ch = [k for k in hmap if k in tmap and json.dumps(hmap[k], sort_keys=True, ensure_ascii=False) != json.dumps(tmap[k], sort_keys=True, ensure_ascii=False)]
    print(f"changed ids: {len(ch)}")
    for k in sorted(ch):
        o, n = hmap[k], tmap[k]
        diffs = {f: (o.get(f), n.get(f)) for f in set(o) | set(n) if o.get(f) != n.get(f)}
        print(f"  {k}:")
        for f, (ov, nv) in sorted(diffs.items()):
            print(f"    {f}: {json.dumps(ov, ensure_ascii=False)[:110]}")
            print(f"      -> {json.dumps(nv, ensure_ascii=False)[:110]}")

print("\n=== manifest.yaml version ===")
import re
for l in head(f"{B}/manifest.yaml"):
    if "version" in l: print("HEAD:", l.strip())
for l in tree(f"{B}/manifest.yaml"):
    if "version" in l: print("tree:", l.strip())

print("\nPROBLEMS:", problems if problems else "NONE")
