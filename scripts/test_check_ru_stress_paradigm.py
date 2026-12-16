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
import unittest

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

    # RUN 3: the verified-placement sidecar (scripts/data/ru-stress-verified.jsonl)
    import json
    assert m.load_verified(os.path.join(td, 'nope.jsonl')) == {}, \
        'the sidecar is optional; absent must not break the gate'
    assert m.split_accent('ря́ды') == ('ряды', frozenset({2}))
    with tempfile.TemporaryDirectory() as td2:
        vp = os.path.join(td2, 'verified.jsonl')
        # M4-D-012: an uncited licence row is refused at load, not silently used
        open(vp, 'w', encoding='utf-8').write(json.dumps(
            {'token': 'ря́ды', 'lemma': 'ряд', 'source': 'gramota.ru'}) + '\n')
        try:
            m.load_verified(vp)
            raise AssertionError('sidecar row missing url/checked_at must be refused')
        except ValueError:
            pass
        open(vp, 'w', encoding='utf-8').write(json.dumps(
            {'token': 'ря́ды', 'lemma': 'ряд', 'source': 'gramota.ru',
             'url': 'https://gramota.ru/poisk?query=ряды&mode=all', 'checked_at': '2026-11-29'},
            ensure_ascii=False) + '\n' + json.dumps(
            {'token': 'пе́тля', 'lemma': '*', 'source': 'gramota.ru',
             'url': 'https://gramota.ru/poisk?query=петля&mode=all', 'checked_at': '2026-11-29'},
            ensure_ascii=False) + '\n')
        vm = m.load_verified(vp)
        assert ('ряды', '2') in vm and ('петля', '2') in vm
        # lemma-scoped row: licences ONLY its exact taught lexeme, in the
        # reading path only (a wrong-lexeme reading stays a VIOLATION)
        assert m.verified_hit(vm, 'ряды', frozenset({2}), 'ряд')
        assert m.verified_hit(vm, 'ряды', frozenset({2}), 'рядовый') is None
        assert m.verified_hit(vm, 'ряды', frozenset({2}), None) is None, \
            'a lemma-scoped licence must not fire where the lexeme is unknown'
        # universal row: fires in both paths; a different placement never does
        assert m.verified_hit(vm, 'петля', frozenset({2}), None)
        assert m.verified_hit(vm, 'петля', frozenset({2}), 'петля')
        assert m.verified_hit(vm, 'петля', frozenset({3}), None) is None
    print('unit tests OK')
    return 0


VOWELS = set('аеёиоуыэюя')


def _stripped(base):
    import unicodedata as ud
    return ''.join(c for c in ud.normalize('NFD', ud.normalize('NFC', base)) if not ud.combining(c))


def scan_table_invariants(positions, placement_heads):
    """FIX-RU-STRESS-TABLE-001: mechanical placement-scheme invariants over a
    stress-table `positions` map (-> list of anomalies; empty == scheme valid).

    The table scheme (FIX-M3-CONTENT-RU-002 RUN 2, ru-stress-paradigm-v1b):
    a placement is the 1-BASED INDEX OF THE STRESSED VOWEL (its character
    position, not its index among vowels) in the accent-stripped base;
    Zalizniak's dual-acute tokens register the combined placement PLUS its
    singleton expansions. A grave (`за̀пча́сть`, `э̀косисте́ма`) marks an
    optional/secondary stress and is NOT a placement (gramota: `ЭКОСИСТÉМА
    ... может произноситься с дополнительным ударением: э̀косисте́ма`;
    ru.wikt `за̀п-ча́сть` IPA [ˌzapˈt͡ɕæsʲtʲ]).

    This scanner is the detector for every historical corruption shape:
    the raw-NFC-acute-index tables carried 3997 (d6cd165c) / 3234 (d6bb9f66)
    placements landing on CONSONANTS (e.g. запчасть [[6]] = с, экосистема
    [[9]] = м) — invariant (1) below fails them mechanically, no linguistic
    judgment required.
    """
    bad = []
    for base, psets in positions.items():
        b = _stripped(base)
        vow = {i + 1 for i, c in enumerate(b) if c in VOWELS}
        singles = {tuple(sorted(ps)) for ps in psets}
        for ps in psets:
            for p in ps:
                # (1) every placement must land on a vowel of the stripped base
                if p not in vow:
                    bad.append(('not-a-vowel', base, tuple(sorted(ps)), p))
            # (2) a combined dual-stress placement implies its singletons
            if len(ps) > 1:
                for p in ps:
                    if (p,) not in singles:
                        bad.append(('missing-singleton', base, tuple(sorted(ps)), p))
    # (3) every placement_heads key must be a registered placement of its base
    for base, m in placement_heads.items():
        allowed = {tuple(sorted(ps)) for ps in positions.get(base, [])}
        for key in m:
            if tuple(int(x) for x in key.split(',')) not in allowed:
                bad.append(('orphan-placement-heads', base, key, None))
    return bad


# hand-checked ground truth (FIX-RU-STRESS-TABLE-001): word -> exact full
# placement list as the scheme must render it. Provenance per row; each was
# verified against an external authority (gramota.ru metaslovar / ru.wikt IPA)
# INDEPENDENTLY of the Zalizniak source the table is built from.
GROUND_TRUTH = [
    ('вода', [[4]], 'вода́; в1о2д3а4 (also resolves the M5 misread: [[4]] is the '
                     'char position of а, NOT an impossible 4th vowel)'),
    ('город', [[2]], 'го́род; г1о2 (the historical recipe-pair half; [[2]] means '
                     'the 1st of two о\'s at char 2 — NOT the 2nd vowel)'),
    ('дом', [[2]], 'дом (dom, stress on о)'),
    ('хлеб', [[3]], 'хлеб (stress on е, х1л2е3б4)'),
    ('молоко', [[6]], 'молоко́; gramota paradigm, final о = 6th char'),
    ('яиц', [[2]], 'яи́ц (GEN pl of яйцо; й drops: я1и2ц3) — the M4-D-003 served '
                   'form я́иц=[[1]] stays a violation'),
    ('запчасть', [[5]], 'запча́сть; gramota paradigm + ru.wikt IPA [ˌzapˈt͡ɕæsʲtʲ] '
                        '— the grave-marked head за̀пча́сть puts MAIN stress on а5'),
    ('экосистема', [[8]], 'экосисте́ма; gramota Большой орфоэпический (main é, '
                          'optional secondary è) == source э̀косисте́ма'),
    ('папа', [[2]], 'па́па; range-numbered head `1-2/па́па` (RUN 2 fix B)'),
    ('слово', [[3]], 'сло́во; numbered homograph head `1/сло́во` (RUN 1 fix)'),
    ('тотчас', [[2], [2, 5], [5]], 'то́тчас//тотча́с both norm; dual-acute expansion'),
]


def table_invariant():
    """FIX-RU-STRESS-TABLE-001: the vendored table must satisfy the scheme
    invariants and render the hand-checked ground truth exactly."""
    import gzip
    import json
    with gzip.open(os.path.join(REPO, 'scripts', 'data', 'ru-stress-paradigm.json.gz'),
                   'rt', encoding='utf-8') as fh:
        d = json.load(fh)
    pos, ph = d['positions'], d['placement_heads']
    bad = scan_table_invariants(pos, ph)
    assert not bad, f'{len(bad)} placement-scheme anomalies, first: {bad[0]}'
    for word, expected, _why in GROUND_TRUTH:
        assert pos.get(word) == expected, \
            f'ground truth {word}: table {pos.get(word)} != expected {expected}'

    # teeth: the scanner must reject the historical corruption shapes
    # (raw-NFC-acute-index placements landing on consonants) and the
    # un-expanded dual-stress registration — the table of d6bb9f66/d6cd165c
    # would fail this CI lane, which is the point of the invariant.
    assert scan_table_invariants({'запчасть': [[6]], 'экосистема': [[9]]}, {}) == [
        ('not-a-vowel', 'запчасть', (6,), 6),
        ('not-a-vowel', 'экосистема', (9,), 9)]
    assert scan_table_invariants({'тотчас': [[2, 5]]}, {}) == [
        ('missing-singleton', 'тотчас', (2, 5), 2),
        ('missing-singleton', 'тотчас', (2, 5), 5)]
    assert scan_table_invariants({'вода': [[4]]}, {'вода': {'9': ['вода']}}) == [
        ('orphan-placement-heads', 'вода', '9', None)]
    print(f'table invariant OK ({len(pos)} surfaces, scheme-valid; '
          f'{len(GROUND_TRUTH)} hand-checked ground-truth rows exact)')
    return 0


# ---------------------------------------------------------------------------
# AUDIT-RU-STRESS-TABLE-001 (2026-12-14): the audited placements, with sources.
#
# The month-12 review found pass-2 lanes reading a `table_placements_for_base`
# print as a dictionary verdict, which minted false-positive fix claims (2 of
# 16, both on `стои́т`). Every row below was adjudicated against an external
# authority independent of the Zalizniak source the table is built from, per the
# repo research-discipline rule (source + URL + access date). Full enumeration,
# the pack rows each base lives in, and the verdicts:
#   state/evidence/AUDIT-RU-STRESS-TABLE-001/mismatch-table.md
# ru.wiktionary inflection paradigms fetched 2026-12-14 via
#   https://ru.wiktionary.org/w/api.php?action=parse&prop=text&page=<page>
# (gramota.ru was rate-limiting 429 that day; the remaining SOURCE DISPUTE row
# carries a gramota citation from scripts/data/ru-stress-verified.jsonl instead.
# The former у́став dispute row was RESOLVED by FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001
# — see the resolution pin in audit_units, step (4b).)
AUDITED = [
    # served surface | taught lexeme | placement the SOURCE attests | citation
    ('стои́т', 'стоять', {4},
     'ru.wiktionary.org/wiki/стоять — present paradigm стою́, стои́шь, стои́т, стои́м, '
     'стои́те, стоя́т'),
    # 'хлеба́' (GEN sg of хлеб) was audited here until FIX-RU-CANARY-P34-PHRASE-005
    # (board t_e1dcd983, 2026-12-16) RETRACTED the end-stressed GEN licence at its
    # source: scripts/data/ru-stress-verified.jsonl now carries the corrected
    # 'хле́ба' (vendored table хлеб->[[3]] AND хлеба->[[3]],
    # gramota paradigm, native canary). The resolved state is pinned in
    # audit_units step (4c).
    ('сахара́', 'сахар', {6},
     'ru.wiktionary.org/wiki/сахар — paradigm сахара́, сахара́м, сахара́ми (без сахара́)'),
    ('голоса́', 'голос', {6},
     'ru.wiktionary.org/wiki/голос — {{transcriptions-ru|го́лос|голоса́}} (nominative plural)'),
    ('ря́ды', 'ряд', {2},
     'ru.wiktionary.org/wiki/ряд — {{сущ-ru|ря́д|м 1c, П₂(в)|Сч=ряда́}} → nominative plural ря́ды'),
    ('лесу́', 'лес', {4},
     'ru.wiktionary.org/wiki/лес — клитика по́ лесу, и́з лесу (end-stressed locative)'),
    ('шире́', 'широкий', {4},
     'SOURCE DISPUTE — ru.wiktionary.org/wiki/широкий |степень=ши́ре, while gramota.ru '
     '(Большой орфоэпический) cites ши́ре//шире́; the pack row is the licensed variant'),
    # 'у́став' (устав) was here as a SOURCE DISPUTE until FIX-RU-LEX-HOMOGRAPH-POS-
    # REPAIR-001 (board t_670a6543, 2026-12-16) resolved it on pinned-dictionary
    # evidence; the resolved state is pinned in audit_units step (4b).
]


def audit_units():
    """AUDIT-RU-STRESS-TABLE-001: a checker print must never be readable as a
    dictionary verdict, and the audited bases must behave as the audit found."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        'crsp_audit', os.path.join(REPO, 'scripts', 'check-ru-stress-paradigm.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    surface, heads, ph = m.load_table()
    vmap = m.load_verified()
    try:
        import pymorphy3
        an = pymorphy3.MorphAnalyzer()
    except ImportError:      # system python has no pymorphy3; the verb class needs it
        an = None

    # (1) the convention, as the docstring states it: 1-based CHARACTER index of
    # the accented letter in the accent-stripped base — NOT a vowel ordinal and
    # NOT a syllable index (this is exactly what the M12 lanes misread).
    assert m.split_accent('по́лка') == ('полка', frozenset({2})), \
        'по́лка = char 2 (п1 о2 л3 к4 а5), the 1st vowel of a 5-char base'
    assert m.split_accent('сто́ит') == ('стоит', frozenset({3})), 'сто́ит = to cost'
    assert m.split_accent('стои́т') == ('стоит', frozenset({4})), 'стои́т = to stand'
    assert m.split_accent('ёлка') == ('ёлка', frozenset()), \
        'a bare ё claims no placement; only the combining acute asserts stress'
    assert m.split_accent('аккура́тно') == ('аккуратно', frozenset({6})), \
        '[[6]] is the char position of а, not "the 3rd vowel"'

    # (2) the audit's headline refutation: the table's `полка` [[2]] IS по́лка, so
    # the reported "полka contradicts ru.wiktionary" premise was a lane miscount.
    assert sorted(sorted(s) for s in surface['полка']) == [[2]]
    assert m.explain('по́лка', lemma='полка', table=(surface, heads, ph),
                     vmap=vmap, an=an)['verdict'] == 'CORROBORATED'

    # (3) the defect that manufactured the claims: for every audited base the
    # vendored table does NOT attest the placement the source attests, and
    # `--explain` must therefore refuse to serve the print as correction
    # evidence. (If a table REBUILD adds a placement here, re-run the audit and
    # update mismatch-table.md — do not just relax this assertion.)
    for tok, lemma, src_pl, cite in AUDITED:
        base, _ap = m.split_accent(tok)
        marks = {frozenset(s) for s in surface.get(base, set())}
        assert frozenset(src_pl) not in marks, \
            f'{tok}: table now attests {sorted(src_pl)} for {base} — re-audit ({cite})'

    # (4) and no audited row may reach the file-a-fix class. The `стоит` row is a
    # verb personal form, which only pymorphy can classify.
    for tok, lemma, src_pl, cite in AUDITED:
        if an is None and tok == 'стои́т':
            print('  (skipping the стои́т verb-form assertion: pymorphy3 needs the repo venv)')
            continue
        r = m.explain(tok, lemma=lemma, table=(surface, heads, ph), vmap=vmap, an=an)
        assert r['usable_as_correction_evidence'] is False, \
            f'{tok}: the print still manufactures a fix claim ({r["verdict"]}) — {cite}'

    # (4b) RESOLVED-dispute pin: 'у́став' (устав) was a SOURCE DISPUTE until
    # FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001 (board t_670a6543, 2026-12-16): the
    # pinned Zalizniak-2010 checkout c39322c prints only 'уста́в м 1a'
    # (Нарицательные/В.txt:52), the lexicon row ru.lex.critical3.ustav was
    # adjudicated to that headword, and the incoherent 'у́став' lemma-'*' sidecar
    # licence was retired with a pack-wide not-served proof
    # (state/evidence/FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001/retired-sidecar-row.json).
    # explain() must therefore give the OLD placement the honest fix class (the
    # table contradicts it and the repo now agrees the table is right); a
    # resurrected licence (SIDEWAY_LICENSED here) or a re-served token goes RED.
    r = m.explain('у́став', lemma='устав', table=(surface, heads, ph), vmap=vmap, an=an)
    assert r['verdict'] == 'TABLE_CONTRADICTS' and r['usable_as_correction_evidence'] is True, \
        f"у́став: the FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001 resolution no longer holds — explain() = {r['verdict']}"
    assert ('устав', '1') not in vmap, \
        'the retired у́став (lemma *) ru-stress-verified licence is back — see retired-sidecar-row.json'

    # (4c) RESOLVED-dispute pin: 'хлеба́' (GEN sg of хлеб) was an audited
    # SOURCE DISPUTE until FIX-RU-CANARY-P34-PHRASE-005 (board t_e1dcd983,
    # 2026-12-16) retracted the end-stressed GEN licence at its source (the
    # ru-stress-verified row rewritten to 'хле́ба': vendored table хлеб->[[3]]
    # AND хлеба->[[3]], gramota.ru paradigm, native-speaker canary). The pack
    # now teaches the NOMINATIVE phrase ( skol'ko stoit xleb? ), so neither GEN
    # surface is served. explain() must therefore give the retracted end-stressed
    # placement the honest violation class and the corrected first-stressed
    # placement the licensed/corroborated class; a resurrected 'хлеба́' licence goes RED.
    r = m.explain('хлеба́', lemma='хлеб', table=(surface, heads, ph), vmap=vmap, an=an)
    assert r['verdict'] == 'TABLE_CONTRADICTS' and r['usable_as_correction_evidence'] is True, \
        f"хлеба́: the FIX-RU-CANARY-P34-PHRASE-005 retraction no longer holds — explain() = {r['verdict']}"
    assert ('хлеба', '5') not in vmap, \
        'the retracted bread-genitive end-stressed ru-stress-verified licence is back — see the 2026-12-16 retraction row'
    assert ('хлеба', '4') not in vmap, \
        'a malformed sidecar licence stressing the consonant b (the pre-repair 2026-12-16 shape) is back — see the FIX-RU-VOCAB-COVERAGE-001 token repair note in the ru-stress-verified row'
    r = m.explain('хле́ба', lemma='хлеб', table=(surface, heads, ph), vmap=vmap, an=an)
    assert r['verdict'] in ('CORROBORATED', 'SIDEWAY_LICENSED') and \
        r['usable_as_correction_evidence'] is False, \
        f"хле́ба: the corrected GEN placement no longer reads clean — explain() = {r['verdict']}"
    assert ('хлеба', '3') in vmap, \
        'the corrected bread-genitive first-stressed ru-stress-verified licence (2026-12-16 retraction row) is gone'

    # (5) why the prints mislead: for these bases no dictionary head that owns
    # the printed placement is the taught lexeme — the table is SURFACE-scoped
    # (`хлеба` [[3]] is quoted by `кроха`, `ряды` [[4]] by the сдвоить family,
    # `сахара` [[4]] is the proper-noun head, `стоит` [[3]] by `свеча`).
    for base, taught in (('хлеба', 'хлеб'), ('ряды', 'ряд'),
                         ('сахара', 'сахар'), ('стоит', 'стоять')):
        owners = {h for hs in ph.get(base, {}).values() for h in hs}
        assert taught not in owners, f'{base}: placement heads {owners} unexpectedly include the taught lexeme'

    # (6) the verb-personal-form rule is one shared implementation (gate + explain).
    if an is not None:
        assert m.unverifiable_verb(an.parse('стоит')[0]) is True
        assert m.unverifiable_verb(an.parse('стоять')[0]) is False, 'the infinitive IS printed as a surface'
        assert m.unverifiable_verb(an.parse('лесу')[0]) is False, 'a noun form is not the verb class'
        assert m.explain('стои́т', lemma='стоять', table=(surface, heads, ph), vmap=vmap,
                         an=an)['verdict'] == 'UNVERIFIABLE_VERB_PERSONAL_FORM'
    print(f'audit units OK ({len(AUDITED)} audited bases, sources recorded, '
          'no print serves as a stand-alone dictionary verdict)')
    return 0


class TestRUStressParadigm(unittest.TestCase):
    """`python3 -m unittest scripts/test_check_ru_stress_paradigm.py` entry point
    (the module historically ran as a script via main(); the gate leg lives there
    because it needs to exercise the CLI exit code)."""

    def test_gate_units(self):
        unit_tests()

    def test_table_invariant(self):
        table_invariant()

    def test_audit_units(self):
        audit_units()


def main():
    unit_tests()
    table_invariant()
    audit_units()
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
