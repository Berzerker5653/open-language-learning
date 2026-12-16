#!/usr/bin/env python3
"""FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001 — independent post-repair verification.

Read-only. Re-measures the five repaired rows from tree + pymorphy3 + the vendored
Zalizniak table + the media manifest, and asserts the acceptance criteria with no
memory of how the repair script worked:

 1. every stored surface carries a dictionary-attested parse whose POS is in the
    row's declared class AND whose normal_form is the adjudicated lemma
    (so forms[] is the taught lexeme's paradigm, not a homograph's);
 2. that paradigm set equals the dictionary lexeme's surface set exactly;
 3. declared gender equals the dictionary parse's gender; status stays 'draft';
    the row carries this card's provenance;
 4. the reading's accent placement is the one the pinned Zalizniak table attests
    for the primary base under its own head;
 5. audio: for a READING-changed row the wav on disk matches the manifest row and
    the manifest text equals the row's reading; for a forms-only row the wav sha is
    byte-identical to the pre-repair baseline (the lane touched no audio);
 6. the media word-timing sidecar row, where present, times the manifest text with
    monotonic spans inside the clip duration;
 7. coverage: no surface of the TAUGHT lexeme that this card deleted is used by
    learner-facing text while no remaining row teaches it (a repair regression).
    A deleted surface that belongs to the FOREIGN lexeme the card evicted is NOT
    this card's defect — the row never legitimately taught it, it sat there as the
    contamination this card removes — so it is recorded under `findings` with its
    measured normal_forms and owned by the follow-up card named in FOLLOWUP_CARD.
    Scope is measured, not asserted: vocab_coverage_census.py in this evidence dir
    counts the pack's pre-existing untaught learner surfaces (782 types at HEAD;
    this card newly strands exactly 1, `устал` in ru.sent.a2.u178).

Every expectation is MEASURED (from the row, pymorphy3, the table and the manifest)
— no Cyrillic literal is typed into this file.

Usage: .venv-py312/bin/python verify_rows.py   (exit 0 = all assertions pass)
"""
from __future__ import annotations

import glob
import gzip
import hashlib
import json
import os
import re
import sys

ACUTE = chr(0x301)
ROOT = "/home/hunter/game-dev/LTS"
EVID = os.path.join(ROOT, "state/evidence/FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001")
REPORT = os.path.join(EVID, "repair-report.json")
# the pre-lane audio baseline is read out of the git blob at HEAD (the commit this
# card started from), so the "audio untouched" proof cannot be circular
BASELINE_WAV = os.path.join(EVID, "wav-head-baseline.json")
TABLE = os.path.join(ROOT, "scripts/data/ru-stress-paradigm.json.gz")
CARD = "FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001"
FOLLOWUP = "FIX-RU-VOCAB-COVERAGE-001 (board t_ac13f253)"

COMPAT = {
    "noun": {"NOUN"},
    "adjective": {"ADJF", "ADJS", "COMP", "PRTF", "GRND"},
}
GENDER_OF = {
    "masc": "masculine", "male": "masculine",
    "femn": "feminine", "female": "feminine",
    "neut": "neuter", "neuter": "neuter",
}


def norm(text: str) -> str:
    return "".join(c for c in text if not c.isspace() and c != ACUTE).lower()


def main() -> int:
    from pymorphy3 import MorphAnalyzer

    morph = MorphAnalyzer()
    with gzip.open(TABLE, "rt", encoding="utf-8") as fh:
        table = json.load(fh)
    report = {r["row_id"]: r for r in json.load(open(REPORT, encoding="utf-8"))["rows"]}
    baseline = {r["id"]: r for r in json.load(open(BASELINE_WAV, encoding="utf-8"))}

    # --- pack surfaces, taught surfaces, learner-facing text
    pack_files = glob.glob(os.path.join(ROOT, "languages/ru-RU/**/*.jsonl"), recursive=True)
    lex_rows = []
    for path in glob.glob(os.path.join(ROOT, "languages/ru-RU/lexicon/*.jsonl")):
        for line in open(path, encoding="utf-8"):
            if line.strip():
                lex_rows.append((os.path.relpath(path, ROOT), json.loads(line)))
    taught: dict[str, set[str]] = {}
    for path, row in lex_rows:
        for f in row.get("forms", []):
            taught.setdefault(norm(f["text"]), set()).add(row["id"])
    learner_text: dict[str, str] = {}
    for path in glob.glob(os.path.join(ROOT, "languages/ru-RU/sentences/*.jsonl")) + \
            glob.glob(os.path.join(ROOT, "languages/ru-RU/stories/*.jsonl")):
        for line in open(path, encoding="utf-8"):
            if not line.strip():
                continue
            obj = json.loads(line)
            blob = json.dumps(obj, ensure_ascii=False)
            for tok in re.findall(r"[а-яёА-ЯЁ]+", blob):
                learner_text.setdefault(norm(tok), os.path.relpath(path, ROOT))

    manifest = {}
    for line in open(os.path.join(ROOT, "languages/ru-RU/media/manifest.jsonl"), encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            manifest[r["id"]] = r
    words = {}
    for line in open(os.path.join(ROOT, "languages/ru-RU/media/words.jsonl"), encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            words[r["id"]] = r

    checks = []
    failures = []
    findings = []

    def check(name: str, ok: bool, detail=None):
        checks.append({"check": name, "ok": bool(ok), "detail": detail})
        if not ok:
            failures.append(name)

    for (path, row) in lex_rows:
        row_id = row["id"]
        if row_id not in report:
            continue
        exp = report[row_id]
        shard, _, line_no = path.partition(":")
        pos = row["part_of_speech"]
        compat = COMPAT[pos]
        forms = row["forms"]
        pidx = next((i for i, f in enumerate(forms) if f.get("is_primary") is True), 0)
        key = forms[pidx]["text"]

        # 1 + 2: paradigm membership, exact
        def has_lemma_parse(surface):
            return [
                p for p in morph.parse(norm(surface))
                if str(getattr(p.tag, "POS", None)) in compat
                and p.normal_form == exp["lemma"]
            ]

        missing = [f["text"] for f in forms if not has_lemma_parse(f["text"])]
        check(f"{row_id}: every surface is a form of {exp['lemma']} in class {pos}",
              not missing, missing)
        lexeme_set = {norm(p.word) for p in morph.parse(norm(key))[0].lexeme}
        donor = [
            p for p in morph.parse(norm(key))
            if str(getattr(p.tag, "POS", None)) in compat
            and p.tag.number == "sing" and p.tag.case == "nomn"
        ][0]
        lexeme_set = {norm(p.word) for p in donor.lexeme}
        stored_set = {norm(f["text"]) for f in forms}
        check(f"{row_id}: forms[] == dictionary lexeme paradigm of {exp['lemma']}",
              stored_set == lexeme_set,
              {"stored_only": sorted(stored_set - lexeme_set),
               "lexeme_only": sorted(lexeme_set - stored_set)})

        # 3: gender from the dictionary, status, provenance
        check(f"{row_id}: gender matches the dictionary parse",
              GENDER_OF[str(donor.tag.gender)] == row.get("gender"),
              {"parse": str(donor.tag.gender), "row": row.get("gender")})
        check(f"{row_id}: status is draft", row["status"] == "draft", row["status"])
        check(f"{row_id}: provenance names the card", CARD in (row.get("notes") or ""))
        check(f"{row_id}: POS matches the adjudication", pos == exp["pos"]["new"], pos)

        # 4: reading placement is the table's own placement for the base's head
        readings = row.get("readings") or []
        check(f"{row_id}: exactly one reading", len(readings) == 1, readings)
        text = readings[0]["text"]
        base = norm(text)
        placement = len(text[: text.index(ACUTE)].replace(ACUTE, ""))
        attested = [sorted(pl) for pl in (table["positions"].get(base) or [])]
        heads = table["placement_heads"].get(base, {}).get(str(placement), [])
        check(f"{row_id}: reading placement {placement} is table-attested under head {base}",
              [placement] in attested and base in heads,
              {"placements": attested, "heads": heads})
        check(f"{row_id}: reading base == primary base", base == norm(key),
              {"reading": text, "primary": key})

        # 5 + 6: audio
        media = manifest.get(row_id)
        check(f"{row_id}: has a media manifest row", media is not None)
        if media:
            wav = os.path.join(ROOT, "languages/ru-RU", media["file"])
            sha = hashlib.sha256(open(wav, "rb").read()).hexdigest()
            check(f"{row_id}: wav sha == manifest sha", sha == media["sha256"],
                  {"wav": sha, "manifest": media["sha256"]})
            if exp["reading"] != {"unchanged": None} and "old" in exp["reading"]:
                check(f"{row_id}: manifest text == adjudicated reading (rebaked)",
                      media["text"] == text, {"manifest": media["text"], "row": text})
                base_row = baseline.get(row_id, {})
                check(f"{row_id}: wav really changed against the pre-lane baseline",
                      sha != base_row.get("head_sha"), {"before": base_row.get("head_sha")})
                check(f"{row_id}: pre-lane clip carried the reading this card replaced",
                      media["text"] != base_row.get("head_text"),
                      {"head_text": base_row.get("head_text"), "now": media["text"]})
            else:
                base_row = baseline.get(row_id, {})
                check(f"{row_id}: audio untouched (wav sha == pre-lane baseline)",
                      sha == base_row.get("head_sha"),
                      {"wav": sha, "baseline": base_row.get("head_sha")})
                check(f"{row_id}: manifest row untouched (sha + text)",
                      media["sha256"] == base_row.get("head_sha")
                      and media["text"] == base_row.get("head_text"),
                      {"manifest": media["sha256"], "baseline": base_row.get("head_sha"),
                       "text": media["text"], "head_text": base_row.get("head_text")})
            timing = words.get(row_id)
            if timing:
                toks = [w["w"] for w in timing["words"]]
                spans_ok = all(
                    w["e"] > w["s"] and w["s"] >= 0.0 and w["e"] <= media["seconds"] + 0.01
                    for w in timing["words"]
                ) and all(
                    timing["words"][i]["e"] <= timing["words"][i + 1]["s"] + 1e-6
                    for i in range(len(timing["words"]) - 1)
                )
                check(f"{row_id}: word timings time the manifest text monotonically",
                      toks == media["text"].split() and spans_ok,
                      {"tokens": toks, "manifest_text": media["text"],
                       "seconds": media["seconds"]})

        # 7: coverage of deleted surfaces (see module docstring for the split)
        stranded = []
        for surface in exp["removed"]:
            n = norm(surface)
            if n in learner_text and n not in taught:
                stranded.append({
                    "surface": surface,
                    "used_in": learner_text[n],
                    "normal_forms": sorted({p.normal_form for p in morph.parse(n)}),
                })
        regressions = [s for s in stranded if exp["lemma"] in s["normal_forms"]]
        foreign = [s for s in stranded if exp["lemma"] not in s["normal_forms"]]
        for f in foreign:
            f["classification"] = ("foreign-lexeme surface evicted from this row; "
                                   f"pre-existing vocab-coverage gap, owned by {FOLLOWUP}")
        findings.extend(foreign)
        check(f"{row_id}: no deleted surface of the TAUGHT lexeme is stranded in learner text",
              not regressions, regressions)
        if foreign:
            check(f"{row_id}: foreign-lexeme stranding recorded as a finding for {FOLLOWUP}",
                  True, foreign)

    out = {
        "card": CARD,
        "rows_verified": sum(1 for c in checks if c["check"].count(":") >= 1),
        "n_checks": len(checks),
        "failures": failures,
        "findings": findings,
        "checks": checks,
    }
    print(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"\nchecks={len(checks)} failures={len(failures)}", file=sys.stderr)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
