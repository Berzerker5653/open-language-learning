#!/usr/bin/env python3
"""SPLIT-RUST-LIBRS-001 slice-E pure-move proof runner.

Usage: python3 verify_pure_move_e.py <BASE_SHA>

Proves the slice-E carve (PATH-VIEW-001 unit-path section -> pathview.rs) is a
pure move against the pre-carve tree at <BASE_SHA>:

  1. banner block: the 11-line banner block (opening separator + comment run;
     this banner has NO closing separator) is byte-identical base vs module.
  2. per-item byte identity: each carved top-level decl (UnitPathNodeView,
     unit_kind, unit_path_at, unit_path) is byte-identical between the base
     lib.rs and pathview.rs after stripping exactly the 'pub(crate)'
     visibility prefix added at the module boundary. The ONLY sanctioned
     deviation is that prefix - on the moved fn/async fn/struct signature
     lines AND on the moved struct's field-declaration lines (the stay side
     current_offer reads UnitPathNodeView.review_due/unit_id/title across the
     module boundary; crate root is an ANCESTOR of pathview, so private fields
     are not visible to it - slice-A/D precedent: visibility is not a
     signature). Measurement at base: NO moved signature exceeds the 100-char
     max_width after the prefix, so the rustfmt re-wrap set is EMPTY.
  3. lib.rs removal exactness: head lib.rs == base lib.rs minus the carved
     section's contiguous line range (banner .. trailing blank) plus the two
     glue lines at their rustfmt-sorted positions, byte-pinned to that exact
     expectation.
  4. command-table byte identity: the lts_command_table! macro span is
     untouched (unit_path stays registered - the #[tauri::command] attribute
     moved with the section and the macro resolves the bare name through the
     lib.rs glob re-export); the expanded name lists must match.
  5. sanity: the carved definitions are gone from lib.rs; the sections
     adjacent to the carve (fn home_state before, UNIT-CAPSTONE-001 after)
     are untouched; the glue lines are present.

Exit 0 = proven. Exit 1 = proof failed (details printed).
"""
import re
import subprocess
import sys

REPO = "/home/hunter/game-dev/LTS"
LIB = "apps/desktop/src-tauri/src/lib.rs"
MOD = "apps/desktop/src-tauri/src/pathview.rs"

BANNER_FIRST = "// ---------------------------------------------------------------------------"
BANNER_TITLE_PREFIX = "// PATH-VIEW-001"

# The four top-level decls of the carved PATH-VIEW-001 section (measured at
# base ab44550b): the unit-path view struct + its three fns.
PV_NAMES = [
    "UnitPathNodeView",
    "unit_kind",
    "unit_path",
    "unit_path_at",
]
assert len(PV_NAMES) == 4, len(PV_NAMES)

# Adjacent sections that must NOT have been touched by the carve.
NEIGHBOR_BEFORE = "fn home_state"  # the fn immediately before the carved range
NEIGHBOR_AFTER = "// UNIT-CAPSTONE-001"  # the banner immediately after

# rustfmt re-wraps for signatures exceeding 100 chars after the prefix.
# Measurement at base: every carved signature stays under max_width with the
# 'pub(crate) ' prefix, so the expected re-wrap set is EMPTY.
REWRAPS_EXPECTED = set()

MACRO_DEF = "macro_rules! lts_command_table"


def git(*args):
    return subprocess.run(
        ["git", "-C", REPO] + list(args),
        capture_output=True,
        text=True,
        check=True,
    ).stdout


def read_repo_file(path):
    with open(f"{REPO}/{path}", encoding="utf-8") as f:
        return f.read()


def read_base_file(base, path):
    return git("show", f"{base}:{path}")


def banner_block(lines, title_prefix):
    """Return the banner block [opening separator .. last comment line].

    The PATH-VIEW banner has NO closing separator, so the block is the opening
    separator plus the contiguous comment run that follows the title line.
    """
    for i, ln in enumerate(lines):
        if ln.startswith(title_prefix):
            title_i = i
            break
    else:
        raise AssertionError(f"banner title not found: {title_prefix}")
    start = title_i - 1
    assert lines[start] == BANNER_FIRST, "banner opening separator missing"
    j = title_i
    while j < len(lines) and lines[j].startswith("//"):
        j += 1
    end = j - 1
    assert lines[end].startswith("//"), "banner comment run not found"
    return lines[start : end + 1]


def strip_pubcrate(item_lines):
    """Remove exactly the sanctioned module-boundary visibility prefix.

    Allowed on: fn/async fn/struct signature lines (the prefix the carve adds)
    and struct field-declaration lines (the moved struct's fields, which the
    stay side reads across the module boundary). Anything else would be a
    content change and must fail the proof.
    """
    out = []
    in_struct = False
    for line in item_lines:
        if line.startswith("pub(crate) fn ") or line.startswith("pub(crate) async fn "):
            out.append(line[len("pub(crate) ") :])
            continue
        if line.startswith("pub(crate) struct "):
            in_struct = True
            out.append(line[len("pub(crate) ") :])
            continue
        if in_struct:
            if line == "}":
                in_struct = False
                out.append(line)
                continue
            if line.startswith("    pub(crate) "):
                indent = line[: len(line) - len(line.lstrip())]
                out.append(indent + line.lstrip()[len("pub(crate) ") :])
                continue
            out.append(line)
            continue
        out.append(line)
    return out


def transform(item_lines):
    """Re-apply the sanctioned visibility prefix to a base item, mirroring the
    carve script. Used to compare base item vs stripped module item."""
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


def decl_re_match(line):
    return re.match(
        r"^(?:pub(?:\([^)]*\))?\s+)?(?:async\s+)?(?:fn|struct|enum|const|static|union|trait|type|mod)\s+([A-Za-z_][A-Za-z0-9_]*)",
        line,
    )


def carve_range(lines, name):
    """Return the byte range [start, end) of a top-level item by name."""
    decl_re = re.compile(
        r"^(?:pub(?:\([^)]*\))?\s+)?(?:async\s+)?(?:fn|struct|enum|const|static)\s+" + re.escape(name) + r"\b"
    )
    for i, ln in enumerate(lines):
        if decl_re.match(ln):
            start = i
            depth = 0
            for j in range(i, len(lines)):
                depth += lines[j].count("{") - lines[j].count("}")
                if depth == 0 and j > i:
                    return lines[start : j + 1]
                if depth == 0 and lines[j] == "}" and j == i:
                    # single-line item (e.g. `const X = 1;`) - rare
                    return lines[start : j + 1]
            return lines[start:]
    raise AssertionError(f"item not found in carved module: {name}")


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    base = sys.argv[1]

    base_lib = read_base_file(base, LIB).splitlines()
    head_lib = read_repo_file(LIB).splitlines()
    mod_lines = read_repo_file(MOD).splitlines()

    failures = []

    # 1. banner block byte identity
    try:
        bb = banner_block(base_lib, BANNER_TITLE_PREFIX)
        mb = banner_block(mod_lines, BANNER_TITLE_PREFIX)
        if bb != mb:
            failures.append(f"banner block differs ({len(bb)} vs {len(mb)} lines)")
        else:
            print(f"[ok] banner block byte-identical ({len(bb)} lines)")
    except AssertionError as e:
        failures.append(f"banner block: {e}")

    # 2. per-item byte identity (with the sanctioned prefix + empty rewrap set)
    rewrap_used = set()
    for name in PV_NAMES:
        try:
            base_item = carve_range(base_lib, name)
            mod_item = carve_range(mod_lines, name)
            stripped = strip_pubcrate(mod_item)
            if stripped == base_item:
                print(f"[ok] {name}: byte-identical after prefix strip ({len(base_item)} lines)")
                continue
            # rewrap-tolerant compare: whitespace-insensitive, token stream equal
            norm_a = "".join(stripped).split()
            norm_b = "".join(base_item).split()
            if norm_a == norm_b:
                rewrap_used.add(name)
                print(f"[ok] {name}: identical modulo rustfmt re-wrap ({len(base_item)} lines)")
            else:
                # show first differing line for diagnosis
                for k in range(max(len(base_item), len(stripped))):
                    a = base_item[k] if k < len(base_item) else "<eof>"
                    b = stripped[k] if k < len(stripped) else "<eof>"
                    if a != b:
                        failures.append(
                            f"{name}: content differs at line {k+1}:\n"
                            f"    base:            {a!r}\n    module-stripped: {b!r}"
                        )
                        break
        except AssertionError as e:
            failures.append(f"{name}: {e}")

    if rewrap_used != REWRAPS_EXPECTED:
        failures.append(
            f"rewrap set mismatch: used={sorted(rewrap_used)} expected={sorted(REWRAPS_EXPECTED)}"
        )
    else:
        print(f"[ok] re-wrap set matches expectation ({sorted(REWRAPS_EXPECTED) or 'empty'})")

    # 3. lib.rs removal exactness + glue
    #    head == base minus the carved contiguous range plus the 2 glue lines.
    #    Locate the carved range in base by the banner + the trailing blank.
    try:
        title_i = next(i for i, ln in enumerate(base_lib) if ln.startswith(BANNER_TITLE_PREFIX))
        sec_start = title_i - 1
        assert base_lib[sec_start] == BANNER_FIRST
        # section end = trailing blank before the next banner (UNIT-CAPSTONE)
        next_title = next(
            i for i, ln in enumerate(base_lib) if i > title_i and ln.startswith("// UNIT-CAPSTONE-001")
        )
        sec_end = next_title - 2  # trailing blank line index
        assert base_lib[sec_end] == "", f"expected trailing blank, got {base_lib[sec_end]!r}"
        removed = base_lib[sec_start : sec_end + 1]
        # reconstruct expected head: base minus removed, plus glue at sorted spots
        expected = []
        for i, ln in enumerate(base_lib):
            if sec_start <= i <= sec_end:
                # inject glue at rustfmt-sorted positions around the removal
                if ln.startswith("// UNIT-CAPSTONE-001"):
                    pass  # glue already added below
                continue
            expected.append(ln)
        # The two glue lines: 'mod pathview;' after 'mod packs;', and
        # 'pub(crate) use pathview::*;' after the packdata re-export.
        exp2 = []
        for ln in expected:
            exp2.append(ln)
            if ln == "mod packs;":
                exp2.append("mod pathview;")
            if ln.startswith("pub(crate) use packdata::{"):
                exp2.append("pub(crate) use pathview::*;")
        if exp2 == head_lib:
            print(f"[ok] lib.rs removal exactness: head == base - {len(removed)}-line carve + 2 glue lines")
        else:
            # diagnose first difference
            for k in range(max(len(exp2), len(head_lib))):
                a = exp2[k] if k < len(exp2) else "<eof>"
                b = head_lib[k] if k < len(head_lib) else "<eof>"
                if a != b:
                    failures.append(
                        f"lib.rs reconstruction differs at line {k+1}:\n"
                        f"    expected: {a!r}\n    actual:   {b!r}"
                    )
                    break
            else:
                failures.append(f"lib.rs line-count differs: expected {len(exp2)}, actual {len(head_lib)}")
    except (AssertionError, StopIteration) as e:
        failures.append(f"lib.rs removal exactness: {e}")

    # 4. command-table byte identity: the single-sourced lts_command_table!
    #    macro DEFINITION (macro_rules! lts_command_table { ... }) holds the one
    #    command name list shared by the desktop shell and serve mode. It must
    #    be byte-identical base vs head, and the carved command (unit_path) must
    #    still be listed in it (its #[tauri::command] moved with the section).
    try:
        def macro_def_span(lines):
            start = None
            for i, ln in enumerate(lines):
                if ln.startswith(MACRO_DEF):
                    start = i
                    break
            if start is None:
                raise AssertionError("macro_rules! lts_command_table not found")
            depth = 0
            for j in range(start, len(lines)):
                depth += lines[j].count("{") - lines[j].count("}")
                if depth == 0 and j > start:
                    return lines[start : j + 1]
            raise AssertionError("unterminated lts_command_table macro definition")

        bm = macro_def_span(base_lib)
        hm = macro_def_span(head_lib)
        if bm != hm:
            failures.append(
                f"command-table macro definition differs ({len(bm)} vs {len(hm)} lines)"
            )
        else:
            print(f"[ok] lts_command_table! macro definition byte-identical ({len(bm)} lines)")
        if not any(ln.strip() == "unit_path," for ln in hm):
            failures.append("carved command 'unit_path' missing from the lts_command_table! list")
        else:
            print("[ok] carved command 'unit_path' still listed in lts_command_table!")
    except AssertionError as e:
        failures.append(f"command table: {e}")

    # 5. sanity: carved defs gone; neighbors untouched; glue present
    decl_re = re.compile(
        r"^(?:pub(?:\([^)]*\))?\s+)?(?:async\s+)?(?:fn|struct|enum|const|static|union|trait|type)\s+([A-Za-z_][A-Za-z0-9_]*)"
    )
    head_text = "\n".join(head_lib)
    for name in PV_NAMES:
        for ln in head_lib:
            m = decl_re.match(ln)
            if m and m.group(1) == name:
                failures.append(f"carved def '{name}' still declared in head lib.rs: {ln!r}")
    if NEIGHBOR_BEFORE not in head_text:
        failures.append(f"neighbor-before '{NEIGHBOR_BEFORE}' missing from head lib.rs")
    if NEIGHBOR_AFTER not in head_text:
        failures.append(f"neighbor-after '{NEIGHBOR_AFTER}' missing from head lib.rs")
    if "mod pathview;" not in head_lib:
        failures.append("glue 'mod pathview;' missing from head lib.rs")
    if "pub(crate) use pathview::*;" not in head_lib:
        failures.append("glue 'pub(crate) use pathview::*;' missing from head lib.rs")
    if not failures:
        print("[ok] sanity: carved defs gone, neighbors intact, glue present")

    if failures:
        print("\nPROOF FAILED:")
        for f in failures:
            print("  - " + f)
        return 1
    print("\nPROOF PASSED: slice-E carve is a pure move (base " + base[:8] + ").")
    return 0


if __name__ == "__main__":
    sys.exit(main())
