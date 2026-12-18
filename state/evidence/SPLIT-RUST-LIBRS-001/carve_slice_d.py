"""SPLIT-RUST-LIBRS-001 slice D carve: extract the UX-001 onboarding banner
section AND the adjacent catalog banner section from lib.rs into onboarding.rs
+ catalog.rs (the family the notes measured as "UX-001, 723 lines" at the
slice-C base - the range runs from the UX-001 banner to the next ID-style
banner; measurement at base dfe3897e records: UX-001 banner range L106-523 =
415 lines / 18 decls, catalog banner range L524-829 = 303 lines / 21 decls,
family L106-829 = 724 lines / 39 decls, 0 hard purity blockers both
directions - see state/notes/SPLIT-RUST-LIBRS-001.md slice-D section).

Mechanics mirror carve_slice_b.py / carve_slice_c.py: the contiguous banner
ranges move as units; the only edit is the 'pub(crate)' visibility prefix the
module boundary requires (fn/async fn/struct/enum/const/static signature
lines, struct field-declaration lines). No tests move with these sections
(measured: zero test functions in either range); the stay-side test surface
(create_local_profile / finish_onboarding / data_dir / resolve_data_dir /
bundled_packs_at / available_packs_at / install_bundled_pack_report / ...)
resolves through the lib.rs glob re-exports, and the stay-side PackCandidate
literal + ProfileInfo field reads are served by the field-level pub(crate)
prefixes (slice-A precedent: moved structs' fields gain pub(crate) when the
module boundary needs it).

Usage: python3 state/evidence/SPLIT-RUST-LIBRS-001/carve_slice_d.py
Run from the repo root. On a bad carve restore with:
  git checkout -- apps/desktop/src-tauri/src/lib.rs
  rm apps/desktop/src-tauri/src/onboarding.rs apps/desktop/src-tauri/src/catalog.rs
"""
import os
import re
import sys

NL = chr(10)
SRC = "apps/desktop/src-tauri/src"
LIB = SRC + "/lib.rs"
ONBOARDING = SRC + "/onboarding.rs"
CATALOG = SRC + "/catalog.rs"

# Section anchors (located by content, not hardcoded line numbers).
BANNER_FIRST = "// ---------------------------------------------------------------------------"
UX1_TITLE = "// UX-001: privacy-first onboarding"
CAT_TITLE = "// Community language packs: GitHub-release catalog + local import"
NEXT_BANNER_TITLE = "// PRACTICE-GATE-001: the practice queue is GENERATED from encounter state."

ONBOARDING_NAMES = [
    "BUNDLED_PACKS",
    "BundledPackEntry",
    "BundledPacksSidecar",
    "DEV_PACK_CANDIDATES",
    "PackCandidate",
    "PrivacyNotice",
    "available_packs",
    "available_packs_at",
    "bundled_packs_at",
    "data_dir",
    "install_bundled_pack_report",
    "install_pack",
    "manifest_display_name",
    "manifest_rtl",
    "privacy_notice",
    "resolve_data_dir",
    "warm_installed",
    "warm_pack",
]
assert len(ONBOARDING_NAMES) == 18, len(ONBOARDING_NAMES)

CATALOG_NAMES = [
    "INSTALL_CANCEL",
    "CatalogResponse",
    "ProfileInfo",
    "active_pack",
    "cancel_pack_install",
    "catalog_packs",
    "complete_onboarding",
    "create_local_profile",
    "create_profile",
    "finish_onboarding",
    "import_pack",
    "install_catalog_pack",
    "install_cancel_registry",
    "list_profiles",
    "list_profiles_at",
    "pack_entry_band",
    "resume_profile",
    "resume_profile_at",
    "set_profile_hidden",
    "switch_pack",
    "installed_packs",
]
assert len(CATALOG_NAMES) == 21, len(CATALOG_NAMES)

ONBOARDING_HEADER = [
    "//! The UX-001 onboarding surface carved out of lib.rs (SPLIT-RUST-LIBRS-001",
    "//! slice D): the privacy-first onboarding commands, the bundled/dev pack",
    "//! candidate resolution, the data-dir resolver, and the pack warm-up",
    "//! helpers that share the section's banner range. Pure move - only the",
    "//! 'pub(crate)' visibility the module boundary requires was added. lib.rs",
    "//! keeps `mod onboarding;` + a pub(crate) re-export so every bare",
    "//! reference and the tests-mod `use super::*` resolve unchanged.",
    "",
    "use crate::{",
    "    claims_for, lexicon_index, media_ids, now_secs, pack_assessments, pack_units, packcache, packs,",
    "    progress, rfc3339_utc, writing_tasks,",
    "};",
    "use serde::Serialize;",
    "use std::path::{Path, PathBuf};",
]

CATALOG_HEADER = [
    "//! The community-language-pack catalog surface carved out of lib.rs",
    "//! (SPLIT-RUST-LIBRS-001 slice D): the GitHub-release catalog browse +",
    "//! install/cancel commands, the local .lpk import, the installed/active/",
    "//! switch pack commands, and the profile-lifecycle commands that share",
    "//! the section's banner range (measured: the profile commands live",
    "//! physically inside the catalog banner range; the banner range is the",
    "//! move unit). Pure move - only the 'pub(crate)' visibility the module",
    "//! boundary requires was added. lib.rs keeps `mod catalog;` + a",
    "//! pub(crate) re-export so every bare reference and the tests-mod",
    "//! `use super::*` resolve unchanged.",
    "",
    "use crate::{",
    "    PackGoals, band_sort_key, data_dir, now_secs, pack_goal_files, packs, progress, rfc3339_utc,",
    "};",
    "use serde::Serialize;",
    "use std::path::Path;",
]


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
    if os.path.exists(ONBOARDING) or os.path.exists(CATALOG):
        print("ERROR: onboarding.rs/catalog.rs already exist; refusing to re-carve.")
        return 1

    lib = read_lines(LIB)

    # --- locate the family by content ---
    ux1_title_i = find_line(lib, UX1_TITLE)
    fam_start = ux1_title_i - 1
    assert lib[fam_start] == BANNER_FIRST, "UX-001 banner opening separator missing"

    cat_title_i = find_line(lib, CAT_TITLE, fam_start)
    split_i = cat_title_i - 1  # catalog banner opening separator

    next_title_i = find_line(lib, NEXT_BANNER_TITLE, cat_title_i)
    fam_end = next_title_i - 2  # separator line is next_title_i - 1
    assert lib[fam_end + 1] == BANNER_FIRST, "next banner opening separator missing"
    assert lib[fam_end] == "", "expected trailing blank line, got: " + repr(lib[fam_end])

    print("=== detected ranges (1-based inclusive) ===")
    print(f"  family     {fam_start+1}..{fam_end+1}  ({fam_end-fam_start+1} lines)")
    print(f"  UX-001     {fam_start+1}..{split_i}  ({split_i-fam_start} lines)")
    print(f"  catalog    {split_i+1}..{fam_end+1}  ({fam_end-split_i} lines)")

    # --- sanity: name sets match the carved decls ---
    ux1_names = name_set(lib, fam_start, split_i - 1)
    cat_names = name_set(lib, split_i, fam_end)
    if ux1_names != set(ONBOARDING_NAMES):
        print(f"ERROR: UX-001 name-set mismatch. missing={sorted(set(ONBOARDING_NAMES)-ux1_names)} extra={sorted(ux1_names-set(ONBOARDING_NAMES))}")
        return 1
    if cat_names != set(CATALOG_NAMES):
        print(f"ERROR: catalog name-set mismatch. missing={sorted(set(CATALOG_NAMES)-cat_names)} extra={sorted(cat_names-set(CATALOG_NAMES))}")
        return 1
    print(f"  name sets verified: {len(ux1_names)} + {len(cat_names)} top-level decls")

    # --- build onboarding.rs + catalog.rs ---
    def module_file(header, banner_lo, banner_hi, items_lo, items_hi):
        lines = list(header)
        lines.append("")
        lines.extend(transform(lib[banner_lo : banner_hi + 1]))  # banner block byte-identical
        lines.append("")
        lines.extend(transform(lib[items_lo : items_hi]))  # skip trailing blank
        lines.append("")
        return lines

    # UX-001: banner = fam_start..ux1_banner_end (closing separator INCLUDED,
    # slice-C pattern: sec_banner_end = j), items = close+2..trailing blank
    ux1_banner_end = None
    j = ux1_title_i + 1
    while j < split_i and not lib[j].startswith("// ---"):
        j += 1
    ux1_banner_end = j  # index of the closing separator line
    cat_banner_end = None
    k = cat_title_i + 1
    while k < fam_end and not lib[k].startswith("// ---"):
        k += 1
    cat_banner_end = k  # index of the closing separator line

    onb = module_file(
        ONBOARDING_HEADER, fam_start, ux1_banner_end, ux1_banner_end + 2, split_i - 1
    )
    cat = module_file(CATALOG_HEADER, split_i, cat_banner_end, cat_banner_end + 2, fam_end)

    # --- build new lib.rs (remove family, insert 4 glue lines at their final
    # rustfmt-sorted positions so cargo fmt is a no-op on the glue) ---
    remove = set(range(fam_start, fam_end + 1))
    new_lib = []
    inserted = {"mod_catalog": False, "mod_onboarding": False, "re_catalog": False, "re_onboarding": False}
    for i, line in enumerate(lib):
        if i in remove:
            continue
        if line == "mod explain;":
            new_lib.append("mod catalog;")
            inserted["mod_catalog"] = True
        if line == "pub(crate) use home::*;":
            new_lib.append("pub(crate) use catalog::*;")
            inserted["re_catalog"] = True
        new_lib.append(line)
        if line == "mod netfetch;":
            new_lib.append("mod onboarding;")
            inserted["mod_onboarding"] = True
        if line == "pub(crate) use home::*;":
            new_lib.append("pub(crate) use onboarding::*;")
            inserted["re_onboarding"] = True
    if not all(inserted.values()):
        print(f"ERROR: glue anchors not found ({inserted}); lib.rs NOT written.")
        return 1

    write_lines(ONBOARDING, onb)
    write_lines(CATALOG, cat)
    write_lines(LIB, new_lib)
    print("")
    print("carve written:")
    print(f"  lib.rs       {len(lib)} -> {len(new_lib)} lines")
    print(f"  onboarding.rs {len(onb)} lines")
    print(f"  catalog.rs    {len(cat)} lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())