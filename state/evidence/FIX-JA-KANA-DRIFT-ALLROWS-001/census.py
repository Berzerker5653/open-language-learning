#!/usr/bin/env python3
"""FIX-JA-KANA-DRIFT-ALLROWS-001 — pre-change measurement of the V1 generalization.

Answers three questions over ALL lexicon rows, POS-blind (nothing here is
recalled; every number in gates.log comes from this script's output):

  A) rows with a hiragana reading AND >=1 hiragana form whose forms != reading
     (the form==reading equality arm, generalized past pos.startswith("verb"));
  B) rows with a hiragana reading and NO hiragana form (the missing-kana-surface
     arm, generalized) — with each offender's actual form/readings scripts, so
     the exemption shape can be decided from data;
  C) the same two arms restricted to the verb scope, i.e. what V1 covers today.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]

PACK = Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "languages/ja-JP"

sys.path.insert(0, str(REPO / "scripts"))
import check_ja_lexicon as chk  # noqa: E402


def kana_scripts(x):
    return x.get("script")


def main() -> int:
    arm_a, arm_b = [], []
    verb_arm_a, verb_arm_b = [], []
    total = 0
    with_hira_reading = 0
    pos_counter_a = Counter()
    pos_counter_b = Counter()

    for path, lineno, row in chk.iter_rows(PACK):
        total += 1
        rid = row.get("id", "?")
        pos = row.get("part_of_speech", "")
        forms = row.get("forms", [])
        readings = row.get("readings", [])
        hira_reading = next((x["text"] for x in readings if x.get("script") == "hiragana"), None)
        if hira_reading is None:
            continue
        with_hira_reading += 1
        hira_forms = [f["text"] for f in forms if f.get("script") == "hiragana"]
        rec = {
            "id": rid,
            "pos": pos,
            "shard": path.name,
            "lineno": lineno,
            "hira_reading": hira_reading,
            "hira_forms": hira_forms,
            "form_scripts": Counter(f.get("script") for f in forms),
            "forms": [f.get("text") for f in forms],
            "reading_scripts": Counter(x.get("script") for x in readings),
            "readings": [x.get("text") for x in readings if not x.get("transliteration_system")],
        }
        if not hira_forms:
            arm_b.append(rec)
            pos_counter_b[pos] += 1
            if pos.startswith("verb"):
                verb_arm_b.append(rec)
        else:
            drifted = [f for f in hira_forms if f != hira_reading]
            if drifted:
                arm_a.append(rec)
                pos_counter_a[pos] += 1
                if pos.startswith("verb"):
                    verb_arm_a.append(rec)

    print(f"pack: {PACK}")
    print(f"total lexicon rows:                    {total}")
    print(f"rows with a hiragana reading:          {with_hira_reading}")
    print()
    print(f"ARM A (form==reading), ALL POS:        {len(arm_a)}")
    print(f"  by part_of_speech:                   {dict(pos_counter_a)}")
    for r in arm_a:
        print(f"  A {r['id']} [{r['shard']}:{r['lineno']}] pos={r['pos']} "
              f"forms={r['hira_forms']} reading={r['hira_reading']!r} "
              f"all-forms={r['forms']}")
    print(f"ARM A restricted to pos.startswith('verb'): {len(verb_arm_a)} "
          f"-> {[r['id'] for r in verb_arm_a]}")
    print()
    print(f"ARM B (declared hiragana reading, NO hiragana form), ALL POS: {len(arm_b)}")
    print(f"  by part_of_speech:                   {dict(pos_counter_b)}")
    for r in arm_b:
        print(f"  B {r['id']} [{r['shard']}:{r['lineno']}] pos={r['pos']} "
              f"reading={r['hira_reading']!r} form-scripts={dict(r['form_scripts'])} "
              f"forms={r['forms']} readings={r['readings']}")
    print(f"ARM B restricted to pos.startswith('verb'): {len(verb_arm_b)} "
          f"-> {[r['id'] for r in verb_arm_b]}")
    print()

    # The current verb-scope ALLOW set: does each entry still fire?
    hard, all_v, _ = chk.check(PACK)
    print(f"checker today: {len(all_v)} violation(s), {len(hard)} hard; ALLOW keys={sorted(chk.ALLOW)}")
    for v in all_v:
        print(f"  today: {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
