#!/usr/bin/env python3
"""FIX-RU-SUP4-BRUISE-FORMS-001 — guard proof for scripts/derive-ru-forms.py.

Answers the question the repair leaves open: would a future `--write` run put
the verb paradigm back into the repaired noun row?

  replay_unpatched() reproduces the OLD selection rule (top dictionary parse's
  whole lexeme, POS ignored) on the REPAIRED row;
  derive_patched() calls the shipped derive() (with the POS_CLASS_COMPAT guard)
  on the same row.

Usage: .venv-py312/bin/python guard_proof.py
"""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys

ACUTE = chr(0x301)
ROOT = "/home/hunter/game-dev/LTS"
SHARD = "languages/ru-RU/lexicon/supply-2026-12-15-ru4.jsonl"
LINE_NO = 16
ROW_ID = "ru.lex.sup4.wb05.bruise"


def norm(t: str) -> str:
    return "".join(c for c in t if not c.isspace() and c != ACUTE).lower()


def main() -> int:
    from pymorphy3 import MorphAnalyzer

    spec = importlib.util.spec_from_file_location(
        "derive_ru_forms", os.path.join(ROOT, "scripts", "derive-ru-forms.py")
    )
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    morph = MorphAnalyzer()
    with open(os.path.join(ROOT, SHARD), encoding="utf-8") as fh:
        entry = json.loads(fh.readlines()[LINE_NO - 1])
    assert entry["id"] == ROW_ID

    # what the OLD rule would append to the repaired row (POS ignored)
    key = entry["forms"][0]["text"].replace(ACUTE, "")
    top = [
        p
        for p in morph.parse(key)
        if type(p.methods_stack[0][0]).__name__ == "DictionaryAnalyzer"
    ][0]
    seen = {norm(f.get("text", "")) for f in entry["forms"]}
    reappend_all = [p.word for p in top.lexeme if norm(p.word) not in seen]
    would_reappend = sorted(set(reappend_all))
    reappend_n_parses = len(reappend_all)

    # what the SHIPPED rule does now
    added, reason = mod.derive(morph, entry)

    # corpus-wide: how many rows does the guard now refuse, by class?
    stats, drift = mod.process(write=False)

    out = {
        "row_id": ROW_ID,
        "primary": key,
        "top_parse_tag": str(top.tag),
        "top_parse_lemma": top.normal_form,
        "unpatched_rule_would_reappend_n": len(would_reappend),
        "unpatched_rule_would_reappend_parse_count": reappend_n_parses,
        "unpatched_rule_would_reappend_sample": would_reappend[:12],
        "patched_rule_added_n": len(added),
        "patched_rule_skip_reason": reason,
        "check_drift_files": [os.path.relpath(p, ROOT) for p in drift],
        "check_stats_entries": stats["entries"],
        "check_stats_touched": stats["touched"],
        "check_stats_skipped": stats["skipped"],
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0 if (len(added) == 0 and not drift and reason.startswith("pos-mismatch")) else 1


if __name__ == "__main__":
    sys.exit(main())
