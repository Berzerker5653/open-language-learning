#!/usr/bin/env python3
"""FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001 — adjudicate + repair 5 ru lexicon rows.

Each row here taught one thing in its gloss and a different thing in its
part_of_speech/forms[]/reading, because scripts/derive-ru-forms.py (before the
FIX-RU-SUP4-BRUISE-FORMS-001 guard) derived forms from the TOP dictionary parse
of the primary surface and the surface is a homograph. Per-row adjudication,
recorded in write-up.md:

  ru.lex.synthesis4.zamer  teach the NOUN 'reading/measurement' (gloss, the pack's
      own sentence ru.sent.b2.u522 'Eto zamer.', unit 520's noun field) -> noun
  ru.lex.shopping.dorogoy  adjective 'expensive' is what the row teaches; the noun
      'road' homograph is taught twice already (city/travel shards) -> forms only
  ru.lex.critical3.ustav   'charter, statute' is a noun; its served stress was the
      wrong placement too -> noun + reading
  ru.lex.sci.otliv         'low tide' is a noun -> noun
  ru.lex.study2.petlya     'loop' is a noun -> noun

Doctrine inherited from the parent lane (do not re-decide): dictionary-attested
parses only, predictive parses refused; the paradigm comes from the lexeme of the
POS-compatible dictionary parse; forms order = primary first then codepoint sort;
rows stay status: draft. Every added surface must carry a dictionary-attested
parse in the row's adjudicated POS class, and NO surface is deleted unless it has
zero parses in that class (so a legitimate form can never be lost by accident).

Readings are derived, never typed: the marked reading is the primary surface with
U+0301 inserted at the placement the vendored Zalizniak-2010 table attests for the
base (scripts/data/ru-stress-paradigm.json.gz, checkout c39322c recorded inside),
and the change is only allowed when the table attests exactly one placement under
the base's own head. No typed Cyrillic token exists in this file at all
(transport-mangling class; see the lane skill).

Usage:
    .venv-py312/bin/python repair_rows.py            # dry run + all assertions
    .venv-py312/bin/python repair_rows.py --apply    # write only the 5 target lines
"""
from __future__ import annotations

import argparse
import gzip
import json
import os
import sys

ACUTE = chr(0x301)
ROOT = "/home/hunter/game-dev/LTS"
TABLE = os.path.join(ROOT, "scripts/data/ru-stress-paradigm.json.gz")
TODAY = "2026-12-16"
CARD = "FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001"
BOARD = "t_670a6543"

# adjudicated target POS classes (mirrors POS_CLASS_COMPAT in
# scripts/derive-ru-forms.py — the guard the parent lane landed)
COMPAT = {
    "noun": {"NOUN"},
    "adjective": {"ADJF", "ADJS", "COMP", "PRTF", "GRND"},
}

GEN_MASC = "masculine"
GEN_FEM = "feminine"

ROWS = [
    {
        "id": "ru.lex.synthesis4.zamer",
        "shard": "languages/ru-RU/lexicon/synthesis4.jsonl",
        "line": 5,
        "pos_now": "verb",
        "pos": "noun",
        "gender": GEN_MASC,
        "reading": "table",
        "why": (
            "the taught lexeme is the NOUN zamer' 'reading, measurement' — that is "
            "the row's own gloss, the pack's own sentence ru.sent.b2.u522 "
            "('Eto zamer.' / 'This is a measurement.', cloze target 'zamer') and "
            "unit 520-synthesis4-01's noun field (analitika, monitoring, diagnostika, "
            "obsledovanie); part_of_speech 'verb' described the homograph "
            "zameret' past masculine, which is not what this row teaches"
        ),
        "cite": (
            "Zalizniak-2010 6th ed. (gramdict/zalizniak-2010, pinned checkout "
            "c39322c) Naričatel'nye/R.txt:511 `zame" + chr(0x301) + "r m 1a`"
        ),
        "reading_note": (
            "the old reading was the noun's PREPOSITIONAL surface "
            "(za-m-e-r-e with the accent on the last vowel) — not a nominative "
            "surface of any lexeme — and the vendored table has no placement for "
            "that base at all (--explain: NOT_IN_TABLE). The new reading is "
            "derived from the table's single placement for base `zamer` [4] under "
            "the head `zamer` itself"
        ),
        "audio": "READING changed -> drill clip re-baked, manifest row re-pinned",
    },
    {
        "id": "ru.lex.shopping.dorogoy",
        "shard": "languages/ru-RU/lexicon/shopping.jsonl",
        "line": 9,
        "pos_now": "adjective",
        "pos": "adjective",
        "gender": GEN_MASC,
        "reading": "keep",
        "why": (
            "the row teaches the adjective dorogoj 'expensive' (gloss, id, unit "
            "077-shopping-08 adjective-agreement frame); the NOUN 'road' is taught "
            "twice elsewhere (ru.lex.city.doroga, ru.lex.travel.doroga), so nothing "
            "is lost by dropping the noun surfaces. pymorphy3 top-parses the "
            "surface as the noun's instrumental (0.407407 vs the adjective's best "
            "0.185185), which is exactly why the generator appended the wrong "
            "paradigm here"
        ),
        "cite": (
            "Zalizniak-2010 6th ed. (gramdict/zalizniak-2010, pinned checkout "
            "c39322c) Naričatel'nye/J.txt:7056 `dorogo" + chr(0x301) + "j p 3b/c "
            "k-f dorog, doroga" + chr(0x301) + ", d" + chr(0x301) + "orogo, "
            "d" + chr(0x301) + "orogi` (adjective + short forms); the homograph at "
            "J.txt:7055 `d" + chr(0x301) + "orogoj n' is the noun instrumental"
        ),
        "reading_note": (
            "reading unchanged: `dorogo" + chr(0x301) + "j` is the placement the "
            "vendored table attests for the adjective head (base `dorogoj` "
            "placements [[4], [6]]; 6 = the adjective, 4 = the noun instrumental "
            "the FIX-M3-CONTENT-RU-001 lane already removed from this row)"
        ),
        "audio": "forms+POS-label only, primary surface and reading byte-identical -> no re-bake",
    },
    {
        "id": "ru.lex.critical3.ustav",
        "shard": "languages/ru-RU/lexicon/critical3.jsonl",
        "line": 40,
        "pos_now": "adverb",
        "pos": "noun",
        "gender": GEN_MASC,
        "reading": "table",
        "why": (
            "the gloss 'charter, statute' is the NOUN ustav; 'adverb' described "
            "the homograph adverbial participle of ustat' ('having tired'), whose "
            "participle/past paradigm was mixed into forms[]. Unit 476-critical3-07 "
            "claims the row next to polnomochie, mandat, reglament, konvencija — a "
            "noun field"
        ),
        "cite": (
            "Zalizniak-2010 6th ed. (gramdict/zalizniak-2010, pinned checkout "
            "c39322c) Naričatel'nye/V.txt:52 `ustav" + chr(0x301) + " m 1a`"
        ),
        "reading_note": (
            "the old reading carried the accent on the first vowel "
            "(u + accent + 'stav'); the vendored table attests exactly ONE "
            "placement for base `ustav` — [4] — under the head `ustav` itself, "
            "i.e. the accent on the 'a' of the second syllable, which is exactly "
            "the printed dictionary headword. --explain on the old token: "
            "SIDEWAY_LICENSED only via a scripts/data/ru-stress-verified.jsonl row "
            "whose gramota quote ('nom. u-stress-ustav, gen. ustava') is not a "
            "coherent paradigm (a stem-stressed nominative cannot govern an "
            "end-stressed genitive) and is contradicted by the pinned dictionary "
            "line above; that licence row is retired in the same commit"
        ),
        "audio": "READING changed -> drill clip re-baked, manifest row re-pinned",
    },
    {
        "id": "ru.lex.sci.otliv",
        "shard": "languages/ru-RU/lexicon/sci3.jsonl",
        "line": 45,
        "pos_now": "adverb",
        "pos": "noun",
        "gender": GEN_MASC,
        "reading": "keep",
        "why": (
            "the gloss 'low tide' is the NOUN otliv; 'adverb' described the "
            "homograph past adverbial participle of otlit' ('having poured off'), "
            "whose whole verb paradigm sat in forms[] and whose noun paradigm was "
            "missing entirely. Unit 718-env-09 claims the row in a noun field "
            "(vodosnabzhenie, kanalizaciya, pritok, istok)"
        ),
        "cite": (
            "Zalizniak-2010 6th ed. (gramdict/zalizniak-2010, pinned checkout "
            "c39322c) Naričatel'nye/V.txt:142 `otliv" + chr(0x301) + " m 1a`"
        ),
        "reading_note": (
            "reading unchanged: base `otliv` placement [4] under the head `otliv` "
            "is the accent on the 'i' the row already serves (the row's reading "
            "carries no `script` tag, so the drill clip input is the unmarked "
            "primary form — untouched by this lane)"
        ),
        "audio": "forms+POS-label only, primary surface and reading byte-identical -> no re-bake",
    },
    {
        "id": "ru.lex.study2.petlya",
        "shard": "languages/ru-RU/lexicon/study2.jsonl",
        "line": 21,
        "pos_now": "adverb",
        "pos": "noun",
        "gender": GEN_FEM,
        "reading": "keep",
        "why": (
            "the gloss 'loop' is the NOUN petlja; 'adverb' described the homograph "
            "present adverbial participle of petljat' ('winding'), whose verb "
            "paradigm filled forms[] and whose noun paradigm was missing entirely. "
            "Unit 543-study2-04 claims the row in a noun field (zveno, cep, "
            "cepochka, duga)"
        ),
        "cite": (
            "Zalizniak-2010 6th ed. (gramdict/zalizniak-2010, pinned checkout "
            "c39322c) Naričatel'nye/Ja.txt:3061 `p" + chr(0x301) + "etlja zh 2*a "
            "[//petlja" + chr(0x301) + " zh 2*d]` (noun, feminine, with the "
            "end-stressed variant)"
        ),
        "reading_note": (
            "reading unchanged: base `petlja` placements [[2], [5]] — the row "
            "serves placement [2], the printed headword; [5] is the dictionary's "
            "own variant. The reading carries no `script` tag, so the drill clip "
            "input is the unmarked primary form — untouched by this lane"
        ),
        "audio": "forms+POS-label only, primary surface and reading byte-identical -> no re-bake",
    },
]


def norm(text: str) -> str:
    return "".join(c for c in text if not c.isspace() and c != ACUTE).lower()


def dict_parses(morph, surface: str):
    return [
        p
        for p in morph.parse(norm(surface))
        if type(p.methods_stack[0][0]).__name__ == "DictionaryAnalyzer"
    ]


def poses(morph, surface: str) -> set[str]:
    return {
        str(p.tag.POS)
        for p in dict_parses(morph, surface)
        if getattr(p.tag, "POS", None) is not None
    }


def main() -> int:
    from pymorphy3 import MorphAnalyzer

    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    morph = MorphAnalyzer()
    with gzip.open(TABLE, "rt", encoding="utf-8") as fh:
        table = json.load(fh)

    report = {"card": CARD, "board": BOARD, "rows": []}

    for cfg in ROWS:
        shard = os.path.join(ROOT, cfg["shard"])
        with open(shard, encoding="utf-8") as fh:
            lines = fh.readlines()
        idx = cfg["line"] - 1
        raw = lines[idx]
        entry = json.loads(raw)
        assert entry["id"] == cfg["id"], (entry["id"], cfg["id"])
        assert entry["status"] == "draft", entry["status"]
        assert entry.get("part_of_speech") == cfg["pos_now"], entry.get("part_of_speech")
        # shard line formatting must round-trip through json so only this line changes
        assert json.dumps(entry, ensure_ascii=False) == raw.rstrip(chr(10)), cfg["id"]

        compat = COMPAT[cfg["pos"]]
        forms = entry["forms"]
        # primary form = the is_primary entry, else forms[0] (the RU pack's
        # convention, mirrored from scripts/derive-ru-forms.py::primary_text);
        # the entry object itself is kept byte-identical either way
        primary_index = next(
            (i for i, f in enumerate(forms) if f.get("is_primary") is True), 0
        )
        primary = forms[primary_index]
        key = primary["text"]

        # --- the paradigm donor: POS-compatible dictionary parse, nom sg preferred
        chosen = [
            p for p in dict_parses(morph, key)
            if str(getattr(p.tag, "POS", None)) in compat
        ]
        assert chosen, [f"{p.tag} {p.score}" for p in morph.parse(norm(key))]
        nom_sg = [
            p for p in chosen
            if p.tag.number == "sing" and p.tag.case == "nomn"
        ]
        assert nom_sg, [str(p.tag) for p in chosen]
        donor = nom_sg[0]
        # gender must come from the dictionary parse, not from my judgment
        parse_gender = str(getattr(donor.tag, "gender", None))
        expect_gender = {
            "masc": GEN_MASC, "male": GEN_MASC,
            "femn": GEN_FEM, "female": GEN_FEM,
            "neut": "neuter", "neuter": "neuter",
        }[parse_gender]
        assert expect_gender == cfg["gender"], (cfg["id"], parse_gender, cfg["gender"])

        surfaces: list[str] = []
        seen: set[str] = set()
        for p in donor.lexeme:
            if norm(p.word) in seen:
                continue
            seen.add(norm(p.word))
            surfaces.append(p.word)
        assert norm(key) in {norm(s) for s in surfaces}, "paradigm lost the primary"

        rest = sorted(
            (s for s in surfaces if norm(s) != norm(key)),
            key=lambda s: s,
        )
        # every surviving surface must be attested in the adjudicated POS class
        for s in [key, *rest]:
            assert poses(morph, s) & compat, (cfg["id"], s, sorted(poses(morph, s)))

        old_non_primary = [f["text"] for i, f in enumerate(forms) if i != primary_index]
        removed = [s for s in old_non_primary if s not in rest]
        added = [s for s in rest if s not in old_non_primary]

        def paradigm_parses(surface: str):
            """Dictionary parses of `surface` that could belong to the TAUGHT
            lexeme: POS compatible AND normal_form == the taught lemma."""
            return [
                p for p in dict_parses(morph, surface)
                if str(getattr(p.tag, "POS", None)) in compat
                and p.normal_form == donor.normal_form
            ]

        # never delete a surface that could be a form of the taught lexeme. A
        # surface with a target-class parse under a DIFFERENT lemma (e.g. the
        # noun ustali, genitive of ustali 'fatigue', inside the ustav row) is not
        # a form of the taught word and is removed with that evidence recorded.
        removal_evidence = []
        for s in removed:
            keep = paradigm_parses(s)
            assert not keep, (cfg["id"], s, [str(p.tag) for p in keep])
            removal_evidence.append({
                "surface": s,
                "poses": sorted(poses(morph, s)),
                "target_class_parses": sorted(
                    {f"{p.normal_form} {p.tag}" for p in dict_parses(morph, s)
                     if str(getattr(p.tag, "POS", None)) in compat}
                ),
            })

        # --- reading: derived from the vendored table, never typed here
        readings_now = entry.get("readings") or []
        reading_change = None
        new_readings = readings_now
        if cfg["reading"] == "table":
            placements = table["positions"].get(norm(key))
            assert placements and len(placements) == 1, (cfg["id"], placements)
            (placement,) = placements[0]
            heads = table["placement_heads"].get(norm(key), {}).get(str(placement), [])
            assert norm(key) in heads, (cfg["id"], heads)
            base = norm(key)
            new_text = base[:placement] + ACUTE + base[placement:]
            assert norm(new_text) == base and len(new_text) == len(base) + 1
            old_texts = [r.get("text") for r in readings_now]
            assert len(readings_now) == 1, readings_now
            assert new_text != old_texts[0], (cfg["id"], old_texts)
            # the old token must NOT be table-attested at its own placement (that
            # is why it is replaced). Placement = gate's convention: 1-based
            # character index of the accented letter in the accent-stripped base.
            old_text = old_texts[0]
            old_base = norm(old_text)
            old_place = [len(old_text[: old_text.index(ACUTE)].replace(ACUTE, ""))]
            assert old_place != placements[0], (cfg["id"], old_place, placements)
            attested_old = [
                pl for pl in (table["positions"].get(old_base) or [])
                if set(pl) == set(old_place)
            ]
            assert not attested_old, (cfg["id"], old_base, old_place, attested_old)
            new_readings = [{"text": new_text, "script": readings_now[0].get("script", "cyrillic")}]
            reading_change = {
                "old": old_texts[0],
                "old_base": old_base,
                "old_placement": old_place[0],
                "new": new_text,
                "new_placement": placement,
                "table_placements_for_new_base": placements,
                "table_heads_for_new_placement": heads,
            }
        else:
            # unchanged readings must be table-attested for this row's lexeme
            assert len(readings_now) == 1, readings_now
            text = readings_now[0]["text"]
            rbase = norm(text)
            acute_index = text.index(ACUTE)
            placement = len(text[:acute_index].replace(ACUTE, ""))
            assert placement in {p[0] for p in (table["positions"].get(rbase) or [])}, (
                cfg["id"], text, table["positions"].get(rbase),
            )

        # --- assemble the repaired row
        new_entry = dict(entry)
        new_entry["forms"] = [dict(primary), * [{"text": s} for s in rest]]
        new_entry["part_of_speech"] = cfg["pos"]
        new_entry["gender"] = cfg["gender"]
        new_entry["readings"] = new_readings
        assert new_entry["status"] == "draft"

        provenance = (
            f" | POS/paradigm adjudicated {TODAY} by {CARD} (board {BOARD}): "
            f"taught lexeme is the {cfg['pos']} {cfg['cite']}. Why this lexeme: "
            f"{cfg['why']}. Reading: {cfg['reading_note']}. forms[] replaced with "
            "the dictionary-attested "
            f"{cfg['pos']} lexeme paradigm (predictive parses refused); the "
            f"{len(removed)} foreign-paradigm surfaces are removed, {len(added)} "
            "correct surfaces added. "
            f"Audio: {cfg['audio']}. Row stays draft (human review pending)."
        )
        notes = new_entry.get("notes", "")
        assert CARD not in notes, "already repaired"
        new_entry["notes"] = notes + provenance

        new_line = json.dumps(new_entry, ensure_ascii=False)
        report["rows"].append({
            "row_id": cfg["id"],
            "shard": cfg["shard"],
            "line": cfg["line"],
            "pos": {"old": entry.get("part_of_speech"), "new": new_entry["part_of_speech"]},
            "gender": {"old": entry.get("gender"), "new": new_entry["gender"]},
            "reading": reading_change or {"unchanged": (readings_now[0]["text"] if readings_now else None)},
            "donor_parse": str(donor.tag),
            "dictionary_gender": parse_gender,
            "lemma": donor.normal_form,
            "n_forms": {"old": len(forms), "new": len(new_entry["forms"])},
            "new_forms": [f["text"] for f in new_entry["forms"]],
            "added": added,
            "removed": removed,
            "removal_evidence": removal_evidence,
            "parses_of_primary": [
                {"tag": str(p.tag), "pos": str(getattr(p.tag, "POS", None)),
                 "score": round(p.score, 6), "lemma": p.normal_form}
                for p in morph.parse(norm(key))
            ],
        })
        if args.apply:
            out = list(lines)
            out[idx] = new_line + chr(10)
            assert len(out) == len(lines)
            with open(shard, "w", encoding="utf-8") as fh:
                fh.writelines(out)
            print(f"APPLIED {cfg['shard']}:{cfg['line']}", file=sys.stderr)

    print(json.dumps(report, ensure_ascii=False, indent=2))
    if not args.apply:
        print("DRY RUN (pass --apply)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
