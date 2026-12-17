"""SPLIT-RUST-LIBRS-001 slice A pure-move proof (reproducible).

Usage: python3 state/evidence/SPLIT-RUST-LIBRS-001/verify_pure_move.py <base-sha>

<base-sha> is the commit immediately before the slice-A code commit (the
lib.rs state before the carve). For each carved item it compares the base
lib.rs text against the text now in util.rs / packdata.rs. The ONLY allowed
deviation is the 'pub(crate) ' visibility prefix the module boundary
requires (fn/struct signature lines and struct field-declaration lines) -
visibility is not a signature. Every other byte must match: no re-indent
(lib.rs top level and the new modules are both column 0), no body change.
The moved rfc3339 test is copied byte-for-byte into util.rs's tests mod.

It also proves:
  * the command-table region (macro_rules! lts_command_table ... through the
    SERVE_COMMAND_NAMES const) is byte-identical base vs head;
  * the ordered desktop-only list (wire_commands call site) and the ordered
    shared list (macro body) are equal base vs head - the macro's expanded
    name list is unchanged, and command registration order is preserved;
  * every carved definition is gone from head lib.rs and the neighbours the
    slice must NOT have taken (parse_goal_modality, split_item_id,
    goal_derived_state, derive_pairs, band_sort_key) are still present;
  * the mod declarations + pub(crate) re-exports are present in head.

Exit code 0 = pure move proven.
"""
import subprocess
import sys

NL = chr(10)
SRC = "apps/desktop/src-tauri/src"
LIB = SRC + "/lib.rs"
UTIL = SRC + "/util.rs"
PACKDATA = SRC + "/packdata.rs"

UTIL_ITEMS = [
    ("fn dimension_kebab(", "fn", UTIL),
    ("fn fnv1a(", "fn", UTIL),
    ("fn now_secs(", "fn", UTIL),
    ("fn rfc3339_utc(", "fn", UTIL),
]
PACKDATA_ITEMS = [
    ("struct PackGoals {", "struct", PACKDATA),
    ("struct PackGoal {", "struct", PACKDATA),
    ("struct PackPrereq {", "struct", PACKDATA),
    ("fn parse_dimension(", "fn", PACKDATA),
    ("fn parse_state(", "fn", PACKDATA),
]
TEST_PREFIX = "    fn rfc3339_conversion_is_correct("

CARVED_FN_NAMES = [
    "dimension_kebab",
    "fnv1a",
    "now_secs",
    "rfc3339_utc",
    "parse_dimension",
    "parse_state",
]
CARVED_STRUCT_NAMES = ["PackGoals", "PackGoal", "PackPrereq"]
NEIGHBORS_STAY = [
    "parse_goal_modality",
    "split_item_id",
    "goal_derived_state",
    "derive_pairs",
    "band_sort_key",
]


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        return f.read().split(NL)


def load_base(base_sha):
    out = subprocess.run(
        ["git", "show", base_sha + ":" + LIB],
        capture_output=True,
        text=True,
        check=True,
    )
    return out.stdout.split(NL)


def find_sig(lines, prefix):
    for i, line in enumerate(lines):
        if line.startswith(prefix):
            return i
    raise AssertionError("signature not found: " + prefix)


def find_sig_mod(lines, prefix):
    for i, line in enumerate(lines):
        probe = line
        if probe.startswith("pub(crate) "):
            probe = probe[len("pub(crate) "):]
        if probe.startswith(prefix):
            return i
    raise AssertionError("module signature not found: " + prefix)


def walk_up(lines, sig_idx):
    start = sig_idx
    i = sig_idx - 1
    while i >= 0:
        s = lines[i].lstrip()
        if s.startswith("///") or s.startswith("//!") or s.startswith("#["):
            start = i
            i -= 1
        else:
            break
    return start


def find_close(lines, sig_idx, indent):
    target = indent + "}"
    for i in range(sig_idx + 1, len(lines)):
        if lines[i] == target:
            return i
    raise AssertionError("closing brace not found (indent=" + repr(indent) + ")")


def carve_range(lines, prefix, kind, finder):
    sig = finder(lines, prefix)
    start = walk_up(lines, sig)
    indent = "    " if kind == "test" else ""
    close = find_close(lines, sig, indent)
    return lines[start : close + 1]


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


def transform(item_lines, kind):
    if kind == "test":
        return list(item_lines)
    out = []
    prefixed = 0
    for line in item_lines:
        if kind == "fn":
            if line.startswith("fn "):
                out.append("pub(crate) " + line)
                prefixed += 1
            else:
                out.append(line)
        elif kind == "struct":
            if line.startswith("struct "):
                out.append("pub(crate) " + line)
                prefixed += 1
            elif is_field_line(line):
                indent = line[: len(line) - len(line.lstrip())]
                out.append(indent + "pub(crate) " + line.lstrip())
                prefixed += 1
            else:
                out.append(line)
    return out, prefixed


def extract_command_span(lines):
    start = None
    end = None
    for i, line in enumerate(lines):
        if line.startswith("macro_rules! lts_command_table {"):
            start = i
        if (
            start is not None
            and "SERVE_COMMAND_NAMES: &[&str] = lts_command_table!(emit_serve_command_names;);"
            in line
        ):
            end = i
            break
    if start is None or end is None:
        raise AssertionError("command-table span not found")
    return lines[start : end + 1]


def extract_desktop_only(lines):
    wi = None
    for i, line in enumerate(lines):
        if line.startswith("fn wire_commands("):
            wi = i
            break
    if wi is None:
        raise AssertionError("wire_commands not found")
    j = wi
    while j < len(lines) and "lts_command_table!(" not in lines[j]:
        j += 1
    k = j + 1
    if not lines[k].strip().startswith("emit_generate_handler;"):
        raise AssertionError("emit_generate_handler; not right after lts_command_table!(")
    k += 1
    idents = []
    while k < len(lines) and "))" not in lines[k]:
        tok = lines[k].strip().rstrip(",")
        if tok:
            idents.append(tok)
        k += 1
    return idents


def extract_shared_list(lines):
    mi = None
    for i, line in enumerate(lines):
        if line.startswith("macro_rules! lts_command_table {"):
            mi = i
            break
    if mi is None:
        raise AssertionError("macro not found")
    j = mi
    while j < len(lines) and "$($desktop_only,)*" not in lines[j]:
        j += 1
    k = j + 1
    idents = []
    while k < len(lines):
        tok = lines[k].strip().rstrip(",")
        if tok == ")":
            break
        if tok:
            idents.append(tok)
        k += 1
    return idents


def def_present(lines, kind, name):
    target = ("fn " + name + "(") if kind == "fn" else ("struct " + name + " {")
    return any(line.startswith(target) for line in lines)


def main():
    if len(sys.argv) < 2:
        print("usage: verify_pure_move.py <base-sha>")
        return 2
    base_sha = sys.argv[1]
    base = load_base(base_sha)
    head_lib = read_lines(LIB)
    util = read_lines(UTIL)
    packdata = read_lines(PACKDATA)

    ok = True
    print("base sha: " + base_sha)
    print(
        "lib.rs lines  base="
        + str(len(base))
        + "  head="
        + str(len(head_lib))
        + "   util.rs="
        + str(len(util))
        + "   packdata.rs="
        + str(len(packdata))
    )
    print("")
    print("=== per-item byte-identity (modulo the pub(crate) visibility prefix) ===")
    print("{:34s} {:>6s} {:>6s} {:>9s}  {}".format("item", "base", "mod", "prefixed", "exact"))
    all_items = UTIL_ITEMS + PACKDATA_ITEMS
    for prefix, kind, modpath in all_items:
        base_item = carve_range(base, prefix, kind, find_sig)
        mod_lines = read_lines(modpath)
        mod_item = carve_range(mod_lines, prefix, kind, find_sig_mod)
        expected, prefixed = transform(base_item, kind)
        exact = mod_item == expected
        ok = ok and exact
        print(
            "{:34s} {:6d} {:6d} {:9d}  {}".format(
                prefix.strip(), len(base_item), len(mod_item), prefixed, str(exact)
            )
        )
        if not exact:
            import difflib

            for d in list(difflib.unified_diff(expected, mod_item, lineterm=""))[:40]:
                print("    " + d)

    # moved test: byte-for-byte, no visibility transform
    base_test = carve_range(base, TEST_PREFIX, "test", find_sig)
    mod_test = carve_range(util, TEST_PREFIX, "test", find_sig_mod)
    test_exact = base_test == mod_test
    ok = ok and test_exact
    print(
        "{:34s} {:6d} {:6d} {:9s}  {}".format(
            "test rfc3339_conversion", len(base_test), len(mod_test), "-", str(test_exact)
        )
    )

    print("")
    print("=== command-table region + expanded name list ===")
    base_span = extract_command_span(base)
    head_span = extract_command_span(head_lib)
    span_exact = base_span == head_span
    ok = ok and span_exact
    print("command-table span (macro..SERVE_COMMAND_NAMES): {} lines, byte-identical={}".format(len(base_span), str(span_exact)))
    if not span_exact:
        import difflib

        for d in list(difflib.unified_diff(base_span, head_span, lineterm=""))[:40]:
            print("    " + d)

    base_desk = extract_desktop_only(base)
    head_desk = extract_desktop_only(head_lib)
    desk_eq = base_desk == head_desk
    ok = ok and desk_eq
    print("desktop-only list ({} idents) equal={}".format(len(base_desk), str(desk_eq)))
    print("  " + ", ".join(head_desk))

    base_shared = extract_shared_list(base)
    head_shared = extract_shared_list(head_lib)
    shared_eq = base_shared == head_shared
    ok = ok and shared_eq
    print("shared list ({} idents) equal={}".format(len(base_shared), str(shared_eq)))
    print("  first3=" + ", ".join(head_shared[:3]) + "  last=" + head_shared[-1])

    print("")
    print("=== definition presence / absence in head lib.rs ===")
    for name in CARVED_FN_NAMES:
        present = def_present(head_lib, "fn", name)
        ok = ok and (not present)
        print("carved fn {:20s} still defined in head? {} (want False)".format(name, str(present)))
    for name in CARVED_STRUCT_NAMES:
        present = def_present(head_lib, "struct", name)
        ok = ok and (not present)
        print("carved struct {:16s} still defined in head? {} (want False)".format(name, str(present)))
    for name in NEIGHBORS_STAY:
        present = def_present(head_lib, "fn", name)
        ok = ok and present
        print("neighbour fn {:20s} still defined in head? {} (want True)".format(name, str(present)))

    print("")
    print("=== glue present in head lib.rs ===")
    glue = {
        "mod packdata;": any(line == "mod packdata;" for line in head_lib),
        "mod util;": any(line == "mod util;" for line in head_lib),
        "packdata re-export": any("pub(crate) use packdata::{" in line for line in head_lib),
        "util re-export": any("pub(crate) use util::{" in line for line in head_lib),
    }
    for label, present in glue.items():
        ok = ok and present
        print("{:22s} present={} (want True)".format(label, str(present)))

    print("")
    print("RESULT: " + ("PURE MOVE PROVEN" if ok else "MISMATCH"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())