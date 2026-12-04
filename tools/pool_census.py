#!/usr/bin/env python3
"""POOL-DEPTH-AUDIT-001 census re-run (used by CONTENT-SUPPLY-RU-001 acceptance).

Program over languages/<pack> stores + the level-0 sim learner's introduced
set (~/.hermes/sim-chains/lts-m9/<lang>-data/profiles.db scheduler_state,
chain day 270). Banding: content band = goal band of the hosting unit(s);
UNREACHABLE = rows referenced by zero unit activities (fail closed for NEW
seeding per ORPHAN-CONTENT-001). Frontier = A1+A2 unintroduced content rows
(lex+sent), single-band hosted, as reported in runway-table.md.

--chain <prefix> (SUPPLY-CADENCE-OPS-001): re-anchor the introduced-set to a
live monthly sim chain (e.g. lts-m11) instead of lts-m9. Chain dirs resolve as
~/.hermes/sim-chains/<prefix>-<lang>-data/profiles.db, falling back to the
older ~/.hermes/sim-chains/<prefix>/<lang>-data/profiles.db layout. In chain
mode each pack uses its own sim profile (RU prof-1a922f83..., JA
prof-eb071f16...; falls back to the sole profile in the db if the known one is
absent) and JA unit banding goes through unit goal_id -> goals.yaml band,
because the id regex below is RU-specific (the same mapping used for
census-day330.json; see state/evidence/ESCALATE-R15-DEPTHS-001/). The default
(no --chain) behavior is byte-for-byte the POOL-DEPTH-AUDIT-001 tool.
"""
import json, sqlite3, sys, glob, re, os, argparse
from collections import defaultdict
import yaml

PACKS = {'ru': 'languages/ru-RU', 'ja': 'languages/ja-JP'}
PROFILE = 'prof-1a922f83-a38e-4360-9936-05209a85d478'
# Per-pack sim profiles for re-anchored chains (one profile per pack per chain).
CHAIN_PROFILES = {'ru': PROFILE, 'ja': 'prof-eb071f16-c8aa-4fea-b49f-ab4c6c7736f0'}

def chain_db_path(prefix, lang):
    base = os.path.expanduser('~/.hermes/sim-chains')
    flat = f'{base}/{prefix}-{lang}-data/profiles.db'
    if os.path.exists(flat):
        return flat
    return f'{base}/{prefix}/{lang}-data/profiles.db'

def chain_profile(db, lang):
    con = sqlite3.connect(f'file:{db}?mode=ro', uri=True)
    ids = {r[0] for r in con.execute('SELECT DISTINCT profile_id FROM scheduler_state')}
    con.close()
    want = CHAIN_PROFILES[lang]
    if want in ids:
        return want
    if len(ids) == 1:
        return next(iter(ids))
    sys.exit(f'chain db {db}: profile {want} absent and profiles not unique ({sorted(ids)})')

def goal_band_map(lang, root='.'):
    """ja chain banding: unit goal_id -> band label from goals.yaml."""
    g = yaml.safe_load(open(os.path.join(root, PACKS[lang], 'curriculum/goals.yaml')))
    return {x['id']: x['band'].upper() for x in g['goals']}

def rows_and_units(lang, root='.', goal_band=None):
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
        if goal_band is not None:
            band = goal_band.get(d.get('goal_id') or '', 'UNKNOWN-GOAL')
        else:
            m = re.match(r'ru\.unit\.(?:unit\.)?([A-Za-z0-9+._-]+?)\.', d['id'])
            band = (m.group(1) if m else 'unknown').upper()
        band_of_unit[d['id']] = band
        for a in d.get('activities', []):
            for c in (a.get('content_refs') or []):
                hosts[c].add(band)
    return row_type, hosts, band_of_unit, n_units

def introduced(lang, chain=None):
    if chain is None:
        db = os.path.expanduser(f'~/.hermes/sim-chains/lts-m9/{lang}-data/profiles.db')
        profile = PROFILE
    else:
        db = chain_db_path(chain, lang)
        profile = chain_profile(db, lang)
    con = sqlite3.connect(f'file:{db}?mode=ro', uri=True)
    ids = {r[0].rsplit('#', 1)[0] for r in con.execute(
        'SELECT DISTINCT item_id FROM scheduler_state WHERE profile_id=?', (profile,))}
    con.close()
    return ids

def census(lang, root='.', chain=None):
    ja_chain = bool(chain) and lang == 'ja'
    goal_band = goal_band_map(lang, root) if ja_chain else None
    row_type, hosts, band_of_unit, n_units = rows_and_units(lang, root, goal_band)
    intr = introduced(lang, chain)
    # band buckets
    bands = defaultdict(lambda: defaultdict(lambda: {'total': 0, 'introduced': 0, 'pool': 0}))
    frontier = 0  # lex+sent+gram, single-band A1/A2, unintroduced
    # (JA chain mode counts lex+sent only — the census-day330.json method note)
    for rid, t in row_type.items():
        bset = hosts.get(rid)
        band = '+'.join(sorted(bset)) if bset else 'UNREACHABLE'
        if band == 'A1' or band == 'A2':
            if ja_chain and t == 'gram':
                pass
            else:
                frontier += (rid not in intr)
        bucket = bands[band][t]
        bucket['total'] += 1
        if rid in intr:
            bucket['introduced'] += 1
        else:
            bucket['pool'] += 1
    out = {'pack': lang, 'n_units': n_units, 'n_introduced_rows': len(row_type.keys() & intr),
           'frontier_A1_A2_content_singleband': frontier,
           'bands': {b: dict(ts) for b, ts in sorted(bands.items())}}
    if ja_chain:
        out['ja_frontier_note'] = ('chain mode: banding via unit goal_id -> goals.yaml band; '
                                   'frontier counts single-band A1/A2 lex+sent rows only (gram '
                                   'excluded) — the census-day330.json method note')
    return out

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description='POOL-DEPTH-AUDIT-001 frontier pool census')
    ap.add_argument('root', nargs='?', default='.', help='repo root whose languages/ stores to census')
    ap.add_argument('--chain', default=None, metavar='PREFIX',
                    help="sim chain prefix to re-anchor the introduced-set to (default lts-m9)")
    args = ap.parse_args()
    out = {lang: census(lang, args.root, args.chain) for lang in PACKS}
    print(json.dumps(out, ensure_ascii=False, indent=1))
