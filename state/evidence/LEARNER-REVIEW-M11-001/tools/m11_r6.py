#!/usr/bin/env python3
"""LEARNER-REVIEW-M11-001 R-6/R-10 quantifier (owner surface-policy question).

M6 recorded 20/738 = 2.7% as an ad-hoc controller pass with no stored script.
This is the reproducible definition (unchanged since m7_r6.py), applied
IDENTICALLY to the M10 official window (271-300, fidelity re-verify) and the
M11 window (301-330) so the delta is honest.

Unit = a unique stripped text string served anywhere in a ja per-day log
(same iter_texts scope as the experience metrics, len >= 2).
Loanword-surface class = string consists ONLY of hiragana + the long-vowel
mark ー (spaces allowed), contains at least one ー, and length >= 2.
"""
import json
import re
from pathlib import Path

REPO = Path("/home/hunter/game-dev/LTS")
M10 = REPO / "state/evidence/LEARNER-REVIEW-M10-001/sim"
M11 = REPO / "state/evidence/LEARNER-REVIEW-M11-001/sim"
HIRA_ONLY = re.compile(r"^[ぁ-んー ]+$")

TEXT_KEYS = {
    "text", "surface", "reading", "gloss", "prompt", "label", "title",
    "sentence", "question", "answer", "body", "line", "meaning", "hint",
    "transcript", "translation", "romanization", "cue", "reason", "heading",
}


def iter_texts(obj, _d=0):
    if _d > 12:
        return
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "args":
                continue
            if isinstance(v, str) and k in TEXT_KEYS:
                yield v
            else:
                yield from iter_texts(v, _d + 1)
    elif isinstance(obj, list):
        for v in obj:
            yield from iter_texts(v, _d + 1)


def measure(sim_dir: Path, first: int, last: int):
    units, hits = set(), {}
    for f in sorted((sim_dir / "raw").glob("ja-day*.json")):
        rec = json.loads(f.read_text())
        if not (first <= rec["day"] <= last):
            continue
        for call in rec["calls"]:
            for t in iter_texts(call.get("resp")):
                t = t.strip()
                if len(t) < 2:
                    continue
                units.add(t)
                if HIRA_ONLY.match(t) and "ー" in t:
                    hits.setdefault(t, set()).add(rec["day"])
    return {"window": f"{first}-{last}", "served_text_units": len(units),
            "all_hiragana_longvowel_units": len(hits),
            "share_pct": round(100 * len(hits) / max(1, len(units)), 1),
            "examples": sorted(hits, key=lambda s: -len(hits[s]))[:15]}


if __name__ == "__main__":
    out = {"m10_official_reverify": measure(M10, 271, 300), "m11": measure(M11, 301, 330)}
    (M11 / "r6-quantification.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    for k, v in out.items():
        print(k, f"{v['all_hiragana_longvowel_units']}/{v['served_text_units']}"
              f" = {v['share_pct']}%")
        print("  examples:", v["examples"][:10])