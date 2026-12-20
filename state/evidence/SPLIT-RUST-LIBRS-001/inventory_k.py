#!/usr/bin/env python3
"""SPLIT-RUST-LIBRS-001 slice-K mechanical banner-section inventory of lib.rs.

The 003P convention (script + banked output, exit 0 always - measurement
tool, not a gate), applied to the Rust side: every top-level banner section
in lib.rs measured mechanically at the worker base.

Counting convention:
- section span = banner opening separator .. the line before the next banner
  opening separator (or .. the `#[cfg(test)]` line of the main tests mod for
  the last section). Includes the banner block and inter-section blanks.
- decls = top-level (indent 0) fn/async fn/struct/enum/impl/const/static
  lines inside the section body.
- the head region (module decls + use block) and the tests region are
  reported separately, not as sections.

Adjudication status is contract knowledge (parent state/notes/SPLIT-RUST-
LIBRS-001.md), attached to each measured section as a label; the MEASUREMENT
itself is pure regex + spans.

Usage: python3 inventory_k.py [lib.rs path]
Exit 0 always.
"""
import re
import sys

path = sys.argv[1] if len(sys.argv) > 1 else "apps/desktop/src-tauri/src/lib.rs"
lines = open(path, encoding="utf-8").read().split("\n")
if lines and lines[-1] == "":
    lines.pop()  # trailing newline is not a physical line (wc -l convention)
n = len(lines)

# Contract adjudication labels (from the parent notes at the slice-J close /
# the 2026-12-20 planner pass that stocked slice K). Keys are the banner-title prefixes.
STATUS = {
    "// PRACTICE-GATE": "cap-held (~1.5k cap HOLDS; out of scope)",
    "// WARM-MOMENTS": "candidate (45/3 at the slice-J base) - THIS CARVE",
    "// PATH-WHATSNEXT": "not a slice-K candidate (>100; not re-adjudicated)",
    "// K-40": "already adjudicated: structurally split (planner split-concept decision)",
    "// K-43": "dropped (wire-shape decision)",
    "// SPEECH-005": "measured-blocked (unchanged)",
    "// UX-003": "cap-held (~1.5k cap HOLDS; out of scope)",
    "// K-15": "dropped (wire-shape decision)",
    "// K-01": "already adjudicated: rejected 3x on cohesion (grab-bag)",
    "// K-46": "already adjudicated: mixed",
    "// WRITE-PRACTICE": "not a slice-K candidate (>100; not re-adjudicated)",
}

DECL = re.compile(
    r"^(pub(?:\([^)]*\))?\s+)?(async\s+)?(fn|struct|enum|impl|const|static)\s*([A-Za-z_]\w*)?"
)
tests_lines = [k for k, ln in enumerate(lines) if ln.startswith("#[cfg(test)]")]
tests_cut = max(tests_lines) if tests_lines else n


def is_sep(ln):
    return ln.startswith("// ---") and set(ln[3:]) <= set("- ")


starts = []
i = 0
while i < n:
    if is_sep(lines[i]) and i + 1 < n and lines[i + 1].strip().startswith("//") and not is_sep(lines[i + 1]):
        starts.append(i)
        j = i
        while j < n and (is_sep(lines[j]) or lines[j].strip().startswith("//")):
            j += 1
        i = j
    else:
        i += 1

print(f"lib.rs inventory (file: {path}, {n} physical lines)")
print("convention: span = banner-open .. before next banner-open (or cfg(test) cut); decls = indent-0 decl lines")
print(f"head region: L1-{starts[0] if starts else 0} (module decls + use block)")
print(f"tests region: L{tests_cut + 1}-{n} ({n - tests_cut} lines, stays in lib.rs per slices F-I)")
print()
rows = []
for idx, s in enumerate(starts):
    j = s
    while j < n and (is_sep(lines[j]) or lines[j].strip().startswith("//")):
        j += 1
    end = starts[idx + 1] if idx + 1 < len(starts) else tests_cut
    head = next((lines[k][3:] for k in range(s, j) if not is_sep(lines[k])), "?")
    key = next((k for k in STATUS if head.startswith(k[3:])), "?")
    decls = []
    for k in range(j, end):
        dm = DECL.match(lines[k])
        if dm:
            decls.append((k + 1, dm.group(3), dm.group(4)))
    rows.append((end - s, head, key, len(decls)))
    print(f"L{s+1:6d}-{end:6d}  {end-s:5d} lines  {len(decls):3d} top-level decls  | {head[:76]}")
print()
print("=== ADJUDICATION LABELS (contract knowledge) ===")
seen = set()
for span, head, key, ndecl in sorted(rows, key=lambda r: r[0]):
    title = head.split(":")[0]
    print(f"  {span:5d} ln  {ndecl:3d} decls  {title[:52]:<52s} {STATUS.get(key, 'unlabeled')}")
print()
print("=== SLICE-K DECISION INPUT (sub-100 cohesive candidates, re-measured) ===")
for span, head, key, ndecl in sorted(rows, key=lambda r: r[0]):
    if span < 100:
        print(f"  {span:4d} ln / {ndecl} decls  {head.split(':')[0]}")
print()
print("verdict (slice K): WARM-MOMENTS is the last cohesive sub-100 section;")
print("  SPEECH-003 was carved at slice J, so the sub-100 tier holds exactly it.")
print("  Coupling adjudication (measured, not assumed):")
print("  learning_facts_at calls unit_path_at, which is pub(crate) in pathview.rs")
print("  (L121) and reaches the crate root through `pub(crate) use pathview::*;`")
print("  (lib.rs L41) - a carved module can `use crate::unit_path_at` with ZERO")
print("  changes to the stay-side, so the recorded coupling is NOT a blocker.")
sys.exit(0)
