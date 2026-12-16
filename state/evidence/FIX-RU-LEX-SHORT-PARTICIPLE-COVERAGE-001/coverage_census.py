#!/usr/bin/env python3
"""FIX-RU-LEX-SHORT-PARTICIPLE-COVERAGE-001 — stranded-surface census re-run.

The parent census (state/evidence/FIX-RU-LEX-PRTF-LEXEME-SCOPE-001/coverage_census.py)
compared HEAD against a worktree mid-repair. For this card the direction of travel
is an ADDITION, so a same-HEAD run would be vacuously green. This version measures
the acceptance question directly, non-vacuously:

  BASE_REF  = the lexicon state BEFORE the scope repair (parent lane's base
              002e6fc2): the union of every forms[] surface credited then.
  NOW       = the worktree lexicon with the new ru.lex.instructions.slomat row.
  dropped   = credited at BASE, credited nowhere NOW  (the repair's strandings).
  used      = every Cyrillic token in the pack's own learner text
              (sentences/*.jsonl + stories/*.jsonl).
  ACCEPTANCE: used ∩ dropped == 0 — no surface the pack itself writes is
              credited nowhere.

Usage: /home/hunter/game-dev/LTS/.venv-py312/bin/python coverage_census.py [BASE_REF]
"""
from __future__ import annotations
import glob, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
ACUTE = chr(0x301)
LEX_GLOB = "languages/ru-RU/lexicon/*.jsonl"
TEXT_GLOBS = ["languages/ru-RU/sentences/*.jsonl", "languages/ru-RU/stories/*.jsonl"]
WORD = re.compile(r"[\u0400-\u04ff\u0451]+")
DEFAULT_BASE = "002e6fc2"


def norm(t: str) -> str:
    return "".join(c for c in t if not c.isspace() and c != ACUTE).lower()


def surfaces(lines) -> set[str]:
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
    base_ref = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_BASE
    paths = sorted(glob.glob(os.path.join(ROOT, LEX_GLOB)))
    base_cov = set()
    for p in paths:
        rel = os.path.relpath(p, ROOT)
        r = subprocess.run(["git", "-C", ROOT, "show", f"{base_ref}:{rel}"],
                           capture_output=True, text=True)
        if r.returncode == 0:
            base_cov |= surfaces(r.stdout.splitlines())
    now_cov = set()
    for p in paths:
        with open(p, encoding="utf-8") as fh:
            now_cov |= surfaces(fh)
    dropped = base_cov - now_cov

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

    stranded = {t: sorted(v) for t, v in used.items() if t in dropped}
    untaught = {t for t in used if t not in now_cov}
    print(json.dumps({
        "base_ref": base_ref,
        "credited_at_base": len(base_cov),
        "credited_now": len(now_cov),
        "surfaces_dropped_by_scope_repair_still_uncredited": len(dropped),
        "learner_text_token_types": len(used),
        "stranded_in_learner_text": len(stranded),
        "learner_text_tokens_credited_now": len(used) - len(untaught),
        "learner_text_tokens_credited_now_pct": round(100 * (len(used) - len(untaught)) / len(used), 2),
    }, indent=2))
    for t, where in sorted(stranded.items()):
        print("  STRANDED", t, "<-", ", ".join(where[:3]))
    for probe in ("сломан", "сломана", "сломано", "сломаны", "сломать"):
        print(f"  probe {probe}: credited_now={probe in now_cov} in_dropped={probe in dropped}")
    return 0 if not stranded else 1


if __name__ == "__main__":
    sys.exit(main())
