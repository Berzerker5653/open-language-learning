"""SPLIT-RUST-LIBRS-001 slice F carve: extract the UNIT-CAPSTONE-001
section-capstone banner section from lib.rs into capstone.rs.

Measured at base 553c0766 (see state/notes/SPLIT-RUST-LIBRS-001.md slice-F
section): the UNIT-CAPSTONE-001 banner range is lib.rs L1788-2065 (278 lines:
12-line banner block WITH closing separator + blank + 264 item lines +
trailing blank), 11 top-level decls (CAPSTONE_ITEM_CAP, CAPSTONE_ITEM_SECONDS,
band_key, capstone_pool, capstone_select, capstone_passes, capstone_plan_at,
capstone_plan, CapstoneResultView, capstone_complete_at, capstone_complete),
ONE cohesive concept (the section capstone review). Pick-by-measurement:
largest still-clean cohesive candidate (WRITE-001 229/6, K-01 208/16 grab-bag,
K-46 157/12 mixed, PROGRESS-STATS 143/5, GAME-001 139/6, SPEECH-003 63/4).

Purity: ZERO hard blockers. Cross-boundary surface (measured):
  - pathview.rs (sibling module) consumes band_key (L278/L334) and
    capstone_pool (L342) via `use crate::{...}` -> both gain the pub(crate)
    prefix; the lib.rs glob re-export makes them resolve at the crate root
    (slice-B/C/D/E mechanism: settings.rs pack_goals / home.rs lexicon_entries
    reach pathview.rs the same way).
  - lib.rs tests (`use super::*`) consume capstone_plan_at,
    capstone_complete_at, capstone_passes and read CapstoneResultView fields
    (res.items/res.correct/res.passed) -> those 3 fns + the struct + its 3
    field lines gain the pub(crate) prefix (slice-E precedent: visibility is
    not a signature).
  - lts_command_table! (lib.rs) lists capstone_plan/capstone_complete -> the
    two #[tauri::command] fns gain the pub(crate) prefix (slice-E unit_path
    precedent; the macro resolves the bare name through the glob re-export).
  - capstone_select + the two consts are consumed ONLY inside the moved
    section -> they stay private (byte-identical, NO prefix). This is the
    slice-F deviation from slice E's uniform transform: the prefix set is
    per-item, not blanket.
Everything else the moved code references is crate-root private items
reachable from a descendant module (PlanView, PlanItemView, PackUnit,
pack_units - pathview.rs precedent), crate-root-re-exported pub(crate) items
(data_dir, fnv1a, lexicon_entries, now_secs, orth_entries, pack_goals,
rfc3339_utc), the ctx module const (PACK_NOT_INSTALLED - catalog.rs
precedent: `use crate::ctx::PACK_NOT_INSTALLED;`), or external-crate/std
items (lts_storage, lts_langpack, lts_domain, tauri, serde, std).

Mechanics mirror carve_slice_b/c/d/e.py: the contiguous banner range moves as
a unit; the banner block has a CLOSING separator (slice-C/D pattern: scan the
comment run to the "// ---" line). Measurement at base: every prefixed
signature stays under the 100-char max_width, so the rustfmt re-wrap set is
EMPTY.

Usage: python3 state/evidence/SPLIT-RUST-LIBRS-001/carve_slice_f.py
Run from the repo root. On a bad carve restore with:
  git checkout -- apps/desktop/src-tauri/src/lib.rs
  rm apps/desktop/src-tauri/src/capstone.rs
"""
import os
import re
import sys

NL = chr(10)
SRC = "apps/desktop/src-tauri/src"
LIB = SRC + "/lib.rs"
CAPSTONE = SRC + "/capstone.rs"

# Section anchors (located by content, not hardcoded line numbers).
BANNER_FIRST = "// ---------------------------------------------------------------------------"
UC_TITLE = "// UNIT-CAPSTONE-001 (PROGRESSION-UX-AUDIT-2026-11-22 \u00a7B8, the B8-lite"
NEXT_BANNER_TITLE = "// WARM-MOMENTS-001 (ADR-0002 amendment, calm-but-warm): the gentle-facts"

CAPSTONE_NAMES = [
    "CAPSTONE_ITEM_CAP",
    "CAPSTONE_ITEM_SECONDS",
    "band_key",
    "capstone_pool",
    "capstone_select",
    "capstone_passes",
    "capstone_plan_at",
    "capstone_plan",
    "CapstoneResultView",
    "capstone_complete_at",
    "capstone_complete",
]
assert len(CAPSTONE_NAMES) == 11, len(CAPSTONE_NAMES)

# Items that cross the module boundary and gain the pub(crate) prefix
# (measured consumer set: pathview.rs, lib.rs tests, lts_command_table!).
PREFIX_ITEMS = {
    "band_key",
    "capstone_pool",
    "capstone_passes",
    "capstone_plan_at",
    "capstone_plan",
    "CapstoneResultView",
    "capstone_complete_at",
    "capstone_complete",
}
# Items consumed ONLY inside the moved section: byte-identical, NO prefix.
NO_PREFIX_ITEMS = {"CAPSTONE_ITEM_CAP", "CAPSTONE_ITEM_SECONDS", "capstone_select"}
assert PREFIX_ITEMS | NO_PREFIX_ITEMS == set(CAPSTONE_NAMES)
assert not (PREFIX_ITEMS & NO_PREFIX_ITEMS)

CAPSTONE_HEADER = [
    "//! The UNIT-CAPSTONE-001 section-capstone surface carved out of lib.rs",
    "//! (SPLIT-RUST-LIBRS-001 slice F): the section review node - the recall",
    "//! pool, the deterministic selection, the gate math, the plan + complete",
    "//! commands, and the section-key contract (band_key) they share. Pure",
    "//! move - only the 'pub(crate)' visibility the module boundary requires",
    "//! was added. lib.rs keeps `mod capstone;` + a pub(crate) re-export so",
    "//! every bare reference and the tests-mod `use super::*` resolve unchanged.",
    "",
    "use crate::ctx::PACK_NOT_INSTALLED;",
    "use crate::{",
    "    PackUnit, PlanItemView, PlanView, data_dir, fnv1a, lexicon_entries, now_secs, orth_entries,",
    "    pack_goals, pack_units, rfc3339_utc,",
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
    """Per-item visibility prefix only: fn/async fn/struct signature lines get
    'pub(crate) ' when the item is in PREFIX_ITEMS (consumed across the module
    boundary), struct field lines get it when their struct is; NO_PREFIX items
    and everything else (bodies, comments, attributes, derive lines,
    continuation lines, consts) passes through byte-identical."""
    out = []
    in_struct = False
    take = False
    for line in item_lines:
        m = re.match(r"^(?:async\s+)?fn\s+([A-Za-z_]\w*)", line)
        if m:
            take = m.group(1) in PREFIX_ITEMS
            out.append(("pub(crate) " if take else "") + line)
            continue
        m = re.match(r"^struct\s+([A-Za-z_]\w*)", line)
        if m:
            take = m.group(1) in PREFIX_ITEMS
            in_struct = True
            out.append(("pub(crate) " if take else "") + line)
            continue
        if in_struct:
            if line == "}":
                in_struct = False
                take = False
                out.append(line)
                continue
            if is_field_line(line):
                indent = line[: len(line) - len(line.lstrip())]
                out.append(indent + ("pub(crate) " if take else "") + line.lstrip())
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
    if os.path.exists(CAPSTONE):
        print("ERROR: capstone.rs already exists; refusing to re-carve.")
        return 1

    lib = read_lines(LIB)

    # --- locate the section by content ---
    uc_title_i = find_line(lib, UC_TITLE)
    uc_start = uc_title_i - 1  # banner opening separator
    assert lib[uc_start] == BANNER_FIRST, "UNIT-CAPSTONE banner opening separator missing"

    # banner block = SEP + comment run + CLOSING separator (slice-C/D pattern):
    # scan from the title while the line is not a closing "// ---" separator.
    j = uc_title_i + 1
    while j < len(lib) and not lib[j].startswith("// ---"):
        j += 1
    banner_end = j  # index of the closing separator line
    assert lib[banner_end] == BANNER_FIRST, "banner closing separator not found"
    assert lib[banner_end + 1] == "", "expected blank line after closing separator, got: " + repr(lib[banner_end + 1])

    items_start = banner_end + 2  # first item line (skip the blank)

    # the section ends at the trailing blank before the next banner
    next_title_i = find_line_prefix(lib, NEXT_BANNER_TITLE, banner_end)
    next_sep_i = next_title_i - 1
    assert lib[next_sep_i] == BANNER_FIRST, "next banner (WARM-MOMENTS) separator missing"
    uc_end = next_sep_i - 1  # trailing blank line index
    assert lib[uc_end] == "", "expected trailing blank line, got: " + repr(lib[uc_end])

    print("=== detected ranges (1-based inclusive) ===")
    print(f"  UNIT-CAPSTONE  {uc_start+1}..{uc_end+1}  ({uc_end-uc_start+1} lines)")
    print(f"  banner         {uc_start+1}..{banner_end+1}  ({banner_end-uc_start+1} lines)")
    print(f"  items          {items_start+1}..{uc_end}  ({uc_end-items_start+1} lines)")

    # --- sanity: name set matches the carved decls ---
    names = name_set(lib, items_start, uc_end - 1)
    if names != set(CAPSTONE_NAMES):
        print(
            f"ERROR: name-set mismatch. missing={sorted(set(CAPSTONE_NAMES)-names)} "
            f"extra={sorted(names-set(CAPSTONE_NAMES))}"
        )
        return 1
    print(f"  name set verified: {len(names)} top-level decls")

    # --- build capstone.rs ---
    lines = list(CAPSTONE_HEADER)
    lines.append("")
    lines.extend(transform(lib[uc_start : banner_end + 1]))  # banner block byte-identical
    lines.append("")
    lines.extend(transform(lib[items_start:uc_end]))  # skip trailing blank
    lines.append("")
    capstone = lines

    # --- build new lib.rs (remove the section, insert 2 glue lines at their
    # rustfmt-sorted positions so cargo fmt is a no-op on the glue:
    # 'mod capstone;' BEFORE 'mod catalog;', 'pub(crate) use capstone::*;'
    # BEFORE 'pub(crate) use catalog::*;') ---
    remove = set(range(uc_start, uc_end + 1))
    new_lib = []
    inserted = {"mod": False, "reexport": False}
    for i, line in enumerate(lib):
        if i in remove:
            continue
        if line == "mod catalog;":
            new_lib.append("mod capstone;")
            inserted["mod"] = True
        if line == "pub(crate) use catalog::*;":
            new_lib.append("pub(crate) use capstone::*;")
            inserted["reexport"] = True
        new_lib.append(line)
    if not all(inserted.values()):
        print(f"ERROR: glue anchors not found ({inserted}); lib.rs NOT written.")
        return 1

    write_lines(CAPSTONE, capstone)
    write_lines(LIB, new_lib)
    print("")
    print("carve written:")
    print(f"  lib.rs      {len(lib)} -> {len(new_lib)} lines")
    print(f"  capstone.rs {len(capstone)} lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())