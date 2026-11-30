#!/usr/bin/env python3
"""POOL-DEPTH-AUDIT-001 census re-run (used by CONTENT-SUPPLY-RU-001 acceptance).

Program over languages/<pack> stores + the level-0 sim learner's introduced
set (~/.hermes/sim-chains/lts-m9/<lang>-data/profiles.db scheduler_state,
chain day 270). Banding: content band = goal band of the hosting unit(s);
UNREACHABLE = rows referenced by zero unit activities (fail closed for NEW
seeding per ORPHAN-CONTENT-001). Frontier = A1+A2 unintroduced content rows
(lex+sent), single-band hosted, as reported in runway-table.md.
"""
import json, sqlite3, sys, glob, re, os
from collections import defaultdict
import yaml

PACKS = {'ru': 'languages/ru-RU', 'ja': 'languages/ja-JP'}
PROFILE = 'prof-1a922f83-a38e-4360-9936-05209a85d478'

def rows_and_units(lang, root='.'):
    base = os.path.join(root, PACKS[lang])
    row_type = {}
    for f in sorted(glob.glob(f'{base}/lexicon/*.jsonl')):
        for line in open(f):
            line = line.strip()
            if line:
                rid = json.loads(line)['id']
                row_type[rid] = 'lex'
    for f in sorted(glob.glob(f'{base}/sentences/*.jsonl')):
        for line in open(f):
            line = line.strip()
            if line:
                rid = json.loads(line)['id']
                row_type[rid] = 'sent'
    for line in open(f'{base}/grammar/concepts.jsonl'):
        line = line.strip()
        if line:
            rid = json.loads(line)['id']
            row_type[rid] = 'gram'
    band_of_unit = {}
    hosts = defaultdict(set)
    n_units = 0
    for f in sorted(glob.glob(f'{base}/curriculum/units/*.yaml')):
        d = yaml.safe_load(open(f))
        n_units += 1
        m = re.match(r'ru\.unit\.(?:unit\.)?([A-Za-z0-9+._-]+?)\.', d['id'])
        band = (m.group(1) if m else 'unknown').upper()
        band_of_unit[d['id']] = band
        for a in d.get('activities', []):
            for c in (a.get('content_refs') or []):
                hosts[c].add(band)
    return row_type, hosts, band_of_unit, n_units

def introduced(lang):
    db = os.path.expanduser(f'~/.hermes/sim-chains/lts-m9/{lang}-data/profiles.db')
    con = sqlite3.connect(f'file:{db}?mode=ro', uri=True)
    ids = {r[0].rsplit('#', 1)[0] for r in con.execute(
        'SELECT DISTINCT item_id FROM scheduler_state WHERE profile_id=?', (PROFILE,))}
    con.close()
    return ids

def census(lang, root='.'):
    row_type, hosts, band_of_unit, n_units = rows_and_units(lang, root)
    intr = introduced(lang)
    # band buckets
    bands = defaultdict(lambda: defaultdict(lambda: {'total': 0, 'introduced': 0, 'pool': 0}))
    frontier = 0  # lex+sent+gram, single-band A1/A2, unintroduced
    for rid, t in row_type.items():
        bset = hosts.get(rid)
        band = '+'.join(sorted(bset)) if bset else 'UNREACHABLE'
        if band == 'A1' or band == 'A2':
            frontier += (rid not in intr)
        bucket = bands[band][t]
        bucket['total'] += 1
        if rid in intr:
            bucket['introduced'] += 1
        else:
            bucket['pool'] += 1
    return {'pack': lang, 'n_units': n_units, 'n_introduced_rows': len(row_type.keys() & intr),
            'frontier_A1_A2_content_singleband': frontier,
            'bands': {b: dict(ts) for b, ts in sorted(bands.items())}}

if __name__ == '__main__':
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    out = {lang: census(lang, root) for lang in PACKS}
    print(json.dumps(out, ensure_ascii=False, indent=1))
