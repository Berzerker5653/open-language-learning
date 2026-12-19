#!/usr/bin/env python3
"""SPLIT-RUST-LIBRS-001 slice-G pure-move proof runner.

Usage: python3 verify_pure_move_g.py <BASE_SHA>

Proves the slice-G carve (WRITE-001 production-writing practice section ->
writing.rs) is a pure move against the pre-carve tree at <BASE_SHA>:

  1. banner block: the 4-line banner block (opening separator + 2-line comment
     run + CLOSING separator - this banner HAS one, slice-C/D/F pattern) is
     byte-identical base vs module.
  2. whole-section identity (slice-E/F pattern): re-applying the carve's
     selective per-item visibility transform to the base section's item range
     must reproduce the module's item range byte-for-byte (covers inter-item
     doc comments, blank lines, attributes, bodies).
  3. per-item byte identity for all 6 decls. The sanctioned deviation is the
     'pub(crate)' prefix, and it is PER-ITEM (slice-F pattern): writing_tasks
     (onboarding.rs consumes it across the sibling boundary AND the lib.rs
     subject test reaches it via use super::*), writing_task + writing_submit
     (lts_command_table! resolves them through the lib.rs glob re-export).
     WRITING_CACHE + writing_tasks_for_profile + build_writing_tasks are
     consumed ONLY inside the moved section: they must be byte-identical with
     NO prefix at all. Measurement at base: writing_task's signature is 99
     chars; the pub(crate) prefix pushes it to 110 > the 100-char max_width,
     so rustfmt re-wraps it to the 3-line form - the re-wrap set is
     {writing_task} (NOT empty unlike slice F). writing_tasks (27) and
     writing_submit (29) stay under max_width. writing_task's BODY is
     byte-identical; only its signature line is re-formatted, so the
     rewrap-tolerant compare (whitespace-insensitive token stream) must
     match exactly for that one item and for NO other.
  4. lib.rs removal exactness: head lib.rs == base lib.rs minus the carved
     section's contiguous line range (banner .. trailing blank) plus the two
     glue lines at their rustfmt-sorted positions ('mod writing;' AFTER
     'mod verify;', 'pub(crate) use writing::*;' AFTER the util re-export),
     byte-pinned to that exact expectation.
  5. command-table byte identity: the lts_command_table! macro span is
     untouched (writing_task/writing_submit stay registered - the
     #[tauri::command] attributes moved with the section and the macro
     resolves the bare names through the lib.rs glob re-export); the
     expanded name lists must match.
  6. sanity: the carved definitions are gone from lib.rs; the sections
     adjacent to the carve (fn reference_audio_at before, UX-003 after) are
     untouched; the glue lines are present.

Exit 0 = proven. Exit 1 = proof failed (details printed).
"""
import re
import subprocess
import sys

REPO = "/home/hunter/game-dev/LTS"
LIB = "apps/desktop/src-tauri/src/lib.rs"
MOD = "apps/desktop/src-tauri/src/writing.rs"

BANNER_FIRST = "// ---------------------------------------------------------------------------"
BANNER_TITLE_PREFIX = "// WRITE-001"
NEXT_BANNER_PREFIX = "// UX-003"

# The six top-level decls of the carved WRITE-001 section (measured at base
# ec86b15e).
WRITE_NAMES = [
    "WRITING_CACHE",
    "writing_tasks",
    "writing_tasks_for_profile",
    "build_writing_tasks",
    "writing_task",
    "writing_submit",
]
assert len(WRITE_NAMES) == 6, len(WRITE_NAMES)

# Per-item sanctioned prefix set (mirrors carve_slice_g.py exactly).
PREFIX_ITEMS = {"writing_tasks", "writing_task", "writing_submit"}
NO_PREFIX_ITEMS = {"WRITING_CACHE", "writing_tasks_for_profile", "build_writing_tasks"}
assert PREFIX_ITEMS | NO_PREFIX_ITEMS == set(WRITE_NAMES)

# Adjacent sections that must NOT have been touched by the carve.
NEIGHBOR_BEFORE = "fn reference_audio_at"  # the fn immediately before the carved range
NEIGHBOR_AFTER = "// UX-003"  # the banner immediately after

# rustfmt re-wraps for signatures exceeding 100 chars after the prefix.
# Measurement at base: writing_task's signature is 99 chars -> 110 with the
# prefix -> re-wrapped. writing_tasks (27) / writing_submit (29) stay under.
REWRAPS_EXPECTED = {"writing_task"}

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

    The WRITE-001 banner HAS a closing separator (slice-C/D/F pattern):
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

    Allowed on fn/async fn signature lines (the prefix the carve adds).
    Anything else would be a content change and must fail the proof.
    """
    out = []
    for line in item_lines:
        if line.startswith("pub(crate) fn ") or line.startswith("pub(crate) async fn "):
            out.append(line[len("pub(crate) ") :])
            continue
        out.append(line)
    return out


def transform(item_lines):
    """Re-apply the sanctioned per-item visibility prefix to a base section,
    mirroring carve_slice_g.py exactly. Used for the whole-section identity
    check."""
    out = []
    for line in item_lines:
        m = re.match(r"^(?:async\s+)?fn\s+([A-Za-z_]\w*)", line)
        if m:
            take = m.group(1) in PREFIX_ITEMS
            out.append(("pub(crate) " if take else "") + line)
            continue
        out.append(line)
    return out


def carve_range(lines, name):
    """Return the byte range [start .. end] (inclusive) of a top-level item
    by name.

    Slice-F fix retained: multi-line signatures (no '{' on the decl line)
    must not terminate early - locate the first '{' line and count braces
    from there; brace-less single-line items (the static) end at the first
    ';'. Braces inside format strings in this section are balanced per line,
    so the naive count is sound (slice-E/F precedent).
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


def rewrap_normalize(lines):
    """Normalize away rustfmt's param re-wrap artifacts for comparison: all
    whitespace, plus the trailing comma rustfmt adds before ')' when it breaks
    a signature onto multiple lines. Sound ONLY for the signature region of an
    item in the measured rewrap set; the body is compared byte-identically
    separately (see body_start_index)."""
    j = re.sub(r"\s+", "", "".join(lines))
    return j.replace(",)", ")")


def body_start_index(item_lines):
    """Index of the first body line: the line AFTER the '{' that takes brace
    depth 0 -> 1 (the body-opening brace). The signature is item_lines[:idx].
    Braces inside format strings later in the body are balanced and sit past
    this index, so the first depth-0 '{' is unambiguously the body opener."""
    depth = 0
    for i, ln in enumerate(item_lines):
        for ch in ln:
            if ch == "{":
                if depth == 0:
                    return i + 1
                depth += 1
            elif ch == "}":
                depth -= 1
    raise AssertionError("no body-opening brace found")


def whole_section_align(tb, mi):
    """Compare transform(base_items) (tb) to the module item region (mi),
    allowing the measured rustfmt re-wrap: a 1-line signature in tb expanding
    to k lines in mi. All other lines must match byte-identically. Returns
    (ok, detail)."""
    i = j = 0
    while i < len(tb) and j < len(mi):
        if tb[i] == mi[j]:
            i += 1
            j += 1
            continue
        matched = False
        for k in (2, 3, 4):
            if j + k <= len(mi) and rewrap_normalize([tb[i]]) == rewrap_normalize(mi[j : j + k]):
                i += 1
                j += k
                matched = True
                break
        if not matched:
            return False, f"differs at tb line {i+1}: {tb[i]!r} vs mi {mi[j]!r}"
    if i != len(tb) or j != len(mi):
        return False, f"length mismatch: tb consumed {i}/{len(tb)}, mi consumed {j}/{len(mi)}"
    return True, None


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
        # module side: no next banner inside writing.rs - the item range runs
        # to EOF (splitlines drops the trailing blank the file ends with).
        m_title_i = next(i for i, ln in enumerate(mod_lines) if ln.startswith(BANNER_TITLE_PREFIX))
        m_banner_end = m_title_i + 1
        while not mod_lines[m_banner_end].startswith("// ---"):
            m_banner_end += 1
        m_items_start = m_banner_end + 2
        assert mod_lines[m_banner_end + 1] == "", "expected blank after closing separator"
        base_items = base_lib[b_items_start : b_items_end]
        mod_items = mod_lines[m_items_start:]
        tb = transform(base_items)
        ok, detail = whole_section_align(tb, mod_items)
        if ok:
            print(f"[ok] whole-section identity: transform(base {len(base_items)} item lines) == module verbatim (rewrap-aware alignment)")
        else:
            failures.append(f"whole-section: {detail}")
    except (AssertionError, StopIteration) as e:
        failures.append(f"whole-section: {e}")

    # 3. per-item byte identity (per-item prefix map + measured rewrap set)
    rewrap_used = set()
    for name in WRITE_NAMES:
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
            if name in REWRAPS_EXPECTED:
                # sanctioned rustfmt param re-wrap: the BODY must be
                # byte-identical; the SIGNATURE is compared modulo whitespace
                # + the trailing comma + the pub(crate) prefix.
                base_body_i = body_start_index(base_item)
                mod_body_i = body_start_index(stripped)
                body_ok = base_item[base_body_i:] == stripped[mod_body_i:]
                sig_ok = rewrap_normalize(base_item[:base_body_i]) == rewrap_normalize(stripped[:mod_body_i])
                if body_ok and sig_ok:
                    rewrap_used.add(name)
                    print(f"[ok] {name}: body byte-identical + signature modulo rustfmt re-wrap "
                          f"({len(base_item)} lines; body opens at line {base_body_i+1} base / {mod_body_i+1} module)")
                else:
                    failures.append(f"{name}: rewrap compare failed (body_ok={body_ok} sig_ok={sig_ok})")
                continue
            # not a rewrap item and not byte-identical -> hard content failure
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
        print(f"[ok] re-wrap set matches expectation ({sorted(REWRAPS_EXPECTED)})")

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
        # The two glue lines: 'mod writing;' AFTER 'mod verify;', and
        # 'pub(crate) use writing::*;' AFTER the util re-export line.
        exp2 = []
        for ln in expected:
            if ln == "mod verify;":
                exp2.append(ln)
                exp2.append("mod writing;")
                continue
            if ln.startswith("pub(crate) use util::{"):
                exp2.append(ln)
                exp2.append("pub(crate) use writing::*;")
                continue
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
    #    head, and the carved commands (writing_task, writing_submit) must
    #    still be listed in it.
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
        for cmd in ("writing_task", "writing_submit"):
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
    for name in WRITE_NAMES:
        for ln in head_lib:
            m = decl_re.match(ln)
            if m and m.group(1) == name:
                failures.append(f"carved def '{name}' still declared in head lib.rs: {ln!r}")
    if NEIGHBOR_BEFORE not in head_text:
        failures.append(f"neighbor-before '{NEIGHBOR_BEFORE}' missing from head lib.rs")
    if NEIGHBOR_AFTER not in head_text:
        failures.append(f"neighbor-after '{NEIGHBOR_AFTER}' missing from head lib.rs")
    if "mod writing;" not in head_lib:
        failures.append("glue 'mod writing;' missing from head lib.rs")
    if "pub(crate) use writing::*;" not in head_lib:
        failures.append("glue 'pub(crate) use writing::*;' missing from head lib.rs")
    if not failures:
        print("[ok] sanity: carved defs gone, neighbors intact, glue present")

    if failures:
        print("\nPROOF FAILED:")
        for f in failures:
            print("  - " + f)
        return 1
    print("\nPROOF PASSED: slice-G carve is a pure move (base " + base[:8] + ").")
    return 0


if __name__ == "__main__":
    sys.exit(main())