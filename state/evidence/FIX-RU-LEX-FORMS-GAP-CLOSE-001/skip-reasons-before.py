#!/usr/bin/env python3
"""FIX-RU-LEX-FORMS-GAP-CLOSE-001 — pre-fix skip reasons, read from git.

The lane's own working tree already carries the fix, so the pre-fix skip
reasons are reproduced against a commit argument: lexicon rows are read
straight out of `git show <commit>:<file>`, never from the working tree.
Before the lane commit, that commit is HEAD.

Usage:
    /home/hunter/game-dev/LTS/.venv-py312/bin/python skip-reasons-before.py <commit>
"""
import importlib.util
import io
import json
import subprocess
import sys

ROOT = "/home/hunter/game-dev/LTS"
_spec = importlib.util.spec_from_file_location(
    "drv", ROOT + "/scripts/derive-ru-forms.py")
drv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(drv)

GAPS = [("пахла", "ru.lex.stories202611.pahnut"),
        ("пахло", "ru.lex.stories202611.pahnut"),
        ("правду", "ru.lex.messages.pravda"),
        ("рабочую", "ru.lex.study3.rabochiy"),
        ("стоил", "ru.lex.shopping.stoit"),
        ("чего", "ru.lex.personal.chto")]
FILES = ["languages/ru-RU/lexicon/" + f for f in
         ("stories202611.jsonl", "messages.jsonl", "study3.jsonl",
          "shopping.jsonl", "personal.jsonl")]

commit = sys.argv[1] if len(sys.argv) > 1 else "HEAD"
rows = {}
for rel in FILES:
    blob = subprocess.run(["git", "-C", ROOT, "show", f"{commit}:{rel}"],
                          capture_output=True, text=True, check=True).stdout
    for line in blob.splitlines():
        if line.strip():
            e = json.loads(line)
            rows[e["id"]] = e

from pymorphy3 import MorphAnalyzer
morph = MorphAnalyzer()
out = []
for surface, rid in GAPS:
    e = rows[rid]
    added, reason = drv.derive(morph, e)
    out.append({"surface": surface, "row": rid, "at_commit": commit,
                "declared_pos": e.get("part_of_speech"),
                "n_forms_at_commit": len(e.get("forms", [])),
                "surface_in_row_forms": drv.norm(surface) in
                [drv.norm(f.get("text", "")) for f in e.get("forms", [])],
                "derive_added": len(added),
                "derive_skip_reason": reason or "no-new-forms"})
print(json.dumps(out, ensure_ascii=False, indent=1))
