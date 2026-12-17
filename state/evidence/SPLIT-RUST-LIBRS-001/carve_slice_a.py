"""SPLIT-RUST-LIBRS-001 slice A carve: extract util.rs + packdata.rs from lib.rs.

Mechanical pure-move extraction (no hand transcription). For each carved item
it locates the signature line, walks up over contiguous doc-comment /
attribute lines, and finds the closing brace by exact line content
(rustfmt puts a top-level item's closing brace on its own line at column 0;
the moved test's closing brace sits at 4-space indent inside lib.rs tests
mod). Item bodies are never re-indented: lib.rs top level and the new
modules are both column 0, so moved bytes stay identical. The only edit is
the 'pub(crate) ' visibility prefix the module boundary requires (fn/struct
signature lines and struct field-declaration lines). The moved test is
copied byte-for-byte (tests need no visibility).

Usage: python3 state/evidence/SPLIT-RUST-LIBRS-001/carve_slice_a.py
Run from the repo root. On a bad carve restore with:
  git checkout -- apps/desktop/src-tauri/src/lib.rs
  rm apps/desktop/src-tauri/src/util.rs apps/desktop/src-tauri/src/packdata.rs
"""
import os
import sys

NL = chr(10)
SRC = "apps/desktop/src-tauri/src"
LIB = SRC + "/lib.rs"
UTIL = SRC + "/util.rs"
PACKDATA = SRC + "/packdata.rs"

# (signature prefix, kind) -- kind in {"fn", "struct", "test"}
UTIL_ITEMS = [
    ("fn dimension_kebab(", "fn"),
    ("fn fnv1a(", "fn"),
    ("fn now_secs(", "fn"),
    ("fn rfc3339_utc(", "fn"),
]
PACKDATA_ITEMS = [
    ("struct PackGoals {", "struct"),
    ("struct PackGoal {", "struct"),
    ("struct PackPrereq {", "struct"),
    ("fn parse_dimension(", "fn"),
    ("fn parse_state(", "fn"),
]
TEST_PREFIX = "    fn rfc3339_conversion_is_correct("

UTIL_HEADER = [
    "//! Shared leaf utilities carved out of lib.rs (SPLIT-RUST-LIBRS-001",
    "//! slice A): a deterministic FNV-1a hash, modality kebab-casing, and the",
    "//! wall-clock helpers. Pure moves - only the 'pub(crate)' visibility the",
    "//! module boundary requires was added; bodies are byte-identical.",
]
PACKDATA_HEADER = [
    "//! Pack goal-map data shapes and their string parsers, carved out of",
    "//! lib.rs (SPLIT-RUST-LIBRS-001 slice A). Pure moves - only the",
    "//! 'pub(crate)' visibility the module boundary requires was added.",
    "//! scenarios.rs and packs.rs reach these through the pub(crate) use",
    "//! re-exports in lib.rs.",
]

REEXPORT_PACKDATA = (
    "pub(crate) use packdata::{parse_dimension, parse_state, PackGoal, "
    "PackGoals, PackPrereq};"
)
REEXPORT_UTIL = (
    "pub(crate) use util::{dimension_kebab, fnv1a, now_secs, rfc3339_utc};"
)


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        return f.read().split(NL)


def write_lines(path, lines):
    with open(path, "w", encoding="utf-8") as f:
        f.write(NL.join(lines))


def find_sig(lines, prefix):
    for i, line in enumerate(lines):
        if line.startswith(prefix):
            return i
    raise AssertionError("signature not found: " + prefix)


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
    raise AssertionError("closing brace not found (indent=" + repr(indent) + ")")


def carve_range(lines, prefix, kind):
    sig = find_sig(lines, prefix)
    start = walk_up(lines, sig)
    indent = "    " if kind == "test" else ""
    close = find_close(lines, sig, indent)
    return start, close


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


def transform(item_lines, kind):
    if kind == "test":
        return list(item_lines)
    out = []
    for line in item_lines:
        if kind == "fn":
            if line.startswith("fn "):
                out.append("pub(crate) " + line)
            else:
                out.append(line)
        elif kind == "struct":
            if line.startswith("struct "):
                out.append("pub(crate) " + line)
            elif is_field_line(line):
                indent = line[: len(line) - len(line.lstrip())]
                out.append(indent + "pub(crate) " + line.lstrip())
            else:
                out.append(line)
    return out


def build_module(header, items, with_tests, test_lines):
    lines = list(header)
    lines.append("")
    for idx, item in enumerate(items):
        if idx > 0:
            lines.append("")
        lines.extend(item)
    if with_tests:
        lines.append("")
        lines.append("#[cfg(test)]")
        lines.append("mod tests {")
        lines.append("    use super::*;")
        lines.append("")
        lines.extend(test_lines)
        lines.append("}")
    lines.append("")
    return lines


def main():
    if os.path.exists(UTIL) or os.path.exists(PACKDATA):
        print("ERROR: util.rs or packdata.rs already exists; refusing to re-carve.")
        print("Restore lib.rs and remove the modules first (see module docstring).")
        return 1

    lib = read_lines(LIB)
    original_len = len(lib)

    carved_ranges = []
    util_items = []
    for prefix, kind in UTIL_ITEMS:
        s, e = carve_range(lib, prefix, kind)
        util_items.append(transform(lib[s : e + 1], kind))
        carved_ranges.append((s, e, prefix))
    packdata_items = []
    for prefix, kind in PACKDATA_ITEMS:
        s, e = carve_range(lib, prefix, kind)
        packdata_items.append(transform(lib[s : e + 1], kind))
        carved_ranges.append((s, e, prefix))
    ts, te = carve_range(lib, TEST_PREFIX, "test")
    test_lines = transform(lib[ts : te + 1], "test")
    carved_ranges.append((ts, te, "test rfc3339_conversion_is_correct"))

    print("=== detected carved ranges (1-based inclusive) ===")
    for s, e, name in carved_ranges:
        print(
            "  {:44s} lines {:6d}..{:6d}  ({} lines)".format(
                name, s + 1, e + 1, e - s + 1
            )
        )
    print("  total carved item lines: " + str(sum(e - s + 1 for s, e, _ in carved_ranges)))

    util_text = build_module(UTIL_HEADER, util_items, True, test_lines)
    packdata_text = build_module(PACKDATA_HEADER, packdata_items, False, None)

    remove_set = set()
    for s, e, _ in carved_ranges:
        for i in range(s, e + 1):
            remove_set.add(i)
    new_lib = [line for i, line in enumerate(lib) if i not in remove_set]

    final_lib = []
    inserted_packdata_mod = False
    inserted_util_mod = False
    for line in new_lib:
        final_lib.append(line)
        if line == "mod packcache;":
            final_lib.append("mod packdata;")
            inserted_packdata_mod = True
        elif line == "mod scenarios;":
            final_lib.append("mod util;")
            final_lib.append(REEXPORT_PACKDATA)
            final_lib.append(REEXPORT_UTIL)
            inserted_util_mod = True
    if not inserted_packdata_mod or not inserted_util_mod:
        print("ERROR: mod anchor lines not found; lib.rs NOT written.")
        return 1

    write_lines(UTIL, util_text)
    write_lines(PACKDATA, packdata_text)
    write_lines(LIB, final_lib)
    print("")
    print("carve written:")
    print("  lib.rs    " + str(original_len) + " -> " + str(len(final_lib)) + " lines")
    print("  util.rs   " + str(len(util_text)) + " lines")
    print("  packdata.rs " + str(len(packdata_text)) + " lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())