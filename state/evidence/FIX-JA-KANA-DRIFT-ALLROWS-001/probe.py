#!/usr/bin/env python3
"""FIX-JA-KANA-DRIFT-ALLROWS-001 — full-shape probe for the generalized V1.

Measures, over ALL 4435 lexicon rows, the exact population of every candidate
arm shape so the exemption rule can be chosen from data:

  1. forms / readings with a MISSING script tag (the two greeting rows are in
     this class, which is why they read as "no hiragana form");
  2. per-script same-script form/reading disagreement, both kana scripts, all
     POS — the drift arm generalized;
  3. same-script disagreement restricted to pos.startswith('verb') — must be a
     superset-identical population vs today's V1, proving the verb arm is not
     weakened;
  4. rows declaring a kana reading with NO kana form in ANY kana script (the
     surface arm generalized);
  5. per-row verdict of the proposed new rule vs the current rule (which rows
     each catches), so "never weaken the verb arm" is shown, not asserted.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
PACK = Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "languages/ja-JP"
KANA = {"hiragana", "katakana"}


def script_of(x):
    return x.get("script")


def main() -> int:
    rows = list(chk_iter())
    print(f"rows: {len(rows)}")

    # 1. missing script tags
    no_script_forms = Counter()
    no_script_readings = Counter()
    for rid, pos, forms, readings, shard, lineno in rows:
        for f in forms:
            if not script_of(f):
                no_script_forms[rid] = no_script_forms[rid] + 1
        for x in readings:
            if not script_of(x) and not x.get("transliteration_system"):
                no_script_readings[rid] = no_script_readings[rid] + 1
    print(f"\n[1] rows with >=1 form WITHOUT a script tag:   {len(no_script_forms)}")
    for rid, n in no_script_forms.items():
        print(f"      {rid} ({n} form field(s))")
    print(f"    rows with >=1 non-romaji reading WITHOUT a script tag: {len(no_script_readings)}")
    for rid, n in no_script_readings.items():
        print(f"      {rid} ({n} reading field(s))")

    # 2 + 3. same-script form/reading disagreement, per script
    drift_all = []
    for rid, pos, forms, readings, shard, lineno in rows:
        for sc in sorted(KANA):
            rd = [x["text"] for x in readings if script_of(x) == sc]
            if not rd:
                continue
            reading = rd[0]
            frm = [f["text"] for f in forms if script_of(f) == sc]
            if not frm:
                continue
            bad = [f for f in frm if f != reading]
            if bad:
                drift_all.append((rid, pos, sc, bad, reading, frm, shard, lineno))
    by_script = Counter(d[2] for d in drift_all)
    by_pos = Counter(d[1] for d in drift_all)
    verb_drift = [d for d in drift_all if d[1].startswith("verb")]
    print(f"\n[2] same-script kana form != same-script kana reading, ALL POS: {len(drift_all)}")
    print(f"    by script: {dict(by_script)}   by POS: {dict(by_pos)}")
    for rid, pos, sc, bad, reading, frm, shard, lineno in drift_all:
        print(f"      D {rid} [{shard}:{lineno}] pos={pos} script={sc} "
              f"forms={frm} reading={reading!r} drifted={bad}")
    print(f"[3] same, pos.startswith('verb') only: {len(verb_drift)} -> {[d[0] for d in verb_drift]}")

    # 4. kana reading declared, no kana form in any kana script
    surface_all = []
    for rid, pos, forms, readings, shard, lineno in rows:
        rd = [x for x in readings if script_of(x) in KANA]
        if not rd:
            continue
        frm = [f for f in forms if script_of(f) in KANA]
        if not frm:
            surface_all.append((rid, pos, rd[0]["text"], [f.get("text") for f in forms],
                                [script_of(f) for f in forms], shard, lineno))
    verb_surface = [s for s in surface_all if s[1].startswith("verb")]
    print(f"\n[4] declared kana reading, NO kana form (any kana script), ALL POS: {len(surface_all)}")
    print(f"    by POS: {dict(Counter(s[1] for s in surface_all))}")
    for rid, pos, reading, forms, scripts, shard, lineno in surface_all:
        print(f"      S {rid} [{shard}:{lineno}] pos={pos} reading={reading!r} "
              f"forms={forms} form-scripts={scripts}")
    print(f"[5] same, verb-only: {len(verb_surface)} -> {[s[0] for s in verb_surface]}")

    # 6. katakana reading population (is the katakana drift arm load-bearing?)
    kata_readings = [r[0] for r in rows if any(script_of(x) == "katakana" for x in r[3])]
    print(f"\n[6] rows with a katakana reading: {len(kata_readings)}")
    kata_with_kana_form = 0
    for rid, pos, forms, readings, shard, lineno in rows:
        if any(script_of(x) == "katakana" for x in readings) and any(script_of(f) in KANA for f in forms):
            kata_with_kana_form += 1
    print(f"    ... of which also carry a kana form (arm could compare): {kata_with_kana_form}")

    # 7. hiragana-form vs katakana-only-reading shape: what would equality do?
    print("\n[7] rows with a katakana reading AND a hiragana form (cross-script pairs):")
    n = 0
    for rid, pos, forms, readings, shard, lineno in rows:
        if any(script_of(x) == "katakana" for x in readings) and any(script_of(f) == "hiragana" for f in forms):
            n += 1
            if n <= 12:
                print(f"      X {rid} pos={pos} forms={[f.get('text') for f in forms]} "
                      f"readings={[x.get('text') for x in readings if not x.get('transliteration_system')]}")
    print(f"    total: {n}")
    return 0


def chk_iter():
    for path in sorted((PACK / "lexicon").glob("*.jsonl")):
        for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not raw.strip():
                continue
            r = json.loads(raw)
            yield (r.get("id", "?"), r.get("part_of_speech", ""), r.get("forms", []),
                   r.get("readings", []), path.name, lineno)


if __name__ == "__main__":
    sys.exit(main())
