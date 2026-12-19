"""SPLIT-RUST-LIBRS-001 slice G carve: extract the WRITE-001 production-writing
practice banner section from lib.rs into writing.rs.

Measured at base ec86b15e (lib.rs 22,967 lines). Pick-by-measurement among the
remaining candidates (re-measured at this base, see the slice-G notes section):
  WRITE-001 230/6 (LARGEST, cohesive), K-01 209/15 (rejected at slice F on
  cohesion - grab-bag), K-46 158/12 (mixed), PROGRESS-STATS 144/5, GAME-001
  140/6, SPEECH-003 64/1 (too small). WRITE-001 is the largest still-clean
  COHESIVE candidate: all 6 decls are the production-writing concept (typed
  answers via the platform IME) - the WRITING_CACHE parse cache, the shared
  target list, the profile-resolved target list, the lexicon->task builder,
  the next-target command, and the grade+evidence-submit command.

The WRITE-001 banner range is lib.rs L4603-4832 (230 lines: 4-line banner block
WITH closing separator + blank + 224 item lines + trailing blank), 6 top-level
decls (WRITING_CACHE, writing_tasks, writing_tasks_for_profile,
build_writing_tasks, writing_task, writing_submit).

Purity: ZERO hard blockers. Cross-boundary surface (measured):
  - onboarding.rs (sibling module) consumes writing_tasks (L410, via
    `use crate::{... writing_tasks}`) -> gains the pub(crate) prefix; the
    lib.rs glob re-export makes it resolve at the crate root (slice-B/C/D/E/F
    mechanism).
  - lib.rs tests (`use super::*`) consume writing_tasks (the
    writing_targets_are_parsed_once_per_version_root subject test stays in
    lib.rs per the slice-F precedent: subject tests resolve through the
    re-export, the item gains pub(crate)).
  - lts_command_table! (lib.rs) lists writing_task/writing_submit -> the two
    #[tauri::command] fns gain the pub(crate) prefix (slice-F capstone_plan/
    capstone_complete precedent; the macro resolves the bare name through the
    glob re-export).
  - WRITING_CACHE + writing_tasks_for_profile + build_writing_tasks are
    consumed ONLY inside the moved section -> they stay private (byte-identical,
    NO prefix). The single L9497 mention of WRITING_CACHE is doc-comment prose
    in the WRITE-PRACTICE-001 section, not a code reference.
Everything else the moved code references is crate-root private items reachable
from a descendant module (practice_pools_for_profile, practice_eligible,
checked_unit, is_mined_item, lemma_rows, record_form_error, ErrorSink -
pathview.rs precedent), crate-root-re-exported items (data_dir via onboarding,
lexicon_texts via home, rfc3339_utc via util), the ctx module items (Ctx,
NO_ACTIVE_PACK, PACK_NOT_INSTALLED - catalog/capstone precedent), the sibling
modules packcache/packs/packrows, or external-crate/std items (lts_storage,
lts_langpack, lts_domain, lts_activity, lts_learner_model, std).

RUSTFMT RE-WRAP SET (measured, NOT empty unlike slice F): writing_task's
signature is 99 chars; the pub(crate) prefix pushes it to 110 > the 100-char
max_width, so rustfmt re-wraps it to the 3-line form (verified with
`rustfmt --edition 2021` on the isolated signature). The carve adds the prefix
and leaves the wrap to `cargo fmt --all`; the re-wrap set is {writing_task}.
The other two prefixed signatures stay under 100 (writing_tasks 27,
writing_submit 29). writing_task's BODY is byte-identical; only its signature
line is re-formatted.

Mechanics mirror carve_slice_b/c/d/e/f.py: the contiguous banner range moves
as a unit; the banner block has a CLOSING separator (slice-C/D/F pattern).

Usage: python3 state/evidence/SPLIT-RUST-LIBRS-001/carve_slice_g.py
Run from the repo root. On a bad carve restore with:
  git checkout -- apps/desktop/src-tauri/src/lib.rs
  rm apps/desktop/src-tauri/src/writing.rs
"""
import os
import re
import sys

NL = chr(10)
SRC = "apps/desktop/src-tauri/src"
LIB = SRC + "/lib.rs"
WRITING = SRC + "/writing.rs"

# Section anchors (located by content, not hardcoded line numbers).
BANNER_FIRST = "// ---------------------------------------------------------------------------"
W_TITLE = "// WRITE-001: production-writing practice (typed answers via the platform"
NEXT_BANNER_TITLE = "// UX-003: first lessons"

WRITE_NAMES = [
    "WRITING_CACHE",
    "writing_tasks",
    "writing_tasks_for_profile",
    "build_writing_tasks",
    "writing_task",
    "writing_submit",
]
assert len(WRITE_NAMES) == 6, len(WRITE_NAMES)

# Items that cross the module boundary and gain the pub(crate) prefix
# (measured consumer set: onboarding.rs sibling, lib.rs tests, lts_command_table!).
PREFIX_ITEMS = {"writing_tasks", "writing_task", "writing_submit"}
# Items consumed ONLY inside the moved section: byte-identical, NO prefix.
NO_PREFIX_ITEMS = {"WRITING_CACHE", "writing_tasks_for_profile", "build_writing_tasks"}
assert PREFIX_ITEMS | NO_PREFIX_ITEMS == set(WRITE_NAMES)
assert not (PREFIX_ITEMS & NO_PREFIX_ITEMS)

WRITING_HEADER = [
    "//! The WRITE-001 production-writing practice surface carved out of lib.rs",
    "//! (SPLIT-RUST-LIBRS-001 slice G): typed-answer writing tasks derived from",
    "//! the active pack's lexicon, the per-version-root parse cache, the",
    "//! next-target command, and the grade + evidence-submit command. Pure move",
    "//! - only the 'pub(crate)' visibility the module boundary requires was added",
    "//! (the writing_task signature is re-wrapped by rustfmt: the prefix pushes it",
    "//! past the 100-char max_width). lib.rs keeps `mod writing;` + a pub(crate)",
    "//! re-export so every bare reference and the tests-mod `use super::*` resolve",
    "//! unchanged.",
    "",
    "use crate::ctx::{Ctx, NO_ACTIVE_PACK, PACK_NOT_INSTALLED};",
    "use crate::{",
    "    ErrorSink, checked_unit, data_dir, is_mined_item, lemma_rows, lexicon_texts,",
    "    packcache, packs, packrows, practice_eligible, practice_pools_for_profile,",
    "    record_form_error, rfc3339_utc,",
    "};",
    "use std::path::{Path, PathBuf};",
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


def find_line_prefix(lines, prefix, start=0):
    for i in range(start, len(lines)):
        if lines[i].startswith(prefix):
            return i
    raise AssertionError("anchor prefix not found: " + prefix[:60])


def transform(item_lines):
    """Per-item visibility prefix only: fn signature lines get 'pub(crate) '
    when the item is in PREFIX_ITEMS; everything else (bodies, comments,
    attributes, the static, continuation lines) passes through byte-identical.
    The writing_task signature re-wrap is left to `cargo fmt --all` (measured:
    rustfmt --edition 2021 wraps the 110-char prefixed signature to 3 lines)."""
    out = []
    for line in item_lines:
        m = re.match(r"^(?:async\s+)?fn\s+([A-Za-z_]\w*)", line)
        if m:
            take = m.group(1) in PREFIX_ITEMS
            out.append(("pub(crate) " if take else "") + line)
            continue
        out.append(line)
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
    if os.path.exists(WRITING):
        print("ERROR: writing.rs already exists; refusing to re-carve.")
        return 1

    lib = read_lines(LIB)

    # --- locate the section by content ---
    w_title_i = find_line(lib, W_TITLE)
    w_start = w_title_i - 1  # banner opening separator
    assert lib[w_start] == BANNER_FIRST, "WRITE-001 banner opening separator missing"

    # banner block = SEP + comment run + CLOSING separator (slice-C/D/F pattern)
    j = w_title_i + 1
    while j < len(lib) and not lib[j].startswith("// ---"):
        j += 1
    banner_end = j  # index of the closing separator line
    assert lib[banner_end] == BANNER_FIRST, "banner closing separator not found"
    assert lib[banner_end + 1] == "", "expected blank after closing separator, got: " + repr(lib[banner_end + 1])

    items_start = banner_end + 2  # first item line (skip the blank)

    # the section ends at the trailing blank before the next banner (UX-003)
    next_title_i = find_line_prefix(lib, NEXT_BANNER_TITLE, banner_end)
    next_sep_i = next_title_i - 1
    assert lib[next_sep_i] == BANNER_FIRST, "next banner (UX-003) separator missing"
    w_end = next_sep_i - 1  # trailing blank line index
    assert lib[w_end] == "", "expected trailing blank line, got: " + repr(lib[w_end])

    print("=== detected ranges (1-based inclusive) ===")
    print(f"  WRITE-001  {w_start+1}..{w_end+1}  ({w_end-w_start+1} lines)")
    print(f"  banner     {w_start+1}..{banner_end+1}  ({banner_end-w_start+1} lines)")
    print(f"  items      {items_start+1}..{w_end}  ({w_end-items_start+1} lines)")

    # --- sanity: name set matches the carved decls ---
    names = name_set(lib, items_start, w_end - 1)
    if names != set(WRITE_NAMES):
        print(
            f"ERROR: name-set mismatch. missing={sorted(set(WRITE_NAMES)-names)} "
            f"extra={sorted(names-set(WRITE_NAMES))}"
        )
        return 1
    print(f"  name set verified: {len(names)} top-level decls")

    # --- build writing.rs ---
    lines = list(WRITING_HEADER)
    lines.append("")
    lines.extend(transform(lib[w_start : banner_end + 1]))  # banner block byte-identical
    lines.append("")
    lines.extend(transform(lib[items_start:w_end]))  # skip trailing blank
    lines.append("")
    writing = lines

    # --- build new lib.rs (remove the section, insert 2 glue lines at their
    # rustfmt-sorted positions: 'mod writing;' AFTER 'mod verify;',
    # 'pub(crate) use writing::*;' AFTER the util re-export) ---
    remove = set(range(w_start, w_end + 1))
    new_lib = []
    inserted = {"mod": False, "reexport": False}
    for i, line in enumerate(lib):
        if i in remove:
            continue
        if line == "mod verify;":
            new_lib.append(line)
            new_lib.append("mod writing;")
            inserted["mod"] = True
            continue
        if line.startswith("pub(crate) use util::{"):
            new_lib.append(line)
            new_lib.append("pub(crate) use writing::*;")
            inserted["reexport"] = True
            continue
        new_lib.append(line)
    if not all(inserted.values()):
        print(f"ERROR: glue anchors not found ({inserted}); lib.rs NOT written.")
        return 1

    write_lines(WRITING, writing)
    write_lines(LIB, new_lib)
    print("")
    print("carve written:")
    print(f"  lib.rs     {len(lib)} -> {len(new_lib)} lines")
    print(f"  writing.rs {len(writing)} lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())