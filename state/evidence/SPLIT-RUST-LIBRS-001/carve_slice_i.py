"""SPLIT-RUST-LIBRS-001 slice I carve: extract the GAME-001 capability-driven
world layer banner section from lib.rs into world.rs.

Measured at base 0a1ccaf3 (lib.rs 22,597 lines). GAME-001 is the named pick
per the slice-H Next-slice guidance (re-measured at this base, not the stale
ranking): the section sits at L2859-2998 (140 lines: 6-line banner WITH
closing separator + blank + 132 item lines + trailing blank), 6 top-level
decls (world_config_at, WorldMissing, WorldEnvironment, world_state,
pack_label_index, world_state_at) - the -142 shift from slice H's 144-line
stats carve (L2857-3000 at base b7de0c42) lands the range exactly where the
guidance predicted. Cap-held sections unchanged (PRACTICE-GATE ~1,674 /
UX-003 ~3,338 out; SPEECH-005 measured-blocked and adjacent-below, untouched;
dropped sections remain dropped).

Purity: ZERO hard blockers. Cross-boundary surface (measured, not assumed):
  - lib.rs tests (`use super::*`) consume world_state_at directly (6 call
    sites: L14108/L14116/L14205/L14237/L14332/L14335) and read the struct
    fields: WorldEnvironment.id/.unlocked/.missing and WorldMissing.target/
    .modality/.label -> the 2 fns + the 2 struct decls + 6 field lines gain
    the pub(crate) prefix (slice-F/G/H per-item precedent: crate root is an
    ANCESTOR of world; visibility is not a signature).
  - lts_command_table! (lib.rs L9527) lists world_state -> pub(crate)
    (slice-E/F/G/H command precedent; the macro resolves the bare name
    through the glob re-export; the #[tauri::command] attribute moves with
    the section).
  - WorldEnvironment.display_name is consumed ONLY inside the moved section
    (constructed in world_state_at; serde reads private fields; the tests
    never name it - measured 0 reads) -> byte-identical, NO prefix.
  - world_config_at + pack_label_index are consumed ONLY inside the moved
    section (each called once by world_state_at) -> byte-identical, NO
    prefix.
  - The moved code's external references resolve with the home.rs L10 /
    stats.rs L11 precedent set: data_dir (onboarding's pub(crate) fn through
    the root glob), derive_pairs (crate-root PRIVATE fn at L313, reachable
    from a descendant module - the band_sort_key/pack_goal_files slice-H
    precedent), lexicon_entries (home.rs pub(crate) through the root glob),
    dimension_kebab + now_secs + rfc3339_utc (the util re-exports L42),
    packs + packcache (crate-root modules via `use crate::{...}` - home.rs
    L10 the exact precedent); lts_world / lts_langpack / lts_storage /
    serde / tauri resolve via the extern prelude / fully-qualified paths.

RUSTFMT RE-WRAP SET (measured, predicted {world_state_at}): every prefixed
line stays under the 100-char max_width EXCEPT world_state_at - its
signature goes 91 -> 102 chars with the pub(crate) prefix, over max_width,
so rustfmt re-wraps that one signature (the slice-G {writing_task} pattern:
body byte-identical, signature modulo re-wrap; the proof runner verifies it
explicitly). The carve adds the prefixes and leaves the wrap to
`cargo fmt --all`; the re-wrap set is then MEASURED from the fmt diff.

Mechanics mirror carve_slice_b/c/d/e/f/g/h.py: the contiguous banner range
moves as a unit; the banner block has a CLOSING separator (slice-C/D/F/G/H
pattern); field-level prefixes with struct-context tracking (slice-H
mechanic, 6 field lines here).

Usage: python3 state/evidence/SPLIT-RUST-LIBRS-001/carve_slice_i.py
Run from the repo root. On a bad carve restore with:
  git checkout -- apps/desktop/src-tauri/src/lib.rs
  rm apps/desktop/src-tauri/src/world.rs
"""
import os
import re
import sys

NL = chr(10)
SRC = "apps/desktop/src-tauri/src"
LIB = SRC + "/lib.rs"
WORLD = SRC + "/world.rs"

# Section anchors (located by content, not hardcoded line numbers).
BANNER_FIRST = "// ---------------------------------------------------------------------------"
GAME_TITLE = "// GAME-001: capability-driven world layer. Unlocks come from derived"
NEXT_BANNER_TITLE = "// SPEECH-005"

WORLD_NAMES = [
    "world_config_at",
    "WorldMissing",
    "WorldEnvironment",
    "world_state",
    "pack_label_index",
    "world_state_at",
]
assert len(WORLD_NAMES) == 6, len(WORLD_NAMES)

# Items that cross the module boundary and gain the pub(crate) prefix
# (measured consumer set: lib.rs tests via use super::*, lts_command_table!).
PREFIX_FNS = {"world_state", "world_state_at"}
PREFIX_STRUCTS = {"WorldMissing", "WorldEnvironment"}
# Field lines that gain the prefix (the stay-side tests read exactly these).
# WorldEnvironment.display_name stays private: consumed only inside the
# moved section (measured 0 test reads).
PREFIX_FIELDS = {
    "WorldMissing": {"target", "modality", "label"},
    "WorldEnvironment": {"id", "unlocked", "missing"},
}
assert (set(PREFIX_FNS) | set(PREFIX_STRUCTS)) <= set(WORLD_NAMES)
assert not (set(PREFIX_FNS) & set(PREFIX_STRUCTS))
# The two decls consumed ONLY inside the moved section stay private.
PRIVATE_NAMES = set(WORLD_NAMES) - (set(PREFIX_FNS) | set(PREFIX_STRUCTS))
assert PRIVATE_NAMES == {"world_config_at", "pack_label_index"}, PRIVATE_NAMES
EXPECTED_FIELD_PREFIXES = sum(len(v) for v in PREFIX_FIELDS.values())
assert EXPECTED_FIELD_PREFIXES == 6, EXPECTED_FIELD_PREFIXES

WORLD_HEADER = [
    "//! The GAME-001 capability-driven world layer carved out of lib.rs",
    "//! (SPLIT-RUST-LIBRS-001 slice I): pack-declared environments and the",
    "//! world_state command - unlocks derive from capabilities only (ADR-0002:",
    "//! no activity counts, dates, or streaks feed this path). Pure move -",
    "//! only the 'pub(crate)' visibility the module boundary requires was",
    "//! added (2 fn signatures, 2 struct decls, 6 field lines;",
    "//! WorldEnvironment.display_name stays private: the stay-side tests never",
    "//! read it). The world_state_at signature crosses the 100-char max_width",
    "//! with the prefix (91 -> 102 chars), so rustfmt re-wraps that signature",
    "//! only (body byte-identical - the slice-G pattern). lib.rs keeps",
    "//! `mod world;` + a pub(crate) re-export so every bare reference and the",
    "//! tests-mod `use super::*` resolve unchanged.",
    "",
    "use crate::{data_dir, derive_pairs, dimension_kebab, lexicon_entries};",
    "use crate::{now_secs, packcache, packs, rfc3339_utc};",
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
    the private WorldEnvironment.display_name) passes through byte-identical.
    Any rustfmt re-wrap is left to `cargo fmt --all` (measured from the fmt
    diff: predicted {world_state_at}).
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
    if os.path.exists(WORLD):
        print("ERROR: world.rs already exists; refusing to re-carve.")
        return 1

    lib = read_lines(LIB)

    # --- locate the section by content (anchors asserted unique) ---
    game_title_i = find_unique(lib, GAME_TITLE)
    game_start = game_title_i - 1  # banner opening separator
    assert lib[game_start] == BANNER_FIRST, "GAME-001 banner opening separator missing"

    # banner block = SEP + comment run + CLOSING separator (slice-C/D/F/G/H pattern)
    j = game_title_i + 1
    while j < len(lib) and not lib[j].startswith("// ---"):
        j += 1
    banner_end = j  # index of the closing separator line
    assert lib[banner_end] == BANNER_FIRST, "banner closing separator not found"
    assert lib[banner_end + 1] == "", "expected blank after closing separator, got: " + repr(lib[banner_end + 1])

    items_start = banner_end + 2  # first item line (skip the blank)

    # the section ends at the trailing blank before the next banner (SPEECH-005)
    next_title_i = find_unique_prefix(lib, NEXT_BANNER_TITLE, banner_end)
    next_sep_i = next_title_i - 1
    assert lib[next_sep_i] == BANNER_FIRST, "next banner (SPEECH-005) separator missing"
    game_end = next_sep_i - 1  # trailing blank line index
    assert lib[game_end] == "", "expected trailing blank line, got: " + repr(lib[game_end])

    print("=== detected ranges (1-based inclusive) ===")
    print(f"  GAME-001     {game_start+1}..{game_end+1}  ({game_end-game_start+1} lines)")
    print(f"  banner     {game_start+1}..{banner_end+1}  ({banner_end-game_start+1} lines)")
    print(f"  items      {items_start+1}..{game_end}  ({game_end-items_start} lines)")
    assert game_end - game_start + 1 == 140, "section line count != 140 (card prediction)"
    assert game_end - items_start == 132, "item line count != 132"

    # --- sanity: name set matches the carved decls ---
    names = name_set(lib, items_start, game_end - 1)
    if names != set(WORLD_NAMES):
        print(
            f"ERROR: name-set mismatch. missing={sorted(set(WORLD_NAMES)-names)} "
            f"extra={sorted(names-set(WORLD_NAMES))}"
        )
        return 1
    print(f"  name set verified: {len(names)} top-level decls")

    # --- old-to-new signature pairs (the card-required evidence quotes) ---
    print("")
    print("=== sanctioned prefix pairs (old -> new) ===")
    for i in range(items_start, game_end):
        line = lib[i]
        m = re.match(r"^(?:async\s+)?fn\s+([A-Za-z_]\w*)", line)
        if m and m.group(1) in PREFIX_FNS:
            new = "pub(crate) " + line
            print(f"  {line}")
            print(f"  -> {new}  ({len(line)} -> {len(new)} chars"
                  + (", OVER max_width -> rustfmt re-wrap" if len(new) > 100 else "")
                  + ")")
            continue
        m = re.match(r"^struct\s+([A-Za-z_]\w*)\s*\{", line)
        if m and m.group(1) in PREFIX_STRUCTS:
            new = "pub(crate) " + line
            print(f"  {line}")
            print(f"  -> {new}  ({len(line)} -> {len(new)} chars)")
    print(f"  field lines: {EXPECTED_FIELD_PREFIXES} sanctioned (WorldMissing.target/.modality/"
          f".label + WorldEnvironment.id/.unlocked/.missing); WorldEnvironment.display_name NO prefix")

    # --- build world.rs ---
    lines = list(WORLD_HEADER)
    lines.append("")
    lines.extend(transform(lib[game_start : banner_end + 1]))  # banner block byte-identical
    lines.append("")
    lines.extend(transform(lib[items_start:game_end], EXPECTED_FIELD_PREFIXES))  # skip trailing blank
    lines.append("")
    world = lines

    # --- build new lib.rs (remove the section, insert 2 glue lines at their
    # rustfmt-sorted positions: 'mod world;' AFTER 'mod verify;',
    # 'pub(crate) use world::*;' AFTER the util re-export) ---
    remove = set(range(game_start, game_end + 1))
    new_lib = []
    inserted = {"mod": False, "reexport": False}
    for i, line in enumerate(lib):
        if i in remove:
            continue
        if line == "mod verify;":
            new_lib.append(line)
            new_lib.append("mod world;")
            inserted["mod"] = True
            continue
        if line == "pub(crate) use util::{dimension_kebab, fnv1a, now_secs, rfc3339_utc};":
            new_lib.append(line)
            new_lib.append("pub(crate) use world::*;")
            inserted["reexport"] = True
            continue
        new_lib.append(line)
    if not all(inserted.values()):
        print(f"ERROR: glue anchors not found ({inserted}); lib.rs NOT written.")
        return 1

    write_lines(WORLD, world)
    write_lines(LIB, new_lib)
    print("")
    print("carve written:")
    print(f"  lib.rs    {len(lib)} -> {len(new_lib)} lines")
    print(f"  world.rs  {len(world)} lines")
    print("")
    print("predicted rustfmt re-wrap set: {world_state_at} (91 -> 102 chars > max_width 100)")
    print("NEXT: cargo fmt --all (measure the re-wrap from the fmt diff), then")
    print("  cargo fmt --all --check must be zero-diff.")
    return 0


if __name__ == "__main__":
    sys.exit(main())