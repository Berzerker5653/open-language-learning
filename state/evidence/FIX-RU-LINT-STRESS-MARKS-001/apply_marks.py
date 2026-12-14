#!/usr/bin/env python3
"""FIX-RU-LINT-STRESS-MARKS-001 apply script.

Builds the 128-row decision table, applies stress marks (combining acute
U+0301 built from explicit escapes) to readings + notes in
languages/ru-RU/lexicon/supply-2026-12-03.jsonl, and updates the matching
media/manifest.jsonl text fields (K-65: manifest text must equal the declared
reading). Asserts before/after invariants on every row.

Dry-run by default; --apply writes.
"""
import json, sys, gzip, unicodedata as ud

ACUTE = '\u0301'
REPO = '/home/hunter/game-dev/LTS'
LEX = REPO + '/languages/ru-RU/lexicon/supply-2026-12-03.jsonl'
MAN = REPO + '/languages/ru-RU/media/manifest.jsonl'
SCRATCH = '/home/hunter/.hermes/cache/scratch'

# Adjudicated rows: word -> (position, source, url, note)
ADJUDICATED = {
    'километр': (6, 'ru.wiktionary inflection table киломе́тр + gramota.ru/meta/kilometr + Zalizniak table [[6]]; the [4] print (кило́метр) on the page belongs to a different section, not the distance lexeme',
                 'https://ru.wiktionary.org/wiki/километр', 'table-corroborated'),
    'тупик': (4, 'тупи́к = dead-end lexeme (gramota.ru/meta/tupik_5492.h2 Большой орфоэпический словарь paradigm тупи́к/тупика́; МАС via kartaslov: ТУПИ́К, -а́ = dead end vs ТУ́Пик, -а = seabird homograph); row gloss "dead end" (ru.lex.sup2.route.tupik); table prints both [[2],[4]] (homograph pair)',
              'https://gramota.ru/meta/tupik_5492.h2', 'homograph-resolved'),
    'пристать': (6, 'gramota.ru/meta/pristat приста́ть + Zalizniak table [[6]]; wiktionary page carries no marked headword form (verb), inflected forms corroborate stem',
                 'https://gramota.ru/meta/pristat', 'table-corroborated'),
    'тамбур': (2, 'та́мбур = vestibule lexeme (Ушаков ТА́МБУР, -а incl. railway-car sense via gramota.ru/meta/hyper/w5292; Ефремова ТА́МБУР I; wiktionary та́м-бур МФА [ˈtambʊr]); ТАМБУ́Р is the танбур instrument homograph, not this lexeme (row gloss "intercar vestibule", ru.lex.sup2.transport.tambur); table prints both [[2],[5]]',
               'https://gramota.ru/meta/hyper/w5292', 'homograph-resolved'),
    'делопроизводитель': (13, 'делопроизводи́тель — stress on 6th syllable и (sinonim.org/kp/делопроизводитель + openrussian.org full paradigm делопроизводи́теля/делопроизводи́тели); Zalizniak table ABSENT (modern compound); wiktionary page has no marked forms',
                          'https://en.openrussian.org/ru/делопроизводитель', 'table-absent'),
    'испуганный': (4, 'испу́ганный (Ушаков ИСПУ\'ГАННЫЙ via kartaslov/FЭБ; МАС/Евгеньева ИСПУ́ГАННЫЙ; openrussian paradigm) + Zalizniak table [[4]]',
                  'https://kartaslov.ru/значение-слова/испуганный', 'table-corroborated'),
    'напрячь': (5, 'напря́чь (МАС via gufo.me напрячься напря́чься; en.wiktionary conjugation напря́чь naprjáč\' class 8b; ФЭБ XVIII-c. dict НАПРЯ́ЧЬ) + Zalizniak table [[5]]',
                'https://ru.wiktionary.org/wiki/напрячь', 'table-corroborated'),
    'ободрить': (6, 'gramota.ru/meta/obodrit ободри́ть + Zalizniak table [[6]]',
                  'https://gramota.ru/meta/obodrit', 'table-corroborated'),
    'ободриться': (6, 'gramota.ru/meta/obodritsya ободри́ться + Zalizniak table [[6]]',
                    'https://gramota.ru/meta/obodritsya', 'table-corroborated'),
    'вдохновить': (8, 'gramota.ru/meta/vdokhnovit вдохнови́ть + Zalizniak table [[8]]',
                    'https://gramota.ru/meta/vdokhnovit', 'table-corroborated'),
}

# TABLE-ABSENT words needing VERIFIED sidecar rows
VERIFIED_ROWS = [
    {'token': 'валида́тор', 'lemma': 'валидатор',
     'source': 'ru.wiktionary inflection table валида́тор (marked headword + paradigm); modern loanword, Zalizniak-2010 table ABSENT',
     'url': 'https://ru.wiktionary.org/wiki/валидатор', 'checked_at': '2026-12-14',
     'note': 'FIX-RU-LINT-STRESS-MARKS-001 (board t_fed2ce66): stress mark landed on the sup2 supply reading; table cannot attest (loanword post-2010), surface licensed here, lemma-scoped.'},
    {'token': 'уны́ло', 'lemma': 'уныло',
     'source': 'ru.wiktionary inflection table уны́ло (marked headword); predicative/adverbial — Zalizniak-2010 table ABSENT for this surface (known predicative gap)',
     'url': 'https://ru.wiktionary.org/wiki/уныло', 'checked_at': '2026-12-14',
     'note': 'FIX-RU-LINT-STRESS-MARKS-001 (board t_fed2ce66): stress mark landed on the sup2 supply reading; surface licensed here, lemma-scoped.'},
    {'token': 'делопроизводи́тель', 'lemma': 'делопроизводитель',
     'source': 'openrussian.org full paradigm делопроизводи́тель/делопроизводи́теля + sinonim.org (stress on 6th syllable и); Zalizniak-2010 table ABSENT',
     'url': 'https://en.openrussian.org/ru/делопроизводитель', 'checked_at': '2026-12-14',
     'note': 'FIX-RU-LINT-STRESS-MARKS-001 (board t_fed2ce66): stress mark landed on the sup2 supply reading; wiktionary page carries no marked forms; surface licensed here, lemma-scoped.'},
]

def mark(word, pos):
    """Insert acute AFTER the char at 1-based pos. Explicit escapes only."""
    assert 1 <= pos <= len(word), (word, pos)
    ch = word[pos - 1]
    vowels = 'аеёиоуыэюя'
    assert ch in vowels, f'{word}: char at pos {pos} is {ch!r}, not a vowel'
    marked = word[:pos] + ACUTE + word[pos:]
    assert marked.replace(ACUTE, '') == word
    assert marked.count(ACUTE) == 1
    return marked

def main():
    apply = '--apply' in sys.argv
    res = json.load(open(SCRATCH + '/results.json'))
    words = json.load(open(SCRATCH + '/ru-lint-words.json'))

    decisions = {}   # row -> dict
    for k, r in res.items():
        w = r['word']
        if r['status'] == 'ok_unique':
            pos = r['positions'][0]
            head = [t for t in r.get('marked_forms', []) if t.replace(ACUTE, '') == w]
            if head:
                src = 'ru.wiktionary inflection table (marked headword ' + head[0] + ')'
            else:
                src = 'ru.wiktionary inflection table (marked paradigm forms)'
            url = 'https://ru.wiktionary.org/wiki/' + w
            corrob = 'table-corroborated'
            if w in ADJUDICATED:
                raise SystemExit(f'unexpected adjudicated word in ok_unique: {w}')
        elif w in ADJUDICATED:
            pos, src, url, corrob = ADJUDICATED[w]
        else:
            raise SystemExit(f'UNRESOLVED row {k} {w}: {r["status"]}')
        m = mark(w, pos)
        decisions[k] = {'id': words[k]['id'], 'word': w, 'marked': m, 'pos': pos,
                        'source': src, 'url': url, 'corroboration': corrob}
    assert len(decisions) == 128, len(decisions)

    # cross-check decisions against the table for the record
    table = json.load(gzip.open(REPO + '/scripts/data/ru-stress-paradigm.json.gz', 'rt'))
    tpos = table['positions']
    table_state = {}
    for k, d in decisions.items():
        tp = tpos.get(d['word'])
        if tp is None:
            table_state[k] = 'ABSENT'
        else:
            vals = [x[0] if isinstance(x, list) else x for x in tp]
            table_state[k] = 'MATCH' if d['pos'] in vals else f'MISMATCH(table={vals})'
    from collections import Counter
    print('table corroboration:', Counter(table_state.values()))
    for k, v in table_state.items():
        if v != 'MATCH':
            print('  ', k, decisions[k]['word'], v)

    # ---- apply to lexicon ----
    lex_lines = open(LEX).read().splitlines()
    assert len(lex_lines) >= 155
    new_lex = []
    changed_rows = []
    for i, line in enumerate(lex_lines):
        if str(i) in decisions:
            d = decisions[str(i)]
            r = json.loads(line)
            assert r['id'] == d['id'], (i, r['id'], d['id'])
            old_read = r['readings'][0]['text']
            assert old_read == d['word'], (i, old_read, d['word'])
            r['readings'][0]['text'] = d['marked']
            # notes: append the landing record
            note_add = (f' Stress mark landed 2026-12-14 (FIX-RU-LINT-STRESS-MARKS-001): '
                        f'{d["marked"]} per {d["source"]}; Zalizniak table: {table_state[str(i)].lower()}. '
                        f'Citation: {d["url"]}')
            assert 'FIX-RU-LINT-STRESS-MARKS-001' not in r['notes']
            r['notes'] = r['notes'].rstrip() + note_add
            new_lex.append(json.dumps(r, ensure_ascii=False))
            changed_rows.append(i)
        else:
            new_lex.append(line)
    assert len(changed_rows) == 128

    # ---- apply to manifest (K-65: text must equal declared reading) ----
    man_lines = open(MAN).read().splitlines()
    new_man = []
    changed_man = []
    id2row = {d['id']: k for k, d in decisions.items()}
    for i, line in enumerate(man_lines):
        r = json.loads(line)
        if r['id'] in id2row:
            k = id2row[r['id']]
            d = decisions[k]
            assert r['text'] == d['word'], (i, r['text'], d['word'])
            r['text'] = d['marked']
            new_man.append(json.dumps(r, ensure_ascii=False))
            changed_man.append(i)
        else:
            new_man.append(line)
    assert len(changed_man) == 128, len(changed_man)

    print('lexicon rows changed:', len(changed_rows), '| manifest rows changed:', len(changed_man))

    if apply:
        with open(LEX, 'w') as f:
            f.write('\n'.join(new_lex) + '\n')
        with open(MAN, 'w') as f:
            f.write('\n'.join(new_man) + '\n')
        with open(REPO + '/scripts/data/ru-stress-verified.jsonl', 'a') as f:
            for row in VERIFIED_ROWS:
                f.write(json.dumps(row, ensure_ascii=False) + '\n')
        json.dump(decisions, open(SCRATCH + '/decisions.json', 'w'), ensure_ascii=False, indent=1)
        print('APPLIED')
    else:
        json.dump(decisions, open(SCRATCH + '/decisions-dry.json', 'w'), ensure_ascii=False, indent=1)
        print('DRY RUN ok')

if __name__ == '__main__':
    main()
