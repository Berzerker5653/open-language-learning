#!/usr/bin/env python3
"""AUDIT-RU-STRESS-TABLE-001 leg A: enumerate every stress-marked token the
checker walks in languages/ru-RU and classify base against the vendored table.

Classes per base:
  agree        claimed placement in table marks
  noisy        table marks non-empty but claimed NOT in them  <- FP factory
  silent       table has no entry for the base (cannot corroborate)
"""
import importlib.util, json, os, re, sys, glob, collections

REPO = '/home/hunter/game-dev/LTS'
sys.path.insert(0, os.path.join(REPO, 'scripts'))
spec = importlib.util.spec_from_file_location('csp', os.path.join(REPO, 'scripts/check-ru-stress-paradigm.py'))
csp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(csp)

import pymorphy3
an = pymorphy3.MorphAnalyzer()

surface, heads, ph = csp.load_table()
vmap = csp.load_verified()
TOK = csp.TOK
PACK = os.path.join(REPO, 'languages', 'ru-RU')


def unverifiable_verb(p):
    t = p.tag
    for g in ('INFN', 'PRTF', 'GRND', 'IMPR', 'IMPER'):
        try:
            if g in t:
                return False
        except ValueError:
            pass
    return 'VERB' in t


rows = []

def probe(where, tok):
    base, ap = csp.split_accent(tok)
    if not ap or not base:
        return
    base = base.lower()
    if any(not ('а' <= c <= 'я' or c == 'ё' or c == '-') for c in base):
        return
    marks = surface.get(base)
    p = an.parse(base)
    p0 = p[0] if p else None
    is_verb_form = bool(p0 is not None and unverifiable_verb(p0))
    if marks is None:
        cls = 'silent'
    elif ap in marks:
        cls = 'agree'
    else:
        cls = 'noisy-verbform' if is_verb_form else 'noisy'
    rows.append({
        'where': where, 'token': tok, 'base': base,
        'claimed': sorted(ap),
        'table': sorted(sorted(m) for m in (marks or set())),
        'class': cls,
        'pos': p0.tag.cyr_repr if p0 else None,
        'normal_form': p0.normal_form.lower() if p0 else None,
        'in_heads': base in heads,
        'verified_hit': bool(csp.verified_hit(vmap, base, ap, None)),
    })

for f in sorted(glob.glob(os.path.join(PACK, 'lexicon', '*.jsonl'))):
    for ln, line in enumerate(open(f, encoding='utf-8'), 1):
        if not line.strip():
            continue
        d = json.loads(line)
        for r in d.get('readings', []):
            if r.get('script') not in (None, 'cyrillic'):
                continue
            probe(f'lexicon/{os.path.basename(f)}:{ln} {d["id"]}', r['text'])
for f in sorted(glob.glob(os.path.join(PACK, 'sentences', '*.jsonl'))):
    for ln, line in enumerate(open(f, encoding='utf-8'), 1):
        if not line.strip():
            continue
        d = json.loads(line)
        toks = TOK.findall(d.get('text', ''))
        for ct in d.get('cloze_targets', []):
            toks += TOK.findall(ct)
        for t in toks:
            probe(f'sentences/{os.path.basename(f)}:{ln} {d["id"]}', t)
for f in sorted(glob.glob(os.path.join(PACK, 'stories', '*.yaml'))):
    for ln, line in enumerate(open(f, encoding='utf-8'), 1):
        if line.startswith('title:'):
            for t in TOK.findall(line):
                probe(f'stories/{os.path.basename(f)}:{ln}', t)
for name in ('labels.jsonl', 'words.jsonl'):
    f = os.path.join(PACK, 'media', name)
    if not os.path.exists(f):
        continue
    for ln, line in enumerate(open(f, encoding='utf-8'), 1):
        if not line.strip():
            continue
        d = json.loads(line)
        toks = [t.get('t', '') for t in d.get('tokens', [])] + [w.get('w', '') for w in d.get('words', [])]
        for t in toks:
            for t2 in TOK.findall(t):
                probe(f'media/{name}:{ln} {d["id"]}', t2)

out = os.environ.get('OUT', '/home/hunter/.hermes/cache/scratch/ru-stress-sweep.jsonl')
with open(out, 'w', encoding='utf-8') as fh:
    for r in rows:
        fh.write(json.dumps(r, ensure_ascii=False) + '\n')

c = collections.Counter(r['class'] for r in rows)
print('tokens probed:', len(rows), dict(c))
print()
print('=== NOISY bases (table attests a placement that is not the served one) ===')
agg = collections.defaultdict(lambda: {'count': 0, 'verb': False, 'sample': None, 'table': None, 'claimed': set()})
for r in rows:
    if not r['class'].startswith('noisy'):
        continue
    k = (r['base'], tuple(map(tuple, r['table'])))
    a = agg[k]
    a['count'] += 1
    a['verb'] = a['verb'] or r['class'] == 'noisy-verbform'
    if a['sample'] is None:
        a['sample'] = r
    a['claimed'].add(tuple(r['claimed']))
for (base, tbl), a in sorted(agg.items(), key=lambda kv: (-kv[1]['count'], kv[0][0])):
    s = a['sample']
    print(f"{base:20s} table={[list(x) for x in tbl]} claimed={[list(x) for x in sorted(a['claimed'])]} "
          f"n={a['count']} verbform={a['verb']} pos={s['pos']} nf={s['normal_form']} "
          f"verified={s['verified_hit']} head={s['in_heads']}")
print('distinct noisy base+table pairs:', len(agg))
