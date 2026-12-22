#!/usr/bin/env python3
"""Dump per-group dictionary parse evidence for ADJUDIC-LEXEME-SIBLINGS-24-001 (fix lex_id = frozenset of words)."""
import json, glob, sys
BASE = '/home/hunter/game-dev/LTS/'
EV = BASE + 'state/evidence/ADJUDIC-LEXEME-SIBLINGS-24-001/'
import pymorphy3
morph = pymorphy3.MorphAnalyzer()

newp = glob.glob(EV+'report-lexeme-siblings-head-*.json')[0]
rep = json.load(open(newp))
rows = {r['row']: r for r in rep['rows'] if r['v2_adds']}
blob5 = {'ru.lex.future.pomeshaet','ru.lex.neg.otstoyat','ru.lex.shopping.stoit','ru.lex.soc.urezat','ru.lex.socialplans.izmenit'}

dump=[]
for rid, r in sorted(rows.items()):
    top_lid = frozenset(next(s['surfaces'] for s in r['sibling_lexemes'] if s['is_top']))
    entry={'id':rid,'primary':r['primary'],'pos':r['pos_declared'],'gloss':r['glosses_en'],'blob':bool(r['blob_lexemes']),
           'top_surfaces':sorted(top_lid),'groups':[]}
    for sib in r['sibling_lexemes']:
        if not sib['v2_surfaces']: continue
        lid = frozenset(sib['surfaces'])
        g={'size':sib['size'],'is_top':sib['is_top'],'members':sorted(lid),'foreign_members':sib['foreign_members'],
           'surface_parses':{}}
        for s in sorted(sib['v2_surfaces']):
            parses=[]
            for p in morph.parse(s):
                ms=p.methods_stack[0][0]
                if type(ms).__name__!='DictionaryAnalyzer': continue
                wl=frozenset(m.word for m in p.lexeme)
                cls='SIB' if wl==lid else ('TOP' if wl==top_lid else 'OTHER')
                parses.append({'nf':p.normal_form,'tag':str(p.tag),'lex':cls})
            g['surface_parses'][s]=parses
        entry['groups'].append(g)
    dump.append(entry)
json.dump(dump, open(EV+'group-evidence.json','w'), ensure_ascii=False, indent=1)

# compact human-readable print
for e in dump:
    if e['blob']:
        print(f"\n== BLOB {e['id']} nf={e['primary']} gloss={e['gloss']} -> auto-REJECT"); continue
    print(f"\n== {e['id']} nf={e['primary']} pos={e['pos']} gloss={e['gloss']}")
    print(f"   TOP lexeme ({len(e['top_surfaces'])}): {e['top_surfaces']}")
    for g in e['groups']:
        print(f"   -- sibling size={g['size']} foreign_members={g['foreign_members']}")
        print(f"      members: {g['members']}")
        # group surfaces by set of (nf,posclass) of their SIB parses
        sig={}
        for s,parses in g['surface_parses'].items():
            sp=[p for p in parses if p['lex']=='SIB']
            key=tuple(sorted({(p['nf'],p['tag']) for p in sp}))
            sig.setdefault(key,[]).append(s)
        for k,v in sorted(sig.items(), key=lambda x:-len(x[1])):
            print(f"      [{len(v)}] {v}")
            for kk in k[:3]: print(f"            sib-tag: {kk[0]} :: {kk[1]}")
            if len(k)>3: print(f"            (+{len(k)-3} more tags)")
