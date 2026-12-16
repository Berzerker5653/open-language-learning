#!/usr/bin/env python3
"""FIX-RU-SUP4-BRUISE-FORMS-001 sweep — homograph paradigm contamination census.

Scans every languages/ru-RU/lexicon/*.jsonl row that carries more than one
surface in forms[] and answers two questions per row:

  A. GENERATOR REPLAY — reproduce scripts/derive-ru-forms.py's parse selection
     (top dictionary-attested parse of the primary surface, whole lexeme kept).
     Does that parse's POS class contradict the row's declared
     part_of_speech, and if so is there any POS-compatible dictionary parse of
     the primary surface? Those rows are the re-contamination risk set: a
     future --write run would append the wrong lexeme to them.
  B. SYMPTOM — for every non-primary surface actually stored in the row, does
     ANY dictionary-attested parse have a POS compatible with the declared
     part_of_speech? A surface with none cannot belong to the taught lexeme's
     paradigm (the bruise row's ушибившая/ушибут class).

Direction split for B: noun row carrying verb-only surfaces, verb row carrying
noun-only surfaces, other declared POS carrying foreign-paradigm surfaces.

POS_CLASS_COMPAT mirrors the guard added to scripts/derive-ru-forms.py by this
card, so the sweep and the guard measure the same thing.

Usage:
    .venv-py312/bin/python sweep_pos_forms.py            # summary to stdout
    .venv-py312/bin/python sweep_pos_forms.py --json OUT # full detail to OUT
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys

ACUTE = chr(0x301)  # U+0301 COMBINING ACUTE ACCENT (built, never a literal)
ROOT = "/home/hunter/.hermes/cache/scratch/prtf-wt"  # ROOT override: measure THIS worktree (attributable to one lane)
LEXICON_GLOB = os.path.join(ROOT, "languages", "ru-RU", "lexicon", "*.jsonl")

# Declared lexicon part_of_speech -> pymorphy3 POS classes whose lexeme can
# legitimately supply that row's surfaces. Deliberately generous on the
# same-word classes (comparatives COMP and short participles PRTS are real
# paradigm members, not contamination) and conservative where the pack's own
# taxonomy is noisy (adverb excludes GRND: the adverb-labeled hits below are
# nouns wearing the wrong label, see the evidence write-up).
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
    # phrase / other / unset -> no guard (multiword or unclassifiable rows)
}
VERBISH = {"VERB", "INFN", "PRTF", "PRTS", "GRND"}
NOUNISH = {"NOUN"}


def norm(text: str) -> str:
    return "".join(c for c in text if not c.isspace() and c != ACUTE).lower()


def primary_text(entry):
    for f in entry.get("forms") or []:
        if f.get("is_primary") is True and f.get("text"):
            return f["text"]
    forms = entry.get("forms") or []
    return forms[0].get("text") if forms else None


def single_cyrillic_token(text):
    if not text or " " in text or not text.strip():
        return False
    for ch in text:
        o = ord(ch)
        # U+0400-U+04FF Cyrillic block (includes ё U+0451), U+0301 acute, hyphen
        if not (0x400 <= o <= 0x4FF or o == 0x451 or o == 0x301 or ch == "-"):
            return False
    return True


def dict_parses(morph, surface):
    """(POS, parse) for every dictionary-attested parse (predictive refused)."""
    out = []
    for p in morph.parse(surface.replace(ACUTE, "")):
        if type(p.methods_stack[0][0]).__name__ != "DictionaryAnalyzer":
            continue
        pos = getattr(p.tag, "POS", None)
        out.append((str(pos) if pos is not None else None, p))
    return out


def main() -> int:
    from pymorphy3 import MorphAnalyzer

    ap = argparse.ArgumentParser()
    ap.add_argument("--json", dest="json_out")
    args = ap.parse_args()

    morph = MorphAnalyzer()
    stats = {
        "rows_total": 0,
        "rows_multi_form": 0,
        "A_top_parse_pos_mismatch": 0,
        "A_mismatch_and_no_compatible_parse": 0,
        "B_rows_with_pos_impossible_surface": 0,
        "B_noun_rows_with_verb_only_surfaces": 0,
        "B_verb_rows_with_noun_only_surfaces": 0,
        "B_other_pos_foreign_surfaces": 0,
        "B_impossible_surface_count": 0,
    }
    findings = []

    for path in sorted(glob.glob(LEXICON_GLOB)):
        rel = os.path.relpath(path, ROOT)
        with open(path, encoding="utf-8") as fh:
            for lineno, line in enumerate(fh, 1):
                line = line.strip()
                if not line:
                    continue
                entry = json.loads(line)
                stats["rows_total"] += 1
                forms = entry.get("forms") or []
                if len(forms) <= 1:
                    continue
                stats["rows_multi_form"] += 1
                pos = entry.get("part_of_speech", "")
                allowed = POS_CLASS_COMPAT.get(pos)
                primary = primary_text(entry)
                key = (primary or "").replace(ACUTE, "")

                top_pos = None
                compatible_parses = []
                if allowed is not None and single_cyrillic_token(key):
                    dp = dict_parses(morph, key)
                    if dp:
                        top_pos = dp[0][0]
                        compatible_parses = [
                            p for p_pos, p in dp if p_pos in allowed
                        ]
                        if top_pos not in allowed:
                            stats["A_top_parse_pos_mismatch"] += 1
                            if not compatible_parses:
                                stats["A_mismatch_and_no_compatible_parse"] += 1

                bad = []
                for f in forms:
                    if f.get("is_primary") is True:
                        continue
                    t = f.get("text") or ""
                    if allowed is None or not single_cyrillic_token(t):
                        continue
                    dp = dict_parses(morph, t)
                    if not dp:
                        continue
                    poses = {p for p, _ in dp if p}
                    if not (poses & allowed):
                        bad.append(
                            {
                                "surface": t,
                                "poses": sorted(poses),
                                "verb_only": bool(poses) and poses <= VERBISH,
                                "noun_only": bool(poses) and poses <= NOUNISH,
                            }
                        )
                if bad:
                    stats["B_rows_with_pos_impossible_surface"] += 1
                    stats["B_impossible_surface_count"] += len(bad)
                    bp = {p for b in bad for p in b["poses"]}
                    if pos == "noun" and all(b["verb_only"] for b in bad):
                        direction = "noun_row_with_verb_paradigm"
                        stats["B_noun_rows_with_verb_only_surfaces"] += 1
                    elif pos == "verb" and all(b["noun_only"] for b in bad):
                        direction = "verb_row_with_noun_paradigm"
                        stats["B_verb_rows_with_noun_only_surfaces"] += 1
                    else:
                        direction = "other_pos_foreign_surfaces"
                        stats["B_other_pos_foreign_surfaces"] += 1
                    findings.append(
                        {
                            "direction": direction,
                            "file": rel,
                            "line": lineno,
                            "id": entry.get("id"),
                            "declared_pos": pos,
                            "primary": primary,
                            "gloss_en": (entry.get("glosses") or {}).get("en-US"),
                            "readings": [r.get("text") for r in entry.get("readings", [])],
                            "n_forms": len(forms),
                            "n_impossible": len(bad),
                            "impossible_sample": [b["surface"] for b in bad[:12]],
                            "impossible_poses": sorted(bp),
                            "top_parse_pos": top_pos,
                            "primary_has_compatible_parse": bool(compatible_parses),
                        }
                    )

    detail = {"stats": stats, "findings": findings}
    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as fh:
            json.dump(detail, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    for f in sorted(
        findings, key=lambda x: (x["direction"], x["file"], x["line"])
    ):
        print(
            f"  [{f['direction']}] {f['file']}:{f['line']} {f['id']} "
            f"pos={f['declared_pos']} primary={f['primary']!r} "
            f"gloss={f['gloss_en']} n_forms={f['n_forms']} "
            f"impossible={f['n_impossible']} top_parse_pos={f['top_parse_pos']} "
            f"sample={f['impossible_sample'][:6]}"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
