#!/usr/bin/env python3
"""SPLIT-RUST-LIBRS-001 slice-H pure-move proof runner.

Usage: python3 verify_pure_move_h.py <BASE_SHA>

Proves the slice-H carve (PROGRESS-STATS-001 memory stats strip -> stats.rs)
is a pure move against the pre-carve tree at <BASE_SHA>:

  1. banner block: the 6-line banner block (opening separator + 4-line
     comment run + CLOSING separator - slice-C/D/F/G pattern) is byte-identical
     base vs module.
  2. whole-section identity (slice-E/F/G pattern): re-applying the sanctioned
     visibility transform to the base section's item range must reproduce the
     module's item range. The measured re-wrap set is EMPTY (every prefixed
     line stays under the 100-char max_width: memory_stats_at 82->93,
     memory_stats 74->85, struct decls 20-22->31-33, field lines <=39), so
     the compare is EXACT; the rewrap-aware alignment machinery from slice G
     is retained and asserts the tolerance was NEVER exercised.
  3. per-item byte identity for all 5 decls. The sanctioned deviation is the
     'pub(crate)' prefix, PER-ITEM AND PER-FIELD-LINE (slice-F
     CapstoneResultView precedent: crate root is an ANCESTOR of stats;
     visibility is not a signature):
       - memory_stats_at + memory_stats: the lib.rs tests consume
         memory_stats_at via use super::* and lts_command_table! (L9671)
         resolves memory_stats through the glob re-export.
       - BandRetention + ActivityDay + MemoryStats struct decls: element /
         return types of the pub(crate) items (private_interfaces) and their
         fields are read by the stay-side tests.
       - field lines: MemoryStats.due_today/.est_minutes/.band_retention/
         .activity_days, BandRetention.retention_pct, ActivityDay.date/
         .events (exactly the 7 lines the tests read).
     BandRetention.band + BandRetention.scheduled_items are consumed ONLY
     inside the moved section: they must be byte-identical with NO prefix -
     the strip is struct-context-aware and an over-prefixed field line fails
     the proof (built-in negative control).
     POSITIVE assertions close the other direction: every sanctioned line
     must CARRY the prefix in the module (a missing prefix fails too).
  4. lib.rs removal exactness: head lib.rs == base lib.rs minus the carved
     section's contiguous line range (banner .. trailing blank) plus the two
     glue lines at their rustfmt-sorted positions ('mod stats;' AFTER
     'mod settings;', 'pub(crate) use stats::*;' AFTER the settings
     re-export), byte-pinned to that exact expectation.
  5. command-table byte identity: the lts_command_table! macro span is
     untouched (memory_stats stays registered - the #[tauri::command]
     attribute moved with the section and the macro resolves the bare name
     through the glob re-export); the expanded name lists must match.
  6. sanity: the carved definitions are gone from lib.rs; the sections
     adjacent to the carve (async fn goal_map before, GAME-001 after) are
     untouched; the glue lines are present.

Independence note (card requirement): this runner is an INDEPENDENT algorithm
from carve_slice_h.py. The carve pushes prefixes INTO base lines via a
state machine; this runner pulls prefixes OFF module lines (reverse
direction), re-derives the section bounds from the base tree with its own
banner scan, and reconstructs head lib.rs byte-pinned. The sanctioned
deviation set is the shared contract; the verification path is not.

Exit 0 = proven. Exit 1 = proof failed (details printed).
"""
import re
import subprocess
import sys

REPO = "/home/hunter/game-dev/LTS"
LIB = "apps/desktop/src-tauri/src/lib.rs"
MOD = "apps/desktop/src-tauri/src/stats.rs"

BANNER_FIRST = "// ---------------------------------------------------------------------------"
BANNER_TITLE_PREFIX = "// PROGRESS-STATS-001 (market audit U7/U14)"
NEXT_BANNER_PREFIX = "// GAME-001"

# The five top-level decls of the carved PROGRESS-STATS section (measured at
# base b7de0c42).
STATS_NAMES = [
    "BandRetention",
    "ActivityDay",
    "MemoryStats",
    "memory_stats_at",
    "memory_stats",
]
assert len(STATS_NAMES) == 5, len(STATS_NAMES)

# Sanctioned prefix sets (the contract shared with the carve script).
PREFIX_FNS = {"memory_stats_at", "memory_stats"}
PREFIX_STRUCTS = {"BandRetention", "ActivityDay", "MemoryStats"}
PREFIX_FIELDS = {
    "BandRetention": {"retention_pct"},
    "ActivityDay": {"date", "events"},
    "MemoryStats": {"due_today", "est_minutes", "band_retention", "activity_days"},
}
# Field lines that must stay PRIVATE (consumed only inside the moved section).
PRIVATE_FIELDS = {
    "BandRetention": {"band", "scheduled_items"},
}

# Adjacent sections that must NOT have been touched by the carve.
NEIGHBOR_BEFORE = "async fn goal_map"  # the fn immediately before the carved range
NEIGHBOR_AFTER = "// GAME-001"  # the banner immediately after

# Measured re-wrap set: EMPTY (every prefixed line <= 100 chars). The
# tolerance machinery below must never fire; if it does, the proof fails.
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


def unique(lines, pred, why):
    hits = [i for i, ln in enumerate(lines) if pred(ln)]
    if len(hits) != 1:
        raise AssertionError(f"anchor not unique ({len(hits)} hits): {why}")
    return hits[0]


def banner_block(lines, title_prefix):
    """Return the banner block [opening separator .. closing separator].

    The PROGRESS-STATS banner HAS a closing separator (slice-C/D/F/G pattern):
    scan from the title while the line is not a '// ---' separator line.
    """
    title_i = unique(lines, lambda ln: ln.startswith(title_prefix), title_prefix)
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
    title_i = unique(lines, lambda ln: ln.startswith(BANNER_TITLE_PREFIX), BANNER_TITLE_PREFIX)
    start = title_i - 1
    assert lines[start] == BANNER_FIRST, "banner opening separator missing"
    j = title_i + 1
    while j < len(lines) and not lines[j].startswith("// ---"):
        j += 1
    banner_end = j
    items_start = banner_end + 2
    assert lines[banner_end + 1] == "", "expected blank after closing separator"
    next_title = unique(
        lines[banner_end:], lambda ln: ln.startswith(NEXT_BANNER_PREFIX), NEXT_BANNER_PREFIX
    ) + banner_end
    items_end = next_title - 2  # trailing blank line index
    assert lines[items_end] == "", f"expected trailing blank, got {lines[items_end]!r}"
    return start, banner_end, items_start, items_end


def transform(item_lines):
    """Re-apply the sanctioned visibility prefixes to a base section, mirroring
    carve_slice_h.py's contract (fn/struct decl lines + the 7 sanctioned field
    lines with struct-context tracking). Used for the whole-section identity
    check. The module side is compared EXACTLY (rewrap set measured EMPTY)."""
    out = []
    current_struct = None
    for line in item_lines:
        m = re.match(r"^(?:async\s+)?fn\s+([A-Za-z_]\w*)", line)
        if m:
            take = m.group(1) in PREFIX_FNS
            out.append(("pub(crate) " if take else "") + line)
            current_struct = None
            continue
        m = re.match(r"^struct\s+([A-Za-z_]\w*)\s*\{", line)
        if m:
            name = m.group(1)
            take = name in PREFIX_STRUCTS
            out.append(("pub(crate) " if take else "") + line)
            current_struct = name if take else None
            continue
        if current_struct is not None:
            if line == "}":
                current_struct = None
                out.append(line)
                continue
            fm = re.match(r"^    ([a-z_][a-z0-9_]*)(:.*)$", line)
            if fm and fm.group(1) in PREFIX_FIELDS.get(current_struct, set()):
                out.append("    pub(crate) " + fm.group(1) + fm.group(2))
                continue
        out.append(line)
    return out


def carve_range(lines, name):
    """Return the byte range [start .. end] (inclusive) of a top-level item
    by name.

    Slice-F fix retained: multi-line signatures (no '{' on the decl line)
    must not terminate early - locate the first '{' line and count braces
    from there. Braces inside format strings in this section are balanced
    per line, so the naive count is sound (slice-E/F/G precedent).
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
                    raise AssertionError(f"item end not found: {name}")
    raise AssertionError(f"item not found in carved module: {name}")


def strip_sanctioned(item_lines, name):
    """Remove exactly the sanctioned module-boundary visibility prefixes
    (REVERSE direction of the carve - independence).

    fn signature lines: strip when name in PREFIX_FNS.
    struct decl line: strip when name in PREFIX_STRUCTS.
    field lines (4-space indent): strip only the fields in
    PREFIX_FIELDS[name]; a prefix on any OTHER line (e.g. the private
    BandRetention.band/.scheduled_items) is left in place and therefore
    FAILS the byte comparison - the built-in negative control.
    """
    out = []
    in_struct = name in PREFIX_STRUCTS
    for line in item_lines:
        if line.startswith("pub(crate) fn ") or line.startswith("pub(crate) async fn "):
            if name in PREFIX_FNS:
                out.append(line[len("pub(crate) ") :])
            else:
                out.append(line)  # unsanctioned fn prefix -> compare fails
            continue
        if in_struct and line.startswith("pub(crate) struct "):
            out.append(line[len("pub(crate) ") :])
            continue
        if in_struct:
            fm = re.match(r"^    pub\(crate\) ([a-z_][a-z0-9_]*)(:.*)$", line)
            if fm and fm.group(1) in PREFIX_FIELDS.get(name, set()):
                out.append("    " + fm.group(1) + fm.group(2))
                continue
        out.append(line)
    return out


def rewrap_normalize(lines):
    """Normalize away rustfmt's param re-wrap artifacts for comparison: all
    whitespace, plus the trailing comma rustfmt adds before ')' when it breaks
    a signature onto multiple lines. RETAINED from slice G; the measured
    re-wrap set for slice H is EMPTY, so this must never fire (asserted)."""
    j = re.sub(r"\s+", "", "".join(lines))
    return j.replace(",)", ")")


def whole_section_align(tb, mi):
    """Compare transform(base_items) (tb) to the module item region (mi).
    Exact match preferred (the measured re-wrap set is EMPTY); on mismatch,
    the rewrap-aware alignment from slice G runs and reports WHICH tb lines
    needed the tolerance, so the empty expectation can be asserted. Returns
    (ok, detail, tolerant_tb_indices)."""
    tolerant = set()
    i = j = 0
    while i < len(tb) and j < len(mi):
        if tb[i] == mi[j]:
            i += 1
            j += 1
            continue
        matched = False
        for k in (2, 3, 4):
            if j + k <= len(mi) and rewrap_normalize([tb[i]]) == rewrap_normalize(mi[j : j + k]):
                tolerant.add(i)
                i += 1
                j += k
                matched = True
                break
        if not matched:
            return False, f"differs at tb line {i+1}: {tb[i]!r} vs mi {mi[j]!r}", tolerant
    if i != len(tb) or j != len(mi):
        return False, f"length mismatch: tb consumed {i}/{len(tb)}, mi consumed {j}/{len(mi)}", tolerant
    return True, None, tolerant


def body_start_index(item_lines):
    """Index of the first body line: the line AFTER the '{' that takes brace
    depth 0 -> 1 (the body-opening brace). The signature is item_lines[:idx].
    (Slice-G helper; retained for the rewrap path, which must stay unused.)"""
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

    # 2. whole-section identity: transform(base items) == module items, EXACT
    #    (measured re-wrap set EMPTY; tolerance must never fire)
    try:
        b_start, b_banner_end, b_items_start, b_items_end = section_bounds(base_lib)
        m_title_i = unique(mod_lines, lambda ln: ln.startswith(BANNER_TITLE_PREFIX), "module banner")
        m_banner_end = m_title_i + 1
        while not mod_lines[m_banner_end].startswith("// ---"):
            m_banner_end += 1
        m_items_start = m_banner_end + 2
        assert mod_lines[m_banner_end + 1] == "", "expected blank after closing separator"
        base_items = base_lib[b_items_start : b_items_end]
        mod_items = mod_lines[m_items_start:]
        tb = transform(base_items)
        if tb == mod_items:
            print(
                f"[ok] whole-section identity: transform(base {len(base_items)} item lines) "
                f"== module verbatim EXACT (rewrap tolerance never exercised)"
            )
        else:
            ok, detail, tolerant = whole_section_align(tb, mod_items)
            if ok and not tolerant:
                failures.append("alignment matched but line-for-line compare failed (internal error)")
            elif ok and tolerant:
                failures.append(
                    f"rewrap tolerance exercised at tb lines {sorted(x+1 for x in tolerant)} - "
                    f"measured re-wrap set is EMPTY, expected exact match"
                )
            else:
                failures.append(f"whole-section: {detail}")
    except AssertionError as e:
        failures.append(f"whole-section: {e}")

    # 3. per-item byte identity + positive prefix assertions + width measurement
    rewrap_used = set()
    prefixed_widths = []
    for name in STATS_NAMES:
        try:
            base_item = carve_range(base_lib, name)
            mod_item = carve_range(mod_lines, name)
            stripped = strip_sanctioned(mod_item, name)

            # POSITIVE: the decl line must carry the prefix in the module.
            decl_line = mod_item[0]
            want_prefix = name in PREFIX_FNS or name in PREFIX_STRUCTS
            if want_prefix and not decl_line.startswith("pub(crate) "):
                failures.append(f"{name}: decl line missing the sanctioned prefix: {decl_line!r}")
            if not want_prefix and decl_line.startswith("pub(crate) "):
                failures.append(f"{name}: unsanctioned prefix on decl line: {decl_line!r}")
            if want_prefix:
                prefixed_widths.append(decl_line)

            # POSITIVE + NEGATIVE on field lines (struct items only).
            if name in PREFIX_STRUCTS:
                sanctioned = PREFIX_FIELDS[name]
                private = PRIVATE_FIELDS.get(name, set())
                seen_sanctioned, seen_private = set(), set()
                for ln in mod_item[1:]:
                    fm = re.match(r"^    (pub\(crate\) )?([a-z_][a-z0-9_]*):", ln)
                    if fm:
                        if fm.group(2) in sanctioned:
                            seen_sanctioned.add(fm.group(2))
                            if not fm.group(1):
                                failures.append(f"{name}: sanctioned field missing prefix: {ln!r}")
                            prefixed_widths.append(ln)
                        elif fm.group(2) in private:
                            seen_private.add(fm.group(2))
                            if fm.group(1):
                                failures.append(f"{name}: PRIVATE field over-prefixed: {ln!r}")
                if seen_sanctioned != sanctioned:
                    failures.append(
                        f"{name}: sanctioned fields seen {sorted(seen_sanctioned)} != {sorted(sanctioned)}"
                    )
                if private and seen_private != private:
                    failures.append(
                        f"{name}: private fields seen {sorted(seen_private)} != {sorted(private)}"
                    )

            if stripped == base_item:
                print(
                    f"[ok] {name}: byte-identical after sanctioned prefix strip "
                    f"({len(base_item)} lines)"
                )
                continue
            if name in REWRAPS_EXPECTED:
                # rewrap path (slice-G machinery) - MUST stay unused for slice H.
                base_body_i = body_start_index(base_item)
                mod_body_i = body_start_index(stripped)
                body_ok = base_item[base_body_i:] == stripped[mod_body_i:]
                sig_ok = rewrap_normalize(base_item[:base_body_i]) == rewrap_normalize(
                    stripped[:mod_body_i]
                )
                if body_ok and sig_ok:
                    rewrap_used.add(name)
                    print(f"[ok] {name}: body byte-identical + signature modulo rustfmt re-wrap")
                else:
                    failures.append(f"{name}: rewrap compare failed (body_ok={body_ok} sig_ok={sig_ok})")
                continue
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

    # width measurement of every sanctioned prefixed line (the re-wrap report)
    over = [ln for ln in prefixed_widths if len(ln) > 100]
    print(
        f"[ok] re-wrap measurement: {len(prefixed_widths)} sanctioned prefixed lines "
        f"(5 decls + 7 fields); max width {max((len(ln) for ln in prefixed_widths), default=0)} <= 100; over-width: {len(over)}"
    )
    if over:
        failures.append(f"over-width prefixed lines (unexpected rewrap): {over}")

    if rewrap_used != REWRAPS_EXPECTED:
        failures.append(
            f"rewrap set mismatch: used={sorted(rewrap_used)} expected={sorted(REWRAPS_EXPECTED)}"
        )
    else:
        print("[ok] re-wrap set EMPTY as measured (slice-G tolerance machinery retained, never exercised)")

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
        # The two glue lines: 'mod stats;' AFTER 'mod settings;', and
        # 'pub(crate) use stats::*;' AFTER the settings re-export line.
        exp2 = []
        for ln in expected:
            if ln == "mod settings;":
                exp2.append(ln)
                exp2.append("mod stats;")
                continue
            if ln == "pub(crate) use settings::*;":
                exp2.append(ln)
                exp2.append("pub(crate) use stats::*;")
                continue
            exp2.append(ln)
        if exp2 == head_lib:
            print(
                f"[ok] lib.rs removal exactness: head == base - {len(removed)}-line carve + 2 glue lines"
            )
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
    except AssertionError as e:
        failures.append(f"lib.rs removal exactness: {e}")

    # 5. command-table byte identity: the single-sourced lts_command_table!
    #    macro DEFINITION holds the one command name list shared by the
    #    desktop shell and serve mode. It must be byte-identical base vs
    #    head, and the carved command (memory_stats) must still be listed.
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
        for cmd in ("memory_stats",):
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
    for name in STATS_NAMES:
        for ln in head_lib:
            m = decl_re.match(ln)
            if m and m.group(1) == name:
                failures.append(f"carved def '{name}' still declared in head lib.rs: {ln!r}")
    if NEIGHBOR_BEFORE not in head_text:
        failures.append(f"neighbor-before '{NEIGHBOR_BEFORE}' missing from head lib.rs")
    if NEIGHBOR_AFTER not in head_text:
        failures.append(f"neighbor-after '{NEIGHBOR_AFTER}' missing from head lib.rs")
    if "mod stats;" not in head_lib:
        failures.append("glue 'mod stats;' missing from head lib.rs")
    if "pub(crate) use stats::*;" not in head_lib:
        failures.append("glue 'pub(crate) use stats::*;' missing from head lib.rs")
    if not failures:
        print("[ok] sanity: carved defs gone, neighbors intact, glue present")

    if failures:
        print("\nPROOF FAILED:")
        for f in failures:
            print("  - " + f)
        return 1
    print("\nPROOF PASSED: slice-H carve is a pure move (base " + base[:8] + ").")
    return 0


if __name__ == "__main__":
    sys.exit(main())