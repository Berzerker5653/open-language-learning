#!/usr/bin/env python3
"""Land ACCEPTED lexeme-sibling forms on existing ru lexicon rows (ADJUDIC-LEXEME-SIBLINGS-24-001).
Per-line json round-trip; lossless round-trip asserted for every line of every touched file."""
import json, glob, sys, subprocess

BASE='/home/hunter/game-dev/LTS/'
EV=BASE+'state/evidence/ADJUDIC-LEXEME-SIBLINGS-24-001/'
rep = json.load(open(glob.glob(EV+'report-lexeme-siblings-head-*.json')[0]))
rows = {r['row']: r for r in rep['rows'] if r['v2_adds']}

DESC = {
 'ru.lex.everyday.stul': "the ё-stem plural variant (стулья/стульев/стульям/стульями/стульях) — a second dictionary-attested plural paradigm of the same noun",
 'ru.lex.housing.stul':  "the ё-stem plural variant (стулья/стульев/стульям/стульями/стульях) — a second dictionary-attested plural paradigm of the same noun",
 'ru.lex.feelings.vyglyadet': "present active participles + gerund (выглядящий series, выглядеть) of the same impf intr verb",
 'ru.lex.instructions.narezat': "the perfective aspect partner of the same verb (нарежу/нарежешь/нарежь/нарежьте future+imperative series and the perf passive нарезанный series)",
 'ru.lex.neg.nastavat': "the verb's own present passive participle series (-емый full forms and short forms)",
 'ru.lex.neg.otkazyvat': "the verb's own present passive participle series (-емый full forms and short forms)",
 'ru.lex.routines.prosypatsya': "the perfective aspect partner of the same verb (просыплюсь/просыпишься/просыпется/просыпься series)",
 'ru.lex.routines.uzhinat': "the verb's own present passive participle series (-аемый full forms and short forms)",
 'ru.lex.shopping.pokupat': "passive past participle (покупанный series) + 1pl imperative (покупаемте) of the same verb",
 'ru.lex.socialplans.perenesti': "present passive participle series (-имый full + short forms) + present active participles + gerund перенося of the same verb",
 'ru.lex.timeplans.perenesti': "present passive participle series (-имый full + short forms) + present active participles + gerund перенося of the same verb",
 'ru.lex.socialplans.podtverdit': "the verb's own present passive participle series (-емый full forms and short forms)",
 'ru.lex.stories202611.utverzhdat': "the verb's own present passive participle series (-емый full forms and short forms)",
 'ru.lex.sup3.jpast1.brush': "present passive participle series (-аемый full + short forms) + present active participles + gerund подметая of the same verb",
 'ru.lex.sup3.jpast2.instruct': "perfective-aspect forms of the biaspectual verb (gerund инструктировав, 1pl imperative инструктируемте)",
}
NOTE = (" Lexeme-sibling forms adjudicated 2026-12-22 (ADJUDIC-LEXEME-SIBLINGS-24-001): "
        "{n} dictionary-attested forms added — {desc} — from the second same-normal_form lexeme of "
        "this word in the pinned Zaliznyak generation (pymorphy3-dicts-ru 2.4.417150.4580142, "
        "OpenCorpora/Zaliznyak gramdict c39322c; DictionaryAnalyzer parses only); per-row verdict in "
        "state/evidence/ADJUDIC-LEXEME-SIBLINGS-24-001/verdicts.jsonl.")

# build targets
targets = {}
for rid, desc in DESC.items():
    surs = sorted(rows[rid]['v2_adds'])
    assert len(surs) == len(set(surs))
    targets[rid] = (surs, NOTE.format(n=len(surs), desc=desc))

# locate rows
loc = {}   # rid -> (path, line_no)
files = sorted(glob.glob(BASE+'languages/ru-RU/lexicon/*.jsonl'))
for path in files:
    for i, line in enumerate(open(path, encoding='utf-8')):
        e = json.loads(line)
        rid = e.get('id')
        if rid in targets:
            assert rid not in loc, f'{rid} in two shards: {loc[rid][0]} and {path}'
            loc[rid] = (path, i)
missing = set(targets) - set(loc)
assert not missing, missing
print(f"{len(targets)} rows located, each in exactly one shard")

# apply per file
touched = {}
for path in files:
    lines = open(path, encoding='utf-8').read().splitlines(keepends=True)
    changed = False
    for i, line in enumerate(lines):
        e = json.loads(line)
        # lossless round-trip assertion for EVERY line of every touched file
        if json.dumps(e, ensure_ascii=False) + '\n' != line:
            sys.exit(f'LOSSLESS ROUND-TRIP FAILED {path}:{i+1} id={e.get("id")}')
        rid = e.get('id')
        if rid not in targets: continue
        surs, note = targets[rid]
        existing = {f['text'] for f in e['forms']}
        dup = existing & set(surs)
        assert not dup, f'{rid}: surface already present {dup}'
        for s in surs:
            e['forms'].append({'text': s})
        e['notes'] = (e.get('notes', '') + note) if e.get('notes') else note.strip(' ')
        lines[i] = json.dumps(e, ensure_ascii=False) + '\n'
        changed = True
    if changed:
        touched[path] = lines

if '--write' not in sys.argv:
    print('DRY RUN — files that would change:', [p.split('/')[-1] for p in touched]); sys.exit(0)

for path, lines in touched.items():
    open(path, 'w', encoding='utf-8').write(''.join(lines))
print(f"WROTE {len(touched)} files:", [p.split('/')[-1] for p in touched])
