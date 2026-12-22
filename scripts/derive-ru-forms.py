#!/usr/bin/env python3
"""FIX-WRITE-PRACTICE-FORMS-001 (review S-D1) — pre-generate ru lexicon forms[].

The free-writing usage chips and the typing/writing accepted-form matchers
(`used_targets`, `build_writing_tasks`) are forms-LIST-driven: an attempt
token credits a target only if it equals (normalized) a surface listed in
that entry's `forms[]`. Measured at HEAD before this lane, 0 of 4,071 RU
lexicon entries carried more than one form, so natural Russian inflections
(accusative «книгу», prepositional «доме») could never light a chip and were
additionally flagged "not in dictionary" — a learner-visible broken promise
(state/evidence/REVIEW-WRITE-PRACTICE-001/spec-verdict.md, S-D1).

This generator appends the dictionary-attested inflection paradigm of each
entry's primary form to its `forms[]`, reusing the pinned morphology
authorities the READER-FLOW-001 sidecar already trusts
(`scripts/build-morphology-table.py`):

    pymorphy3==2.0.6
    pymorphy3-dicts-ru==2.4.417150.4580142

Provenance posture (NEVER asserted as settled): the dictionary's word data
descends from OpenCorpora and the Zaliznyak grammar tables; the underlying
data licenses are marked for human review, same posture as the sidecar and
`scripts/build-grammar-labels.py`. Every touched entry carries the
derivation in its `notes` string, and entries stay `draft` — the
morphologically derived surfaces are unreviewed until a human pass.

Generation rules (deterministic):
  - the primary form is the is_primary entry or `forms[0]` (the RU pack's
    convention); its text is used as the parse key (U+0301 stripped);
  - single-token Cyrillic keys only — phrases, hyphenated multiword
    entries, and anything the parse key cannot normalize are skipped;
  - the top parse must be dictionary-attested (`DictionaryAnalyzer`) —
    pymorphy's predictive suffix model is refused, same gate as the sidecar;
  - the top parse's part of speech must be compatible with the row's declared
    `part_of_speech` (see POS_CLASS_COMPAT). A homograph surface can top-parse
    as the wrong lexeme — pymorphy3 2.0.6 ranks 'ушиб' (noun 'bruise' vs verb
    past masc of 'ушибить') as a 3-way score tie at 0.333333 and the verb wins
    the tie-break, which appended a whole verb paradigm to a NOUN row
    (ru.lex.sup4.wb05.bruise, fixed by FIX-RU-SUP4-BRUISE-FORMS-001). Such rows
    are now REFUSED (skip reason `pos-mismatch`): no paradigm beats no
    paradigm, and a wrong-POS paradigm teaches the learner surfaces that cannot
    occur for the taught word. Choosing a POS-compatible parse instead (and so
    deriving the *right* paradigm for these rows) is deliberately out of scope
    — it changes pack content row by row and belongs with the per-row
    adjudication recorded in state/evidence/FIX-RU-SUP4-BRUISE-FORMS-001/;
  - lexeme members are kept only inside the declared POS's surface scope (see
    LEXEME_SCOPE); a declared POS absent from that map keeps the whole lexeme
    paradigm (`Parse.lexeme`) as before. Surfaces whose normalization
    (lowercase, U+0301-stripped, NFC — mirroring the app's
    `normalize_writing_token`) equals an already-listed form's are skipped;
  - added surfaces are sorted (locale-independent codepoint order) so the
    output is deterministic and a re-run is idempotent.

Lexeme scope policy (FIX-RU-LEX-PRTF-LEXEME-SCOPE-001, board t_c8a4fd7d)
------------------------------------------------------------------------
A participle used as an adjective tops-parses as PRTF, which `POS_CLASS_COMPAT`
correctly accepts for an adjective row — but pymorphy3's `Parse.lexeme` for such
a participle spans the WHOLE source verb, so an unscoped append credited the
adjective card with the verb's finite paradigm: the взвешенный row ("balanced,
weighed") listed взвесил / взвесит / взвесить, the обвиняемый row ("defendant")
listed обвиняет / обвинять, and so on, 19 rows in total. That is not a homograph
tie (the parent card FIX-RU-SUP4-BRUISE-FORMS-001 fixed that class with the
`pos-mismatch` guard); it is a LEXEME SCOPE error, and the guard could not see
it because the lexeme itself, not the row's POS label, is what overreaches.

Policy DECIDED here: a `part_of_speech: adjective` row credits ADJECTIVAL
surfaces only — {ADJF, ADJS, COMP, PRTF}:

  - ADJF / PRTF: the full adjectival and full participial paradigm, which is
    what the row actually teaches, including the participle's own active
    past/present forms (взвесивший, обвиняющий) and every case/number/gender
    form of the taught surface (обвиняемого, взвешенную) — this is what keeps
    substantivised participles (обвиняемый "defendant") writable;
  - ADJS / COMP: short adjectives and comparatives (сдержан, примирим).

Excluded from an adjective row, even though they sit in the same lexeme:

  - VERB / INFN — finite verb forms and the infinitive (взвесил, гарантировать):
    surfaces of the source verb. The consumers (`used_targets`,
    `build_writing_tasks`) credit a written token to a card only when it equals
    a listed surface, so keeping them asserts "взвесил is a form of the word
    this card teaches" — a false claim about the taught lexeme, not a harmless
    bonus;
  - GRND — the gerund (взвесив, обязывая): an adverbial form of the verb, never
    an inflection of the adjective;
  - PRTS — the short participle (взвешена, обвиняема): the verb's passive
    voice paradigm. It is also outside the POS classes the repo's own census
    accepts for an adjective row (POS_CLASS_COMPAT["adjective"]), so scoping it
    out keeps generator, content and census agreeing on one rule.

Consequence measured by this card, and accepted: a learner who writes a
source-verb surface (взвесил) no longer lights the participle-adjective card.
If the pack wants that verb credited, the verb needs its own lexicon row —
which is what a lexicon is for (state/evidence/FIX-RU-LEX-PRTF-LEXEME-SCOPE-001/
write-up.md records the stranded-surface census).

Only touched lines are re-serialized; untouched lines keep their bytes.

Lexeme-walk widening — DESIGN DECISION (FIX-RU-LEX-GENERATOR-LEXEME-WALK-001,
board t_00449661)
-------------------------------------------------------------------------------
This card measured whether derive() may walk MORE than the top parse's lexeme
(a same-lemma widening: every dictionary parse of the primary surface whose
normal_form equals the top parse's). DECISION: the widening is REJECTED and
per-row adjudication stays the doctrine; the generator gains a READ-ONLY
REPORTING mode instead (`--report-lexeme-siblings`). Measured at this HEAD:
the class is 87 rows keyed by LEXEME IDENTITY (the parent census keyed by
(normal_form, POS) and so missed 41 same-POS rows — including ru.lex.shopping.
stoit and ru.lex.stories202611.pahnut themselves); the card's constraint set
(same-lemma walk + POS_CLASS_COMPAT + LEXEME_SCOPE) still projects +446
surfaces / 26 rows INCLUDING proven cross-word imports — pymorphy3's
dictionary merges paradigms under one normal_form (the stoit(tran) 42-surface
lexeme carries the standing verb's стоя*/стоят surfaces into a "costs" row;
pomeshaet/urezat/izmenit carry foreign -анн-/-ем- participle series), so no
POS-class or register filter can bound the walk, and the dictionary's own
parse-back is internally inconsistent (otkazyvat's passive series is cohesive,
izmenit's identical-shaped series is not). A cohesion guard blocks the blobs
but still projects +329 unadjudicated surfaces, and meaning-level homographs
(ru.lex.family.est, gloss "there is; have", credited the 58-surface EAT-verb
paradigm — dictionary-attested, POS-compatible, cohesion-clean) are invisible
to any morphological rule. Full measurement, the four guard stacks (V1/V2/
V3m/V3l), and the register-filter decision (belongs in generator doctrine for
any future widening — V2 reproduces the parent adjudication exactly, +0 on
pahnut and chto — but is NOT wired into --write) are recorded in
state/notes/FIX-RU-LEX-GENERATOR-LEXEME-WALK-001.md. The reporting mode is
the standing input for the next adjudication batch: per-row gloss, sibling
lexemes with surfaces, guarded-walk projections, register-withheld and
blob/foreign-member flags. --write and --check behavior is byte-identical.

Adjudication holdouts — per-row exclusions as DATA (FIX-RU-LEX-EST-SPLIT-001,
board t_24739c80)
--------------------------------------------------------------------------------
A meaning-level homograph is invisible to every morphological rule this generator
has. `ru.lex.family.est` (gloss "there is; have"; unit 036 teaches the possession
pattern) carries a primary surface the dictionary tops-parses as the EAT-verb
INFN (score 0.8929, DictionaryAnalyzer), so `derive()` re-derives the whole eat
paradigm onto it whatever POS_CLASS_COMPAT / LEXEME_SCOPE / cohesion says — the
exact class FIX-RU-LEX-GENERATOR-LEXEME-WALK-001 proved no automatic rule can
bound. Per-row adjudication moved those surfaces to `ru.lex.food.est` (gloss
"to eat"); an unmodified generator would undo that split on the next `--write`
and leave `--check` permanently red (measured: the shrunk row re-derives +57).
Because "an automatic walk must not be able to re-import surfaces adjudication
deliberately withheld" is the standing doctrine, the exclusion is recorded as
data in `scripts/data/derive-ru-forms-holdouts.jsonl`, one record per adjudicated
row: `{"id", "card", "verdict", "reason", "held": [surface, ...]}`.
  - `derive()` never proposes a held surface, so `--write` cannot resurrect it;
  - `--check` AND `--write` FAIL when a row lists one of its own held surfaces
    (a split that got undone), which makes the gate STRICTER than before: the
    record now pins the split;
  - rows with no holdout record are untouched — `--write`/`--check`/reporting
    behaviour is byte-identical for every other row.

Usage:
    .venv/bin/python scripts/derive-ru-forms.py --write   # regenerate forms[]
    .venv/bin/python scripts/derive-ru-forms.py --check   # exit 1 on drift
    .venv/bin/python scripts/derive-ru-forms.py --report-lexeme-siblings
        # read-only JSON report for the adjudication batch; never writes
        # (never gated on holdout violations either: an adjudication batch must
        #  be able to read the report while a split is mid-flight)
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import sys

ACUTE = "\u0301"

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEXICON_GLOB = os.path.join(ROOT, "languages", "ru-RU", "lexicon", "*.jsonl")

PROVENANCE = (
    " Inflected surface forms appended 2026-11-28 by "
    "scripts/derive-ru-forms.py from pymorphy3 2.0.6 + "
    "pymorphy3-dicts-ru 2.4.417150.4580142 (OpenCorpora/Zaliznyak "
    "tables; dictionary-attested lexeme paradigm only, predictive "
    "parses refused); morphologically derived, human review pending."
)

# Declared lexicon `part_of_speech` -> pymorphy3 POS classes whose lexeme may
# legitimately supply that row's surfaces. Classes are exactly pymorphy3's
# OpenCorpora PARTS_OF_SPEECH (pymorphy3/tagset.py): NOUN ADJF ADJS COMP VERB
# INFN PRTF PRTS GRND NUMR ADVB NPRO PRED PREP CONJ PRCL INTJ.
# FIX-RU-SUP4-BRUISE-FORMS-001 (board t_3fec2078): the guard that uses this map
# refuses a paradigm whose POS contradicts the row. The same surface under two
# lexemes (homograph) is exactly the contamination class, so the map is
# generous about same-word classes (a comparative COMP inside an adjective row
# and a short participle PRTS inside a verb row are ordinary paradigm members)
# and conservative about `adverb`, whose census hits were nouns and participles
# wearing the wrong label (state/evidence/FIX-RU-SUP4-BRUISE-FORMS-001/).
# A POS this map does not know (phrase/other/unset) stays unguarded.
POS_CLASS_COMPAT: dict[str, set[str]] = {
    "noun": {"NOUN"},
    "verb": {"VERB", "INFN", "PRTF", "PRTS", "GRND"},
    "adjective": {"ADJF", "ADJS", "COMP", "PRTF", "GRND"},
    "adverb": {"ADVB", "PRED"},
    "numeral": {"NUMR"},
    "pronoun": {"NPRO", "ADJF"},
    "preposition": {"PREP"},
    "conjunction": {"CONJ"},
    "particle": {"PRCL"},
    "interjection": {"INTJ"},
    "predicative": {"PRED", "ADVB"},
}


# Declared lexicon `part_of_speech` -> the pymorphy3 POS classes a lexeme
# MEMBER may itself parse as to be credited as one of that row's surfaces.
# FIX-RU-LEX-PRTF-LEXEME-SCOPE-001 (board t_c8a4fd7d): a participle's
# `Parse.lexeme` spans the whole source verb, so the POS_CLASS_COMPAT top-parse
# guard cannot stop a compatible participle from importing the verb's finite
# paradigm. This map scopes what a row may credit; it is deliberately NARROWER
# than POS_CLASS_COMPAT (which answers "may this lexeme supply the row at all"
# and stays untouched), and it is deliberately keyed by the same declared POS
# so the row, the generator and the census apply one rule. A declared POS
# absent here keeps the previous whole-lexeme behavior — no unadjudicated row
# changes content. See the module docstring for the full decision and its
# consequence for writing-practice credit.
LEXEME_SCOPE: dict[str, set[str]] = {
    "adjective": {"ADJF", "ADJS", "COMP", "PRTF"},
}

# FIX-RU-LEX-GENERATOR-LEXEME-WALK-001 (board t_00449661): the register
# grammemes the per-row adjudication withholds — the parent card
# (FIX-RU-LEX-FORMS-GAP-CLOSE-001) applied this filter by hand and banked
# every withheld surface. The lexeme-walk widening this card measured was
# REJECTED (module docstring + state/notes/FIX-RU-LEX-GENERATOR-LEXEME-
# WALK-001.md), so this constant feeds ONLY the read-only reporting mode's
# projections; no --write path consults it. The decision recorded there: the
# register filter belongs in generator doctrine for any FUTURE widening
# (measured: it reproduces the parent adjudication exactly — +0 on pahnut
# and chto), because an automatic walk must not be able to re-import
# surfaces adjudication deliberately withheld.
REGISTER_GRMEMES = ("Infr", "Slng", "Dist")


def norm(text: str) -> str:
    """Mirror the app's normalize_writing_token(Cyrillic): strip whitespace,
    strip U+0301, lowercase."""
    return "".join(
        c for c in text if not c.isspace() and c != ACUTE
    ).lower()


def is_single_cyrillic_token(text: str) -> bool:
    if not text or " " in text or not text.strip():
        return False
    for ch in text:
        if not ("\u0400" <= ch <= "\u04ff" or ch == "\u0451" or ch == ACUTE or ch == "-"):
            return False
    return True


# FIX-RU-LEX-EST-SPLIT-001 (board t_24739c80): adjudication holdouts as DATA.
# One record per adjudicated row in scripts/data/derive-ru-forms-holdouts.jsonl:
# {"id", "card", "verdict", "reason", "held": [surface, ...]}. See the module
# docstring for why no morphological rule can bound the ru.lex.family.est
# homograph class and why the record makes the gate STRICTER: derive() never
# proposes a held surface (so --write cannot resurrect adjudicated-away
# content), and --check/--write FAIL when a row lists one of its own held
# surfaces (a split that got undone). Rows without a record are untouched.
HOLDOUTS_PATH = os.path.join(ROOT, "scripts", "data",
                             "derive-ru-forms-holdouts.jsonl")

_holdouts_cache: dict[str, dict] | None = None


def holdouts() -> dict[str, dict]:
    """row id -> holdout record; a missing file simply means no holdouts."""
    global _holdouts_cache
    if _holdouts_cache is None:
        records: dict[str, dict] = {}
        try:
            with open(HOLDOUTS_PATH, encoding="utf-8") as fh:
                for line in fh:
                    if not line.strip():
                        continue
                    rec = json.loads(line)
                    records[rec["id"]] = rec
        except FileNotFoundError:
            pass
        _holdouts_cache = records
    return _holdouts_cache


def held_surfaces(row_id: str) -> set[str] | None:
    """Normalized held surfaces for one row, or None if the row has no
    holdout record (byte-identical behaviour for every such row)."""
    rec = holdouts().get(row_id or "")
    if rec is None:
        return None
    return {norm(s) for s in rec.get("held", [])}


def primary_text(entry: dict) -> str | None:
    forms = entry.get("forms") or []
    for f in forms:
        if f.get("is_primary") is True and f.get("text"):
            return f["text"]
    first = forms[0].get("text") if forms else None
    return first or None


def derive(morph, entry: dict) -> tuple[list[dict], str]:
    """Return (extra_form_objects, skipped_reason) for one entry."""
    primary = primary_text(entry)
    if primary is None:
        return [], "no-forms"
    key = primary.replace(ACUTE, "")
    if not is_single_cyrillic_token(key):
        return [], "phrase-or-unparsed"
    parsed = morph.parse(key)
    if not parsed:
        return [], "no-parse"
    top = parsed[0]
    if type(top.methods_stack[0][0]).__name__ != "DictionaryAnalyzer":
        return [], "predictive-only"
    # POS guard (FIX-RU-SUP4-BRUISE-FORMS-001): refuse a paradigm whose POS
    # contradicts the row's declared part of speech. See POS_CLASS_COMPAT.
    allowed = POS_CLASS_COMPAT.get(entry.get("part_of_speech") or "")
    top_pos = getattr(top.tag, "POS", None)
    if allowed is not None and top_pos is not None and str(top_pos) not in allowed:
        return [], f"pos-mismatch:{top_pos}"
    # Lexeme scope (FIX-RU-LEX-PRTF-LEXEME-SCOPE-001): within a compatible
    # lexeme, a member is credited only if its own parse sits in the declared
    # POS's surface scope. Unscoped POS keeps whole-lexeme behavior.
    scope = LEXEME_SCOPE.get(entry.get("part_of_speech") or "")
    # Adjudication holdout (FIX-RU-LEX-EST-SPLIT-001): surfaces that per-row
    # adjudication deliberately withheld are never re-proposed — an automatic
    # walk must not be able to re-import them. See HOLDOUTS_PATH.
    held = held_surfaces(entry.get("id") or "")
    seen = {norm(f.get("text", "")) for f in entry.get("forms", [])}
    added: list[dict] = []
    for p in top.lexeme:
        text = p.word
        if not text or not is_single_cyrillic_token(text):
            continue
        if scope is not None:
            member_pos = getattr(p.tag, "POS", None)
            if member_pos is None or str(member_pos) not in scope:
                continue
        n = norm(text)
        if not n or n in seen:
            continue
        if held is not None and n in held:
            continue
        seen.add(n)
        added.append({"text": text})
    added.sort(key=lambda f: f["text"])
    return added, ""


def rewrite(entry: dict, added: list[dict]) -> dict:
    entry = dict(entry)
    entry["forms"] = list(entry.get("forms", [])) + added
    notes = entry.get("notes", "")
    entry["notes"] = notes + PROVENANCE
    return entry


def process(write: bool) -> tuple[dict, list[str], list[str]]:
    from pymorphy3 import MorphAnalyzer

    morph = MorphAnalyzer()
    stats = {
        "entries": 0,
        "touched": 0,
        "added_forms": 0,
        "skipped": {},
        "multi_before": 0,
        "multi_after": 0,
    }
    drift_files: list[str] = []
    violations: list[str] = []
    for path in sorted(glob.glob(LEXICON_GLOB)):
        out_lines = []
        file_changed = False
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    out_lines.append(line)
                    continue
                entry = json.loads(line)
                stats["entries"] += 1
                # A row that lists one of its OWN holdout surfaces is an
                # undone split (FIX-RU-LEX-EST-SPLIT-001): gate it red in
                # --check AND --write, whatever else the row derives.
                held = held_surfaces(entry.get("id") or "")
                if held is not None:
                    rec = holdouts()[entry.get("id") or ""]
                    for f in entry.get("forms", []):
                        n = norm(f.get("text", ""))
                        if n and n in held:
                            violations.append(
                                f"{entry.get('id')}: lists holdout surface "
                                f"{f.get('text')!r} withheld by "
                                f"{rec.get('card', '?')} - an adjudicated "
                                "split was undone"
                            )
                was_multi = len(entry.get("forms", [])) > 1
                if was_multi:
                    stats["multi_before"] += 1
                added, reason = derive(morph, entry)
                if added:
                    new_entry = rewrite(entry, added)
                    stats["touched"] += 1
                    stats["added_forms"] += len(added)
                    stats["multi_after"] += 1
                    file_changed = True
                    out_lines.append(
                        json.dumps(new_entry, ensure_ascii=False) + "\n"
                    )
                else:
                    stats["skipped"][reason or "no-new-forms"] = (
                        stats["skipped"].get(reason or "no-new-forms", 0) + 1
                    )
                    if was_multi:
                        stats["multi_after"] += 1
                    out_lines.append(line)
        # multi_after counts include pre-existing multi-form entries kept as-is
        if write:
            if file_changed:
                with open(path, "w", encoding="utf-8") as fh:
                    fh.writelines(out_lines)
        else:
            with open(path, encoding="utf-8") as fh:
                if fh.read() != "".join(out_lines):
                    drift_files.append(path)
    return stats, drift_files, violations


def _dict_attested(parses) -> list:
    return [p for p in parses
            if type(p.methods_stack[0][0]).__name__ == "DictionaryAnalyzer"]


def _is_register_parse(p) -> bool:
    s = str(p.tag)
    return any(g in s for g in REGISTER_GRMEMES)


def _member_pos(p) -> str | None:
    pos = getattr(p.tag, "POS", None)
    return str(pos) if pos is not None else None


def _sorted_uniq(seq) -> list[str]:
    out: list[str] = []
    for s in seq:
        if s not in out:
            out.append(s)
    return sorted(out)


def report_lexeme_siblings() -> dict:
    """FIX-RU-LEX-GENERATOR-LEXEME-WALK-001 — READ-ONLY reporting mode.

    Flags every lexicon row whose primary surface's dictionary parses span
    more than one pymorphy3 lexeme sharing the top parse's normal_form, and
    projects what a same-lemma lexeme-walk widening of derive() would add
    under four guard stacks:

      V1  = same-lemma walk + POS_CLASS_COMPAT member filter + LEXEME_SCOPE
            (the widening card's stated constraint set);
      V2  = V1 + the adjudication register filter (REGISTER_GRMEMES withheld);
      V3m = V2 + member-level cohesion (a member whose own best dictionary
            parse has normal_form != the top parse's is dropped);
      V3l = V2 + lexeme-level cohesion (a sibling lexeme with ANY foreign
            member is excluded wholesale).

    Lexemes are keyed by IDENTITY (frozenset of member surfaces), not by
    (normal_form, POS) the way the parent census keyed them: same-POS
    paradigm fragments (aspect pairs, passive-participle series, the
    stoit(tran) blob) share one (normal_form, POS) key and are invisible to
    that definition. Rows whose top parse derive() REFUSES (pos-mismatch /
    predictive-only) are still reported, with a rescue_candidate flag when a
    sibling lexeme carries V2-compatible surfaces.

    This function never writes: it exists so the next adjudication batch
    works from a measured, per-row input list instead of re-deriving the
    class by hand. The widening itself was REJECTED — see the module
    docstring's design-decision section and
    state/notes/FIX-RU-LEX-GENERATOR-LEXEME-WALK-001.md.
    """
    from pymorphy3 import MorphAnalyzer

    morph = MorphAnalyzer()
    parse_cache: dict[str, list] = {}

    def parsed(word: str) -> list:
        if word not in parse_cache:
            parse_cache[word] = morph.parse(word)
        return parse_cache[word]

    def best_dict_parse(word: str):
        dicts = _dict_attested(parsed(word))
        return dicts[0] if dicts else None

    stats = {
        "rows_total": 0,
        "rows_unparsable_key": 0,
        "rows_no_dict_parse": 0,
        "rows_single_same_lemma_lexeme": 0,
        "rows_multi_same_lemma_lexemes": 0,
        "rows_multi_also_census_nfpos_keyed": 0,
        "rows_multi_identity_only": 0,
        "flagged_v1": 0,
        "flagged_v2": 0,
        "flagged_v3m": 0,
        "flagged_v3l": 0,
        "v1_surfaces": 0,
        "v2_surfaces": 0,
        "v3m_surfaces": 0,
        "v3l_surfaces": 0,
        "rows_with_blob_lexemes": 0,
        "rescue_candidates": 0,
        "register_withheld_surfaces": 0,
    }
    flagged: list[dict] = []

    for path in sorted(glob.glob(LEXICON_GLOB)):
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                entry = json.loads(line)
                stats["rows_total"] += 1
                primary = primary_text(entry)
                if primary is None:
                    stats["rows_no_dict_parse"] += 1
                    continue
                key = primary.replace(ACUTE, "")
                if not is_single_cyrillic_token(key):
                    stats["rows_unparsable_key"] += 1
                    continue
                dicts = _dict_attested(parsed(key))
                if not dicts:
                    stats["rows_no_dict_parse"] += 1
                    continue
                top = dicts[0]
                declared = entry.get("part_of_speech") or ""
                allowed = POS_CLASS_COMPAT.get(declared)
                scope = LEXEME_SCOPE.get(declared)
                top_pos = _member_pos(top)
                top_accepted = (allowed is None or top_pos is None
                                or top_pos in allowed)
                _added, reason = derive(morph, entry)
                cur_reason = reason or "no-new-forms"

                # group same-normal_form dictionary parses by lexeme IDENTITY
                groups: dict[frozenset, list] = {}
                for p in dicts:
                    if p.normal_form != top.normal_form:
                        continue
                    lid = frozenset(m.word for m in p.lexeme)
                    groups.setdefault(lid, []).append(p)
                top_lid = frozenset(m.word for m in top.lexeme)

                if len(groups) <= 1:
                    stats["rows_single_same_lemma_lexeme"] += 1
                    continue
                stats["rows_multi_same_lemma_lexemes"] += 1
                nfpos = {(p.normal_form, _member_pos(p)) for p in dicts
                         if p.normal_form == top.normal_form}
                census_keyed = len(nfpos) > 1
                if census_keyed:
                    stats["rows_multi_also_census_nfpos_keyed"] += 1
                else:
                    stats["rows_multi_identity_only"] += 1

                seen = {norm(f.get("text", ""))
                        for f in entry.get("forms", [])}
                lex_reports = []
                v1_all: list[str] = []
                v2_all: list[str] = []
                v3m_all: list[str] = []
                v3l_all: list[str] = []
                register_withheld: list[dict] = []
                blob_lexemes: list[dict] = []
                for lid, member_parses in sorted(
                        groups.items(), key=lambda kv: sorted(kv[0])):
                    rep = member_parses[0]
                    lex_v1: list[str] = []
                    lex_v2: list[str] = []
                    lex_foreign: list[dict] = []
                    for m in rep.lexeme:
                        w = m.word
                        if not w or not is_single_cyrillic_token(w):
                            continue
                        pos = _member_pos(m)
                        n = norm(w)
                        if not n or n in seen:
                            continue
                        if allowed is not None and (pos is None
                                                    or pos not in allowed):
                            continue
                        if scope is not None and (pos is None
                                                  or pos not in scope):
                            continue
                        lex_v1.append(n)
                        if _is_register_parse(m):
                            register_withheld.append(
                                {"surface": w, "pos": pos,
                                 "lexeme_is_top": lid == top_lid})
                            continue
                        lex_v2.append(n)
                        bp = best_dict_parse(w)
                        if (bp is not None
                                and bp.normal_form != top.normal_form):
                            lex_foreign.append({"surface": w,
                                                "normal_form": bp.normal_form})
                    foreign_set = {norm(f["surface"]) for f in lex_foreign}
                    lex_reports.append({
                        "is_top": lid == top_lid,
                        "size": len(lid),
                        "surfaces": sorted(lid),
                        "v2_surfaces": _sorted_uniq(lex_v2),
                        "foreign_members": lex_foreign,
                    })
                    v1_all.extend(lex_v1)
                    v2_all.extend(lex_v2)
                    v3m_all.extend([s for s in lex_v2 if s not in foreign_set])
                    if not lex_foreign:
                        v3l_all.extend(lex_v2)
                    else:
                        blob_lexemes.append({
                            "lexeme_is_top": lid == top_lid,
                            "size": len(lid),
                            "foreign_count": len(lex_foreign),
                            "foreign_members": lex_foreign,
                        })

                v1u = _sorted_uniq(v1_all)
                v2u = _sorted_uniq(v2_all)
                v3mu = _sorted_uniq(v3m_all)
                v3lu = _sorted_uniq(v3l_all)
                flagged.append({
                    "row": entry["id"],
                    "primary": primary,
                    "pos_declared": declared,
                    "glosses_en": (entry.get("glosses") or {}).get("en-US"),
                    "current_derive_reason": cur_reason,
                    "top_parse": {
                        "word": top.word,
                        "tag": str(top.tag),
                        "normal_form": top.normal_form,
                        "lexeme_size": len(top_lid),
                        "pos_accepted": top_accepted,
                    },
                    "n_same_lemma_lexemes_identity": len(groups),
                    "census_nfpos_keyed_multi": census_keyed,
                    "sibling_lexemes": lex_reports,
                    "v1_adds": v1u,
                    "v2_adds": v2u,
                    "v3m_adds": v3mu,
                    "v3l_adds": v3lu,
                    "register_withheld": register_withheld,
                    "blob_lexemes": blob_lexemes,
                    "rescue_candidate": (not top_accepted) and bool(v2u),
                })
                stats["flagged_v1"] += 1 if v1u else 0
                stats["flagged_v2"] += 1 if v2u else 0
                stats["flagged_v3m"] += 1 if v3mu else 0
                stats["flagged_v3l"] += 1 if v3lu else 0
                stats["v1_surfaces"] += len(v1u)
                stats["v2_surfaces"] += len(v2u)
                stats["v3m_surfaces"] += len(v3mu)
                stats["v3l_surfaces"] += len(v3lu)
                stats["rows_with_blob_lexemes"] += 1 if blob_lexemes else 0
                stats["rescue_candidates"] += \
                    1 if flagged[-1]["rescue_candidate"] else 0
                stats["register_withheld_surfaces"] += len(register_withheld)

    flagged.sort(key=lambda r: r["row"])
    return {
        "report": "lexeme-sibling report (read-only; FIX-RU-LEX-GENERATOR-"
                  "LEXEME-WALK-001)",
        "decision": "same-lemma lexeme-walk widening REJECTED; per-row "
                    "adjudication stays the doctrine; this report is the "
                    "standing input for the next adjudication batch. See "
                    "state/notes/FIX-RU-LEX-GENERATOR-LEXEME-WALK-001.md",
        "summary": stats,
        "rows": flagged,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true", help="regenerate forms[]")
    mode.add_argument("--check", action="store_true", help="exit 1 if committed lexicon has drifted")
    mode.add_argument("--report-lexeme-siblings", action="store_true",
                      help="read-only JSON report of same-lemma sibling-lexeme rows "
                           "(FIX-RU-LEX-GENERATOR-LEXEME-WALK-001); never writes")
    args = ap.parse_args()

    if args.report_lexeme_siblings:
        print(json.dumps(report_lexeme_siblings(), ensure_ascii=False, indent=1))
        return 0

    stats, drift_files, violations = process(write=args.write)
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    if violations:
        for v in violations:
            print("HOLDOUT VIOLATION: " + v, file=sys.stderr)
        return 1
    if args.check and drift_files:
        print("DRIFT in: " + ", ".join(os.path.relpath(p, ROOT) for p in drift_files), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
