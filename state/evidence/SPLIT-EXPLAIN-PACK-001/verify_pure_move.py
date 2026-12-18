#!/usr/bin/env python3
"""SPLIT-EXPLAIN-PACK-001 pure-move proof. Usage: verify_pure_move.py <base-sha>

Independent re-derivation of the carve: re-asserts every boundary against the
base revision, rebuilds the expected explain.rs / explain_pack.rs from base
lines only, and diffs against the worktree. Accepts exactly one documented
fmt normalization: cargo fmt removing the blank line at the explain.rs tail
seam (the pre-pack file ended `    }\\n}\\n` with no blank). Exits 0 = proven.
"""
import hashlib
import subprocess
import sys

REPO = sys.argv[2] if len(sys.argv) > 2 else "."
BASE_SHA = sys.argv[1]
EXPLAIN = "apps/desktop/src-tauri/src/explain.rs"
PACK = "apps/desktop/src-tauri/src/explain_pack.rs"

NEW_BULLET = [
    "//   * EXPLAIN-PACK-001: the offline pack path lives in the companion\n",
    "//     module `explain_pack`; it reads installed pack content and the\n",
    "//     profile's pack selection and writes nothing either (pinned by\n",
    "//     `pack_explain_performs_zero_store_writes` there). The AI path above\n",
    "//     stays the fallback for content the pack does not carry.\n",
]
MODULE_HEADER = (
    "//! EXPLAIN-PACK-001: the offline pack path, companion to `explain` (the\n"
    "//! G4 AI path). One contract spans both: the explain writes no state and\n"
    "//! is never a grade. The pack path reads the installed pack's own authored\n"
    "//! content and the profile's pack selection, and writes nothing either\n"
    "//! (pinned by `pack_explain_performs_zero_store_writes` below).\n"
)


def git(*args):
    return subprocess.run(
        ["git", "-C", REPO, *args], capture_output=True, text=True, check=True
    ).stdout


def fail(msg):
    print(f"VERIFY_FAIL: {msg}")
    sys.exit(1)


lines = git("show", f"{BASE_SHA}:{EXPLAIN}").splitlines(keepends=True)

# --- boundary re-assertions against base (same facts the carve relied on) ---
n = len(lines)
if n != 1173:
    fail(f"base explain.rs has {n} lines, expected 1173")
checks = [
    (19, lambda s: "EXPLAIN-PACK-001" in s, "L20 header bullet start"),
    (23, lambda s: "fallback for content" in s, "L24 bullet end"),
    (24, lambda s: s.startswith("// ---"), "L25 header close"),
    (254, lambda s: s.startswith("// ---") and "EXPLAIN-PACK-001: the offline pack path" in lines[255], "L255 pack banner"),
    (602, lambda s: s.rstrip("\n") == "}", "L603 prod section end"),
    (603, lambda s: s == "\n", "L604 blank"),
    (604, lambda s: s.startswith("// ---"), "L605 Tests banner"),
    (712, lambda s: s.strip() == "fn seed(data: &Path) -> String {", "L713 seed start"),
    (715, lambda s: s.strip() == "}", "L716 seed end"),
    (917, lambda s: s.strip().startswith("// ---"), "L918 fixture banner"),
    (918, lambda s: "The fixture pack is written" in s, "L919 fixture banner text"),
    (1171, lambda s: s.rstrip("\n") == "    }", "L1172 last pack test end"),
    (1172, lambda s: s == "}\n", "L1173 mod close"),
]
for idx, pred, what in checks:
    if not pred(lines[idx]):
        fail(f"boundary assertion failed: {what} (line {idx + 1})")

prod = lines[254:603]
seed = lines[712:716]
tests = lines[917:1172]

# --- rebuild expected outputs from base lines only ---
expected_explain = (
    "".join(lines[0:19])
    + "".join(NEW_BULLET)
    + "".join(lines[24:254])
    + "".join(lines[604:917])
    + lines[1172]
)
expected_pack = (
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

with open(f"{REPO}/{PACK}", encoding="utf-8", newline="") as f:
    actual_pack = f.read()
with open(f"{REPO}/{EXPLAIN}", encoding="utf-8", newline="") as f:
    actual_explain = f.read()

if actual_pack != expected_pack:
    fail("explain_pack.rs differs from base-derived reconstruction")
print(f"explain_pack.rs: byte-equal to base-derived reconstruction "
      f"({len(actual_pack.splitlines())} lines)")

# explain.rs: reconstruction, allowing the one documented fmt seam normalization
fmt_normalized = expected_explain.replace("    }\n\n}\n", "    }\n}\n")
if actual_explain == expected_explain:
    print(f"explain.rs: byte-equal to base-derived reconstruction "
          f"({len(actual_explain.splitlines())} lines)")
elif actual_explain == fmt_normalized:
    print(f"explain.rs: byte-equal to base-derived reconstruction modulo the one "
          f"documented fmt seam normalization (blank line before mod close removed) "
          f"({len(actual_explain.splitlines())} lines)")
else:
    el = actual_explain.splitlines(keepends=True)
    exp = fmt_normalized.splitlines(keepends=True)
    for i, (a, b) in enumerate(zip(el, exp)):
        if a != b:
            fail(f"explain.rs diverges at line {i + 1}: {a!r} != {b!r}")
    fail(f"explain.rs line-count divergence: {len(el)} vs {len(exp)}")

# --- containment: moved blocks live in explain_pack.rs, not explain.rs ---
for name, blk in (("prod", prod), ("tests", tests)):
    text = "".join(blk)
    if text not in actual_pack:
        fail(f"{name} block not byte-identical inside explain_pack.rs")
    if text in actual_explain:
        fail(f"{name} block leaked into explain.rs")
if "".join(seed) not in actual_pack:
    fail("seed helper not inlined into explain_pack.rs tests")
if "".join(seed) not in actual_explain:
    fail("seed helper missing from explain.rs (G4 tests call it)")
print("containment: prod+tests byte-identical in explain_pack.rs and absent from "
      "explain.rs; seed intentionally present in BOTH (card: inlined helper)")

for name, blk in (("prod L255-603", prod), ("seed L713-716", seed),
                  ("tests L918-1172", tests)):
    d = hashlib.sha256("".join(blk).encode()).hexdigest()[:16]
    print(f"  {name}: {len(blk)} lines sha256:{d}")
print("VERIFY_OK")