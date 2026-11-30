#!/usr/bin/env python3
"""FIX-RU-SIDECAR-DELIVERY-001 validation gate (read-only, exits non-zero on any violation).

Proves, against the SHIPPED clips (wav headers, not prose):
  1. every applied id's sidecar row is absent (plain-render fallback) or has
     spans within the clip duration, monotonic (s>=0, e<=dur, e>=s, s monotonic);
  2. media/manifest.jsonl `seconds` matches the on-disk wav header duration
     (tolerance 10 ms) for every applied id;
  3. recomputed rows carry the manifest's own single text token as `w`;
  4. the WHOLE sidecar stays schema-valid + monotonic and id-unique
     (same check as scripts/generate-word-timings.py check_schema);
  5. rows for ids OUTSIDE the applied list are byte-identical to git HEAD
     (this lane touched nothing it did not own).

Usage: python3 state/evidence/FIX-RU-SIDECAR-DELIVERY-001/validate_sidecar.py
"""
from __future__ import annotations

import json
import subprocess
import sys
import wave
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
PACK = REPO / "languages/ru-RU"
APPLIED = REPO / "state/evidence/RU-DELIVERY-REPAIR-001/applied-ids-all.txt"

errors: list[str] = []


def check(cond: bool, msg: str) -> None:
    if not cond:
        errors.append(msg)


def main() -> int:
    applied = [x.strip() for x in APPLIED.read_text(encoding="utf-8").splitlines() if x.strip()]
    manifest: dict[str, dict] = {}
    for l in (PACK / "media/manifest.jsonl").read_text(encoding="utf-8").splitlines():
        if l.strip():
            r = json.loads(l)
            manifest[r["id"]] = r

    text = (PACK / "media/words.jsonl").read_text(encoding="utf-8")
    sidecar: dict[str, dict] = {}
    seen_ids: set[str] = set()
    n_rows = 0
    for l in text.splitlines():
        if not l.strip():
            errors.append("blank line in sidecar")
            continue
        n_rows += 1
        o = json.loads(l)
        ident = o["id"]
        check(ident not in seen_ids, f"duplicate sidecar id {ident}")
        seen_ids.add(ident)
        prev_s = -1.0
        ws = o.get("words")
        if ws is not None:
            for w in ws:
                check(isinstance(w.get("w"), str)
                      and isinstance(w.get("s"), (int, float))
                      and isinstance(w.get("e"), (int, float)),
                      f"{ident}: bad word fields")
                check(w["e"] >= w["s"] and w["s"] >= prev_s, f"{ident}: non-monotonic times")
                prev_s = w["s"]
        sidecar[ident] = o

    n_absent = n_ok = 0
    for ident in applied:
        m = manifest.get(ident)
        check(m is not None, f"{ident}: no manifest row")
        if m is None:
            continue
        wav = PACK / m["file"]
        check(wav.exists(), f"{ident}: shipped wav missing")
        if not wav.exists():
            continue
        with wave.open(str(wav)) as wf:
            dur = wf.getnframes() / wf.getframerate()
        check(abs(dur - m["seconds"]) <= 0.01,
              f"{ident}: manifest seconds {m['seconds']} != wav header {dur:.3f}")
        row = sidecar.get(ident)
        if row is None or row.get("words") is None:
            n_absent += 1  # plain-render fallback — allowed branch of the contract
            continue
        n_ok += 1
        for w in row["words"]:
            check(0.0 <= w["s"] and w["e"] <= dur and w["e"] >= w["s"],
                  f"{ident}: span [{w['s']}, {w['e']}] outside clip duration {dur:.3f}")
        tokens = m["text"].split()
        if len(tokens) == 1 and len(row["words"]) == 1:
            check(row["words"][0]["w"] == tokens[0],
                  f"{ident}: w {row['words'][0]['w']!r} != manifest token {tokens[0]!r}")

    # 5. untouched rows byte-identical vs HEAD
    head = subprocess.run(
        ["git", "-C", str(REPO), "show", "HEAD:languages/ru-RU/media/words.jsonl"],
        capture_output=True, text=True, check=True).stdout
    head_rows = {}
    for l in head.splitlines():
        if l.strip():
            o = json.loads(l)
            head_rows[o["id"]] = l
    applied_set = set(applied)
    changed_unowned = [i for i, l in ((json.loads(l)["id"], l) for l in text.splitlines() if l.strip())
                       if i not in applied_set and head_rows.get(i) != l]
    check(not changed_unowned, f"unowned rows changed: {changed_unowned[:5]}")
    removed_unowned = [i for i in head_rows if i not in applied_set and i not in seen_ids]
    check(not removed_unowned, f"unowned rows removed: {removed_unowned[:5]}")

    owned = [i for i in applied if i in head_rows]
    print(f"sidecar_rows={n_rows} applied={len(applied)} "
          f"owned_rows_before={len(owned)} owned_rows_after={n_ok} absent_ok={n_absent}")
    if errors:
        print(f"FAIL: {len(errors)} violation(s)")
        for e in errors[:20]:
            print("  " + e)
        return 1
    print("PASS: every applied id satisfies the invariant (present-and-matching or absent-fallback); "
          "manifest seconds match wav headers; whole sidecar schema-valid, monotonic, id-unique; "
          "unowned rows byte-identical to HEAD")
    return 0


if __name__ == "__main__":
    sys.exit(main())
