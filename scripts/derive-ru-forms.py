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

Usage:
    .venv/bin/python scripts/derive-ru-forms.py --write   # regenerate forms[]
    .venv/bin/python scripts/derive-ru-forms.py --check   # exit 1 on drift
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


def process(write: bool) -> tuple[dict, list[str]]:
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
    return stats, drift_files


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true", help="regenerate forms[]")
    mode.add_argument("--check", action="store_true", help="exit 1 if committed lexicon has drifted")
    args = ap.parse_args()

    stats, drift_files = process(write=args.write)
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    if args.check and drift_files:
        print("DRIFT in: " + ", ".join(os.path.relpath(p, ROOT) for p in drift_files), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
