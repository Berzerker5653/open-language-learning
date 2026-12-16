#!/usr/bin/env python3
"""FIX-RU-SUP4-BRUISE-FORMS-001 — enumerate every row the derive-ru-forms.py
POS guard now refuses, so the follow-up cards carry exact targets.

Usage: .venv-py312/bin/python enumerate_refusals.py [--json OUT]
"""
from __future__ import annotations

import argparse
import glob
import importlib.util
import json
import os
import sys

ROOT = "/home/hunter/game-dev/LTS"
LEXICON_GLOB = os.path.join(ROOT, "languages/ru-RU/lexicon/*.jsonl")


def main() -> int:
    from pymorphy3 import MorphAnalyzer

    ap = argparse.ArgumentParser()
    ap.add_argument("--json", dest="json_out")
    args = ap.parse_args()

    spec = importlib.util.spec_from_file_location(
        "derive_ru_forms", os.path.join(ROOT, "scripts", "derive-ru-forms.py")
    )
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    morph = MorphAnalyzer()
    rows = []
    for path in sorted(glob.glob(LEXICON_GLOB)):
        rel = os.path.relpath(path, ROOT)
        with open(path, encoding="utf-8") as fh:
            for lineno, line in enumerate(fh, 1):
                line = line.strip()
                if not line:
                    continue
                entry = json.loads(line)
                added, reason = mod.derive(morph, entry)
                if not reason.startswith("pos-mismatch"):
                    continue
                primary = mod.primary_text(entry)
                rows.append(
                    {
                        "file": rel,
                        "line": lineno,
                        "id": entry.get("id"),
                        "declared_pos": entry.get("part_of_speech"),
                        "primary": primary,
                        "gloss_en": (entry.get("glosses") or {}).get("en-US"),
                        "n_forms": len(entry.get("forms") or []),
                        "refused_top_parse_pos": reason.split(":", 1)[1],
                        "added_n": len(added),
                    }
                )
    rows.sort(key=lambda r: (r["refused_top_parse_pos"], r["file"], r["line"]))
    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as fh:
            json.dump(rows, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
    print(json.dumps({"refused_rows": len(rows)}, ensure_ascii=False))
    for r in rows:
        print(
            f"  [{r['refused_top_parse_pos']}] {r['file']}:{r['line']} {r['id']} "
            f"pos={r['declared_pos']} primary={r['primary']!r} "
            f"n_forms={r['n_forms']} gloss={r['gloss_en']}"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
