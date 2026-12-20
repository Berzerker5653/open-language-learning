#!/usr/bin/env python3
"""SPLIT-RUST-LIBRS-001 slice-J carve: SPEECH-003 model manager -> speech_models.rs.

Deterministic pure move of the SPEECH-003 banner section (base 7e422449,
lib.rs L8645-8708: 64 lines = 3-line banner WITH closing separator + blank
+ 60 item lines + trailing blank; 4 top-level fn decls: available_models,
install_model_at, install_model, delete_model) out of lib.rs into
apps/desktop/src-tauri/src/speech_models.rs behind `mod speech_models;` +
`pub(crate) use speech_models::*;` at rustfmt-sorted positions.

Per-item prefix policy (slice-F/G/H/I precedent - crate root is an ANCESTOR
of the new module; visibility is not a signature):

    PREFIX (consumed across the boundary - measured at base):
      - available_models: lts_command_table! registers the bare name
        (resolved through the glob re-export).
      - install_model:    lts_command_table! (same).
      - delete_model:     lts_command_table! (same).
      - install_model_at: serve.rs routes `crate::install_model_at`
        (serve.rs L350) and the lib.rs tests call it via use super::*
        (L10927).
    NO PREFIX: none - every item of this section crosses the boundary;
    there are no structs and no field lines in the section.

Re-wrap set: PREDICTED EMPTY (slice E/H pattern). Every prefixed line fits:
available_models 68 chars, install_model_at decl line 31, install_model
decl line 34, delete_model 74 - all <= 100 max_width. cargo fmt verifies
(sanctioned re-wrap only if the fmt diff disagrees; measured, not assumed).

The #[tauri::command] attributes move with the section; the lts_command_table!
definition and registration order stay byte-identical. Tests stay in lib.rs
(slices F-I precedent).

Mechanics mirror carve_slice_i.py: locate the contiguous banner range, move
it as a unit, splice the glue lines at the sorted positions, assert every
other line is untouched. Idempotent-guarded: refuses to run twice.
"""
import re
import sys

REPO = "/home/hunter/game-dev/LTS"
LIB = f"{REPO}/apps/desktop/src-tauri/src/lib.rs"
MOD = f"{REPO}/apps/desktop/src-tauri/src/speech_models.rs"

BANNER_TITLE = "// SPEECH-003"
NEXT_BANNER = "// K-46"

PREFIX_FNS = {"available_models", "install_model_at", "install_model", "delete_model"}
PREFIX = "pub(crate) "

MOD_HEADER = [
    "//! The SPEECH-003 model-manager layer carved out of lib.rs",
    "//! (SPLIT-RUST-LIBRS-001 slice J): catalog listing, staged install, and",
    "//! delete of versioned, checksummed, licensed speech models over the",
    "//! `models` machinery. Pure move - only the 'pub(crate)' visibility the",
    "//! module boundary requires was added (4 fn signatures; zero structs,",
    "//! zero re-wraps: every prefixed line stays under the 100-char max_width",
    "//! - the slice E/H predicted-empty pattern). lib.rs keeps",
    "//! `mod speech_models;` + a pub(crate) re-export so the three",
    "//! lts_command_table! entries, the serve.rs `crate::install_model_at`",
    "//! route, and the tests-mod `use super::*` resolve unchanged.",
    "",
    "use crate::{data_dir, models, now_secs, progress, rfc3339_utc};",
    "use std::path::Path;",
    "",
]

MOD_GAFT = "mod speech_models;"
USE_GAFT = "pub(crate) use speech_models::*;"
MOD_AFTER = "mod settings;"       # sorted: settings < speech_models < stats
USE_AFTER = "pub(crate) use settings::*;"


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
    assert len(nxt) == 1, "next banner (K-46) not unique after section"
    removed_end = nxt[0] - 2  # the trailing blank before the next banner's separator
    assert lines[removed_end] == "", f"expected trailing blank, got {lines[removed_end]!r}"
    return start, banner_end, items_start, removed_end


def prefix_items(item_lines):
    """Push the sanctioned pub(crate) prefixes INTO the base item lines
    (state machine over top-level fn decls; the only decl kinds here)."""
    out, prefixed = [], []
    for line in item_lines:
        m = re.match(r"^(?:async\s+)?fn\s+([A-Za-z_]\w*)", line)
        if m and m.group(1) in PREFIX_FNS:
            out.append(PREFIX + line)
            prefixed.append(m.group(1))
            continue
        assert not re.match(r"^(fn|async fn|struct|enum|impl|const|static|trait)\b", line) or m, (
            f"unexpected top-level decl not in the contract: {line!r}"
        )
        out.append(line)
    assert sorted(prefixed) == sorted(PREFIX_FNS), f"prefix set mismatch: {sorted(prefixed)}"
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
    assert not __import__("os").path.exists(MOD), f"module file already exists: {MOD}"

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
    # sanity: exactly 2 extra lines beyond the removal
    assert len(out) == len(lines) - (removed_end - start + 1) + 2
    with open(LIB, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")

    print(f"carved lib.rs L{start+1}-{removed_end+1} ({removed_end-start+1} lines) -> speech_models.rs")
    print(f"prefixed (4): {sorted(prefixed)}")
    print(f"lib.rs: {len(lines)} -> {len(out)} lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())
