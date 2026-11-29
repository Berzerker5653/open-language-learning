#!/usr/bin/env python3
"""FIX-M3-CONTENT-RU-001 CI wrapper: the RU reading-vs-paradigm stress gate.

Runs scripts/check-ru-stress-paradigm.py --check against the vendored
scripts/data/ru-stress-paradigm.json.gz table and fails on any NEW hard
violation beyond scripts/data/ru-stress-allowlist.jsonl. Needs pymorphy3
(tools/requirements.txt). The Zalizniak-2010 checkout is only needed to
regenerate the table (--build-table), not here.
"""
import os
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, 'scripts'))


def unit_tests():
    """FIX-M3-CONTENT-RU-002: gate-logic units (the allowlist-shrinking fixes)."""
    import tempfile
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        'crsp', os.path.join(REPO, 'scripts', 'check-ru-stress-paradigm.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)

    # single-accent metric unchanged (allowlist/ph keys stay stable)
    assert m.split_accent('сло́во') == ('слово', frozenset({3}))
    # dual-stress dict token: placements keyed to STRIPPED-base vowel index,
    # so both legitimate single stresses of `то́тча́с` are licensable
    assert m.split_accent('то́тча́с') == ('тотчас', frozenset({2, 5}))
    assert m.split_accent('то́тчас') == ('тотчас', frozenset({2}))
    assert frozenset({2}) in m.placement_variants(frozenset({2, 5}))
    assert frozenset({5}) in m.placement_variants(frozenset({2, 5}))
    assert m.placement_variants(frozenset({3})) == [frozenset({3})]
    # RUN 2: a Zalizniak pre-stress GRAVE must not skew the acute placement
    # (the `запчасть` impossible-placement anomaly: grave-marked dictionary
    # heads registered their forms one vowel to the right of the pack rows)
    assert m.split_accent('за̀пча́сть') == ('запчасть', frozenset({5}))
    assert m.split_accent('э̀косисте́ма') == ('экосистема', frozenset({8}))
    # grave must agree with the single-acute pack-row rendering of the same word
    assert m.split_accent('э̀косисте́ма') == m.split_accent('экосисте́ма')

    # numbered homograph heads register; dual-stress singles land in ph
    with tempfile.TemporaryDirectory() as td:
        for d in ('Нарицательные', 'Глаголы'):
            os.mkdir(os.path.join(td, d))
        open(os.path.join(td, 'Нарицательные', 'Т.txt'), 'w', encoding='utf-8').write(
            '1/сло́во с 1c ✧ ве́рить на́ слово\nто́тча́с н\nэ̀косисте́ма ж 1a\n1-2/па́па мо <жо 1a>\n')
        open(os.path.join(td, 'Собственные.txt'), 'w', encoding='utf-8').close()
        out = os.path.join(td, 'table.json.gz')
        m.build_table(td, out)
        import gzip
        import json
        data = json.load(gzip.open(out, 'rt', encoding='utf-8'))
        assert 'слово' in data['heads'], 'numbered head `1/сло́во` must register'
        assert '2' in data['placement_heads'].get('тотчас', {}), \
            'single stress of a dual-stress head must map to the head'
        assert data['placement_heads']['тотчас']['2'] == ['тотчас']
        assert data['placement_heads']['тотчас']['5'] == ['тотчас']
        assert data['placement_heads'].get('экосистема', {}).get('8') == ['экосистема'], \
            'grave-marked head must register its surface at the STRIPPED-base placement'
        assert 'папа' in data['heads'], 'range-numbered head `1-2/па́па` must register'
        assert data['placement_heads'].get('папа', {}).get('2') == ['папа'], \
            'range-numbered head must own its own stressed surface'

    # the гонки/гонка relaxation and its guardrails, through the gate's own rule
    lexeme_variants = m.lexeme_variants
    import pymorphy3
    an = pymorphy3.MorphAnalyzer()
    assert lexeme_variants(an, 'гонки', 'гонка') == {'гонка'}
    assert lexeme_variants(an, 'кавычки', 'кавычка') == {'кавычка'}
    assert lexeme_variants(an, 'родословная', 'родословный') == {'родословный'}
    # RUN 2: lemma POS gate must scan all parses (пеня top-parses as the
    # пенить gerund, but IS a taught noun here) — пе́ни мн. _от_ пеня (штраф)
    assert lexeme_variants(an, 'пени', 'пеня') == {'пеня'}
    # the wrong-lexeme classes this gate exists to catch must stay violations
    assert lexeme_variants(an, 'дорога', 'дорогой') == set()   # ADJS bridge
    assert lexeme_variants(an, 'устав', 'устать') == set()     # GRND bridge
    assert lexeme_variants(an, 'сдержанный', 'сдержать') == set()  # PRTF/VERB
    print('unit tests OK')
    return 0


def main():
    unit_tests()
    r = subprocess.run(
        [sys.executable, os.path.join(REPO, 'scripts', 'check-ru-stress-paradigm.py'), '--check'],
        cwd=REPO)
    if r.returncode != 0:
        print('FAIL: new RU stress-vs-paradigm violations (see output above); '
              'fix the rows — do not extend the allowlist to make this pass without '
              'a follow-up ledger row per allowlisted token')
        return 1
    print('PASS: ru stress-vs-paradigm gate')
    return 0


if __name__ == '__main__':
    sys.exit(main())
