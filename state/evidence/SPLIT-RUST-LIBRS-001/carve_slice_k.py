#!/usr/bin/env python3
"""SPLIT-RUST-LIBRS-001 slice-K carve: WARM-MOMENTS gentle-facts -> warm_moments.rs.

Deterministic pure move of the WARM-MOMENTS-001 banner section (base ee56ba16,
lib.rs L1798-1842: 45 lines = 3-line banner WITH closing separator + blank
+ 32 item lines + trailing blank; 3 top-level decls: struct LearningFactsView,
fn learning_facts_at, async fn learning_facts) out of lib.rs into
apps/desktop/src-tauri/src/warm_moments.rs behind `mod warm_moments;` +
`pub(crate) use warm_moments::*;` at rustfmt-sorted positions.

Per-item prefix policy (slice-F/G/H/I precedent - crate root is an ANCESTOR
of the new module; visibility is not a signature). Measured at base:

    PREFIX (consumed across the boundary):
      - struct LearningFactsView  - return type of both pub(crate) fns
        (private_interfaces) and constructed/read by the stay-side test.
      - field days_active         - read by the lib.rs tests (L14808, L14871,
        L14905, L14930) via use super::*.
      - field units_done          - read by the same tests (L14809, L14904,
        L14931).
      - fn learning_facts_at      - called by the lib.rs tests via use super::*.
      - async fn learning_facts   - lts_command_table! registers the bare name
        (definition list L9300), resolved through the glob re-export.
    NO PREFIX: none - every item of this section crosses the boundary.

Re-wrap set: PREDICTED {learning_facts_at} - the base signature line is 90
chars, the prefixed line is 101 > the 100-char max_width (the slice-G/I
pattern: 1 line -> 4 lines, body byte-identical). cargo fmt verifies; the
proof runner measures the actual re-wrap set, never assumes it.

The recorded coupling is adjudicated legal, not a blocker: learning_facts_at
calls unit_path_at, which is pub(crate) in pathview.rs L121 and reaches the
crate root through `pub(crate) use pathview::*;` (lib.rs L41) - the carved
module imports it with ZERO changes to the stay-side.

The #[tauri::command] attribute moves with the section; the lts_command_table!
definition and registration order stay byte-identical. Tests stay in lib.rs
(slices F-J precedent - the learning_facts test shares stay-side helpers).

Mechanics mirror carve_slice_j.py: locate the contiguous banner range, move it
as a unit, splice the glue lines at the sorted positions, assert every other
line is untouched. Idempotent-guarded: refuses to run twice.
"""
import re
import os
import sys

REPO = "/home/hunter/game-dev/LTS"
LIB = f"{REPO}/apps/desktop/src-tauri/src/lib.rs"
MOD = f"{REPO}/apps/desktop/src-tauri/src/warm_moments.rs"

BANNER_TITLE = "// WARM-MOMENTS-001"
NEXT_BANNER = "// PATH-WHATSNEXT-001"

PREFIX = "pub(crate) "
PREFIX_FNS = {"learning_facts_at", "learning_facts"}
PREFIX_STRUCT = "LearningFactsView"
PREFIX_FIELDS = {"days_active", "units_done"}

MOD_HEADER = [
    "//! The WARM-MOMENTS-001 gentle-facts wire carved out of lib.rs",
    "//! (SPLIT-RUST-LIBRS-001 slice K): two engine-owned durable counts -",
    "//! DISTINCT graded-evidence days and done non-capstone path nodes -",
    "//! behind the learning_facts command. Pure move - only the 'pub(crate)'",
    "//! visibility the module boundary requires was added (2 fn signatures,",
    "//! 1 struct decl, 2 field lines; ONE sanctioned rustfmt re-wrap at",
    "//! learning_facts_at, whose prefixed signature measures 101 chars over",
    "//! the 100-char max_width - the slice G/I pattern, body byte-identical).",
    "//! The stay-side call coupling is legal as-is: unit_path_at is pub(crate)",
    "//! in pathview.rs and reaches this module through the crate-root glob.",
    "//! lib.rs keeps `mod warm_moments;` + a pub(crate) re-export so the",
    "//! lts_command_table! entry and the tests-mod `use super::*` resolve",
    "//! unchanged.",
    "",
    "use crate::{data_dir, unit_path_at};",
    "use serde::Serialize;",
    "use std::path::Path;",
    "",
]

MOD_GAFT = "mod warm_moments;"
USE_GAFT = "pub(crate) use warm_moments::*;"
MOD_AFTER = "mod verify;"          # sorted: verify < warm_moments < world
USE_AFTER = "pub(crate) use util::{dimension_kebab, fnv1a, now_secs, rfc3339_utc};"


def section_bounds(lines):
    """(start, banner_end, items_start, removed_end) 0-based; removed_end is
    the trailing-blank index (inclusive end of the removed range)."""
    hits = [i for i, ln in enumerate(lines) if ln.startswith(BANNER_TITLE)]
    assert len(hits) == 1, f"banner title not unique: {hits}"
    title_i = hits[0]
    assert lines[title_i - 1].startswith("// ---"), "banner opening separator missing"
    start = title_i - 1
    j = title_i + 1
    while not lines[j].startswith("// ---"):
        j += 1
    banner_end = j  # closing separator
    assert lines[banner_end + 1] == "", "expected blank after closing separator"
    items_start = banner_end + 2
    nxt = [i for i in range(banner_end, len(lines)) if lines[i].startswith(NEXT_BANNER)]
    assert len(nxt) == 1, "next banner (PATH-WHATSNEXT-001) not unique after section"
    removed_end = nxt[0] - 2  # the trailing blank before the next banner's separator
    assert lines[removed_end] == "", f"expected trailing blank, got {lines[removed_end]!r}"
    return start, banner_end, items_start, removed_end


def prefix_items(item_lines):
    """Push the sanctioned pub(crate) prefixes INTO the base item lines.

    State machine: top-level fn decls are prefixed by name; the one struct
    decl is prefixed, and while inside its body the two sanctioned field
    lines are prefixed (struct body = indent-4 `name: Type,` lines up to the
    closing brace at indent 0)."""
    out = []
    prefixed = []
    in_struct = False
    for line in item_lines:
        m = re.match(r"^(?:async\s+)?fn\s+([A-Za-z_]\w*)", line)
        if m:
            assert m.group(1) in PREFIX_FNS, f"fn outside the contract: {line!r}"
            out.append(PREFIX + line)
            prefixed.append(m.group(1))
            continue
        ms = re.match(r"^struct\s+([A-Za-z_]\w*)\s*\{", line)
        if ms:
            assert ms.group(1) == PREFIX_STRUCT, f"struct outside the contract: {line!r}"
            out.append(PREFIX + line)
            prefixed.append("struct " + ms.group(1))
            in_struct = True
            continue
        if in_struct:
            if line == "}":
                in_struct = False
                out.append(line)
                continue
            mf = re.match(r"^    ([a-z_][A-Za-z0-9_]*)\s*:", line)
            assert mf and mf.group(1) in PREFIX_FIELDS, f"field outside the contract: {line!r}"
            out.append(line[:4] + PREFIX + line[4:])
            prefixed.append("field " + mf.group(1))
            continue
        assert not re.match(r"^(fn|async fn|struct|enum|impl|const|static|trait)\b", line), (
            f"unexpected top-level decl not in the contract: {line!r}"
        )
        out.append(line)
    expected = sorted(list(PREFIX_FNS) + ["struct " + PREFIX_STRUCT] + ["field " + f for f in PREFIX_FIELDS])
    assert sorted(prefixed) == expected, f"prefix set mismatch: {sorted(prefixed)} != {expected}"
    return out, prefixed


def main():
    with open(LIB, encoding="utf-8") as f:
        src = f.read()
    lines = src.split("\n")
    if lines and lines[-1] == "":
        lines.pop()  # trailing newline is not a physical line (wc -l convention)

    if any(ln == MOD_GAFT for ln in lines):
        print("carve already applied (glue present) - refusing to run twice")
        return 1
    assert not os.path.exists(MOD), f"module file already exists: {MOD}"

    start, banner_end, items_start, removed_end = section_bounds(lines)
    banner = lines[start : banner_end + 1]
    item_lines = lines[items_start : removed_end]
    transformed, prefixed = prefix_items(item_lines)

    # module file: doc header + use block + blank + banner + blank + items
    mod_out = MOD_HEADER + banner + [""] + transformed
    with open(MOD, "w", encoding="utf-8") as f:
        f.write("\n".join(mod_out) + "\n")

    # lib.rs: splice out [start..removed_end], graft the two glue lines
    out = []
    for ln in lines[:start] + lines[removed_end + 1 :]:
        out.append(ln)
        if ln == MOD_AFTER:
            out.append(MOD_GAFT)
        elif ln == USE_AFTER:
            out.append(USE_GAFT)
    assert len(out) == len(lines) - (removed_end - start + 1) + 2
    with open(LIB, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")

    print(f"carved lib.rs L{start+1}-{removed_end+1} ({removed_end-start+1} lines) -> warm_moments.rs")
    print(f"prefixed ({len(prefixed)}): {sorted(prefixed)}")
    print(f"lib.rs: {len(lines)} -> {len(out)} lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())
