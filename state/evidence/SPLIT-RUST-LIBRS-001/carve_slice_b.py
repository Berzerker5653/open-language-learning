"""SPLIT-RUST-LIBRS-001 slice B carve: extract the SETTINGS-001 banner
section from lib.rs into settings.rs.

Pick-by-measurement at base 208080b4 (see state/notes/SPLIT-RUST-LIBRS-001.md
slice-B section): SETTINGS-001 (lib.rs 1312-1952, 641 lines) is the largest
banner section with ZERO hard purity blockers - the larger sections were
dropped by measurement (literal construction of stay-side structs with
private fields: SPEAK-PRACTICE-001 x6, CONTENT-CONFIRM-001 x2, K-15 x1,
K-43 x3; UX-003/PRACTICE-GATE-001 exceed the ~1.5k prod cap with no
sub-banners to split at).

Mechanics mirror carve_slice_a.py: the contiguous banner range moves as a
unit; the only edit is the 'pub(crate)' visibility prefix the module boundary
requires (fn/struct signature lines, struct field-declaration lines,
static/const declaration lines). Six signatures exceed rustfmt's 100-char
max_width after the prefix and are re-wrapped by rustfmt - token streams are
identical, only the wrapping changes (verified in the fmt diff review).
Tests move with their section where they are self-contained:
profile_import_path_must_live_inside_the_data_dir moves byte-for-byte; the
other three subject tests are fixture-coupled (measured) and stay, resolving
the moved items through the crate-root re-export.

Usage: python3 state/evidence/SPLIT-RUST-LIBRS-001/carve_slice_b.py
Run from the repo root. On a bad carve restore with:
  git checkout -- apps/desktop/src-tauri/src/lib.rs
  rm apps/desktop/src-tauri/src/settings.rs
"""
import os
import re
import sys

NL = chr(10)
SRC = "apps/desktop/src-tauri/src"
LIB = SRC + "/lib.rs"
SETTINGS = SRC + "/settings.rs"

# Section anchors (located by content, not hardcoded line numbers).
BANNER_FIRST = "// ---------------------------------------------------------------------------"
BANNER_TITLE = "// SETTINGS-001: the Settings surface — microphone decision, romanisation"
NEXT_BANNER_TITLE = "// PRACTICE-GATE-001: the practice queue is GENERATED from encounter state."
MOD_ANCHOR = "mod scenarios;"
REEXPORT_ANCHOR = "pub(crate) use util::{dimension_kebab, fnv1a, now_secs, rfc3339_utc};"

MOVED_TEST_SIG = "    fn profile_import_path_must_live_inside_the_data_dir("

MOVED_NAMES = [
    "ImportOutcome",
    "ImportPreview",
    "PACK_GOALS_CACHE",
    "goal_derived_state",
    "goal_is_locked",
    "goal_locked_new_content",
    "get_kana_keyboard",
    "get_microphone_device",
    "get_microphone_enabled",
    "get_playback_device",
    "get_romaji_mode",
    "is_kana_script",
    "kana_keyboard_at",
    "microphone_device_at",
    "microphone_enabled_at",
    "pack_goals",
    "parse_mode",
    "playback_device_at",
    "preview_bundle",
    "prereq_satisfied",
    "profile_delete",
    "profile_delete_at",
    "profile_export",
    "profile_export_at",
    "profile_import",
    "profile_import_at",
    "profile_import_preview",
    "profile_import_preview_at",
    "read_bundle",
    "resolve_bundle_path",
    "romaji_mode_at",
    "set_kana_keyboard",
    "set_kana_keyboard_at",
    "set_microphone_device",
    "set_microphone_device_at",
    "set_microphone_enabled",
    "set_microphone_enabled_at",
    "set_playback_device",
    "set_playback_device_at",
    "set_romaji_mode",
    "set_romaji_mode_at",
    "unit_goal_locked",
]
assert len(MOVED_NAMES) == 42, len(MOVED_NAMES)

HEADER = [
    "//! The SETTINGS-001 surface carved out of lib.rs (SPLIT-RUST-LIBRS-001",
    "//! slice B): the microphone/romanisation/kana-keyboard/output-device",
    "//! settings commands, the profile export/import/delete promises, and the",
    "//! goal-lock helpers that share the section's banner range. Pure move -",
    "//! only the 'pub(crate)' visibility the module boundary requires was",
    "//! added (six over-wide signatures re-wrapped by rustfmt; token streams",
    "//! identical). lib.rs keeps `mod settings;` + a pub(crate) re-export so",
    "//! every bare reference and the tests-mod `use super::*` resolve",
    "//! unchanged. The section's self-contained test moved with its subject;",
    "//! the fixture-coupled subject tests stay in lib.rs and resolve through",
    "//! the re-export (measured, recorded in the notes).",
    "",
    "use crate::{",
    "    data_dir, now_secs, pack_goal_files, parse_dimension, parse_state, resume_profile_at,",
    "    rfc3339_utc, PackGoal, PackGoals, PackPrereq, PackUnit,",
    "};",
    "use std::path::{Path, PathBuf};",
]

REEXPORT = "pub(crate) use settings::*;"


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
    if os.path.exists(SETTINGS):
        print("ERROR: settings.rs already exists; refusing to re-carve.")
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

    # --- locate the moved test by signature ---
    tsig = None
    for i, line in enumerate(lib):
        if line.startswith(MOVED_TEST_SIG):
            tsig = i
            break
    if tsig is None:
        raise AssertionError("moved test signature not found")
    t_start = walk_up(lib, tsig)
    t_end = find_close(lib, tsig, "    ")
    # delete the blank line BEFORE the test doc too (avoid double blank in lib.rs)
    assert lib[t_start - 1] == "", "expected blank line before moved test doc"
    t_delete_start = t_start - 1

    print("=== detected ranges (1-based inclusive) ===")
    print(f"  section      {range_start+1}..{range_end+1}  ({range_end-range_start+1} lines)")
    print(f"  banner block {sec_start+1}..{sec_banner_end+1}")
    print(f"  moved test   {t_start+1}..{t_end+1}  (delete from {t_delete_start+1})")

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

    # --- build settings.rs ---
    section_lines = transform(lib[range_start : sec_banner_end + 1])
    items_lines = transform(lib[sec_banner_end + 2 : range_end])  # skip trailing blank
    test_lines = lib[t_start : t_end + 1]  # byte-for-byte, no transform
    mod_lines = list(HEADER)
    mod_lines.append("")
    mod_lines.extend(section_lines)  # banner block (byte-identical)
    mod_lines.append("")
    mod_lines.extend(items_lines)
    mod_lines.append("")
    mod_lines.append("#[cfg(test)]")
    mod_lines.append("mod tests {")
    mod_lines.append("    use super::*;")
    mod_lines.append("")
    mod_lines.extend(test_lines)
    mod_lines.append("}")
    mod_lines.append("")

    # --- build new lib.rs ---
    remove = set(range(range_start, range_end + 1))
    remove.update(range(t_delete_start, t_end + 1))
    new_lib = []
    inserted_mod = inserted_reexport = False
    for i, line in enumerate(lib):
        if i in remove:
            continue
        new_lib.append(line)
        if line == MOD_ANCHOR:
            new_lib.append("mod settings;")
            inserted_mod = True
        elif line == REEXPORT_ANCHOR:
            new_lib.append(REEXPORT)
            inserted_reexport = True
    if not (inserted_mod and inserted_reexport):
        print("ERROR: glue anchors not found; lib.rs NOT written.")
        return 1

    write_lines(SETTINGS, mod_lines)
    write_lines(LIB, new_lib)
    print("")
    print("carve written:")
    print(f"  lib.rs      {len(lib)} -> {len(new_lib)} lines")
    print(f"  settings.rs {len(mod_lines)} lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())