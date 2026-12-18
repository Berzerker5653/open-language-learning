#!/usr/bin/env python3
"""SPLIT-EXPLAIN-PACK-001 mechanical carve: move the EXPLAIN-PACK-001 pack
path out of explain.rs into a new explain_pack module.

Pure move: every moved range is extracted BYTE-FOR-BYTE from the base
revision via git show - nothing is hand-transcribed. The only typed text is
the new //! module header and the reworded G4 header bullet (ASCII-only).

Usage: carve_explain_pack.py <base-sha> [repo-root]

Aborts if the working tree's explain.rs/lib.rs differ from the base blobs
(a sibling lane may have dirty edits in the lane files).
"""
import hashlib
import subprocess
import sys

BASE_SHA = sys.argv[1]
REPO = sys.argv[2] if len(sys.argv) > 2 else "."
EXPLAIN = "apps/desktop/src-tauri/src/explain.rs"
LIBRS = "apps/desktop/src-tauri/src/lib.rs"
PACK = "apps/desktop/src-tauri/src/explain_pack.rs"

# Typed text (ASCII-only by policy). The moved blocks carry their own
# non-ASCII bytes verbatim from the base - they are never retyped.
MODULE_HEADER = (
    "//! EXPLAIN-PACK-001: the offline pack path, companion to `explain` (the\n"
    "//! G4 AI path). One contract spans both: the explain writes no state and\n"
    "//! is never a grade. The pack path reads the installed pack's own authored\n"
    "//! content and the profile's pack selection, and writes nothing either\n"
    "//! (pinned by `pack_explain_performs_zero_store_writes` below).\n"
)

NEW_BULLET = [
    "//   * EXPLAIN-PACK-001: the offline pack path lives in the companion\n",
    "//     module `explain_pack`; it reads installed pack content and the\n",
    "//     profile's pack selection and writes nothing either (pinned by\n",
    "//     `pack_explain_performs_zero_store_writes` there). The AI path above\n",
    "//     stays the fallback for content the pack does not carry.\n",
]


def git(*args):
    return subprocess.run(
        ["git", *args], cwd=REPO, capture_output=True, text=True, check=True
    ).stdout


def blob_sha(path):
    return git("rev-parse", f"{BASE_SHA}:{path}").strip()


def worktree_sha(path):
    return git("hash-object", path).strip()


def main():
    # Safety: lane files must be clean against the base revision.
    for path in (EXPLAIN, LIBRS):
        if blob_sha(path) != worktree_sha(path):
            sys.exit(f"ABORT: {path} differs from base {BASE_SHA} (sibling WIP?)")

    lines = git("show", f"{BASE_SHA}:{EXPLAIN}").splitlines(keepends=True)
    n = len(lines)

    # Boundary assertions (1-indexed line numbers from the measured base).
    assert n == 1173, f"expected 1173 base lines, got {n}"
    assert "EXPLAIN-PACK-001" in lines[19], lines[19]          # L20 bullet start
    assert "fallback for content" in lines[23], lines[23]      # L24 bullet end
    assert lines[24].startswith("// ---"), lines[24]           # L25 header close
    assert lines[254].startswith("// ---"), lines[254]         # L255 pack banner
    assert "EXPLAIN-PACK-001: the offline pack path" in lines[255], lines[255]
    assert lines[602].rstrip("\n") == "}", lines[602]          # L603 fn close
    assert lines[603] == "\n", repr(lines[603])                # L604 blank
    assert lines[604].startswith("// ---"), lines[604]         # L605 Tests banner
    assert lines[712].strip() == "fn seed(data: &Path) -> String {", lines[712]
    assert lines[715].strip() == "}", lines[715]               # L716 seed close
    assert lines[917].strip().startswith("// ---"), lines[917]  # L918 fixture banner
    assert "The fixture pack is written" in lines[918], lines[918]
    assert lines[1171].rstrip("\n") == "    }", lines[1171]    # L1172 last test
    assert lines[1172] == "}\n", repr(lines[1172])             # L1173 mod close

    # Ranges (1-indexed inclusive -> 0-indexed slices).
    prod = lines[254:603]    # L255..L603: pack banner + production section
    seed = lines[712:716]    # L713..L716: the G4 tests seed helper (verbatim)
    tests = lines[917:1172]  # L918..L1172: fixture banner + pack tests

    # --- new explain_pack.rs ---
    pack = (
        MODULE_HEADER
        + "\n"
        + "use serde::Serialize;\n"
        + "use std::path::Path;\n"
        + "\n"
        + "".join(prod)
        + "\n"
        + "#[cfg(test)]\n"
        + "mod tests {\n"
        + "    use super::*;\n"
        + "    use lts_storage::Store;\n"
        + "\n"
        + "".join(seed)
        + "\n"
        + "".join(tests)
        + "}\n"
    )

    # --- new explain.rs: base minus L255..L604 and L918..L1172, bullet reworded.
    # Keep L1..L19, NEW_BULLET (replaces L20..L24), L25..L254,
    # L605..L917 (Tests banner + G4 tests), L1173 (mod close).
    explain = (
        "".join(lines[0:19])
        + "".join(NEW_BULLET)
        + "".join(lines[24:254])
        + "".join(lines[604:917])
        + lines[1172]
    )

    with open(f"{REPO}/{PACK}", "w", encoding="utf-8", newline="") as f:
        f.write(pack)
    with open(f"{REPO}/{EXPLAIN}", "w", encoding="utf-8", newline="") as f:
        f.write(explain)

    # Proof record: sizes + sha256 of every moved block.
    print(f"base: {BASE_SHA}")
    print(f"explain.rs: {n} -> {explain.count(chr(10))} lines")
    print(f"explain_pack.rs: {pack.count(chr(10))} lines")
    for name, block in (("prod L255-603", prod), ("seed L713-716", seed),
                        ("tests L918-1172", tests)):
        digest = hashlib.sha256("".join(block).encode()).hexdigest()[:16]
        print(f"moved {name}: {len(block)} lines sha256:{digest}")
    print("CARVE_OK")


if __name__ == "__main__":
    main()