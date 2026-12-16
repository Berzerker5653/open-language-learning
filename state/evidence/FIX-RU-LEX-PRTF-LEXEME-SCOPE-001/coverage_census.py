#!/usr/bin/env python3
"""FIX-RU-LEX-PRTF-LEXEME-SCOPE-001 — stranding census.

Removing a surface from a row takes away credit coverage. This measures what
actually got stranded: for every surface the HEAD lexicon credited anywhere in
the pack, is it still credited somewhere in the repaired lexicon, and is it used
in the pack's own learner text (sentences + stories)? A token that is both
newly-uncovered and used by the pack is a real regression and must be escalated
(a verb that deserves its own row), not silently absorbed.

Usage:
    /home/hunter/game-dev/LTS/.venv-py312/bin/python coverage_census.py
"""
from __future__ import annotations

import glob
import json
import os
import re
import subprocess
import sys

ROOT = "/home/hunter/.hermes/cache/scratch/prtf-wt"
ACUTE = chr(0x301)
LEX_GLOB = "languages/ru-RU/lexicon/*.jsonl"
TEXT_GLOBS = ["languages/ru-RU/sentences/*.jsonl", "languages/ru-RU/stories/*.jsonl"]
WORD = re.compile(r"[\u0400-\u04ff\u0451]+")


def norm(t: str) -> str:
    return "".join(c for c in t if not c.isspace() and c != ACUTE).lower()


def surfaces_from_lines(lines) -> set[str]:
    out = set()
    for line in lines:
        line = line.strip()
        if not line:
            continue
        e = json.loads(line)
        for f in e.get("forms") or []:
            t = f.get("text")
            if t:
                out.add(norm(t))
    return out


def main() -> int:
    paths = sorted(glob.glob(os.path.join(ROOT, LEX_GLOB)))
    head_cov = set()
    for p in paths:
        rel = os.path.relpath(p, ROOT)
        res = subprocess.run(
            ["git", "-C", ROOT, "show", f"HEAD:{rel}"],
            capture_output=True, text=True, check=True,
        )
        head_cov |= surfaces_from_lines(res.stdout.splitlines())
    with_cov = set()
    for p in paths:
        with open(p, encoding="utf-8") as fh:
            with_cov |= surfaces_from_lines(fh)
    lost = head_cov - with_cov

    used: dict[str, set[str]] = {}
    for g in TEXT_GLOBS:
        for p in sorted(glob.glob(os.path.join(ROOT, g))):
            with open(p, encoding="utf-8") as fh:
                for line in fh:
                    line = line.strip()
                    if not line:
                        continue
                    e = json.loads(line)
                    texts = [e.get("text", "")] if isinstance(e.get("text"), str) else []
                    texts += [s.get("text", "") for s in e.get("sentences", []) if isinstance(s, dict)]
                    for t in texts:
                        for w in WORD.findall(t):
                            used.setdefault(norm(w), set()).add(os.path.relpath(p, ROOT))

    stranded = {t: sorted(v) for t, v in used.items() if t in lost}
    print(json.dumps({
        "head_credited_surfaces": len(head_cov),
        "repaired_credited_surfaces": len(with_cov),
        "surfaces_no_longer_credited": len(lost),
        "learner_text_token_types": len(used),
        "stranded_in_learner_text": len(stranded),
    }, indent=2))
    for t, where in sorted(stranded.items()):
        print("  STRANDED", t, "<-", ", ".join(where[:3]))
    for t in sorted(lost)[:12]:
        print("  (unused by pack text)", t)
    return 0


if __name__ == "__main__":
    sys.exit(main())
