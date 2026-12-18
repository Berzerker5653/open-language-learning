"""SPLIT-RUST-LIBRS-001 slice D pure-move proof (reproducible).

Usage: python3 state/evidence/SPLIT-RUST-LIBRS-001/verify_pure_move_d.py <base-sha>

<base-sha> is the commit immediately before the slice-D code commit (the
lib.rs state before the UX-001+catalog family carve). The family the notes
measured as "UX-001, 723 lines" at the slice-C base spans TWO banner
sections: the UX-001 onboarding banner (18 decls -> onboarding.rs) and the
adjacent un-ID'd "Community language packs" catalog banner (21 decls ->
catalog.rs); 39 carved top-level declarations total. For each one the proof
compares the base lib.rs text against the text now in the module file.
The ONLY allowed deviations (the slice-C tolerance set, verbatim):
  * the 'pub(crate) ' visibility prefix the module boundary requires (fn /
    async fn / struct / enum / const / static signature lines and struct
    field-declaration lines) - visibility is not a signature;
  * for the signatures that exceed rustfmt's 100-char max_width after the
    prefix, rustfmt re-wraps the signature across lines -
    the token stream is identical, only the wrapping changes. The proof
    asserts the re-wrap set is EXACTLY the measured expectation
    (resolve_data_dir, install_pack).

The moved items are copied byte-for-byte into the module files (modulo
visibility).

It also proves:
  * lib.rs removal exactness: head lib.rs == base lib.rs minus the carved
    family range, plus the four glue lines (`mod catalog;` before
    `mod explain;`, `mod onboarding;` after `mod netfetch;`,
    `pub(crate) use catalog::*;` + `pub(crate) use onboarding::*;` after
    `pub(crate) use home::*;`) - every other byte of lib.rs is pinned
    (stronger than slice C's simplified check, which the reviewer's
    two-pointer walk had to compensate for);
  * both banner blocks (UX-001 in onboarding.rs, catalog in catalog.rs) are
    byte-identical to the base banner blocks;
  * the command-table region (macro_rules! lts_command_table ... through the
    SERVE_COMMAND_NAMES const) is byte-identical base vs head;
  * the ordered desktop-only list (wire_commands call site) and the ordered
    shared list (macro body) are equal base vs head;
  * every carved definition is gone from head lib.rs; the neighbours the
    slice must NOT have taken are still present (smoke_ack before the
    family, the PRACTICE-GATE surface after it, and the stay-side helpers
    the moved code calls: pack_goal_files, band_sort_key, claims_for);
  * the glue lines are present in head.

Exit code 0 = pure move proven.
"""
import subprocess
import sys

NL = chr(10)
SRC = "apps/desktop/src-tauri/src"
LIB = SRC + "/lib.rs"
ONBOARDING = SRC + "/onboarding.rs"
CATALOG = SRC + "/catalog.rs"

# (signature prefix, kind) for all 39 carved declarations, in file order.
ONB_ITEMS = [
    ("struct PrivacyNotice {", "struct"),
    ("fn privacy_notice(", "fn"),
    ("struct PackCandidate {", "struct"),
    ("fn manifest_display_name(", "fn"),
    ("static BUNDLED_PACKS:", "static"),
    ("fn manifest_rtl(", "fn"),
    ("const DEV_PACK_CANDIDATES:", "const"),
    ("struct BundledPacksSidecar {", "struct"),
    ("struct BundledPackEntry {", "struct"),
    ("fn bundled_packs_at(", "fn"),
    ("fn available_packs_at(", "fn"),
    ("fn available_packs(", "fn"),
    ("fn resolve_data_dir(", "fn"),
    ("fn data_dir(", "fn"),
    ("fn install_bundled_pack_report(", "fn"),
    ("fn warm_pack(", "fn"),
    ("fn warm_installed(", "fn"),
    ("async fn install_pack(", "fn"),
]
CAT_ITEMS = [
    ("struct CatalogResponse {", "struct"),
    ("async fn catalog_packs(", "fn"),
    ("static INSTALL_CANCEL:", "static"),
    ("fn install_cancel_registry(", "fn"),
    ("fn cancel_pack_install(", "fn"),
    ("async fn install_catalog_pack(", "fn"),
    ("async fn import_pack(", "fn"),
    ("fn installed_packs(", "fn"),
    ("fn active_pack(", "fn"),
    ("fn switch_pack(", "fn"),
    ("struct ProfileInfo {", "struct"),
    ("fn create_local_profile(", "fn"),
    ("fn create_profile(", "fn"),
    ("fn list_profiles_at(", "fn"),
    ("fn pack_entry_band(", "fn"),
    ("fn set_profile_hidden(", "fn"),
    ("fn resume_profile_at(", "fn"),
    ("fn list_profiles(", "fn"),
    ("fn resume_profile(", "fn"),
    ("fn finish_onboarding(", "fn"),
    ("fn complete_onboarding(", "fn"),
]
assert len(ONB_ITEMS) == 18 and len(CAT_ITEMS) == 21

# The measured rustfmt re-wrap set: signatures exceeding the 100-char
# max_width after the pub(crate) prefix (cargo fmt diff, pre- vs post-fmt).
REWRAPS_EXPECTED = {"resolve_data_dir", "install_pack"}

NEIGHBORS_STAY_FNS = [
    "smoke_ack",  # directly before the carved family
    "orth_confusable_pair",  # PRACTICE-GATE neighbour (after the family)
    "practice_eligible",  # PRACTICE-GATE neighbour
    "pack_goal_files",  # stay-side helper the moved catalog code calls
    "band_sort_key",  # stay-side helper the moved catalog code calls
    "claims_for",  # stay-side helper the moved onboarding code calls
]

BANNER_FIRST = "// ---------------------------------------------------------------------------"
UX1_BANNER_TITLE = "// UX-001: privacy-first onboarding"
CAT_BANNER_TITLE = "// Community language packs: GitHub-release catalog + local import"
NEXT_BANNER_PREFIX = "// PRACTICE-GATE-001:"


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


def find_sig(lines, prefix, strip_pubcrate=False):
    for i, line in enumerate(lines):
        probe = line
        if strip_pubcrate and probe.startswith("pub(crate) "):
            probe = probe[len("pub(crate) "):]
        if probe.startswith(prefix):
            return i
    raise AssertionError("signature not found: " + prefix)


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


def carve_range(lines, prefix, kind, strip_pubcrate=False):
    sig = find_sig(lines, prefix, strip_pubcrate)
    start = walk_up(lines, sig)
    if kind == "static" or kind == "const":
        if lines[sig].rstrip().endswith(";"):
            close = sig
        else:
            close = None
            for i in range(sig + 1, len(lines)):
                if lines[i].rstrip().endswith(";"):
                    close = i
                    break
            if close is None:
                raise AssertionError("static/const terminator not found")
    else:
        close = find_close(lines, sig, "")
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
    """The carve transform, recomputed from the base for comparison."""
    out = []
    in_struct = kind == "struct"
    for line in item_lines:
        if kind == "fn" and (line.startswith("fn ") or line.startswith("async fn ")):
            out.append("pub(crate) " + line)
            continue
        if kind == "struct" and line.startswith("struct "):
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
        if kind in ("enum", "const", "static") and (
            line.startswith(kind + " ")
        ):
            out.append("pub(crate) " + line)
            continue
        out.append(line)
    return out


def item_name(prefix):
    tok = prefix.split("(", 1)[0].split("{", 1)[0].split(":", 1)[0].strip()
    parts = tok.split()
    return parts[-1]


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
    if kind == "fn":
        targets = [
            "fn " + name + "(",
            "async fn " + name + "(",
            "pub(crate) fn " + name + "(",
            "pub(crate) async fn " + name + "(",
        ]
    elif kind == "struct":
        targets = ["struct " + name + " {", "pub(crate) struct " + name + " {"]
    else:
        targets = [kind + " " + name, "pub(crate) " + kind + " " + name]
    return any(any(line.startswith(t) for t in targets) for line in lines)


def banner_block(lines, title, limit=None):
    """Return (title_idx, block) for the 3-line banner block at `title`."""
    title_i = None
    end = limit if limit is not None else len(lines)
    for i in range(title_i or 0, end):
        if lines[i] == title:
            title_i = i
            break
    if title_i is None:
        raise AssertionError("banner title not found: " + title[:50])
    assert lines[title_i - 1] == BANNER_FIRST, "banner opening separator missing"
    j = title_i + 1
    while j < len(lines) and not lines[j].startswith("// ---"):
        j += 1
    return title_i, lines[title_i - 1 : j + 1]


def main():
    if len(sys.argv) < 2:
        print("usage: verify_pure_move_d.py <base-sha>")
        return 2
    base_sha = sys.argv[1]
    base = load_base(base_sha)
    head_lib = read_lines(LIB)
    onboarding = read_lines(ONBOARDING)
    catalog = read_lines(CATALOG)
    ok = True

    print("base sha: " + base_sha)
    print(
        "lib.rs lines  base="
        + str(len(base))
        + "  head="
        + str(len(head_lib))
        + "   onboarding.rs="
        + str(len(onboarding))
        + "  catalog.rs="
        + str(len(catalog))
    )
    print("")

    # --- locate the carved family range in the base ---
    ux1_title_i, _ux1_banner = banner_block(base, UX1_BANNER_TITLE)
    fam_start = ux1_title_i - 1
    cat_title_i, _cat_banner = banner_block(base, CAT_BANNER_TITLE, limit=fam_start + 600)
    split_i = cat_title_i - 1
    next_title_i = None
    for i in range(cat_title_i, len(base)):
        if base[i].startswith(NEXT_BANNER_PREFIX):
            next_title_i = i
            break
    if next_title_i is None:
        raise AssertionError("PRACTICE-GATE-001 banner not found after the catalog section")
    fam_end = next_title_i - 2  # trailing blank line index
    assert base[fam_end] == "", "expected trailing blank line, got: " + repr(base[fam_end])
    assert base[fam_end + 1] == BANNER_FIRST, "next banner opening separator missing"

    print("=== detected ranges (1-based inclusive) ===")
    print(f"  family  {fam_start+1}..{fam_end+1}  ({fam_end-fam_start+1} lines)")
    print(f"  UX-001  {fam_start+1}..{split_i}  ({split_i-fam_start} lines)")
    print(f"  catalog {split_i+1}..{fam_end+1}  ({fam_end-split_i+1} lines)")
    print("")

    # --- 1. per-item byte identity (modulo visibility prefix + known re-wraps) ---
    print("=== per-item byte identity (modulo pub(crate) prefix + rustfmt re-wraps) ===")
    print("{:34s} {:>6s} {:>6s} {:>9s}  {}".format("item", "base", "mod", "mode", "exact"))
    rewrap_used = set()
    for module_name, mod_lines, items in (
        ("onboarding.rs", onboarding, ONB_ITEMS),
        ("catalog.rs", catalog, CAT_ITEMS),
    ):
        for prefix, kind in items:
            name = item_name(prefix)
            base_item = carve_range(base, prefix, kind, strip_pubcrate=True)
            mod_item = carve_range(mod_lines, prefix, kind, strip_pubcrate=True)
            expected = transform(base_item, kind)
            if mod_item == expected:
                mode = "exact"
                exact = True
            else:
                # re-wrap-tolerant: identical token stream (whitespace-insensitive,
                # and rustfmt's vertical parameter list adds a trailing comma
                # before the closing paren, so ',)' normalizes to ')')
                a = NL.join(expected)
                b = NL.join(mod_item)
                norm_a = "".join(a.split()).replace(",)", ")")
                norm_b = "".join(b.split()).replace(",)", ")")
                exact = norm_a == norm_b
                mode = "rewrap"
                rewrap_used.add(name)
            ok = ok and exact
            print(
                "{:34s} {:6d} {:6d} {:9s}  {}".format(
                    name, len(base_item), len(mod_item), mode, str(exact)
                )
            )
            if not exact:
                import difflib

                for d in list(difflib.unified_diff(expected, mod_item, lineterm=""))[:40]:
                    print("    " + d)
    rewrap_exact = rewrap_used == REWRAPS_EXPECTED
    ok = ok and rewrap_exact
    print(
        "re-wrap set used ({} items): {}  == expected {}: {}".format(
            len(rewrap_used),
            str(sorted(rewrap_used)) if rewrap_used else "none",
            str(sorted(REWRAPS_EXPECTED)),
            str(rewrap_exact),
        )
    )

    # --- 2. banner block byte-identity (both sections) ---
    print("")
    _ux1_title_i, base_ux1_banner = banner_block(base, UX1_BANNER_TITLE)
    _c_title_i, base_cat_banner = banner_block(base, CAT_BANNER_TITLE, limit=fam_start + 600)
    for mod_name, mod_lines, title, base_banner in (
        ("onboarding.rs", onboarding, UX1_BANNER_TITLE, base_ux1_banner),
        ("catalog.rs", catalog, CAT_BANNER_TITLE, base_cat_banner),
    ):
        mod_banner = None
        for i, line in enumerate(mod_lines):
            if line == title:
                mod_banner = mod_lines[i - 1 : i - 1 + len(base_banner)]
                break
        banner_exact = mod_banner == base_banner if mod_banner else False
        ok = ok and banner_exact
        print(
            "banner block ({} lines) byte-identical in {}: {}".format(
                len(base_banner), mod_name, str(banner_exact)
            )
        )

    # --- 3. lib.rs removal exactness (TRUE byte pin: base - family + glue == head) ---
    print("")
    remove = set(range(fam_start, fam_end + 1))
    expected_head = []
    for i, line in enumerate(base):
        if i in remove:
            continue
        if line == "mod explain;":
            expected_head.append("mod catalog;")
        if line == "pub(crate) use home::*;":
            expected_head.append("pub(crate) use catalog::*;")
        expected_head.append(line)
        if line == "mod netfetch;":
            expected_head.append("mod onboarding;")
        if line == "pub(crate) use home::*;":
            expected_head.append("pub(crate) use onboarding::*;")
    removal_exact = expected_head == head_lib
    ok = ok and removal_exact
    print("lib.rs removal exactness (base - family range + 4 glue lines == head, byte-pinned): {}".format(str(removal_exact)))
    if not removal_exact:
        import difflib

        for d in list(difflib.unified_diff(expected_head, head_lib, lineterm="", n=1))[:40]:
            print("    " + d)

    # --- 4. command-table region + expanded name list ---
    print("")
    base_span = extract_command_span(base)
    head_span = extract_command_span(head_lib)
    span_exact = base_span == head_span
    ok = ok and span_exact
    print("command-table span (macro..SERVE_COMMAND_NAMES): {} lines, byte-identical={}".format(len(base_span), str(span_exact)))

    base_desk = extract_desktop_only(base)
    head_desk = extract_desktop_only(head_lib)
    desk_eq = base_desk == head_desk
    ok = ok and desk_eq
    print("desktop-only list ({} idents) equal={}".format(len(base_desk), str(desk_eq)))

    base_shared = extract_shared_list(base)
    head_shared = extract_shared_list(head_lib)
    shared_eq = base_shared == head_shared
    ok = ok and shared_eq
    print("shared list ({} idents) equal={}".format(len(base_shared), str(shared_eq)))

    # --- 5. definition presence / absence in head lib.rs ---
    print("")
    carved_gone = True
    for prefix, kind in ONB_ITEMS + CAT_ITEMS:
        name = item_name(prefix)
        present = def_present(head_lib, kind, name)
        carved_gone = carved_gone and (not present)
        ok = ok and (not present)
        if present:
            print("ERROR: carved {} {} still defined in head".format(kind, name))
    print("all 39 carved definitions gone from head lib.rs: {}".format(str(carved_gone)))
    for name in NEIGHBORS_STAY_FNS:
        present = def_present(head_lib, "fn", name)
        ok = ok and present
        print("neighbour fn {:24s} still defined in head? {} (want True)".format(name, str(present)))

    # --- 6. glue present in head ---
    print("")
    glue = {
        "mod catalog;": any(line == "mod catalog;" for line in head_lib),
        "mod onboarding;": any(line == "mod onboarding;" for line in head_lib),
        "catalog glob re-export": any(line == "pub(crate) use catalog::*;" for line in head_lib),
        "onboarding glob re-export": any(line == "pub(crate) use onboarding::*;" for line in head_lib),
    }
    for label, present in glue.items():
        ok = ok and present
        print("{:26s} present={} (want True)".format(label, str(present)))

    print("")
    print("RESULT: " + ("PURE MOVE PROVEN" if ok else "MISMATCH"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())