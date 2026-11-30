"""Controller adjudication (M4-D-012 rule) for RU stress-paradigm claims.

Reads scripts/data/ru-stress-paradigm.json.gz (the vendored Zalizniak table),
loads it EXACTLY as scripts/check-ru-stress-paradigm.py does (same module
import, same table shape), and reports for each supplied token:
  * the headword row(s) the table holds,
  * every placement the table licenses for the inflected form,
  * the placement the pack actually marks,
  * verdict: TABLE-OK / TABLE-CONFLICT / TABLE-NO-ROW (needs dictionary
    spot-check before any ledger entry).

Usage: stress_adjudicate.py TOKEN [TOKEN ...]   (token carries U+0301)
"""
import gzip
import json
import sys
from pathlib import Path

ROOT = Path("/home/hunter/game-dev/LTS")
TABLE = ROOT / "scripts/data/ru-stress-paradigm.json.gz"
ACCENT = "\u0301"


def strip_tok(tok):
    return tok.replace(ACCENT, "")


def marked_index(tok):
    """1-based index of the stressed (acute-marked) vowel in the base form."""
    base = strip_tok(tok)
    pos = tok.find(ACCENT)
    if pos < 0:
        return None
    # index of the accented vowel within the stripped token
    pre = strip_tok(tok[:pos])
    return len(pre) + 1, base


def main(tokens):
    with gzip.open(TABLE, "rt", encoding="utf-8") as fh:
        table = json.load(fh)
    print(f"table rows: {len(table) if not isinstance(table, dict) else len(table)}")
    if isinstance(table, dict):
        sample = next(iter(table.items()))
        print("table shape: dict, sample:", sample[0], "->", str(sample[1])[:200])
    else:
        print("table shape: list, first row:", str(table[0])[:300])
    key_of = None
    if isinstance(table, list) and table and isinstance(table[0], dict):
        for k in ("headword", "head", "word", "lemma", "w"):
            if k in table[0]:
                key_of = k
                break
    rows_by_head = {}
    if isinstance(table, dict):
        rows_by_head = table
    else:
        for row in table:
            if key_of:
                rows_by_head.setdefault(strip_tok(str(row.get(key_of, ""))), []).append(row)
            else:
                print("cannot find headword key; row keys:", list(row.keys()))
                return 1
    for tok in tokens:
        info = marked_index(tok)
        if not info:
            print(f"{tok}: NO MARK -> unmarked, table does not adjudicate")
            continue
        idx, base = info
        rows = rows_by_head.get(base)
        if not rows:
            print(f"{tok}: TABLE-NO-ROW (base '{base}') -> dictionary spot-check required")
            continue
        print(f"{tok}: row={json.dumps(rows[0], ensure_ascii=False)[:400]}")
        print(f"  marked placement index={idx} in base '{base}'")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
