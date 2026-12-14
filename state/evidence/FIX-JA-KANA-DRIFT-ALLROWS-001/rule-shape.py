#!/usr/bin/env python3
"""FIX-JA-KANA-DRIFT-ALLROWS-001 — rule-shape decision measurements.

Proves, from the real pack, that the chosen generalization is strictly
non-weakening for the verb arm, and sizes the blast radius of each design
choice:

  M1  rows declaring >1 kana reading in one script (the population where a
      "form must be one of the row's same-script readings" rule differs from
      "form must equal the first reading") — by POS;
  M2  verb rows carrying a kana form ONLY in katakana (the only shape where an
      any-kana-script surface arm could be looser than today's hiragana-only
      arm) — expect 0;
  M3  old-rule vs new-rule flagged sets, computed on the live pack, split
      verb / non-verb: the verb-flagged set must be IDENTICAL, and the
      non-verb set is the new coverage;
  M4  pick_reading simulation (the engine's own selection rule, ported from
      apps/desktop/src-tauri/src/lib.rs) for the two script-tag-less greeting
      rows, before and after adding the missing script tag — the learner-
      visible reading choice must not move.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
PACK = Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "languages/ja-JP"
KANA = ("hiragana", "katakana")


def rows():
    for path in sorted((PACK / "lexicon").glob("*.jsonl")):
        for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not raw.strip():
                continue
            r = json.loads(raw)
            yield (path.name, lineno, r)


def kana_readings(row, script):
    return [x["text"] for x in row.get("readings", []) if x.get("script") == script]


def kana_forms(row, script):
    return [f["text"] for f in row.get("forms", []) if f.get("script") == script]


def old_rule(row):
    """Today's V1, verbatim in behaviour (verb scope, hiragana first-reading)."""
    if not row.get("part_of_speech", "").startswith("verb"):
        return []
    reading = next((x["text"] for x in row.get("readings", []) if x.get("script") == "hiragana"), None)
    if not reading:
        return []
    forms = [f["text"] for f in row.get("forms", []) if f.get("script") == "hiragana"]
    if not forms:
        return ["V1-surface"]
    return ["V1-drift"] if any(f != reading for f in forms) else []


def new_rule(row):
    """The POS-blind V1 AS IMPLEMENTED by this card: same-script comparison
    against the first reading declared in that script, plus a script-aware
    surface requirement (any kana form satisfies a kana reading)."""
    out = []
    kana_reading = False
    kana_form = False
    for sc in KANA:
        reads = kana_readings(row, sc)
        forms = kana_forms(row, sc)
        if reads:
            kana_reading = True
        if forms:
            kana_form = True
        if reads and forms:
            bad = [f for f in forms if f != reads[0]]
            if bad:
                out.append(f"V1-drift[{sc}]")
    if kana_reading and not kana_form:
        out.append("V1-surface")
    return out


def loose_rule(row):
    """The alternative shape that was CONSIDERED and rejected: satisfy the drift
    arm when the form matches ANY reading in the script. Kept here as a
    measurement so the rejection stays evidence: it flags strictly fewer rows,
    and the only rows it excuses are the multi-reading ones (measured: the
    topic particle plus the `he` particle row, which V1 passes anyway)."""
    out = []
    kana_reading = False
    kana_form = False
    for sc in KANA:
        reads = kana_readings(row, sc)
        forms = kana_forms(row, sc)
        if reads:
            kana_reading = True
        if forms:
            kana_form = True
        if reads and forms:
            bad = [f for f in forms if f not in set(reads)]
            if bad:
                out.append(f"V1-drift[{sc}]")
    if kana_reading and not kana_form:
        out.append("V1-surface")
    return out


def pick_reading(readings, primary_script):
    """Port of apps/desktop/src-tauri/src/lib.rs::pick_reading (lines 999-1018)."""
    usable = [r for r in readings if "transliteration_system" not in r]
    chosen = None
    for r in usable:
        if primary_script is not None and r.get("script") != primary_script:
            chosen = r
            break
    if chosen is None and usable:
        chosen = usable[0]
    if chosen is None:
        return None
    t = chosen.get("text")
    return t if t else None


def main() -> int:
    print(f"pack: {PACK}\n")

    # M1
    multi = Counter()
    multi_ids = {}
    for _, _, r in rows():
        pos = r.get("part_of_speech", "")
        for sc in KANA:
            n = len(kana_readings(r, sc))
            if n > 1:
                multi[(sc, pos)] += 1
                multi_ids.setdefault((sc, pos), []).append((r["id"], kana_readings(r, sc),
                                                            kana_forms(r, sc)))
    print("M1 rows with >1 kana reading in one script, by (script, POS):")
    for k, v in sorted(multi.items()):
        print(f"    {k}: {v}")
    for k, lst in multi_ids.items():
        for rid, reads, forms in lst:
            print(f"      {k} {rid} readings={reads} forms={forms}")

    # M2
    verb_katakana_only = []
    for _, _, r in rows():
        if not r.get("part_of_speech", "").startswith("verb"):
            continue
        if kana_readings(r, "hiragana") and not kana_forms(r, "hiragana"):
            verb_katakana_only.append((r["id"], kana_forms(r, "katakana"),
                                       [f.get("text") for f in r.get("forms", [])]))
    print(f"\nM2 verb rows with a hiragana reading but no hiragana form "
          f"(any-kana surface arm could differ here): {len(verb_katakana_only)}")
    for t in verb_katakana_only:
        print(f"      {t}")

    # M3
    posmap = {r["id"]: r.get("part_of_speech", "") for _, _, r in rows()}
    old_flags, new_flags = {}, {}
    for _, _, r in rows():
        rid = r["id"]
        old_flags[rid] = old_rule(r)
        new_flags[rid] = new_rule(r)
    verb_ids = {i for i, p in posmap.items() if p.startswith("verb")}
    nonverb_ids = set(posmap) - verb_ids

    old_v = {i for i in verb_ids if old_flags[i]}
    new_v = {i for i in verb_ids if new_flags[i]}
    old_n = {i for i in nonverb_ids if old_flags[i]}
    new_n = {i for i in nonverb_ids if new_flags[i]}
    print(f"\nM3 verb rows flagged   old={sorted(old_v)}")
    print(f"    verb rows flagged   new={sorted(new_v)}")
    print(f"    verb-flagged sets identical: {old_v == new_v}  (lost: {sorted(old_v - new_v)}, gained: {sorted(new_v - old_v)})")
    print(f"    non-verb rows flagged old={sorted(old_n)} new={sorted(new_n)}")
    for i in sorted(new_n):
        print(f"      NEW COVERAGE {i} pos={posmap[i]} flags={new_flags[i]}")

    # M4
    print("\nM4 pick_reading simulation (engine rule ported from lib.rs):")
    targets = {"ja.lex.greeting.konnichiwa", "ja.expr.introduction.hajimemashite"}
    for _, _, r in rows():
        if r["id"] not in targets:
            continue
        forms = r["forms"]
        prim = next(f for f in forms if f.get("is_primary"))
        before = pick_reading(r["readings"], prim.get("script"))
        after_forms = [dict(f, script="hiragana") if f is prim and not f.get("script") else f for f in forms]
        prim_after = next(f for f in after_forms if f.get("is_primary"))
        after = pick_reading(r["readings"], prim_after.get("script"))
        fed = [x["text"] for x in r["readings"] if x.get("script")]
        print(f"    {r['id']}: primary-script {prim.get('script')!r} -> "
              f"{prim_after.get('script')!r}; picked reading {before!r} -> {after!r}; "
              f"equal={before == after}; bake-fed script readings={fed}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
