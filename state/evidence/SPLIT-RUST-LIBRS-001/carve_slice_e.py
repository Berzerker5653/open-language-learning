"""SPLIT-RUST-LIBRS-001 slice E carve: extract the PATH-VIEW-001 unit-path
banner section from lib.rs into pathview.rs.

Measured at base ab44550b (see state/notes/SPLIT-RUST-LIBRS-001.md slice-E
section): the PATH-VIEW-001 banner range is lib.rs L1786-2169 (384 lines:
11-line banner block + blank + 371 item lines + trailing blank), 4 top-level
decls (UnitPathNodeView, unit_kind, unit_path_at, unit_path), ONE cohesive
concept (the Today-tab unit path view). Purity: ZERO hard blockers - the
moved code's stay-side surface is crate-root private fns/types (band_key,
build_plan_view, capstone_pool, derive_pairs, pack_units, unit_gate_holds,
PackUnit - reachable from a descendant module without any visibility change,
rustc-verified) + already-pub(crate) re-exported module items (data_dir,
now_secs, rfc3339_utc, split_item_id, pack_goals, unit_goal_locked,
prereq_satisfied) + external-crate items (lts_storage::Store methods,
lts_langpack, lts_domain, serde, tauri). The moved UnitPathNodeView's fields
gain the field-level pub(crate) prefix because the stay side (current_offer)
reads them (slice-A/D precedent: visibility is not a signature).

Mechanics mirror carve_slice_b/c/d.py: the contiguous banner range moves as a
unit; the only edit is the 'pub(crate)' visibility prefix the module boundary
requires (fn/async fn/struct signature lines + struct field-declaration
lines). No tests move with this section (measured: zero test functions in the
range); the stay-side test surface resolves through the lib.rs glob re-export.

DIFFERENCE from slice D: the PATH-VIEW banner block has NO closing separator
(SEP + comment lines only), so the banner block is located by scanning the
comment run to the first non-comment line, and the item range ends at the
trailing blank before the next banner (UNIT-CAPSTONE-001).

Usage: python3 state/evidence/SPLIT-RUST-LIBRS-001/carve_slice_e.py
Run from the repo root. On a bad carve restore with:
  git checkout -- apps/desktop/src-tauri/src/lib.rs
  rm apps/desktop/src-tauri/src/pathview.rs
"""
import os
import re
import sys

NL = chr(10)
SRC = "apps/desktop/src-tauri/src"
LIB = SRC + "/lib.rs"
PATHVIEW = SRC + "/pathview.rs"

# Section anchors (located by content, not hardcoded line numbers).
BANNER_FIRST = "// ---------------------------------------------------------------------------"
PV_TITLE = "// PATH-VIEW-001 (state/notes/PROGRESS-PATH-DESIGN-001.md phase 1): the unit"
NEXT_BANNER_TITLE = "// UNIT-CAPSTONE-001 (PROGRESSION-UX-AUDIT-2026-11-22"

PATHVIEW_NAMES = [
    "UnitPathNodeView",
    "unit_kind",
    "unit_path",
    "unit_path_at",
]
assert len(PATHVIEW_NAMES) == 4, len(PATHVIEW_NAMES)

PATHVIEW_HEADER = [
    "//! The PATH-VIEW-001 unit-path surface carved out of lib.rs",
    "//! (SPLIT-RUST-LIBRS-001 slice E): the Today-tab unit path view - the",
    "//! derived node-state struct, the node-kind census, the path builder, and",
    "//! the path command that share the section's banner range. Pure move -",
    "//! only the 'pub(crate)' visibility the module boundary requires was added.",
    "//! lib.rs keeps `mod pathview;` + a pub(crate) re-export so every bare",
    "//! reference and the tests-mod `use super::*` resolve unchanged.",
    "",
    "use crate::{",
    "    PackUnit, band_key, build_plan_view, capstone_pool, data_dir, derive_pairs, now_secs,",
    "    pack_goals, pack_units, prereq_satisfied, rfc3339_utc, split_item_id, unit_gate_holds,",
    "    unit_goal_locked,",
    "};",
    "use serde::Serialize;",
    "use std::path::Path;",
]


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        return f.read().split(NL)


def write_lines(path, lines):
    with open(path, "w", encoding="utf-8") as f:
        f.write(NL.join(lines))


def find_line(lines, exact, start=0):
    for i in range(start, len(lines)):
        if lines[i] == exact:
            return i
    raise AssertionError("anchor line not found: " + exact[:60])


def find_line_prefix(lines, prefix, start=0):
    for i in range(start, len(lines)):
        if lines[i].startswith(prefix):
            return i
    raise AssertionError("anchor prefix not found: " + prefix[:60])


def transform(item_lines):
    """Visibility prefix only: fn/async fn/struct signature lines at column 0 +
    struct field-declaration lines. Everything else (bodies, comments,
    attributes, derive lines, continuation lines) passes through byte-identical."""
    out = []
    in_struct = False
    for line in item_lines:
        if line.startswith("fn ") or line.startswith("async fn "):
            out.append("pub(crate) " + line)
            continue
        if line.startswith("struct "):
            in_struct = True
            out.append("pub(crate) " + line)
            continue
        if in_struct:
            if line == "}":
                in_struct = False
                out.append(line)
                continue
            if is_field_line(line):
                indent = line[: len(line) - len(line.lstrip())]
                out.append(indent + "pub(crate) " + line.lstrip())
                continue
            out.append(line)
            continue
        out.append(line)
    return out


def is_field_line(line):
    if not line.startswith("    "):
        return False
    stripped = line[4:]
    if stripped.startswith("#["):
        return False
    colon = stripped.find(":")
    if colon <= 0:
        return False
    name = stripped[:colon]
    if not (name[0].isalpha() or name[0] == "_"):
        return False
    return all(c.isalnum() or c == "_" for c in name)


def name_set(lines, lo, hi):
    decl_re = re.compile(
        r"^(?:pub(?:\([^)]*\))?\s+)?(?:async\s+)?(fn|struct|enum|const|static)\s+([A-Za-z_][A-Za-z0-9_]*)"
    )
    found = set()
    for i in range(lo, hi + 1):
        m = decl_re.match(lines[i])
        if m:
            found.add(m.group(2))
    return found


def main():
    if os.path.exists(PATHVIEW):
        print("ERROR: pathview.rs already exists; refusing to re-carve.")
        return 1

    lib = read_lines(LIB)

    # --- locate the section by content ---
    pv_title_i = find_line(lib, PV_TITLE)
    pv_start = pv_title_i - 1  # banner opening separator
    assert lib[pv_start] == BANNER_FIRST, "PATH-VIEW banner opening separator missing"

    # banner block = SEP + the comment run (NO closing separator in this banner):
    # scan from the title while lines start with "//"; the run ends at the first
    # non-comment line (the blank before the first item).
    j = pv_title_i
    while j < len(lib) and lib[j].startswith("//"):
        j += 1
    banner_end = j - 1  # index of the last comment line
    assert lib[banner_end].startswith("//"), "banner comment run not found"

    items_start = j + 1  # first item line (skip the blank at j)
    assert lib[j] == "", "expected blank line between banner and items, got: " + repr(lib[j])

    # the section ends at the trailing blank before the next banner
    next_title_i = find_line_prefix(lib, NEXT_BANNER_TITLE, banner_end)
    next_sep_i = next_title_i - 1
    assert lib[next_sep_i] == BANNER_FIRST, "next banner (UNIT-CAPSTONE) separator missing"
    pv_end = next_sep_i - 1  # trailing blank line index
    assert lib[pv_end] == "", "expected trailing blank line, got: " + repr(lib[pv_end])

    print("=== detected ranges (1-based inclusive) ===")
    print(f"  PATH-VIEW  {pv_start+1}..{pv_end+1}  ({pv_end-pv_start+1} lines)")
    print(f"  banner     {pv_start+1}..{banner_end+1}  ({banner_end-pv_start+1} lines)")
    print(f"  items      {items_start+1}..{pv_end}  ({pv_end-items_start+1} lines)")

    # --- sanity: name set matches the carved decls ---
    names = name_set(lib, items_start, pv_end - 1)
    if names != set(PATHVIEW_NAMES):
        print(
            f"ERROR: name-set mismatch. missing={sorted(set(PATHVIEW_NAMES)-names)} "
            f"extra={sorted(names-set(PATHVIEW_NAMES))}"
        )
        return 1
    print(f"  name set verified: {len(names)} top-level decls")

    # --- build pathview.rs ---
    lines = list(PATHVIEW_HEADER)
    lines.append("")
    lines.extend(transform(lib[pv_start : banner_end + 1]))  # banner block byte-identical
    lines.append("")
    lines.extend(transform(lib[items_start:pv_end]))  # skip trailing blank
    lines.append("")
    pathview = lines

    # --- build new lib.rs (remove the section, insert 2 glue lines at their
    # rustfmt-sorted positions so cargo fmt is a no-op on the glue) ---
    remove = set(range(pv_start, pv_end + 1))
    new_lib = []
    inserted = {"mod": False, "reexport": False}
    for i, line in enumerate(lib):
        if i in remove:
            continue
        if line == "pub(crate) use settings::*;":
            new_lib.append("pub(crate) use pathview::*;")
            inserted["reexport"] = True
        new_lib.append(line)
        if line == "mod packs;":
            new_lib.append("mod pathview;")
            inserted["mod"] = True
    if not all(inserted.values()):
        print(f"ERROR: glue anchors not found ({inserted}); lib.rs NOT written.")
        return 1

    write_lines(PATHVIEW, pathview)
    write_lines(LIB, new_lib)
    print("")
    print("carve written:")
    print(f"  lib.rs      {len(lib)} -> {len(new_lib)} lines")
    print(f"  pathview.rs {len(pathview)} lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())
