"""SPLIT-RUST-LIBRS-001 slice C carve: extract the UX-002 banner section
from lib.rs into home.rs.

Pick-by-measurement at base 08555a05 (see state/notes/SPLIT-RUST-LIBRS-001.md
slice-C section): UX-002 home (lib.rs 826-1325, 500 lines) is the clean
runner-up with ZERO hard purity blockers - all structs constructed within the
section are defined within it (LexEntry, PhraseSlot, OrthEntry, KanjiEntry,
ContrastEntry, ContrastItem, ContrastProduction, DisplaySettings). The larger
sections were dropped by measurement (SPEECH-005/PERF-002: literal construction
of stay-side structs with private fields; K-15/K-43: planner decision pending).

Mechanics mirror carve_slice_b.py: the contiguous banner range moves as a
unit; the only edit is the 'pub(crate)' visibility prefix the module boundary
requires (fn/struct signature lines, struct field-declaration lines,
static/const declaration lines). No tests move with this section (measured:
zero test functions in the range).

Usage: python3 state/evidence/SPLIT-RUST-LIBRS-001/carve_slice_c.py
Run from the repo root. On a bad carve restore with:
  git checkout -- apps/desktop/src-tauri/src/lib.rs
  rm apps/desktop/src-tauri/src/home.rs
"""
import os
import re
import sys

NL = chr(10)
SRC = "apps/desktop/src-tauri/src"
LIB = SRC + "/lib.rs"
HOME = SRC + "/home.rs"

# Section anchors (located by content, not hardcoded line numbers).
BANNER_FIRST = "// ---------------------------------------------------------------------------"
BANNER_TITLE = "// UX-002: home, time-budget practice, capability progress"
NEXT_BANNER_TITLE = "// PRACTICE-GATE-001: the practice queue is GENERATED from encounter state."
MOD_ANCHOR = "mod scenarios;"
REEXPORT_ANCHOR = "pub(crate) use settings::*;"

MOVED_NAMES = [
    "ContrastEntry",
    "ContrastItem",
    "ContrastProduction",
    "DisplaySettings",
    "KanjiEntry",
    "LEXICON_CACHE",
    "LexEntry",
    "OrthEntry",
    "POLICY_YAML",
    "PhraseSlot",
    "WEAK_CONFIDENCE",
    "case_vocabulary_leak",
    "contrast_entries",
    "display_settings",
    "display_settings_at",
    "jsonl_dir_texts",
    "kanji_entries",
    "lexicon_entries",
    "lexicon_index",
    "lexicon_texts",
    "orth_confusable_stagger_violations",
    "orth_entries",
    "orth_script_case",
    "pack_has_stress_marks",
    "parse_goal_modality",
    "parse_lexicon_entries",
    "set_display_settings",
    "set_display_settings_at",
    "split_item_id",
]
assert len(MOVED_NAMES) == 29, len(MOVED_NAMES)

HEADER = [
    "//! The UX-002 home surface carved out of lib.rs (SPLIT-RUST-LIBRS-001",
    "//! slice C): lexicon entry preparation, display settings, and the",
    "//! capability progress helpers that share the section's banner range.",
    "//! Pure move - only the 'pub(crate)' visibility the module boundary",
    "//! requires was added (structs already had it; functions and the",
    "//! DisplaySettings struct gained it). lib.rs keeps `mod home;` + a",
    "//! pub(crate) re-export so every bare reference and the tests-mod",
    "//! `use super::*` resolve unchanged.",
    "",
    "use crate::{",
    "    data_dir, now_secs, parse_dimension, rfc3339_utc, PackGoal, PackGoals,",
    "};",
    "use std::path::{Path, PathBuf};",
    "use std::sync::LazyLock;",
]

REEXPORT = "pub(crate) use home::*;"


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


def walk_up(lines, sig_idx):
    start = sig_idx
    i = sig_idx - 1
    while i >= 0:
        s = lines[i].lstrip()
        if s.startswith("///") or s.startswith("//!") or s.startswith("#["):
            start = i
            i -= 1
        else:
            break
    return start


def find_close(lines, sig_idx, indent):
    target = indent + "}"
    for i in range(sig_idx + 1, len(lines)):
        if lines[i] == target:
            return i
    raise AssertionError("closing brace not found")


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


def transform(item_lines):
    """Visibility prefix only: fn/async fn/struct/enum/const/static signature
    lines at column 0 + struct field-declaration lines. Everything else
    (bodies, comments, attributes, derive lines, continuation lines) passes
    through byte-identical."""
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
        if (
            line.startswith("enum ")
            or line.startswith("const ")
            or line.startswith("static ")
        ):
            out.append("pub(crate) " + line)
            continue
        out.append(line)
    return out


def main():
    if os.path.exists(HOME):
        print("ERROR: home.rs already exists; refusing to re-carve.")
        return 1

    lib = read_lines(LIB)

    # --- locate the section by content ---
    title_i = find_line(lib, BANNER_TITLE)
    sec_start = title_i - 1
    assert lib[sec_start] == BANNER_FIRST, "banner opening separator missing"
    # closing separator of the banner block
    sec_banner_end = None
    j = title_i + 1
    while j < len(lib) and not lib[j].startswith("// ---"):
        j += 1
    sec_banner_end = j
    # next banner = section end
    next_title_i = find_line(lib, NEXT_BANNER_TITLE, sec_banner_end)
    sec_end = next_title_i - 2  # separator line is next_title_i - 1
    assert lib[sec_end + 1] == BANNER_FIRST, "next banner opening separator missing"
    # section range (1-based inclusive): banner start .. trailing blank before next banner
    range_start, range_end = sec_start, sec_end  # 0-based inclusive; sec_end is the blank line
    assert lib[range_end] == "", "expected trailing blank line, got: " + repr(lib[range_end])

    print("=== detected ranges (1-based inclusive) ===")
    print(f"  section      {range_start+1}..{range_end+1}  ({range_end-range_start+1} lines)")
    print(f"  banner block {sec_start+1}..{sec_banner_end+1}")

    # --- sanity: every MOVED_NAMES entry is a top-level decl inside the range ---
    decl_re = re.compile(
        r"^(?:pub(?:\([^)]*\))?\s+)?(?:async\s+)?(fn|struct|enum|const|static)\s+([A-Za-z_][A-Za-z0-9_]*)"
    )
    found = set()
    for i in range(range_start, range_end + 1):
        m = decl_re.match(lib[i])
        if m:
            found.add(m.group(2))
    missing = [n for n in MOVED_NAMES if n not in found]
    extra = sorted(found - set(MOVED_NAMES))
    if missing or extra:
        print(f"ERROR: name-set mismatch. missing={missing} extra={extra}")
        return 1
    print(f"  name set verified: {len(found)} top-level decls == MOVED_NAMES")

    # --- build home.rs ---
    section_lines = transform(lib[range_start : sec_banner_end + 1])
    items_lines = transform(lib[sec_banner_end + 2 : range_end])  # skip trailing blank
    mod_lines = list(HEADER)
    mod_lines.append("")
    mod_lines.extend(section_lines)  # banner block (byte-identical)
    mod_lines.append("")
    mod_lines.extend(items_lines)
    mod_lines.append("")

    # --- build new lib.rs ---
    remove = set(range(range_start, range_end + 1))
    new_lib = []
    inserted_mod = inserted_reexport = False
    for i, line in enumerate(lib):
        if i in remove:
            continue
        new_lib.append(line)
        if line == MOD_ANCHOR:
            new_lib.append("mod home;")
            inserted_mod = True
        elif line == REEXPORT_ANCHOR:
            new_lib.append(REEXPORT)
            inserted_reexport = True
    if not (inserted_mod and inserted_reexport):
        print("ERROR: glue anchors not found; lib.rs NOT written.")
        return 1

    write_lines(HOME, mod_lines)
    write_lines(LIB, new_lib)
    print("")
    print("carve written:")
    print(f"  lib.rs      {len(lib)} -> {len(new_lib)} lines")
    print(f"  home.rs {len(mod_lines)} lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())