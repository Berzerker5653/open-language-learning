"""SPLIT-RUST-LIBRS-001 slice H carve: extract the PROGRESS-STATS-001 memory
stats strip banner section from lib.rs into stats.rs.

Measured at base b7de0c42 (lib.rs 22,739 lines). Pick-by-measurement among the
remaining candidates (re-measured at this base, see the slice-H notes section):
  K-01 209 (REJECTED at slices F AND G on cohesion - grab-bag: scenario
  sessions + speech/listening audio + media provenance; no new structural
  evidence), K-46 158 (mixed: device tier + speech-model/pref config +
  catalog refresh + dictation/free-speaking checks), K-40 102 (STRUCTURALLY
  SPLIT: its goal-map producers band_sort_key/goal_map_at/goal_map live at
  L2721-2856 AFTER the dropped K-43 section - a contiguous carve would orphan
  GoalMapView from its producers), PROGRESS-STATS 144/5 (CHOSEN: largest
  still-clean cohesive candidate), GAME-001 140/6 (cohesive; next candidate -
  its world_state_at signature would need a rustfmt re-wrap at 102 chars),
  SPEECH-003 64/4 (cohesive, too small), WARM-MOMENTS 45/3 (cohesive, too
  small). PROGRESS-STATS wins on size AND surface: every prefixed line stays
  under the 100-char max_width (re-wrap set predicted EMPTY, unlike slice G's
  {writing_task}).

The PROGRESS-STATS banner range is lib.rs L2857-3000 (144 lines: 6-line banner
block WITH closing separator + blank + 136 item lines + trailing blank),
5 top-level decls (BandRetention, ActivityDay, MemoryStats, memory_stats_at,
memory_stats).

Purity: ZERO hard blockers. Cross-boundary surface (measured, not assumed):
  - lib.rs tests (`use super::*`) consume memory_stats_at (L14417/L14447) and
    read fields of all three structs (due_today/est_minutes/band_retention/
    activity_days on MemoryStats; retention_pct on BandRetention; date/events
    on ActivityDay) -> the fns + the 3 struct decls + 7 field lines gain the
    pub(crate) prefix (slice-F CapstoneResultView precedent: crate root is an
    ANCESTOR of stats; visibility is not a signature).
  - lts_command_table! (lib.rs L9671) lists memory_stats -> pub(crate)
    (slice-E/F/G command precedent; the macro resolves the bare name through
    the glob re-export).
  - BandRetention.band + BandRetention.scheduled_items are consumed ONLY
    inside the moved section (constructed in memory_stats_at; serde reads
    private fields; the tests never name them) -> byte-identical, NO prefix.
  - The moved code's external references: pack_goal_files + band_sort_key are
    crate-root PRIVATE items in the K-40 region, reachable from a descendant
    module (catalog.rs L14 imports both via `use crate::{...}` - the exact
    precedent); PackGoals is the packdata re-export (lib.rs L37); now_secs +
    rfc3339_utc are the util re-exports (L40); data_dir is onboarding's
    pub(crate) fn reached through the `pub(crate) use onboarding::*;` glob
    (catalog/settings precedent); external crates (lts_storage, lts_scheduler,
    lts_langpack, serde, serde_json, serde_yaml, tauri) + std resolve via the
    extern prelude / std paths.

RUSTFMT RE-WRAP SET (measured, predicted EMPTY): every prefixed line stays
under the 100-char max_width - memory_stats_at 82->93, memory_stats 74->85,
the struct decls 20-22->31-33, the field lines <=39 after the prefix. The
carve adds the prefixes and leaves any wrap to `cargo fmt --all`; the proof
asserts the measured re-wrap set (empty) matches expectation.

Mechanics mirror carve_slice_b/c/d/e/f/g.py: the contiguous banner range moves
as a unit; the banner block has a CLOSING separator (slice-C/D/F/G pattern).
NEW over slice G: field-level prefixes with struct-context tracking (the
section carries 3 structs whose fields the stay-side tests read).

Usage: python3 state/evidence/SPLIT-RUST-LIBRS-001/carve_slice_h.py
Run from the repo root. On a bad carve restore with:
  git checkout -- apps/desktop/src-tauri/src/lib.rs
  rm apps/desktop/src-tauri/src/stats.rs
"""
import os
import re
import sys

NL = chr(10)
SRC = "apps/desktop/src-tauri/src"
LIB = SRC + "/lib.rs"
STATS = SRC + "/stats.rs"

# Section anchors (located by content, not hardcoded line numbers).
BANNER_FIRST = "// ---------------------------------------------------------------------------"
PS_TITLE = "// PROGRESS-STATS-001 (market audit U7/U14): the memory stats strip."
NEXT_BANNER_TITLE = "// GAME-001"

STATS_NAMES = [
    "BandRetention",
    "ActivityDay",
    "MemoryStats",
    "memory_stats_at",
    "memory_stats",
]
assert len(STATS_NAMES) == 5, len(STATS_NAMES)

# Items that cross the module boundary and gain the pub(crate) prefix
# (measured consumer set: lib.rs tests via use super::*, lts_command_table!).
PREFIX_FNS = {"memory_stats_at", "memory_stats"}
PREFIX_STRUCTS = {"BandRetention", "ActivityDay", "MemoryStats"}
# Field lines that gain the prefix (the stay-side tests read exactly these).
# BandRetention.band + BandRetention.scheduled_items stay private: consumed
# only inside the moved section.
PREFIX_FIELDS = {
    "BandRetention": {"retention_pct"},
    "ActivityDay": {"date", "events"},
    "MemoryStats": {"due_today", "est_minutes", "band_retention", "activity_days"},
}
assert set(PREFIX_FNS) | set(PREFIX_STRUCTS) == set(STATS_NAMES)
assert not (set(PREFIX_FNS) & set(PREFIX_STRUCTS))
EXPECTED_FIELD_PREFIXES = sum(len(v) for v in PREFIX_FIELDS.values())
assert EXPECTED_FIELD_PREFIXES == 7, EXPECTED_FIELD_PREFIXES

STATS_HEADER = [
    "//! The PROGRESS-STATS-001 memory stats strip carved out of lib.rs",
    "//! (SPLIT-RUST-LIBRS-001 slice H): the profile's own scheduler + evidence",
    "//! instrument - due-today count, engine-priced est minutes, per-band",
    "//! retention, and the 12-week activity calendar - plus the memory_stats",
    "//! command. Pure move - only the 'pub(crate)' visibility the module",
    "//! boundary requires was added (2 fn signatures, 3 struct decls, 7 field",
    "//! lines; BandRetention.band/.scheduled_items stay private: consumed",
    "//! only inside the moved section). lib.rs keeps `mod stats;` + a",
    "//! pub(crate) re-export so every bare reference and the tests-mod",
    "//! `use super::*` resolve unchanged.",
    "",
    "use crate::{PackGoals, band_sort_key, data_dir, now_secs, pack_goal_files, rfc3339_utc};",
    "use serde::Serialize;",
    "use std::path::Path;",
]


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        return f.read().split(NL)


def write_lines(path, lines):
    with open(path, "w", encoding="utf-8") as f:
        f.write(NL.join(lines))


def find_unique(lines, exact, start=0):
    hits = [i for i in range(start, len(lines)) if lines[i] == exact]
    if len(hits) != 1:
        raise AssertionError(f"anchor not unique ({len(hits)} hits): {exact[:60]}")
    return hits[0]


def find_unique_prefix(lines, prefix, start=0):
    hits = [i for i in range(start, len(lines)) if lines[i].startswith(prefix)]
    if len(hits) != 1:
        raise AssertionError(f"anchor prefix not unique ({len(hits)} hits): {prefix[:60]}")
    return hits[0]


def transform(item_lines, expect_field_prefixes=None):
    """Per-item visibility prefixes with struct-context tracking: fn/struct
    decl lines get 'pub(crate) ' when in the prefix sets; field lines inside a
    prefixed struct get 'pub(crate) ' after the 4-space indent when the field
    is in PREFIX_FIELDS[struct]. Everything else (bodies, comments, attributes,
    the private BandRetention.band/.scheduled_items) passes through
    byte-identical. Any rustfmt re-wrap is left to `cargo fmt --all` (measured:
    predicted EMPTY - every prefixed line stays under max_width).
    expect_field_prefixes: when set, the transform must apply exactly that
    many field prefixes (the banner block passes None; the item range passes
    the measured count)."""
    out = []
    current_struct = None
    field_prefixes = 0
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
                field_prefixes += 1
                continue
        out.append(line)
    if expect_field_prefixes is not None and field_prefixes != expect_field_prefixes:
        raise AssertionError(
            f"field prefix count {field_prefixes} != expected {expect_field_prefixes}"
        )
    return out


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
    if os.path.exists(STATS):
        print("ERROR: stats.rs already exists; refusing to re-carve.")
        return 1

    lib = read_lines(LIB)

    # --- locate the section by content (anchors asserted unique) ---
    ps_title_i = find_unique(lib, PS_TITLE)
    ps_start = ps_title_i - 1  # banner opening separator
    assert lib[ps_start] == BANNER_FIRST, "PROGRESS-STATS banner opening separator missing"

    # banner block = SEP + comment run + CLOSING separator (slice-C/D/F/G pattern)
    j = ps_title_i + 1
    while j < len(lib) and not lib[j].startswith("// ---"):
        j += 1
    banner_end = j  # index of the closing separator line
    assert lib[banner_end] == BANNER_FIRST, "banner closing separator not found"
    assert lib[banner_end + 1] == "", "expected blank after closing separator, got: " + repr(lib[banner_end + 1])

    items_start = banner_end + 2  # first item line (skip the blank)

    # the section ends at the trailing blank before the next banner (GAME-001)
    next_title_i = find_unique_prefix(lib, NEXT_BANNER_TITLE, banner_end)
    next_sep_i = next_title_i - 1
    assert lib[next_sep_i] == BANNER_FIRST, "next banner (GAME-001) separator missing"
    ps_end = next_sep_i - 1  # trailing blank line index
    assert lib[ps_end] == "", "expected trailing blank line, got: " + repr(lib[ps_end])

    print("=== detected ranges (1-based inclusive) ===")
    print(f"  PROGRESS-STATS  {ps_start+1}..{ps_end+1}  ({ps_end-ps_start+1} lines)")
    print(f"  banner     {ps_start+1}..{banner_end+1}  ({banner_end-ps_start+1} lines)")
    print(f"  items      {items_start+1}..{ps_end}  ({ps_end-items_start+1} lines)")

    # --- sanity: name set matches the carved decls ---
    names = name_set(lib, items_start, ps_end - 1)
    if names != set(STATS_NAMES):
        print(
            f"ERROR: name-set mismatch. missing={sorted(set(STATS_NAMES)-names)} "
            f"extra={sorted(names-set(STATS_NAMES))}"
        )
        return 1
    print(f"  name set verified: {len(names)} top-level decls")

    # --- build stats.rs ---
    lines = list(STATS_HEADER)
    lines.append("")
    lines.extend(transform(lib[ps_start : banner_end + 1]))  # banner block byte-identical
    lines.append("")
    lines.extend(transform(lib[items_start:ps_end], EXPECTED_FIELD_PREFIXES))  # skip trailing blank
    lines.append("")
    stats = lines

    # --- build new lib.rs (remove the section, insert 2 glue lines at their
    # rustfmt-sorted positions: 'mod stats;' AFTER 'mod settings;',
    # 'pub(crate) use stats::*;' AFTER the settings re-export) ---
    remove = set(range(ps_start, ps_end + 1))
    new_lib = []
    inserted = {"mod": False, "reexport": False}
    for i, line in enumerate(lib):
        if i in remove:
            continue
        if line == "mod settings;":
            new_lib.append(line)
            new_lib.append("mod stats;")
            inserted["mod"] = True
            continue
        if line == "pub(crate) use settings::*;":
            new_lib.append(line)
            new_lib.append("pub(crate) use stats::*;")
            inserted["reexport"] = True
            continue
        new_lib.append(line)
    if not all(inserted.values()):
        print(f"ERROR: glue anchors not found ({inserted}); lib.rs NOT written.")
        return 1

    write_lines(STATS, stats)
    write_lines(LIB, new_lib)
    print("")
    print("carve written:")
    print(f"  lib.rs     {len(lib)} -> {len(new_lib)} lines")
    print(f"  stats.rs {len(stats)} lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())