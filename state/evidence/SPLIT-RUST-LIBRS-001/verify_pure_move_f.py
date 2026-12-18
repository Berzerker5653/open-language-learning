#!/usr/bin/env python3
"""SPLIT-RUST-LIBRS-001 slice-F pure-move proof runner.

Usage: python3 verify_pure_move_f.py <BASE_SHA>

Proves the slice-F carve (UNIT-CAPSTONE-001 section-capstone section ->
capstone.rs) is a pure move against the pre-carve tree at <BASE_SHA>:

  1. banner block: the 12-line banner block (opening separator + comment run
     + CLOSING separator - this banner HAS one, slice-C/D pattern) is
     byte-identical base vs module.
  2. whole-section identity (stronger than slice E): re-applying the carve's
     selective per-item visibility transform to the base section's item range
     must reproduce the module's item range byte-for-byte (covers inter-item
     doc comments, blank lines, attributes, bodies).
  3. per-item byte identity for all 11 decls. The sanctioned deviation is the
     'pub(crate)' prefix, and it is PER-ITEM (slice-F deviation from slice E's
     blanket transform): band_key, capstone_pool (pathview.rs consumes them
     across the sibling boundary), capstone_passes, capstone_plan_at,
     capstone_complete_at (lib.rs tests consume them via use super::*),
     capstone_plan, capstone_complete (lts_command_table! resolves them
     through the lib.rs glob re-export), CapstoneResultView + its 3 field
     lines (tests read res.items/res.correct/res.passed; crate root is an
     ANCESTOR of capstone, so private fields are not visible to it -
     slice-A/D/E precedent: visibility is not a signature). capstone_select +
     the two consts are consumed ONLY inside the moved section: they must be
     byte-identical with NO prefix at all. Measurement at base: NO moved
     signature exceeds the 100-char max_width after the prefix, so the
     rustfmt re-wrap set is EMPTY.
     FIX over slice E's runner: carve_range counted braces from the decl
     line, which truncates multi-line signatures (four in this section);
     it now locates the first '{' line and counts from there, and handles
     brace-less single-line items (the consts) at the first ';'.
  4. lib.rs removal exactness: head lib.rs == base lib.rs minus the carved
     section's contiguous line range (banner .. trailing blank) plus the two
     glue lines at their rustfmt-sorted positions ('mod capstone;' BEFORE
     'mod catalog;', 'pub(crate) use capstone::*;' BEFORE
     'pub(crate) use catalog::*;'), byte-pinned to that exact expectation.
  5. command-table byte identity: the lts_command_table! macro span is
     untouched (capstone_plan/capstone_complete stay registered - the
     #[tauri::command] attributes moved with the section and the macro
     resolves the bare names through the lib.rs glob re-export); the
     expanded name lists must match.
  6. sanity: the carved definitions are gone from lib.rs; the sections
     adjacent to the carve (fn home_state before, WARM-MOMENTS-001 after)
     are untouched; the glue lines are present.

Exit 0 = proven. Exit 1 = proof failed (details printed).
"""
import re
import subprocess
import sys

REPO = "/home/hunter/game-dev/LTS"
LIB = "apps/desktop/src-tauri/src/lib.rs"
MOD = "apps/desktop/src-tauri/src/capstone.rs"

BANNER_FIRST = "// ---------------------------------------------------------------------------"
BANNER_TITLE_PREFIX = "// UNIT-CAPSTONE-001"
NEXT_BANNER_PREFIX = "// WARM-MOMENTS-001"

# The eleven top-level decls of the carved UNIT-CAPSTONE-001 section
# (measured at base 553c0766).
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

# Per-item sanctioned prefix set (mirrors carve_slice_f.py exactly).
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
NO_PREFIX_ITEMS = {"CAPSTONE_ITEM_CAP", "CAPSTONE_ITEM_SECONDS", "capstone_select"}
assert PREFIX_ITEMS | NO_PREFIX_ITEMS == set(CAPSTONE_NAMES)

# Adjacent sections that must NOT have been touched by the carve.
NEIGHBOR_BEFORE = "fn home_state"  # the fn immediately before the carved range
NEIGHBOR_AFTER = "// WARM-MOMENTS-001"  # the banner immediately after

# rustfmt re-wraps for signatures exceeding 100 chars after the prefix.
# Measurement at base: every prefixed signature stays under max_width with
# the 'pub(crate) ' prefix, so the expected re-wrap set is EMPTY.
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
    """Return the banner block [opening separator .. closing separator].

    The UNIT-CAPSTONE banner HAS a closing separator (slice-C/D pattern):
    scan from the title while the line is not a '// ---' separator line.
    """
    for i, ln in enumerate(lines):
        if ln.startswith(title_prefix):
            title_i = i
            break
    else:
        raise AssertionError(f"banner title not found: {title_prefix}")
    start = title_i - 1
    assert lines[start] == BANNER_FIRST, "banner opening separator missing"
    j = title_i + 1
    while j < len(lines) and not lines[j].startswith("// ---"):
        j += 1
    assert j < len(lines), "banner closing separator not found"
    assert lines[j] == BANNER_FIRST, "banner closing separator malformed"
    return lines[start : j + 1]


def section_bounds(lines):
    """Return (start, banner_end, items_start, items_end_excl_trailing_blank)
    of the carved section in the given line list (0-based inclusive/exclusive)."""
    title_i = next(i for i, ln in enumerate(lines) if ln.startswith(BANNER_TITLE_PREFIX))
    start = title_i - 1
    assert lines[start] == BANNER_FIRST, "banner opening separator missing"
    j = title_i + 1
    while j < len(lines) and not lines[j].startswith("// ---"):
        j += 1
    banner_end = j
    items_start = banner_end + 2
    assert lines[banner_end + 1] == "", "expected blank after closing separator"
    next_title = next(i for i, ln in enumerate(lines) if i > banner_end and ln.startswith(NEXT_BANNER_PREFIX))
    items_end = next_title - 2  # trailing blank line index
    assert lines[items_end] == "", f"expected trailing blank, got {lines[items_end]!r}"
    return start, banner_end, items_start, items_end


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
    """Re-apply the sanctioned per-item visibility prefix to a base section,
    mirroring carve_slice_f.py exactly. Used for the whole-section identity
    check."""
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


def carve_range(lines, name):
    """Return the byte range [start .. end] (inclusive) of a top-level item
    by name.

    Slice-F fix over slice E: multi-line signatures (no '{' on the decl line)
    must not terminate early - locate the first '{' line and count braces
    from there; brace-less single-line items (the consts) end at the first
    ';'. Braces inside format strings in this section are balanced per line,
    so the naive count is sound (slice-E precedent).
    """
    decl_re = re.compile(
        r"^(?:pub(?:\([^)]*\))?\s+)?(?:async\s+)?(?:fn|struct|enum|const|static)\s+"
        + re.escape(name)
        + r"\b"
    )
    for i, ln in enumerate(lines):
        if decl_re.match(ln):
            start = i
            if "{" in ln:
                depth = 0
                for j in range(i, len(lines)):
                    depth += lines[j].count("{") - lines[j].count("}")
                    if depth == 0:
                        return lines[start : j + 1]
                raise AssertionError(f"unterminated item: {name}")
            for j in range(i, len(lines)):
                if ";" in lines[j] and "{" not in lines[j]:
                    return lines[start : j + 1]
                if "{" in lines[j]:
                    depth = 0
                    for k in range(j, len(lines)):
                        depth += lines[k].count("{") - lines[k].count("}")
                        if depth == 0:
                            return lines[start : k + 1]
                    raise AssertionError(f"unterminated item body: {name}")
            raise AssertionError(f"item end not found: {name}")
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

    # 1. banner block byte identity (closing-separator form)
    try:
        bb = banner_block(base_lib, BANNER_TITLE_PREFIX)
        mb = banner_block(mod_lines, BANNER_TITLE_PREFIX)
        if bb != mb:
            failures.append(f"banner block differs ({len(bb)} vs {len(mb)} lines)")
        else:
            print(f"[ok] banner block byte-identical ({len(bb)} lines)")
    except AssertionError as e:
        failures.append(f"banner block: {e}")

    # 2. whole-section identity: transform(base items) == module items
    try:
        b_start, b_banner_end, b_items_start, b_items_end = section_bounds(base_lib)
        # module side: no next banner inside capstone.rs - the item range runs
        # to EOF (splitlines drops the trailing blank the file ends with).
        m_start, m_banner_end = None, None
        m_title_i = next(i for i, ln in enumerate(mod_lines) if ln.startswith(BANNER_TITLE_PREFIX))
        m_banner_end = m_title_i + 1
        while not mod_lines[m_banner_end].startswith("// ---"):
            m_banner_end += 1
        m_items_start = m_banner_end + 2
        assert mod_lines[m_banner_end + 1] == "", "expected blank after closing separator"
        base_items = base_lib[b_items_start : b_items_end]
        mod_items = mod_lines[m_items_start:]
        if transform(base_items) == mod_items:
            print(f"[ok] whole-section identity: transform(base {len(base_items)} item lines) == module verbatim")
        else:
            for k in range(max(len(base_items), len(mod_items))):
                a = transform(base_items)[k] if k < len(base_items) else "<eof>"
                b = mod_items[k] if k < len(mod_items) else "<eof>"
                if a != b:
                    failures.append(
                        f"whole-section differs at item line {k+1}:\n"
                        f"    transform(base): {a!r}\n    module:         {b!r}"
                    )
                    break
            else:
                failures.append(
                    f"whole-section line count differs: {len(base_items)} vs {len(mod_items)}"
                )
    except (AssertionError, StopIteration) as e:
        failures.append(f"whole-section: {e}")

    # 3. per-item byte identity (per-item prefix map + empty rewrap set)
    rewrap_used = set()
    for name in CAPSTONE_NAMES:
        try:
            base_item = carve_range(base_lib, name)
            mod_item = carve_range(mod_lines, name)
            if name in NO_PREFIX_ITEMS:
                if mod_item == base_item:
                    print(f"[ok] {name}: byte-identical, NO prefix (internal-only) ({len(base_item)} lines)")
                else:
                    failures.append(
                        f"{name}: expected byte-identity with no prefix; "
                        f"module item differs ({len(base_item)} vs {len(mod_item)} lines)"
                    )
                continue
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

    # 4. lib.rs removal exactness + glue
    #    head == base minus the carved contiguous range plus the 2 glue lines.
    try:
        sec_start, sec_banner_end, sec_items_start, sec_items_end = section_bounds(base_lib)
        removed = base_lib[sec_start : sec_items_end + 1]
        expected = []
        for i, ln in enumerate(base_lib):
            if sec_start <= i <= sec_items_end:
                continue
            expected.append(ln)
        # The two glue lines: 'mod capstone;' BEFORE 'mod catalog;', and
        # 'pub(crate) use capstone::*;' BEFORE 'pub(crate) use catalog::*;'.
        exp2 = []
        for ln in expected:
            if ln == "mod catalog;":
                exp2.append("mod capstone;")
            if ln == "pub(crate) use catalog::*;":
                exp2.append("pub(crate) use capstone::*;")
            exp2.append(ln)
        if exp2 == head_lib:
            print(f"[ok] lib.rs removal exactness: head == base - {len(removed)}-line carve + 2 glue lines")
        else:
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

    # 5. command-table byte identity: the single-sourced lts_command_table!
    #    macro DEFINITION holds the one command name list shared by the
    #    desktop shell and serve mode. It must be byte-identical base vs
    #    head, and the carved commands (capstone_plan, capstone_complete)
    #    must still be listed in it.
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
        for cmd in ("capstone_plan", "capstone_complete"):
            if not any(ln.strip() == cmd + "," for ln in hm):
                failures.append(f"carved command '{cmd}' missing from the lts_command_table! list")
            else:
                print(f"[ok] carved command '{cmd}' still listed in lts_command_table!")
    except AssertionError as e:
        failures.append(f"command table: {e}")

    # 6. sanity: carved defs gone; neighbors untouched; glue present
    decl_re = re.compile(
        r"^(?:pub(?:\([^)]*\))?\s+)?(?:async\s+)?(?:fn|struct|enum|const|static|union|trait|type)\s+([A-Za-z_][A-Za-z0-9_]*)"
    )
    head_text = "\n".join(head_lib)
    for name in CAPSTONE_NAMES:
        for ln in head_lib:
            m = decl_re.match(ln)
            if m and m.group(1) == name:
                failures.append(f"carved def '{name}' still declared in head lib.rs: {ln!r}")
    if NEIGHBOR_BEFORE not in head_text:
        failures.append(f"neighbor-before '{NEIGHBOR_BEFORE}' missing from head lib.rs")
    if NEIGHBOR_AFTER not in head_text:
        failures.append(f"neighbor-after '{NEIGHBOR_AFTER}' missing from head lib.rs")
    if "mod capstone;" not in head_lib:
        failures.append("glue 'mod capstone;' missing from head lib.rs")
    if "pub(crate) use capstone::*;" not in head_lib:
        failures.append("glue 'pub(crate) use capstone::*;' missing from head lib.rs")
    if not failures:
        print("[ok] sanity: carved defs gone, neighbors intact, glue present")

    if failures:
        print("\nPROOF FAILED:")
        for f in failures:
            print("  - " + f)
        return 1
    print("\nPROOF PASSED: slice-F carve is a pure move (base " + base[:8] + ").")
    return 0


if __name__ == "__main__":
    sys.exit(main())