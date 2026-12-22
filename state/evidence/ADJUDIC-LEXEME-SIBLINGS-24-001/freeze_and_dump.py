#!/usr/bin/env python3
"""Freeze the 24-row batch + dump per-group dictionary evidence for ADJUDIC-LEXEME-SIBLINGS-24-001."""
import json, glob, subprocess, os, sys
BASE = '/home/hunter/game-dev/LTS/'
EV = BASE + 'state/evidence/ADJUDIC-LEXEME-SIBLINGS-24-001/'
sys.path.insert(0, BASE + 'scripts')
import pymorphy3
morph = pymorphy3.MorphAnalyzer()

head = subprocess.run(['git','rev-parse','HEAD'],cwd=BASE,capture_output=True,text=True).stdout.strip()
newp = glob.glob(EV+'report-lexeme-siblings-head-*.json')[0]
rep = json.load(open(newp))
rows = {r['row']: r for r in rep['rows'] if r['v2_adds']}
assert len(rows)==24, len(rows)
tot = sum(len(r['v2_adds']) for r in rows.values())

blob5 = {'ru.lex.future.pomeshaet','ru.lex.neg.otstoyat','ru.lex.shopping.stoit','ru.lex.soc.urezat','ru.lex.socialplans.izmenit'}

# ---- freeze file
frozen = {
 'card':'ADJUDIC-LEXEME-SIBLINGS-24-001','frozen_at_head':head,
 'method':'re-ran committed reporting mode (scripts/derive-ru-forms.py --report-lexeme-siblings) at current HEAD; compared to banked report state/evidence/FIX-RU-LEX-GENERATOR-LEXEME-WALK-001/report-lexeme-siblings.json',
 'delta':'none - identical 24 rows / 423 v2_adds surfaces (rows_total 4671->4783 from RU-005 supply rows; no v2_adds list changed)',
 'rows':[{'id':k,'pos':r['pos_declared'],'gloss':r['glosses_en'],'primary':r['primary'],
          'v2_surfaces':len(r['v2_adds']),'blob_row':k in blob5} for k,r in sorted(rows.items())],
 'total_surfaces':tot,'blob_rows':sorted(blob5),'blob_surfaces':sum(len(rows[k]['v2_adds']) for k in blob5)}
json.dump(frozen, open(EV+'batch-frozen.json','w'), ensure_ascii=False, indent=1)

# ---- evidence dump: per row, per sibling-lexeme group with dictionary parse tags per surface
def lex_id(surfaces): return frozenset(surfaces)
dump=[]
for rid, r in sorted(rows.items()):
    entry={'id':rid,'primary':r['primary'],'pos':r['pos_declared'],'gloss':r['glosses_en'],'blob':bool(r['blob_lexemes']),'groups':[]}
    for sib in r['sibling_lexemes']:
        if not sib['v2_surfaces']: continue
        lid = lex_id(sib['surfaces'])
        g={'size':sib['size'],'is_top':sib['is_top'],'n_v2':len(sib['v2_surfaces']),
           'v2':sorted(sib['v2_surfaces']),'foreign_members':sib['foreign_members'],'surface_parses':{}}
        for s in sorted(sib['v2_surfaces']):
            parses=[]
            for p in morph.parse(s):
                cls=type(p.operation).__name__ if hasattr(p,'operation') else ''
                # DictionaryAnalyzer gate same as generator: methods_stack[0][0]
                ms=p.methods_stack[0][0]
                if type(ms).__name__!='DictionaryAnalyzer': continue
                in_lex = lex_id(m.word for m in p.lexeme) == lid
                parses.append({'nf':p.normal_form,'tag':str(p.tag),'lex':('SIB' if in_lex else ('TOP' if lex_id(m.word for m in p.lexeme)==lex_id(m.word for m in r['sibling_lexemes'][next(i for i,x in enumerate(r['sibling_lexemes']) if x['is_top'])]['surfaces'])) else 'OTHER'))})
            g['surface_parses'][s]=parses
        entry['groups'].append(g)
    dump.append(entry)
json.dump(dump, open(EV+'group-evidence.json','w'), ensure_ascii=False, indent=1)
print('frozen: 24 rows,', tot, 'surfaces; blob rows', 5, '=', frozen['blob_surfaces'], 'surfaces')
for e in dump:
    if e['blob']: continue
    print(f"\n== {e['id']} nf={e['primary']} pos={e['pos']} gloss={e['gloss']} groups={len(e['groups'])}")
    for g in e['groups']:
        print(f"  size={g['size']} is_top={g['is_top']} n_v2={g['n_v2']} v2={g['v2'][:8]}{'...' if len(g['v2'])>8 else ''} foreign={g['foreign_members'][:6]}")
        # condensed parse signature: which (nf,tag-ish pos) each v2 surface parses under as SIB
        sig={}
        for s,parses in g['surface_parses'].items():
            sibparses=[p for p in parses if p['lex']=='SIB']
            key=tuple(sorted({(p['nf'],p['tag'].split(',')[0]) for p in sibparses}))
            sig.setdefault(key,[]).append(s)
        for k,v in sig.items():
            print(f"    SIB-parses {k} -> {len(v)}: {v[:6]}{'...' if len(v)>6 else ''}")
