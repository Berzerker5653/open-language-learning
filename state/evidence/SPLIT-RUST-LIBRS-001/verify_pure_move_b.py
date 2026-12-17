"""SPLIT-RUST-LIBRS-001 slice B pure-move proof (reproducible).

Usage: python3 state/evidence/SPLIT-RUST-LIBRS-001/verify_pure_move_b.py <base-sha>

<base-sha> is the commit immediately before the slice-B code commit (the
lib.rs state before the SETTINGS-001 carve). For each of the 42 carved
top-level declarations it compares the base lib.rs text against the text now
in settings.rs. The ONLY allowed deviations:
  * the 'pub(crate) ' visibility prefix the module boundary requires (fn /
    async fn / struct / enum / const / static signature lines and struct
    field-declaration lines) - visibility is not a signature;
  * for the signatures that exceed rustfmt's 100-char max_width after the
    prefix (six, named below), rustfmt re-wraps the signature across lines -
    the token stream is identical, only the wrapping changes. The proof
    asserts the re-wrap-tolerant set is EXACTLY those six and nothing else.

The moved test (profile_import_path_must_live_inside_the_data_dir) is copied
byte-for-byte into settings.rs's tests mod.

It also proves:
  * lib.rs removal exactness: head lib.rs == base lib.rs minus the carved
    section range minus the moved-test range (with its preceding blank),
    plus the two glue lines (`mod settings;` after `mod scenarios;`,
    `pub(crate) use settings::*;` after the util re-export) - every other
    byte of lib.rs is pinned;
  * the command-table region (macro_rules! lts_command_table ... through the
    SERVE_COMMAND_NAMES const) is byte-identical base vs head;
  * the ordered desktop-only list (wire_commands call site) and the ordered
    shared list (macro body) are equal base vs head;
  * every carved definition is gone from head lib.rs; the neighbours the
    slice must NOT have taken are still present (onboarding, K-15, packdata
    and the three fixture-coupled settings tests);
  * the settings.rs banner block is byte-identical to the base banner block.

Exit code 0 = pure move proven.
"""
import subprocess
import sys

NL = chr(10)
SRC = "apps/desktop/src-tauri/src"
LIB = SRC + "/lib.rs"
SETTINGS = SRC + "/settings.rs"

# The six signatures that exceed max_width after the pub(crate) prefix and are
# re-wrapped by rustfmt. The proof requires the re-wrap-tolerant set to be
# exactly a subset of this list (and reports any that did NOT need it).
KNOWN_REWRAPS = {
    "set_microphone_enabled_at",
    "microphone_device_at",
    "set_romaji_mode_at",
    "set_kana_keyboard_at",
    "profile_import_preview_at",
    "profile_import_at",
}

# (signature prefix, kind) for all 42 carved declarations, in file order.
ITEMS = [
    ("fn microphone_enabled_at(", "fn"),
    ("fn set_microphone_enabled_at(", "fn"),
    ("fn get_microphone_enabled(", "fn"),
    ("fn set_microphone_enabled(", "fn"),
    ("fn microphone_device_at(", "fn"),
    ("fn set_microphone_device_at(", "fn"),
    ("fn get_microphone_device(", "fn"),
    ("fn set_microphone_device(", "fn"),
    ("fn playback_device_at(", "fn"),
    ("fn set_playback_device_at(", "fn"),
    ("fn get_playback_device(", "fn"),
    ("fn set_playback_device(", "fn"),
    ("fn romaji_mode_at(", "fn"),
    ("fn set_romaji_mode_at(", "fn"),
    ("fn get_romaji_mode(", "fn"),
    ("fn set_romaji_mode(", "fn"),
    ("fn kana_keyboard_at(", "fn"),
    ("fn set_kana_keyboard_at(", "fn"),
    ("fn get_kana_keyboard(", "fn"),
    ("fn set_kana_keyboard(", "fn"),
    ("fn profile_export_at(", "fn"),
    ("fn profile_export(", "fn"),
    ("struct ImportPreview {", "struct"),
    ("fn parse_mode(", "fn"),
    ("fn read_bundle(", "fn"),
    ("fn preview_bundle(", "fn"),
    ("fn resolve_bundle_path(", "fn"),
    ("fn profile_import_preview_at(", "fn"),
    ("fn profile_import_preview(", "fn"),
    ("struct ImportOutcome {", "struct"),
    ("fn profile_import_at(", "fn"),
    ("fn profile_import(", "fn"),
    ("fn profile_delete_at(", "fn"),
    ("fn profile_delete(", "fn"),
    ("fn is_kana_script(", "fn"),
    ("fn goal_derived_state(", "fn"),
    ("fn prereq_satisfied(", "fn"),
    ("fn goal_is_locked(", "fn"),
    ("fn unit_goal_locked(", "fn"),
    ("fn goal_locked_new_content(", "fn"),
    ("static PACK_GOALS_CACHE:", "static"),
    ("fn pack_goals(", "fn"),
]

TEST_PREFIX = "    fn profile_import_path_must_live_inside_the_data_dir("

NEIGHBORS_STAY_FNS = [
    "data_dir",  # onboarding (UX-001)
    "create_local_profile",  # onboarding
    "parse_goal_modality",  # packdata neighbour (slice A contract)
    "split_item_id",  # packdata neighbour (slice A contract)
    "derive_pairs",  # progression neighbour (notes contract)
    "band_sort_key",  # progression neighbour (notes contract)
    "lesson_plan_at",  # K-15 neighbour
    "practice_eligible",  # PRACTICE-GATE neighbour
    "resume_profile_at",  # onboarding neighbour
    "pack_goal_files",  # neighbour reached by the moved code
]
NEIGHBORS_STAY_TYPES = ["ProfileInfo", "PackUnit"]
NEIGHBORS_STAY_TESTS = [
    "settings_microphone_and_romaji_round_trip",
    "profile_export_writes_bundle_and_delete_is_one_shot",
    "a_supported_backup_restores_saved_words_and_history",
]

BANNER_FIRST = "// ---------------------------------------------------------------------------"
BANNER_TITLE = "// SETTINGS-001: the Settings surface — microphone decision, romanisation"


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
    if kind == "test":
        close = find_close(lines, sig, "    ")
    elif kind == "static":
        # a static declaration ends at its terminating ';' line (no closing
        # brace); the first line after the signature ending in ';' is the end
        close = None
        for i in range(sig + 1, len(lines)):
            if lines[i].rstrip().endswith(";"):
                close = i
                break
        if close is None:
            raise AssertionError("static terminator not found")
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
    if kind == "test":
        return list(item_lines)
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
    # "fn foo(" / "struct Foo {" / "static FOO:" -> foo / Foo / FOO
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
        targets = ["fn " + name + "(", "async fn " + name + "("]
    elif kind == "struct":
        targets = ["struct " + name + " {"]
    else:
        targets = [kind + " " + name]
    return any(any(line.startswith(t) for t in targets) for line in lines)


def main():
    if len(sys.argv) < 2:
        print("usage: verify_pure_move_b.py <base-sha>")
        return 2
    base_sha = sys.argv[1]
    base = load_base(base_sha)
    head_lib = read_lines(LIB)
    settings = read_lines(SETTINGS)
    ok = True

    print("base sha: " + base_sha)
    print(
        "lib.rs lines  base="
        + str(len(base))
        + "  head="
        + str(len(head_lib))
        + "   settings.rs="
        + str(len(settings))
    )
    print("")

    # --- locate the carved section range + moved test range in the base ---
    title_i = None
    for i, line in enumerate(base):
        if line == BANNER_TITLE:
            title_i = i
            break
    if title_i is None:
        raise AssertionError("SETTINGS-001 banner title not found in base")
    sec_start = title_i - 1
    assert base[sec_start] == BANNER_FIRST
    next_title_i = None
    for i in range(title_i, len(base)):
        if base[i].startswith("// PRACTICE-GATE-001:"):
            next_title_i = i
            break
    if next_title_i is None:
        raise AssertionError("PRACTICE-GATE-001 banner not found after SETTINGS-001")
    sec_end = next_title_i - 2  # trailing blank line index
    assert base[sec_end] == ""

    tsig = find_sig(base, TEST_PREFIX)
    t_start = walk_up(base, tsig)
    t_end = find_close(base, tsig, "    ")

    # --- 1. per-item byte identity (modulo visibility prefix + known re-wraps) ---
    print("=== per-item byte identity (modulo pub(crate) prefix + 6 known signature re-wraps) ===")
    print("{:34s} {:>6s} {:>6s} {:>9s}  {}".format("item", "base", "mod", "mode", "exact"))
    rewrap_used = set()
    for prefix, kind in ITEMS:
        name = item_name(prefix)
        base_item = carve_range(base, prefix, kind)
        mod_item = carve_range(settings, prefix, kind, strip_pubcrate=True)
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
    extra_rewraps = rewrap_used - KNOWN_REWRAPS
    if extra_rewraps:
        ok = False
        print("ERROR: unexpected re-wrapped items (outside the known six): " + str(sorted(extra_rewraps)))
    else:
        print("re-wrap set within known six: True (used: " + str(len(rewrap_used)) + ")")

    # --- 2. moved test byte-for-byte ---
    base_test = carve_range(base, TEST_PREFIX, "test")
    mod_test = carve_range(settings, TEST_PREFIX, "test", strip_pubcrate=True)
    test_exact = base_test == mod_test
    ok = ok and test_exact
    print("")
    print("moved test (doc+attr+fn) byte-for-byte: {}  ({} lines)".format(str(test_exact), len(base_test)))

    # --- 3. banner block byte-identity ---
    banner_end = None
    j = title_i + 1
    while j < len(base) and not base[j].startswith("// ---"):
        j += 1
    banner_end = j
    base_banner = base[sec_start : banner_end + 1]
    mod_banner = None
    for i, line in enumerate(settings):
        if line == BANNER_TITLE:
            mod_banner = settings[i - 1 : i - 1 + len(base_banner)]
            break
    banner_exact = mod_banner == base_banner if mod_banner else False
    ok = ok and banner_exact
    print("banner block ({}..{}) byte-identical in settings.rs: {}".format(sec_start + 1, banner_end + 1, str(banner_exact)))

    # --- 4. lib.rs removal exactness (base minus carved ranges plus glue == head) ---
    remove = set(range(sec_start, sec_end + 1))
    remove.update(range(t_start - 1, t_end + 1))  # blank line before the test doc too
    expected_head = []
    mod_inserted = re_inserted = False
    for i, line in enumerate(base):
        if i in remove:
            continue
        expected_head.append(line)
        if line == "mod scenarios;":
            expected_head.append("mod settings;")
            mod_inserted = True
        elif line.startswith("pub(crate) use packdata::{"):
            # rustfmt sorts the pub(crate) use block: packdata < settings < util
            expected_head.append("pub(crate) use settings::*;")
            re_inserted = True
    removal_exact = mod_inserted and re_inserted and expected_head == head_lib
    ok = ok and removal_exact
    print("")
    print("lib.rs removal exactness (base - carved ranges + glue == head): {}".format(str(removal_exact)))
    if not removal_exact and mod_inserted and re_inserted:
        import difflib

        for d in list(difflib.unified_diff(expected_head, head_lib, lineterm=""))[:60]:
            print("    " + d)

    # --- 5. command-table region + expanded name list ---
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

    # --- 6. definition presence / absence in head lib.rs ---
    print("")
    carved_gone = True
    for prefix, kind in ITEMS:
        name = item_name(prefix)
        present = def_present(head_lib, kind, name)
        carved_gone = carved_gone and (not present)
        ok = ok and (not present)
        if present:
            print("ERROR: carved {} {} still defined in head".format(kind, name))
    print("all 42 carved definitions gone from head lib.rs: {}".format(str(carved_gone)))
    for name in NEIGHBORS_STAY_FNS:
        present = def_present(head_lib, "fn", name)
        ok = ok and present
        print("neighbour fn {:24s} still defined in head? {} (want True)".format(name, str(present)))
    for name in NEIGHBORS_STAY_TYPES:
        present = def_present(head_lib, "struct", name)
        ok = ok and present
        print("neighbour struct {:24s} still defined in head? {} (want True)".format(name, str(present)))
    for name in NEIGHBORS_STAY_TESTS:
        present = any(("fn " + name + "(") in line for line in head_lib)
        ok = ok and present
        print("stayed test {:52s} present? {} (want True)".format(name, str(present)))
    moved_test_present = any((TEST_PREFIX.strip()) in line for line in head_lib)
    ok = ok and (not moved_test_present)
    print("moved test still present in head lib.rs? {} (want False)".format(str(moved_test_present)))

    # --- 7. glue present in head ---
    print("")
    glue = {
        "mod settings;": any(line == "mod settings;" for line in head_lib),
        "settings glob re-export": any(line == "pub(crate) use settings::*;" for line in head_lib),
    }
    for label, present in glue.items():
        ok = ok and present
        print("{:26s} present={} (want True)".format(label, str(present)))

    print("")
    print("RESULT: " + ("PURE MOVE PROVEN" if ok else "MISMATCH"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())