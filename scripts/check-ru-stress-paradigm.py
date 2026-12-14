#!/usr/bin/env python3
"""FIX-M3-CONTENT-RU-001: mechanical RU reading-vs-paradigm stress gate.

Background: month-3 learner review (LEARNER-REVIEW-M3-001) found wrong lexical
stresses served in lexicon readings, sentence texts and baked audio —
dictionary-VALID strings with the WRONG stress (e.g. доро́гой, the instrumental
of the noun дорога, taught as the adjective "expensive"). String-existence
lexicon gates cannot see this class; this gate compares stress PLACEMENT against
the Zalizniak-2010 grammatical dictionary (github gramdict/zalizniak-2010,
checkout c39322c — the provenance pinned in the pack's lexicon notes).

Two modes:

  build-table (authoring-time, needs a zalizniak-2010 checkout):
    .venv/bin/python scripts/check-ru-stress-paradigm.py --build-table \
        --checkout /path/to/zalizniak-2010/dictionary
    Regenerates scripts/data/ru-stress-paradigm.json.gz — a vendored map
    surface -> stress-position sets (position = index of the stressed vowel
    in the accent-stripped NFC token, +1; FIX-M3-CONTENT-RU-002 — it used to
    be the raw acute index, which skewed dual-stress headwords) + entry
    heads. Zalizniak's dual-acute token convention (то́тча́с = either stress)
    is expanded into single placements. Provenance posture for the derived
    table mirrors scripts/build-morphology-table.py: the dictionary data
    licenses are marked for human review.

  check (runs in the CI python battery via scripts/test_check_ru_stress_paradigm.py):
    .venv/bin/python scripts/check-ru-stress-paradigm.py --check
    Sweeps every stress-marked token in languages/ru-RU (lexicon readings,
    sentence texts + cloze targets, story titles, media sidecar tokens) and
    fails (exit 1) on NEW hard violations:

      VIOLATION  a full-form noun/adjective/infinitive surface attested in the
                 dictionary where this exact stress placement appears nowhere;
                 or a lexicon reading whose stress placement is attested ONLY
                 under dictionary heads other than the entry's primary-form
                 lemma (wrong-lexeme readings, доро́гой class).

  Classes deliberately NOT failed (reported counts only):
      UNVERIFIED verb personal forms and proper-noun forms — the dictionary
        encodes their paradigms by stress class, not as full stressed forms,
        so per-form stress cannot be mechanically asserted from this source.
      SUSPECT    lexicon readings whose surface is a homograph head pair
        (e.g. писа́ть vs пи́сать — both dictionary-attested infinitives; the
        taught lexeme is not mechanically disambiguable). Reviewer queue.
      UNKNOWN    surface not dictionary-attested at all.

  scripts/data/ru-stress-allowlist.jsonl lists pre-existing violations awaiting
  their own fix lane (each row: {"where","token","note"}). Fix the row, remove
  the allowlist entry; new violations cannot slip in.

  VERIFIED (FIX-M3-CONTENT-RU-002 RUN 3) is a fourth, distinct class — never a
  silent SUPPORTED. scripts/data/ru-stress-verified.jsonl is a curated,
  externally-cited allow-LICENSE for placements the vendored Zalizniak table
  cannot attest or attributes to the wrong head (variant heads not registered
  as heads, paradigm-class plurals, predicatives/comparatives, and SOURCE
  DISPUTES where modern orthoepic norm and Zalizniak-2010 differ). Per
  M4-D-012 the table alone is never adjudication: every sidecar row carries
  {"token","lemma","source","url","checked_at","note"} and a human/agent
  spot-check decision, so an allowlist entry retires with provenance instead
  of table surgery. Rows with an explicit "lemma" license ONLY that taught
  lexeme in the reading path (a wrong-lexeme reading still goes VIOLATION);
  rows with "lemma": "*" license the surface anywhere.

PLACEMENT CONVENTION — what a printed placement means (AUDIT-RU-STRESS-TABLE-001)
=================================================================================
A placement is the **1-based CHARACTER index of the accented letter inside the
accent-stripped, lowercased, NFC base**. It is NOT a vowel ordinal and NOT a
syllable index:

    полка      -> по́лка = [2]   (п1 о2 л3 к4 а5; the о is the 1st vowel, at char 2)
    стоит      -> сто́ит = [3]   (с1 т2 о3 и4 т5)   "сто́ит" = to cost
    стоит      -> стои́т = [4]   (с1 т2 о3 и4 т5)   "стои́т" = to stand
    аккуратный -> [[6]]                             not "the 3rd vowel"

The accent carrier is any of а е ё и о у ы э ю я, marked with the COMBINING
ACUTE (U+0301). A bare `ё` with no acute contributes NO placement (the token is
reported as unmarked rather than guessing stress from the letter), and the
Zalizniak pre-stress GRAVE (U+0300, `э̀косисте́ма`) marks an optional secondary
stress and is never a placement.

WHAT `table_placements_for_base` IS, and what it is NOT. The table is a SURFACE
index over the whole dictionary text: `positions[base]` collects every
placement printed ANYWHERE for that character string. It is deliberately not
lexeme-scoped and not grammatical-form-scoped, which was measured (2026-12-14,
against ru.wiktionary inflection paradigms — full citation table in
state/evidence/AUDIT-RU-STRESS-TABLE-001/mismatch-table.md) to produce three
classes of mismatch against CORRECT pack rows:

  (a) homograph / proper-noun collision — base `сахара` prints [[4]] because
      the proper noun `Са́хара` (the desert) is a dictionary head, while the
      pack row `без сахара́` [6] is the genitive of `сахар` (paradigm confirms
      сахара́). Base `хлеба` prints [[3]] (= хле́ба) registered under head
      `кроха`, while `бато́н хлеба́` [5] is the 1c(1) genitive of `хлеб`.
  (b) a different case/number of the SAME lexeme — `голоса` prints [[2]]
      (го́лоса, gen sg) while the served `голоса́` [6] is the nominative plural;
      `ряды` prints [[4]] (ряды́, quoted by сдвоить/вздваивать) while the
      served `ря́ды` [2] is the nominative plural of `ряд` (Сч=ряда́).
  (c) verb personal forms are NOT printed as surfaces at all (Zalizniak
      encodes them by stress class), so `стоит` can only ever print [[3]] (the
      cost verb) and never the standing form [[4]], and `лесу` only [[2]]
      while the served locative `лесу́` [4] stays silent.

CONSEQUENCE — this is what manufactured 2 of the 16 month-12 fix claims: a
printed placement is CORROBORATION evidence, never a dictionary verdict, and a
missing or mismatching placement does NOT mean the pack row is wrong.
Adjudicate through `--explain TOKEN [--lemma LEXEME]`, which prints the fields
the review helper printed PLUS the gate's own adjudication (`verdict`,
`usable_as_correction_evidence`) using the classes above: verb personal forms
are UNVERIFIABLE from this source, and a sidecar placement is already
externally cited. File a fix claim only when a print says
`usable_as_correction_evidence: true` AND a dictionary quote is attached.
"""
from __future__ import annotations
import argparse, gzip, json, os, re, sys, unicodedata as ud

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TABLE = os.path.join(ROOT, 'scripts', 'data', 'ru-stress-paradigm.json.gz')
ALLOW = os.path.join(ROOT, 'scripts', 'data', 'ru-stress-allowlist.jsonl')
VERIFIED = os.path.join(ROOT, 'scripts', 'data', 'ru-stress-verified.jsonl')
PACK = os.path.join(ROOT, 'languages', 'ru-RU')
ACUTE = '\u0301'
TOK = re.compile(r'[а-яёА-ЯЁ\u0301\u0300-]+')


def nf(s):
    return ud.normalize('NFC', s)


def split_accent(tok):
    """-> (base_without_accents_lower, placement set).

    Placement = index of the stressed vowel in the STRIPPED base, + 1
    (FIX-M3-CONTENT-RU-002). It used to be the raw index of the combining
    acute in the NFC token — identical for single-accent tokens, but skewed
    by +N for the Nth accent in multi-accent dictionary tokens (dual-stress
    headwords like `то́тча́с`, `йо́гу́рт`), so those never matched the
    legitimate single-stress forms they license.

    RUN 2: the offset must subtract ALL preceding combining marks, not just
    earlier acutes. Zalizniak marks pre-stress with a grave (`э̀косисте́ма`,
    `за̀пча́сть` — thousands of heads), and a grave before the acute skewed
    that head's placements by +1 — the "impossible table placement" anomaly
    run 1 found for запчасть. The pack rows carry single acute, so a
    grave-skewed table blamed CORRECT rows (экосистема/запчасть/
    автобиография/законопроект/налогообложение/нонконформист/робототехника
    class) with an off-by-one "violation".
    """
    t = nf(tok)
    ap = set()
    marks = 0
    for i, c in enumerate(t):
        if c in (ACUTE, '\u0300'):
            if c == ACUTE and i >= 1:
                ap.add(i - marks)
            marks += 1
    base = t.replace(ACUTE, '').replace('\u0300', '').lower()
    return base, frozenset(ap)


# Zalizniak convention: one token carrying two acutes lists two admissible
# stresses (tóтчас//тотча́с). Register each as its own placement as well.
def placement_variants(ap):
    return [ap] + [frozenset({p}) for p in sorted(ap)] if len(ap) > 1 else [ap]


def lexeme_variants(an, head_base, lemma):
    """FIX-M3-CONTENT-RU-002: does dictionary head `head_base` belong to the
    SAME taught lexeme (plural-tantum / gender-pair inflection classes:
    гонки<->гонка, прения<->прение, родословная<->родословный)?

    Deliberately narrow. Accepted only when the head parses as a plain
    NOUN/ADJF form of `lemma` AND `lemma` is itself a plain NOUN/ADJF lemma.
    This keeps the gate's core доро́гой class dead: `дорога` DOES parse as the
    short-adjective homograph ADJS of дорогой, and `устав` as the converb
    (GRND) of устать and `сдержанный` as the participle (PRTF) of сдержать —
    those part-of-speech shifts are exactly the wrong-lexeme stresses this
    gate exists to catch, so PRTF/GRND/ADJS bridges are refused."""
    try:
        # RUN 2: the lemma gate must be `some NOUN/ADJF parse`, not top-parse:
        # `пеня` top-parses as the пенить gerund, so the plural-tantum pair
        # пе́ни<->пеня (dictionary `1-2/пе́ни мн. _от_ ж` — штраф) was refused.
        # The real constraint is the head loop below (normal_form == lemma
        # with POS NOUN/ADJF), which keeps the доро́гой/устав/сдержанный
        # classes refused: those heads never parse back to the taught lemma.
        if not any(p.tag.POS in ('NOUN', 'ADJF') for p in an.parse(lemma)):
            return set()
        return {p.normal_form.lower()
                for p in an.parse(head_base)
                if p.normal_form.lower() == lemma and p.tag.POS in ('NOUN', 'ADJF')}
    except Exception:
        return set()


def build_table(checkout_dir, out_path):
    surface = {}
    ph = {}  # placement_heads: base -> "p1,p2" -> sorted head bases
    heads = {}
    files = sorted(os.path.join(checkout_dir, d, f)
                   for d in ('Нарицательные', 'Глаголы')
                   for f in os.listdir(os.path.join(checkout_dir, d)) if f.endswith('.txt'))
    files.append(os.path.join(checkout_dir, 'Собственные.txt'))
    lines = 0
    for fp in files:
        for line in open(fp, encoding='utf-8'):
            line = nf(line.strip())
            if not line:
                continue
            lines += 1
            # FIX-M3-CONTENT-RU-002 RUN 2: homograph numbering comes in two
            # shapes — `2/среда` AND range heads `1-2/па́па`, `1-3/по́лка`
            # (~560 lines). The old `(?:\d+/\d*/?)?` matched neither hyphen
            # form, so those heads parsed as head=None and their stressed
            # surfaces registered under NO head — check_reading then blamed
            # correct readings for placements quoted only by neighbours
            # (па́па -> ['папка'], the same shape as run 1's `1/сло́во` bug).
            _num = re.match(r'(?:\d+(?:-\d+)?/)?', line)
            m = TOK.match(line, _num.end() if _num else 0)
            # FIX-M3-CONTENT-RU-002: numbered homographs (`1/сло́во с 1c`)
            # failed TOK.match at the digit, leaving head=None so the entry's
            # stressed forms registered under NO head — check_reading then
            # blamed innocent tokens for placements attested only under
            # unrelated entries that merely quote them (сло́во -> ['полк']).
            head = split_accent(m.group(0))[0] if m else None
            if head:
                heads[head] = heads.get(head, 0) + 1
            for tok in TOK.findall(line):
                base, ap = split_accent(tok)
                if not base or not ap:
                    continue
                for pv in placement_variants(ap):
                    surface.setdefault(base, set()).add(pv)
                    if head:
                        ph.setdefault(base, {}).setdefault(
                            ','.join(map(str, sorted(pv))), set()).add(head)
    data = {'format': 'ru-stress-paradigm-v1b',
            'source': 'Zalizniak-2010 grammatical dict (github gramdict/zalizniak-2010, checkout c39322c)',
            'license_posture': 'dictionary-derived data; licenses marked for human review, same posture as scripts/build-morphology-table.py',
            'lines': lines,
            'positions': {b: sorted(sorted(s) for s in sset) for b, sset in surface.items()},
            'placement_heads': {b: {k: sorted(v) for k, v in m.items()} for b, m in ph.items()},
            'heads': sorted(heads)}
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with gzip.open(out_path, 'wt', encoding='utf-8') as fh:
        json.dump(data, fh, ensure_ascii=False, separators=(',', ':'))
    print(f'wrote {out_path}: {len(surface)} surfaces, {len(heads)} heads, {lines} dict lines')


def load_verified(path=VERIFIED):
    """FIX-M3-CONTENT-RU-002 RUN 3: curated verified-placement sidecar ->
    {(base, placement-key): {'lemma': str|'*', 'row': dict}}.

    Keyed by the SAME metric as the table (split_accent on the sidecar token),
    so no hand-computed indices enter the file. Optional file: absent -> {}."""
    out = {}
    if not os.path.exists(path):
        return out
    for line in open(path, encoding='utf-8'):
        if not line.strip():
            continue
        r = json.loads(line)
        base, ap = split_accent(r['token'])
        if not base or not ap:
            raise ValueError(f'ru-stress-verified row without stress: {r}')
        for src in ('source', 'url', 'checked_at'):
            if not r.get(src):
                raise ValueError(f'ru-stress-verified row missing {src} (M4-D-012): {r}')
        key = (base, ','.join(map(str, sorted(ap))))
        out[key] = {'lemma': r.get('lemma', '*'), 'row': r}
    return out


def verified_hit(vmap, base, ap, lemma):
    """Sidecar licence for (base, placement).

    `lemma` is the taught lexeme in the reading path and None in the token
    path. A row-scoped lemma licences ONLY its exact taught lexeme — so a
    wrong-lexeme reading of the same surface stays a VIOLATION — and can never
    fire from the token path where the lexeme is unknown."""
    hit = vmap.get((base, ','.join(map(str, sorted(ap)))))
    if hit is None:
        return None
    lm = hit['lemma']
    if lm != '*' and (lemma is None or lm != lemma):
        return None
    return hit


def unverifiable_verb(p):
    """Verb PERSONAL forms are the one class this source cannot adjudicate.
    Zalizniak encodes them by stress class and never prints them as stressed
    surfaces, so `positions` for a personal-form base is either silent or — the
    dangerous shape — belongs to a DIFFERENT lexeme that merely shares the
    string (`стоит` prints only the cost verb сто́ит [[3]], never standing
    стои́т [[4]]). Exposed at module level so --explain and the gate share one
    rule (AUDIT-RU-STRESS-TABLE-001)."""
    t = p.tag
    for g in ('INFN', 'PRTF', 'GRND', 'IMPR', 'IMPER'):
        try:
            if g in t:
                return False
        except ValueError:
            pass
    return 'VERB' in t


def explain(tok, lemma=None, table=None, vmap=None, an=None):
    """--explain: the gate's OWN adjudication of one token, so a print cannot be
    misread as a dictionary verdict (AUDIT-RU-STRESS-TABLE-001).

    The pass-2 review helper printed `table_placements_for_base` only, and a
    lane that read a mismatch as "content wrong" manufactured fix claims
    (2 of the 16 month-12 claims, both on `стои́т`). This prints the same
    fields PLUS the verdict class the gate itself would file, and a boolean
    that says whether the print may be used as correction evidence at all.

    `lemma` is the taught lexeme when the caller knows it (lexicon reading
    path); None means the token path, where a lemma-scoped sidecar licence
    cannot fire. `an` is an optional pymorphy MorphAnalyzer; without one the
    verb-personal-form class is reported as undetermined and the caller is
    told to re-run under the repo venv.
    """
    surface, heads, ph = table if table is not None else load_table()
    vmap = load_verified() if vmap is None else vmap
    base, ap = split_accent(tok)
    out = {
        'surface': tok, 'base': base,
        'claimed_placements': sorted(ap),
        'table_placements_for_base': sorted(sorted(m) for m in surface.get(base, set())),
        'in_heads': base in heads,
        'placement_convention': ('1-based CHARACTER index of the accented letter in the '
                                 'accent-stripped base (по́лка=[2], сто́ит=[3], стои́т=[4])'),
    }
    if an is None:
        try:
            import pymorphy3
            an = pymorphy3.MorphAnalyzer()
        except ImportError:
            an = None
            out['pymorphy_unavailable'] = True
    if an is not None:
        ps = an.parse(base)
        if ps:
            out['top_parse'] = {'normal_form': ps[0].normal_form.lower(),
                                'tag': ps[0].tag.cyr_repr}
            out['verb_personal_form'] = unverifiable_verb(ps[0])
    hit = verified_hit(vmap, base, ap, lemma) if ap else None
    if hit:
        out['sidecar_row'] = hit['row']

    if not ap:
        out['verdict'] = 'NO_ACCENT_MARKED'
        out['usable_as_correction_evidence'] = False
        out['advice'] = ('the token carries no combining acute, so it claims no stress — '
                         'nothing to check')
    elif hit:
        out['verdict'] = 'SIDEWAY_LICENSED'
        out['usable_as_correction_evidence'] = False
        out['advice'] = ('this placement has an externally-cited row in '
                         'scripts/data/ru-stress-verified.jsonl (quote its source/url); the '
                         'vendored table does not attest it and may not contradict it')
    elif not out['table_placements_for_base']:
        out['verdict'] = 'NOT_IN_TABLE'
        out['usable_as_correction_evidence'] = False
        out['advice'] = ('the table has no surface for this base and cannot corroborate '
                         'either way; cite a dictionary quote (gramota.ru / ru.wiktionary) '
                         'or leave the row alone')
    elif frozenset(ap) in surface[base]:
        out['verdict'] = 'CORROBORATED'
        out['usable_as_correction_evidence'] = False
        out['advice'] = ('the table attests the served placement itself — there is no '
                         'stress defect to file here')
    elif out.get('verb_personal_form'):
        out['verdict'] = 'UNVERIFIABLE_VERB_PERSONAL_FORM'
        out['usable_as_correction_evidence'] = False
        out['advice'] = ('Zalizniak never prints verb personal forms as surfaces: the '
                         'printed placement belongs to a different lexeme or class, not to '
                         'this form. Never file a fix from this print; cite a dictionary '
                         'paradigm for the exact form, or leave it')
    else:
        out['verdict'] = 'TABLE_CONTRADICTS'
        out['usable_as_correction_evidence'] = True
        out['advice'] = ('this is the gate VIOLATION class, but the table is SURFACE-scoped, '
                         'not form-scoped (it may hold another case/number of the same '
                         'lexeme or a homograph/proper noun): attach a dictionary quote for '
                         'the exact form and taught lemma before filing a fix')
    return out


def load_table():
    with gzip.open(TABLE, 'rt', encoding='utf-8') as fh:
        d = json.load(fh)
    return ({b: {frozenset(s) for s in sset} for b, sset in d['positions'].items()},
            set(d['heads']), d['placement_heads'])


def check(venv_python_note='run under the repo venv: .venv/bin/python'):
    import pymorphy3
    surface, heads, ph = load_table()
    vmap = load_verified()
    an = pymorphy3.MorphAnalyzer()

    def top_parse(base):
        ps = an.parse(base)
        return ps[0] if ps else None

    # unverifiable_verb lives at module level (AUDIT-RU-STRESS-TABLE-001) so the
    # gate and --explain can never drift apart on the verb-personal-form class.
    allow = {}
    if os.path.exists(ALLOW):
        for line in open(ALLOW, encoding='utf-8'):
            if line.strip():
                r = json.loads(line)
                # FIX-M3-CONTENT-RU-002: class-A token strings embed the
                # place_heads rendering, which shifts when the table is
                # rebuilt; match on the bare token so a re-rendered existing
                # violation is not misread as a new one.
                key_tok = re.sub(r' \(placement attested only under \[.*\], taught lexeme \'.*\'\)$',
                                 '', r['token'])
                allow[(r['where'].split(' ')[0], key_tok)] = r

    findings = []

    _lexvar = {}

    def lexvar_cached(head_base, lemma):
        key = (head_base, lemma)
        if key not in _lexvar:
            _lexvar[key] = lexeme_variants(an, head_base, lemma)
        return _lexvar[key]

    def check_token(where, tok):
        base, ap = split_accent(tok)
        if not ap or not base:
            return
        if any(not ('а' <= c <= 'я' or c == 'ё' or c == '-') for c in base):
            return
        sset = surface.get(base)
        if sset is None:
            p = top_parse(base)
            if p is not None and (unverifiable_verb(p) or p.normal_form.lower() in heads):
                findings.append(('UNVERIFIED', where, tok))
            elif p is not None:
                findings.append(('UNVERIFIED', where, tok))
            else:
                findings.append(('UNKNOWN', where, tok))
            return
        if ap in sset:
            findings.append(('SUPPORTED', where, tok))
            return
        p = top_parse(base)
        if p is not None and unverifiable_verb(p):
            findings.append(('UNVERIFIED', where, tok))
            return
        if verified_hit(vmap, base, ap, None):
            # RUN 3: externally-cited placement the table cannot attest
            # (variant head, phrase stress, comparative dispute) — reported as
            # its own class, never folded into SUPPORTED.
            findings.append(('VERIFIED', where, tok))
            return
        findings.append(('VIOLATION', where, tok))

    def check_reading(where, tok, lemma):
        base, ap = split_accent(tok)
        if not ap or not base:
            return
        sset = surface.get(base)
        key = ','.join(map(str, sorted(ap)))
        if sset is None or ap not in sset:
            check_token(where, tok)
            return
        place_heads = ph.get(base, {}).get(key) or []
        if lemma is not None and place_heads and lemma not in place_heads \
                and not any(lemma in lexvar_cached(h, lemma) for h in place_heads):
            if verified_hit(vmap, base, ap, lemma):
                # RUN 3: taught lexeme externally confirmed for this placement
                # (paradigm-class plurals, predicatives, variant heads) — a
                # distinct class, and only ever for the sidecar's exact lemma.
                findings.append(('VERIFIED', where, f'{tok} [lemma {lemma!r}]'))
                return
            findings.append(('VIOLATION', where, f'{tok} (placement attested only under {place_heads}, taught lexeme {lemma!r})'))
        elif len(sset) > 1:
            # homograph head pair (e.g. писа́ть vs пи́сать): taught-lexeme
            # disambiguation is not mechanical here -> reviewer queue
            findings.append(('SUSPECT', where, tok))
        else:
            findings.append(('SUPPORTED', where, tok))

    def lexeme_primary_lemma(entry):
        forms = entry.get('forms') or []
        prim = next((f['text'] for f in forms if f.get('is_primary')), forms[0]['text'] if forms else None)
        if not prim:
            return None
        pb, _ = split_accent(prim)
        p = top_parse(pb)
        return p.normal_form.lower() if p else None

    import glob
    for f in sorted(glob.glob(os.path.join(PACK, 'lexicon', '*.jsonl'))):
        for ln, line in enumerate(open(f, encoding='utf-8'), 1):
            if not line.strip():
                continue
            d = json.loads(line)
            lh = lexeme_primary_lemma(d)
            for r in d.get('readings', []):
                if r.get('script') not in (None, 'cyrillic'):
                    continue
                check_reading(f'{os.path.basename(f)}:{ln} {d["id"]}', r['text'], lh)
    for f in sorted(glob.glob(os.path.join(PACK, 'sentences', '*.jsonl'))):
        for ln, line in enumerate(open(f, encoding='utf-8'), 1):
            if not line.strip():
                continue
            d = json.loads(line)
            toks = TOK.findall(d.get('text', ''))
            for ct in d.get('cloze_targets', []):
                toks += TOK.findall(ct)
            for tok in toks:
                check_token(f'{os.path.basename(f)}:{ln} {d["id"]}', tok)
    for f in sorted(glob.glob(os.path.join(PACK, 'stories', '*.yaml'))):
        for ln, line in enumerate(open(f, encoding='utf-8'), 1):
            if line.startswith('title:'):
                for tok in TOK.findall(line):
                    check_token(f'{os.path.basename(f)}:{ln}', tok)
    for name in ('labels.jsonl', 'words.jsonl'):
        f = os.path.join(PACK, 'media', name)
        if not os.path.exists(f):
            continue
        for ln, line in enumerate(open(f, encoding='utf-8'), 1):
            if not line.strip():
                continue
            d = json.loads(line)
            toks = [t.get('t', '') for t in d.get('tokens', [])] + [w.get('w', '') for w in d.get('words', [])]
            for tok in toks:
                for t2 in TOK.findall(tok):
                    check_token(f'media/{name}:{ln} {d["id"]}', t2)

    from collections import Counter
    counts = Counter(s for s, *_ in findings)
    print(f'tokens checked: {len(findings)}  {dict(counts)}')
    hard = [row for row in findings if row[0] == 'VIOLATION']
    fresh = [row for row in hard
             if (row[1].split(' ')[0],
                 re.sub(r' \(placement attested only under \[.*\], taught lexeme \'.*\'\)$', '', row[2]))
             not in allow]
    for row in fresh:
        print('VIOLATION', row[1], '|', repr(row[2]))
    if EMIT.get('allowlist'):
        with open(EMIT['allowlist'], 'w', encoding='utf-8') as fh:
            for row in hard:
                fh.write(json.dumps({'where': row[1].split(' ')[0], 'token': row[2],
                                     'note': 'pre-existing candidate wrong stress (FIX-M3-CONTENT-RU-001 sweep); pending human verification + fix in follow-up lane'}, ensure_ascii=False) + '\n')
        print('wrote allowlist template:', EMIT['allowlist'])
    if fresh:
        print(f'{len(fresh)} new violations (allowlisted: {len(hard) - len(fresh)})')
        return 1
    print(f'gate OK: 0 new violations ({len(hard)} allowlisted)')
    return 0


EMIT = {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--emit-allowlist', help='write a fresh allowlist template covering all current hard violations')
    ap.add_argument('--build-table', action='store_true')
    ap.add_argument('--checkout')
    ap.add_argument('--out', default=TABLE)
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--explain', metavar='TOKEN',
                    help="adjudicate ONE stress-marked token and print the gate's own "
                         "verdict class (AUDIT-RU-STRESS-TABLE-001). A raw "
                         "table_placements_for_base print is corroboration evidence, "
                         "never a dictionary verdict — use this instead.")
    ap.add_argument('--lemma', help='taught lexeme for --explain (lexicon reading path)')
    a = ap.parse_args()
    if a.build_table:
        build_table(a.checkout, a.out)
        return 0
    if a.explain:
        print(json.dumps(explain(a.explain, lemma=a.lemma), ensure_ascii=False, indent=1))
        return 0
    if a.emit_allowlist:
        EMIT['allowlist'] = a.emit_allowlist
    if a.check:
        return check()
    ap.print_help()
    return 2


if __name__ == '__main__':
    sys.exit(main())
