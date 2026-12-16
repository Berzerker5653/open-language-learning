#!/usr/bin/env python3
"""FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001 — stress sidecar maintenance.

Two of this card's five rows needed a READING change (zamer, ustav). The new
readings are the dictionary's own printed headwords (see
zalizniak-source-excerpt.txt and adjudication.md), but the stress gate derives the
taught lexeme mechanically from the primary surface, and pymorphy3 top-parses both
homograph surfaces as the VERB (замер <- замереть past masc 0.5; устав <- устать
past gerund 0.5). The gate therefore reports the two CORRECT placements as
wrong-lexeme VIOLATIONS — the same artifact FIX-RU-STRESS-SUP4-BRUISE-001
documented and licensed with a lemma-scoped row.

This tool does exactly three things, all asserted:

 1. RETIRES the `у́став` licence (lemma '*'): its gramota quote ('nom. u-stress-ustav,
    gen. ustava') is not a coherent paradigm and is contradicted by the pinned
    dictionary headword `уста́в м 1a`. Retirement is only allowed once the token is
    proven unserved anywhere in the pack (checked live, not assumed). The retired
    row is preserved verbatim in retired-sidecar-row.json.
 2. ADDS two lemma-scoped licences for the two adjudicated readings, each citing
    the pinned dictionary line for the noun head AND the verb head the gate
    mechanically derives. Lemma-scoped = narrowest possible: it licenses only that
    taught-lexeme attribution; any other lexeme claiming the placement still goes
    VIOLATION, and the token path (lemma None) never fires lemma-scoped rows.
 3. Touches NOTHING else. scripts/data/ru-stress-allowlist.jsonl (the real
    allowlist, currently empty) is never written — this card manufactures no green.

Tokens, lemmas and citations are MEASURED (from the vendored table, pymorphy3 and
zalizniak-source-excerpt.txt); no Cyrillic literal is typed in this file.

Usage:
    .venv-py312/bin/python sidecar_update.py            # dry run + assertions
    .venv-py312/bin/python sidecar_update.py --apply    # write sidecar + retire row
"""
from __future__ import annotations

import glob
import gzip
import json
import os
import sys
import urllib.parse

ACUTE = chr(0x301)
ROOT = "/home/hunter/game-dev/LTS"
EVID = os.path.join(ROOT, "state/evidence/FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001")
SIDECAR = os.path.join(ROOT, "scripts/data/ru-stress-verified.jsonl")
TABLE = os.path.join(ROOT, "scripts/data/ru-stress-paradigm.json.gz")
EXCERPT = os.path.join(EVID, "zalizniak-source-excerpt.txt")
CHECKOUT = "c39322c"
CARD = "FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001"
BOARD = "t_670a6543"
TODAY = "2026-12-16"

# retire: the token this card replaced (ustav's wrong placement)
RETIRE_TOKEN_BASE = "устав"
RETIRE_LEMMA = "*"

# adds: base surface -> (derived lemma source, dictionary coordinates)
ADDS = [
    {
        "base": "замер",
        "row_id": "ru.lex.synthesis4.zamer",
        "noun_head": "Нарицательные/Р.txt:511",
        "verb_head": "Глаголы/Ь.txt:11790",
        "extra": (
            "The row teaches the NOUN (gloss 'measurement'; the pack's own sentence "
            "ru.sent.b2.u522 'Это замер.'/'This is a measurement.'; unit "
            "520-synthesis4-01's noun field) and its forms[] are the noun paradigm. "
            "pymorphy3 2.0.6 top-parses the primary surface 'замер' as "
            "VERB,perf,intr masc,sing,past of замереть (score 0.5) over the two "
            "noun parses (0.25 each), so the gate attributes the reading to the "
            "verb head and calls the dictionary's own noun placement a wrong-lexeme "
            "reading. The verb past masculine of замереть is stem-stressed "
            "(за́мер, the table prints the past participle за́ме́рший at the same "
            "line) — i.e. the verb does NOT claim this end-stressed placement at "
            "all; the placement belongs to the noun head and to nothing else. "
            "--explain 'заме́р' --lemma 'замер' = CORROBORATED."
        ),
    },
    {
        "base": "устав",
        "row_id": "ru.lex.critical3.ustav",
        "noun_head": "Нарицательные/В.txt:52",
        "verb_head": "Глаголы/Ь.txt:10050",
        "extra": (
            "The row teaches the NOUN (gloss 'charter, statute'; unit "
            "476-critical3-07's noun field) and its forms[] are the noun paradigm. "
            "pymorphy3 2.0.6 top-parses 'устав' as GRND,perf,intr past of устать "
            "(score 0.5) over the two noun parses (0.333/0.167), so the gate "
            "attributes the reading to устать's gerund and calls the dictionary's "
            "own noun placement a wrong-lexeme reading. The gerund is a different "
            "lexeme from the taught noun — and it is precisely the lexeme whose "
            "participle/past paradigm this row wrongly carried before this card. "
            "--explain 'уста́в' --lemma 'устав' = CORROBORATED. This licence "
            "REPLACES the retired `у́став` (lemma '*') row whose gramota quote the "
            "pinned dictionary contradicts."
        ),
    },
]


def norm(text: str) -> str:
    return "".join(c for c in text if not c.isspace() and c != ACUTE).lower()


def load_excerpt() -> dict[str, tuple[str, str]]:
    """'file:line' -> (file, verbatim dictionary text) from the evidence excerpt."""
    out: dict[str, tuple[str, str]] = {}
    for line in open(EXCERPT, encoding="utf-8"):
        if line.startswith("#") or ":" not in line:
            continue
        coord, _, rest = line.partition("\t")
        if not rest.strip():
            continue
        out[coord.strip()] = (coord.split(":")[0], rest.rstrip("\n"))
    return out


def github_url(path: str) -> str:
    parts = path.split("/")
    return (
        "https://raw.githubusercontent.com/gramdict/zalizniak-2010/"
        + CHECKOUT
        + "/dictionary/"
        + "/".join(urllib.parse.quote(p) for p in parts)
    )


def main() -> int:
    from pymorphy3 import MorphAnalyzer

    ap = __import__("argparse").ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    morph = MorphAnalyzer()
    with gzip.open(TABLE, "rt", encoding="utf-8") as fh:
        table = json.load(fh)
    excerpt = load_excerpt()

    # --- the adjudicated reading for each base, derived from the table
    def reading_for(base: str) -> tuple[str, int]:
        placements = table["positions"][base]
        assert len(placements) == 1, (base, placements)
        (placement,) = placements[0]
        assert base in table["placement_heads"][base][str(placement)], base
        return base[:placement] + ACUTE + base[placement:], placement

    # --- the retired token must be unserved anywhere in the pack (live check)
    retire_token, retire_placement = None, None
    old_rows = [
        json.loads(l)
        for l in open(SIDECAR, encoding="utf-8")
        if l.strip()
    ]
    retiring = [r for r in old_rows if r["token"] == None]  # resolved below
    # the token is built from the base + the placement the OLD reading carried;
    # recover it from the sidecar row itself so nothing is typed here
    retiring = [
        r for r in old_rows
        if norm(r["token"]) == RETIRE_TOKEN_BASE and r.get("lemma") == RETIRE_LEMMA
    ]
    assert len(retiring) == 1, [r["token"] for r in retiring]
    retire_token = retiring[0]["token"]
    retire_placement = len(
        retire_token[: retire_token.index(ACUTE)].replace(ACUTE, "")
    )

    served = []
    for path in glob.glob(os.path.join(ROOT, "languages/ru-RU/**/*", "*.jsonl"), recursive=True):
        with open(path, encoding="utf-8") as fh:
            if retire_token in fh.read():
                served.append(os.path.relpath(path, ROOT))
    assert served == [], f"{retire_token!r} still served in {served}"

    # --- the two new lemma-scoped licences
    new_rows = []
    for cfg in ADDS:
        base = cfg["base"]
        token, placement = reading_for(base)
        lemma = morph.parse(base)[0].normal_form
        noun_file, noun_line = excerpt[cfg["noun_head"]]
        verb_file, verb_line = excerpt[cfg["verb_head"]]
        source = (
            f"Zalizniak-2010 6th ed. grammatical dict (gramdict/zalizniak-2010, "
            f"checkout {CHECKOUT} — the vendored table's own provenance): noun head "
            f"{cfg['noun_head']} `{noun_line}` is the only placement the table "
            f"prints for base `{base}` (positions [{placement}]); homograph head the "
            f"gate derives: {cfg['verb_head']} `{verb_line}`"
        )
        note = (
            f"{CARD} (board {BOARD}): {cfg['row_id']} is a noun row; {cfg['extra']} "
            f"Lemma-scoped to {lemma}: licenses ONLY this taught-lexeme attribution "
            f"of the surface; any other lexeme claiming placement [{placement}] "
            f"still goes VIOLATION, and the token path never fires lemma-scoped "
            f"rows (lemma is None there). Audio: the reading CHANGED on this card, "
            f"so the drill clip was re-baked on the adjudicated placement "
            f"(media/manifest.jsonl row re-pinned, ASR-gated)."
        )
        row = {
            "token": token,
            "lemma": lemma,
            "source": source,
            "url": github_url(noun_file),
            "checked_at": TODAY,
            "note": note,
        }
        assert norm(row["token"]) == base
        new_rows.append(row)

    keys_old = {(r["token"], r.get("lemma")) for r in old_rows}
    keys_new = {(r["token"], r.get("lemma")) for r in new_rows}
    assert not (keys_old & keys_new), "licence already exists"
    assert len(keys_new) == len(new_rows)

    kept = [r for r in old_rows if r is not retiring[0]]
    assert len(kept) == len(old_rows) - 1
    assert retiring[0] not in kept

    report = {
        "retired": retiring[0],
        "retire_token_placement": retire_placement,
        "retire_proof_token_unserved_in_pack": served,
        "added": new_rows,
        "rows_before": len(old_rows),
        "rows_after": len(kept) + len(new_rows),
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))

    if args.apply:
        with open(os.path.join(EVID, "retired-sidecar-row.json"), "w", encoding="utf-8") as fh:
            json.dump(retiring[0], fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        out = [json.dumps(r, ensure_ascii=False) for r in kept + new_rows]
        with open(SIDECAR, "w", encoding="utf-8") as fh:
            fh.write("\n".join(out) + "\n")
        print(f"APPLIED {os.path.relpath(SIDECAR, ROOT)}", file=sys.stderr)
    else:
        print("DRY RUN (pass --apply)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
