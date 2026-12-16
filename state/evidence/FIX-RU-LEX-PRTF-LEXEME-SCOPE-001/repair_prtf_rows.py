#!/usr/bin/env python3
"""FIX-RU-LEX-PRTF-LEXEME-SCOPE-001 — one-time content repair for the 19
participle-adjective ru rows that credit their source verb's finite paradigm.

The policy lives in `scripts/derive-ru-forms.py` (module docstring +
LEXEME_SCOPE). This script APPLIES it to stored content: for every
`part_of_speech: adjective` row whose primary surface tops-parses as a
dictionary-attested PRTF, every non-primary surface that carries NO
dictionary-attested parse inside the adjective scope is removed from `forms[]`.

Single source of truth: the scope set and the parse doctrine are imported from
the generator, so the repair and the generator cannot disagree. The script also
PROVES they cannot disagree: a removed surface that the generator would want to
re-append (because it appears in the lexeme with an in-scope member POS) is a
hard failure. `derive-ru-forms.py --check` is the repo-level lock on the same
property.

Lines are re-serialized with the generator's own json settings, and the script
asserts the untouched round-trip is byte-identical first, so no unrelated bytes
move.

Usage:
    /home/hunter/game-dev/LTS/.venv-py312/bin/python repair_prtf_rows.py            # dry run
    /home/hunter/game-dev/LTS/.venv-py312/bin/python repair_prtf_rows.py --write    # apply
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

SPEC = importlib.util.spec_from_file_location(
    "derive_ru_forms",
    os.path.join(HERE, "..", "..", "..", "scripts", "derive-ru-forms.py"),
)
derive = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(derive)  # type: ignore[union-attr]

SCOPE = derive.LEXEME_SCOPE["adjective"]
ACUTE = derive.ACUTE

ADDENDUM = (
    " Participle-adjective surface scope 2026-12-16 "
    "(FIX-RU-LEX-PRTF-LEXEME-SCOPE-001): adjectival classes only "
    "(ADJF/ADJS/COMP/PRTF); the source verb's finite, infinitive, gerund "
    "and short-participle surfaces were removed from forms[]."
)


def dict_poses(morph, surface: str) -> list[str]:
    """POS of every dictionary-attested parse (predictive refused), as the
    generator's doctrine requires."""
    out = []
    for p in morph.parse(surface.replace(ACUTE, "")):
        if type(p.methods_stack[0][0]).__name__ != "DictionaryAnalyzer":
            continue
        pos = getattr(p.tag, "POS", None)
        if pos is not None:
            out.append(str(pos))
    return out


def main() -> int:
    from pymorphy3 import MorphAnalyzer

    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--json", dest="json_out")
    args = ap.parse_args()

    morph = MorphAnalyzer()
    report = {"scope": sorted(SCOPE), "rows": [], "totals": {}}
    removed_total = 0
    repaired = 0
    kept_total = 0
    targets = 0

    for path in sorted(derive.glob.glob(derive.LEXICON_GLOB)):
        rel = os.path.relpath(path, derive.ROOT)
        with open(path, encoding="utf-8") as fh:
            lines = fh.readlines()
        changed = False
        for idx, line in enumerate(lines, 1):
            if not line.strip():
                continue
            entry = json.loads(line)
            if entry.get("part_of_speech") != "adjective":
                continue
            forms = entry.get("forms") or []
            if len(forms) <= 1:
                continue
            primary = derive.primary_text(entry)
            if not primary or not derive.is_single_cyrillic_token(primary.replace(ACUTE, "")):
                continue
            parsed = morph.parse(primary.replace(ACUTE, ""))
            dict_parses = [
                p for p in parsed
                if type(p.methods_stack[0][0]).__name__ == "DictionaryAnalyzer"
            ]
            if not dict_parses:
                continue
            top = dict_parses[0]
            top_pos = getattr(top.tag, "POS", None)
            if top_pos is None or str(top_pos) != "PRTF":
                continue
            targets += 1

            # The headword is never a candidate for removal, whether or not the
            # row bothers to set is_primary (18 of these 19 rows do not).
            head = derive.primary_text(entry)
            kept: list[dict] = []
            removed: list[dict] = []
            for f in forms:
                if f.get("is_primary") is True or f.get("text") == head:
                    kept.append(f)
                    continue
                text = f.get("text") or ""
                poses = dict_poses(morph, text)
                if not poses or set(poses) & SCOPE:
                    kept.append(f)
                else:
                    removed.append({"surface": text, "poses": sorted(set(poses))})

            if not removed:
                continue

            # The lock: a surface the generator would re-append under the new
            # scope must never be removed, or content and generator disagree.
            lexeme_in_scope = {
                p.word for p in top.lexeme
                if getattr(p.tag, "POS", None) is not None
                and str(p.tag.POS) in SCOPE
            }
            reappend = [
                r["surface"] for r in removed if r["surface"] in lexeme_in_scope
            ]

            new_entry = dict(entry)
            new_entry["forms"] = kept
            notes = new_entry.get("notes", "")
            if ADDENDUM.strip() not in notes:
                new_entry["notes"] = notes + ADDENDUM

            # serialization safety: round-trip of the untouched entry must be
            # byte-identical, otherwise the edit would move unrelated bytes
            probe = json.dumps(entry, ensure_ascii=False) + "\n"
            if probe != line:
                raise SystemExit(
                    f"serialization mismatch on {rel}:{idx}; refusing to rewrite"
                )
            newline = json.dumps(new_entry, ensure_ascii=False) + "\n"
            lines[idx - 1] = newline
            changed = True
            repaired += 1
            removed_total += len(removed)
            kept_total += len(kept)
            report["rows"].append(
                {
                    "file": rel,
                    "line": idx,
                    "id": entry.get("id"),
                    "primary": primary,
                    "top_parse_pos": str(top_pos),
                    "n_forms_before": len(forms),
                    "n_forms_after": len(kept),
                    "n_removed": len(removed),
                    "removed": removed,
                    "reappend_would_break_drift": reappend,
                }
            )
            if reappend:
                raise SystemExit(
                    f"LOCK FAILURE {rel}:{idx}: generator would re-append "
                    f"{reappend} — scope filter and repair disagree"
                )
        if changed and args.write:
            with open(path, "w", encoding="utf-8") as fh:
                fh.writelines(lines)

    totals = report["totals"]
    totals["adjective_prtf_rows"] = targets
    totals["rows_repaired"] = repaired
    totals["surfaces_removed"] = removed_total
    totals["surfaces_kept"] = kept_total
    print(json.dumps(totals, indent=2))
    for r in report["rows"]:
        print(
            f"  {r['file']}:{r['line']} {r['id']} {r['primary']!r} "
            f"forms {r['n_forms_before']} -> {r['n_forms_after']} "
            f"(-{r['n_removed']})"
        )
    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as fh:
            json.dump(report, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
