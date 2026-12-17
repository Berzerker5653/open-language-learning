#!/usr/bin/env python3
"""Surgical catalog re-pin for ru-RU 0.5.7 (board t_55446456, owner grant 2026-12-16 21:24).

Adapted from RC-0.5.6-2026-12-01/repin-catalog.py (same line-surgical mechanics:
the live file is prettier-formatted with collapsed one-line arrays; JSON
re-serialization would reformat the whole file and redden fmt:check).

Patches ONLY the ru entry's version/url/sha256/size_bytes lines, then asserts:
  - result parses as JSON
  - pack-id set identical before/after
  - per-entry semantic diff touches only the four allowed fields
  - the ja entry is byte-identical (ja 0.4.18 is published+owned; do not act)
  - whole-file unified diff touches ONLY the 4 expected lines

Usage: repin-catalog.py <catalog> <sha-ru> <size-ru> [--dry]
"""
import json, re, sys, difflib

CAT = sys.argv[1]
SHA_RU, SIZE_RU = sys.argv[2], int(sys.argv[3])
DRY = "--dry" in sys.argv

TARGETS = {
    "org.openlanguage.ru-ru.reference": {
        "version": "0.5.7",
        "url": "https://github.com/Berzerker5653/open-language-learning/releases/download/org.openlanguage.ru-ru.reference-0.5.7/ru-ru-reference-0.5.7.lpk",
        "sha256": SHA_RU,
        "size_bytes": SIZE_RU,
    },
}
ALLOWED = {"version", "url", "sha256", "size_bytes"}

assert len(SHA_RU) == 64 and all(c in "0123456789abcdef" for c in SHA_RU), f"bad sha {SHA_RU}"
assert SIZE_RU > 10_000_000, f"implausible size {SIZE_RU}"

old_text = open(CAT, encoding="utf-8").read()
old_data = json.loads(old_text)
ids_before = sorted(p["pack_id"] for p in old_data["packs"])
assert ids_before == ["org.openlanguage.ja-jp.reference", "org.openlanguage.ru-ru.reference"], ids_before
before_by_id = {p["pack_id"]: dict(p) for p in old_data["packs"]}

lines = old_text.splitlines(keepends=True)

def entry_slice(pid):
    """Return (start, end) line indices of the object containing '"pack_id": "<pid>"'.
    Prettier formats one JSON value per line and opens/closes objects alone, so the
    object start is the nearest preceding line that is exactly whitespace+'{'."""
    idx = next(i for i, l in enumerate(lines) if f'"pack_id": "{pid}"' in l)
    anchor_indent = len(lines[idx]) - len(lines[idx].lstrip())  # pack_id line's own indent (fields level)
    start = next(i for i in range(idx, -1, -1)
                 if lines[i].strip() == "{" and (len(lines[i]) - len(lines[i].lstrip())) < anchor_indent)
    bal = 0
    for j in range(start, len(lines)):
        bal += lines[j].count("{") - lines[j].count("}")
        if bal == 0:
            return start, j
    raise AssertionError(f"unbalanced object from line {start}")

def lit(v):
    return json.dumps(v)

touched = set()
for pid, fields in TARGETS.items():
    i0, i1 = entry_slice(pid)
    for key, value in fields.items():
        pat = re.compile(r'^(\s*)"' + key + r'": .*?(,?)\s*$')
        hit = [k for k in range(i0, i1 + 1) if pat.match(lines[k])]
        assert len(hit) == 1, f"{pid}: expected 1 line for {key}, got {hit}"
        k = hit[0]
        m = pat.match(lines[k])
        eol = "\n" if lines[k].endswith("\n") else ""
        lines[k] = f'{m.group(1)}"{key}": {lit(value)}{m.group(2) if m.group(2) else ""}{eol}'
        touched.add(k)
        print(f"{pid}: {key}: {m.group(0).strip()} -> {value}")

new_text = "".join(lines)
new_data = json.loads(new_text)  # must still parse
after_by_id = {p["pack_id"]: dict(p) for p in new_data["packs"]}
assert sorted(after_by_id) == ids_before, "pack-id set drifted"
for pid in ids_before:
    a, b = before_by_id[pid], after_by_id[pid]
    diff_fields = {k for k in set(a) | set(b) if a.get(k) != b.get(k)}
    if pid in TARGETS:
        assert diff_fields and diff_fields <= ALLOWED, f"{pid}: bad field diff {diff_fields}"
    else:
        assert not diff_fields, f"{pid}: untouched entry drifted {diff_fields}"
    for k in sorted(diff_fields):
        print(f"ASSERT {pid} {k}: {a.get(k)} -> {b.get(k)}")

# whole-file line diff: only the 4 patched lines may differ
udiff = [l for l in difflib.unified_diff(old_text.splitlines(), new_text.splitlines(), lineterm="", n=0)
         if (l.startswith("+") or l.startswith("-")) and not l.startswith(("+++", "---"))]
minus = [l for l in udiff if l.startswith("-")]
plus = [l for l in udiff if l.startswith("+")]
assert len(minus) == 4 and len(plus) == 4, f"expected 4 changed lines, got -{len(minus)}/+{len(plus)}:\n" + "\n".join(udiff)

if DRY:
    print("DRY-RUN: all assertions passed, nothing written")
    sys.exit(0)
open(CAT, "w", encoding="utf-8").write(new_text)
print(f"WROTE {CAT}: 1 entry re-pinned, exactly 4 lines changed")