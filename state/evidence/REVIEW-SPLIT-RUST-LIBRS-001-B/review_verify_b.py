#!/usr/bin/env python3
"""REVIEW-SPLIT-RUST-LIBRS-001-B independent proof (reviewer-written).

The algorithm is deliberately DIFFERENT from the lane's committed runner
(state/evidence/SPLIT-RUST-LIBRS-001/verify_pure_move_b.py: first-match
signature scan, naive line==indent+"}" closing search, one-way prefix
transform, whitespace-COLLAPSE rewrap fallback that cannot see any
whitespace change inside a string literal or comment, set-reconstruction
removal check) and from REVIEW-A's reviewer proof (unique-signature +
brace-depth ranges, whole-file reconstruction, git-diff hunk reconciliation,
two-way module classification).

This proof instead:

  0. grounding: sha256 of the RENAMED probe copies vs `git show <sha>:<path>`
     bytes (the probe runs on copies but is grounded in git bytes);
  1. a real Rust-subset TOKENIZER (line/block comments verbatim, strings with
     escapes, raw strings, char literals vs lifetimes, operators, numbers,
     identifiers) recorded with line numbers - string and comment CONTENT is
     atomic, so any whitespace change inside them is caught (the lane's
     whitespace-collapse fallback cannot see that);
  2. per-declaration derivation by unique exact-signature match (count
     asserted == 1) + TOKENIZER-DEPTH closing detection (fn/struct: closing
     brace at depth 0; static: ';' at depth 0 - not the lane's
     line-ends-with-';' heuristic); token-stream comparison after deleting
     the inserted pub(crate) token runs (trailing-comma-before-close
     canonicalized identically on BOTH streams); byte-compare after an
     independently written prefix transform; rewrap justification measured:
     len("pub(crate) " + base sig line) > 100 for exactly the six named
     signatures and <= 100 for the other 36;
  3. moved test: tokenizer-derived range in base lib.rs AND settings.rs,
     byte-identical INCLUDING leading whitespace; test-mod wrapper present;
     test absent from head lib.rs; the three named stayed tests present;
  4. banner block: independently derived (BANNER_FIRST above the SETTINGS-001
     title through the next '// ---' line), byte-identical in settings.rs;
     section start == the measured pick (1312, 1-indexed), section end 1952;
  5. whole-file reconstruction with a deterministic two-pointer scan:
     head == base - section range - moved-test range (incl. the blank line
     before its doc comment) + 2 glue lines at measured unique anchors;
     ANY other divergence is residue -> difflib dump. PLUS a SequenceMatcher
     opcode classification (autojunk=False): zero 'replace' opcodes allowed
     (a pure move has no content substitution), every delete opcode inside
     the expected deletion sets, every insert opcode exactly one glue line
     with anchor context verified; boundary-blank alignment artifacts are
     reported, not failed;
  6. settings.rs structural accounting: every line explained (module-doc
     header / use block / banner / one of the 42 declaration ranges /
     test-mod wrapper / moved test / blank), the declaration region
     decomposing into exactly 42 item ranges + 41 single-blank separators,
     declaration order == manifest order, and the use-line name set == the
     contract's 13 names (rustfmt re-wrapped the crate use block; set equal);
  7. command table: span macro-start..SERVE_COMMAND_NAMES re-counted (claimed
     169), byte-identical base vs head; shared + desktop-only name lists
     re-extracted by TOKEN scan (not line-rstrip); ordered equality;
     #[tauri::command] count conserved across the carve;
  8. wiring/resolution: every head-lib.rs line matching \bsettings\b
     enumerated and classified (code refs must be exactly the two glue
     lines); zero `settings::` / `crate::settings` qualified paths repo-wide
     at the code commit => forced-rewrite families counted: 0 (every
     old-new pair vacuously quoted: none exist);
  9. census: mod-tests flat-fn counts base vs head vs settings (the notes'
     228 anchor), flat-fn conservation (head == base - 1), head-lib tests
     referencing moved names enumerated (the named stayers + incidental
     users resolving through the glob re-export);
 10. negative control: corruptions (a string-literal byte and an identifier)
     in in-memory copies of settings.rs must be DETECTED (the proof is not
     vacuous).

Inputs: probe dir with RENAMED copies (lib_base.rs, lib_head.rs,
settings_head.rs), base sha, head sha, repo dir (the scratch worktree at the
head commit). Exit 0 = pure move independently re-derived.
"""
import difflib
import hashlib
import re
import subprocess
import sys
import time
from pathlib import Path

PREFIX = "pub(crate) "
SRC = "apps/desktop/src-tauri/src"
LIB_PATH = SRC + "/lib.rs"
SETTINGS_PATH = SRC + "/settings.rs"

KNOWN_REWRAPS = {
    "set_microphone_enabled_at",
    "microphone_device_at",
    "set_romaji_mode_at",
    "set_kana_keyboard_at",
    "profile_import_preview_at",
    "profile_import_at",
}

# (signature prefix, kind) for all 42 carved declarations, in file order
# (the contract's declaration manifest - same data as the lane's, different
# derivation/comparison algorithm).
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
    ("struct ImportOutcome {", "struct"),
    ("fn parse_mode(", "fn"),
    ("fn read_bundle(", "fn"),
    ("fn preview_bundle(", "fn"),
    ("fn resolve_bundle_path(", "fn"),
    ("fn profile_import_preview_at(", "fn"),
    ("fn profile_import_preview(", "fn"),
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

TEST_PREFIX = "fn profile_import_path_must_live_inside_the_data_dir("
STAYED_TESTS = [
    "settings_microphone_and_romaji_round_trip",
    "profile_export_writes_bundle_and_delete_is_one_shot",
    "a_supported_backup_restores_saved_words_and_history",
]
NEIGHBOR_FNS = [
    "data_dir", "create_local_profile", "parse_goal_modality", "split_item_id",
    "derive_pairs", "band_sort_key", "lesson_plan_at", "practice_eligible",
    "resume_profile_at", "pack_goal_files",
]
NEIGHBOR_STRUCTS = ["ProfileInfo", "PackUnit"]
CONTRACT_USE_NAMES = {
    "PackGoal", "PackGoals", "PackPrereq", "PackUnit",
    "data_dir", "now_secs", "pack_goal_files",
    "parse_dimension", "parse_state", "resume_profile_at", "rfc3339_utc",
    "Path", "PathBuf",
}
BANNER_TITLE = "// SETTINGS-001: the Settings surface — microphone decision, romanisation"
BANNER_FIRST = "// ---------------------------------------------------------------------------"
FLAT_FN_RE = re.compile(r"^    (async )?fn ")


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def git_show(repo, sha, path):
    out = subprocess.run(
        ["git", "-C", str(repo), "show", sha + ":" + path],
        capture_output=True, check=True,
    )
    return out.stdout


class Fail(Exception):
    pass


def check(cond, msg):
    if not cond:
        raise Fail(msg)


def item_name(prefix):
    tok = prefix.split("(", 1)[0].split("{", 1)[0].split(":", 1)[0].strip()
    return tok.split()[-1]


# --------------------------------------------------------------------------
# Tokenizer
# --------------------------------------------------------------------------
OPS2 = (
    "->", "=>", "==", "!=", "<=", ">=", "&&", "||", "::", "+=", "-=", "*=",
    "/=", "%=", "^=", "|=", "&=", "<<", ">>", "..",
)
OPS3 = ("<<=", ">>=", "..=")


def tokenize(src):
    """Rust-subset tokenizer -> [(line, kind, text)]. Deterministic:
    identical text -> identical stream. Strings/raw-strings/chars/comments
    are atomic (content-sensitive)."""
    toks = []
    i, n = 0, len(src)
    line = 1
    while i < n:
        c = src[i]
        if c == "\n":
            line += 1
            i += 1
            continue
        if c in " \t\r\f\v":
            i += 1
            continue
        if c == "/" and i + 1 < n and src[i + 1] == "/":
            j = src.find("\n", i)
            if j < 0:
                j = n
            toks.append((line, "comment", src[i:j]))
            i = j
            continue
        if c == "/" and i + 1 < n and src[i + 1] == "*":
            depth = 1
            j = i + 2
            while j < n and depth:
                if src.startswith("/*", j):
                    depth += 1
                    j += 2
                elif src.startswith("*/", j):
                    depth -= 1
                    j += 2
                else:
                    if src[j] == "\n":
                        line += 1
                    j += 1
            toks.append((line, "comment", src[i:j]))
            i = j
            continue
        if c == "r" and i + 1 < n and src[i + 1] in '"#':
            j = i + 1
            h = 0
            while j < n and src[j] == "#":
                h += 1
                j += 1
            if j < n and src[j] == '"':
                j += 1
                close = '"' + "#" * h
                k = src.find(close, j)
                if k < 0:
                    raise Fail("unterminated raw string")
                seg = src[i:k + len(close)]
                toks.append((line, "str", seg))
                line += seg.count("\n")
                i = k + len(close)
                continue
        if c == '"':
            # NOTE: bare newlines inside a string literal are legal Rust and
            # become part of the value (verified against rustc); only
            # \<newline> is a line continuation. So: track the line counter,
            # never fail on a newline; fail only at EOF without a closing
            # quote.
            j = i + 1
            while j < n:
                if src[j] == "\\":
                    if j + 1 < n and src[j + 1] == "\n":
                        line += 1  # \<newline> line continuation
                    j += 2
                    continue
                if src[j] == '"':
                    j += 1
                    break
                if src[j] == "\n":
                    line += 1
                j += 1
            else:
                raise Fail("unterminated string near line %d" % line)
            toks.append((line, "str", src[i:j]))
            i = j
            continue
        if c == "'":
            # char literal (one char, or one escape sequence) vs lifetime
            j = i + 1
            if j < n and src[j] == "\\":
                j += 2  # skip the backslash + the escaped char (may itself be a quote)
            else:
                j += 1
            if j < n and src[j] == "'":
                toks.append((line, "char", src[i:j + 1]))
                i = j + 1
                continue
            k = i + 1
            while k < n and (src[k].isalnum() or src[k] == "_"):
                k += 1
            toks.append((line, "life", src[i:k]))
            i = k
            continue
        if c.isalpha() or c == "_" or c == "$":
            j = i
            while j < n and (src[j].isalnum() or src[j] == "_" or src[j] == "$"):
                j += 1
            toks.append((line, "id", src[i:j]))
            i = j
            continue
        if c.isdigit():
            j = i
            if c == "0" and i + 1 < n and src[i + 1] in "xX":
                j = i + 2
                while j < n and (src[j].isalnum() or src[j] == "_"):
                    j += 1
            else:
                while j < n and (src[j].isdigit() or src[j] == "_"):
                    j += 1
                if j + 1 < n and src[j] == "." and src[j + 1].isdigit():
                    j += 1
                    while j < n and (src[j].isalnum() or src[j] == "_"):
                        j += 1
            toks.append((line, "num", src[i:j]))
            i = j
            continue
        matched = False
        for op in OPS3:
            if src.startswith(op, i):
                toks.append((line, "punct", op))
                i += 3
                matched = True
                break
        if matched:
            continue
        for op in OPS2:
            if src.startswith(op, i):
                toks.append((line, "punct", op))
                i += 2
                matched = True
                break
        if matched:
            continue
        toks.append((line, "punct", c))
        i += 1
    return toks


def canonicalize(texts):
    """Drop a ',' token that immediately precedes ')' or ']' - applied
    IDENTICALLY to both streams (rustfmt's vertical parameter lists add a
    trailing comma; a content change cannot hide behind this because it
    cannot change one side only without also changing the other)."""
    out = []
    for idx, t in enumerate(texts):
        if t == "," and idx + 1 < len(texts) and texts[idx + 1] in (")", "]"):
            continue
        out.append(t)
    return out


# --------------------------------------------------------------------------
# Item derivation
# --------------------------------------------------------------------------
def find_sig_line(lines, prefix, strip=False):
    hits = []
    for i, l in enumerate(lines):
        probe = l[len(PREFIX):] if (strip and l.startswith(PREFIX)) else l
        if probe.startswith(prefix):
            hits.append(i)
    if len(hits) != 1:
        raise Fail("signature not unique (%d hits) for %r" % (len(hits), prefix))
    return hits[0]


def walk_up(lines, sig):
    start = sig
    i = sig - 1
    while i >= 0:
        s = lines[i].lstrip()
        if s.startswith("///") or s.startswith("#[") or s.startswith("#!["):
            start = i
            i -= 1
        else:
            break
    return start


def is_field_line(line):
    if not line.startswith("    ") or line.startswith("     "):
        return False
    if line[4:].startswith("#"):
        return False
    return re.match(r"^[A-Za-z_][A-Za-z0-9_]*\s*:", line[4:]) is not None


def item_range(lines, toks, prefix, kind, strip=False):
    """(start, end) 0-indexed inclusive, doc/attr-inclusive, closing detected
    by tokenizer depth."""
    sig = find_sig_line(lines, prefix, strip)
    start = walk_up(lines, sig)
    sig_line_no = sig + 1  # 1-indexed for tokenizer lines
    if kind == "static":
        d = 0
        for (ln, k, t) in toks:
            if ln < sig_line_no:
                continue
            if t == ";" and d == 0:
                return (start, ln - 1)
            if t in "{([":
                d += 1
            elif t in "})]":
                d -= 1
        raise Fail("static terminator not found")
    d = 0
    seen_open = False
    for (ln, k, t) in toks:
        if ln < sig_line_no:
            continue
        if t == "{":
            d += 1
            seen_open = True
            continue
        if t == "}":
            d -= 1
            if seen_open and d == 0:
                return (start, ln - 1)
    raise Fail("closing brace not found for %r" % prefix)


def transform_item(item, kind):
    """Independent prefix transform: the first fn/async fn/struct/static
    keyword line + struct field lines get the pub(crate) prefix."""
    out = []
    sig_done = False
    in_body = False
    nfields = 0
    for l in item:
        if not sig_done:
            if re.match(r"^(fn |async fn |struct |static )", l):
                out.append(PREFIX + l)
                sig_done = True
                if kind == "struct":
                    in_body = True
                continue
        if kind == "struct" and in_body:
            if l == "}":
                in_body = False
                out.append(l)
                continue
            if is_field_line(l):
                out.append("    " + PREFIX + l[4:])
                nfields += 1
            else:
                out.append(l)
            continue
        out.append(l)
    if not sig_done:
        raise Fail("no declaration keyword line found in item")
    return out, nfields


def strip_prefix_toks(toks):
    """Delete inserted pub ( crate ) token runs from a settings-side stream,
    counting them."""
    out = []
    removed = 0
    i = 0
    n = len(toks)
    while i < n:
        ln, k, t = toks[i]
        if (
            t == "pub"
            and i + 3 < n
            and toks[i + 1][2] == "("
            and toks[i + 2][2] == "crate"
            and toks[i + 3][2] == ")"
            and toks[i + 1][0] == ln
        ):
            i += 4
            removed += 1
            continue
        out.append((ln, k, t))
        i += 1
    return out, removed


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------
def main():
    if len(sys.argv) < 5:
        print("usage: review_verify_b.py <probe-dir> <base-sha> <head-sha> <repo-dir>")
        return 2
    probe = Path(sys.argv[1])
    base_sha = sys.argv[2]
    head_sha = sys.argv[3]
    repo = Path(sys.argv[4])
    out = []
    ok = True

    def say(s=""):
        out.append(s)
        print(s)

    say("REVIEW-SPLIT-RUST-LIBRS-001-B independent proof")
    say("base=%s head=%s" % (base_sha, head_sha))
    say("")

    # --- BLOCK 0: grounding ------------------------------------------------
    say("=== BLOCK 0 - grounding: probe copies vs git bytes (sha256) ===")
    copies = {}
    for name, sha, path in [
        ("lib_base.rs", base_sha, LIB_PATH),
        ("lib_head.rs", head_sha, LIB_PATH),
        ("settings_head.rs", head_sha, SETTINGS_PATH),
    ]:
        disk = (probe / name).read_bytes()
        gbytes = git_show(repo, sha, path)
        h_disk, h_git = sha256_bytes(disk), sha256_bytes(gbytes)
        match = h_disk == h_git
        say("  %-18s sha256=%s matches-git=%s" % (name, h_disk[:16], match))
        if not match:
            ok = False
            say("  ERROR: copy does not match git bytes")
        copies[name] = disk.decode("utf-8")
    lib_base = copies["lib_base.rs"]
    lib_head = copies["lib_head.rs"]
    settings = copies["settings_head.rs"]

    base_lines = lib_base.split("\n")
    head_lines = lib_head.split("\n")
    settings_lines = settings.split("\n")
    say("  wc -l: base=%d head=%d settings=%d (claims: 25503 / 24833 / 717)"
        % (len(base_lines) - 1, len(head_lines) - 1, len(settings_lines) - 1))
    say("")

    t0 = time.time()
    base_toks = tokenize(lib_base)
    head_toks = tokenize(lib_head)
    settings_toks = tokenize(settings)
    say("  tokenized base/head/settings in %.1fs (%d/%d/%d tokens)"
        % (time.time() - t0, len(base_toks), len(head_toks), len(settings_toks)))
    say("")

    # --- BLOCK 1: per-declaration identity ----------------------------------
    say("=== BLOCK 1 - per-declaration identity (token streams + prefix transform) ===")
    n_fns = sum(1 for _, k in ITEMS if k == "fn")
    n_structs = sum(1 for _, k in ITEMS if k == "struct")
    n_statics = sum(1 for _, k in ITEMS if k == "static")
    say("  manifest: 42 decls = %d fns + %d structs + %d statics" % (n_fns, n_structs, n_statics))
    check(n_fns == 39 and n_structs == 2 and n_statics == 1, "manifest kind counts")
    base_ranges = {}
    settings_ranges = {}
    exact_set = set()
    rewrap_set = set()
    over100 = {}
    for prefix, kind in ITEMS:
        name = item_name(prefix)
        bs, be = item_range(base_lines, base_toks, prefix, kind)
        ss, se = item_range(settings_lines, settings_toks, prefix, kind, strip=True)
        base_ranges[name] = (bs, be)
        settings_ranges[name] = (ss, se)
        base_item = base_lines[bs:be + 1]
        settings_item = settings_lines[ss:se + 1]
        transformed, nfields = transform_item(base_item, kind)
        byte_ok = transformed == settings_item
        stoks = [(ln, k, t) for (ln, k, t) in settings_toks if ss + 1 <= ln <= se + 1]
        btoks = [(ln, k, t) for (ln, k, t) in base_toks if bs + 1 <= ln <= be + 1]
        stoks_s, removed = strip_prefix_toks(stoks)
        norm_base = canonicalize([t for (ln, k, t) in btoks])
        norm_sett = canonicalize([t for (ln, k, t) in stoks_s])
        token_ok = norm_base == norm_sett
        expected_prefixes = 1 + (nfields if kind == "struct" else 0)
        prefix_count_ok = removed == expected_prefixes
        sig_idx = next(i for i, l in enumerate(base_item)
                       if re.match(r"^(fn |async fn |struct |static )", l))
        sig_len = len(PREFIX + base_item[sig_idx].rstrip())
        over100[name] = sig_len > 100
        if byte_ok:
            exact_set.add(name)
        else:
            rewrap_set.add(name)
        if not (byte_ok or token_ok):
            ok = False
            say("  ERROR: %s fails BOTH byte and token comparison" % name)
            for dline in list(difflib.unified_diff(transformed, settings_item, lineterm=""))[:30]:
                say("    " + dline)
        if not prefix_count_ok:
            ok = False
            say("  ERROR: %s prefix-run count %d != expected %d" % (name, removed, expected_prefixes))
        if not token_ok:
            ok = False
            say("  ERROR: %s token streams differ (content change, not rewrap)" % name)
            for dline in list(difflib.unified_diff(norm_base, norm_sett, lineterm=""))[:30]:
                say("    " + dline)
        if over100[name] != (name in KNOWN_REWRAPS):
            ok = False
            say("  NOTE: %s sig len with prefix = %d; >100 = %s (known-rewrap = %s)"
                % (name, sig_len, over100[name], name in KNOWN_REWRAPS))
    say("  byte-exact: %d/42; rewrap (token-identical only): %d" % (len(exact_set), len(rewrap_set)))
    say("  rewrap set: %s" % sorted(rewrap_set))
    rewrap_subset = rewrap_set <= KNOWN_REWRAPS
    say("  rewrap set within known six: %s (used %d of 6; lane claims exactly 6)"
        % (rewrap_subset, len(rewrap_set)))
    just_ok = set(n for n in over100 if over100[n]) == KNOWN_REWRAPS
    say("  >100-char sig justification holds for exactly the six: %s" % just_ok)
    if not (rewrap_subset and just_ok and len(rewrap_set) == 6):
        ok = False
    say("")

    # --- BLOCK 2: moved test -------------------------------------------------
    say("=== BLOCK 2 - moved test + stayed tests ===")
    ts_b, te_b = item_range(base_lines, base_toks, "    " + TEST_PREFIX, "fn")
    ts_s, te_s = item_range(settings_lines, settings_toks, "    " + TEST_PREFIX, "fn")
    base_test = base_lines[ts_b:te_b + 1]
    settings_test = settings_lines[ts_s:te_s + 1]
    test_exact = base_test == settings_test
    say("  moved test: base 1-indexed %d..%d, settings 1-indexed %d..%d, %d lines,"
        % (ts_b + 1, te_b + 1, ts_s + 1, te_s + 1, len(base_test)))
    say("  byte-for-byte incl. leading whitespace: %s" % test_exact)
    ok = ok and test_exact
    for label, present in [
        ("#[cfg(test)]", any(l == "#[cfg(test)]" for l in settings_lines)),
        ("mod tests {", any(l == "mod tests {" for l in settings_lines)),
        ("use super::*;", any(l == "    use super::*;" for l in settings_lines)),
    ]:
        say("  settings test-mod wrapper %-14s present=%s" % (label, present))
        ok = ok and present
    moved_present = any(TEST_PREFIX in l for l in head_lines)
    say("  moved test still present in head lib.rs: %s (want False)" % moved_present)
    ok = ok and (not moved_present)
    for name in STAYED_TESTS:
        present = any(("fn " + name + "(") in l for l in head_lines)
        say("  stayed test %-52s present in head: %s (want True)" % (name, present))
        ok = ok and present
    for name in NEIGHBOR_FNS:
        present = any(re.search(r"^(\s*)(async )?fn " + re.escape(name) + r"\(", l) for l in head_lines)
        say("  neighbour fn %-22s still defined in head: %s (want True)" % (name, present))
        ok = ok and present
    for name in NEIGHBOR_STRUCTS:
        present = any(l.startswith("struct " + name + " {") for l in head_lines)
        say("  neighbour struct %-15s still defined in head: %s (want True)" % (name, present))
        ok = ok and present
    say("")

    # --- BLOCK 3: banner block + measured pick --------------------------------
    say("=== BLOCK 3 - banner block + measured pick ===")
    title_hits = [i for i, l in enumerate(base_lines) if l == BANNER_TITLE]
    check(len(title_hits) == 1, "banner title unique")
    title_i = title_hits[0]
    sec_start = title_i - 1
    check(base_lines[sec_start] == BANNER_FIRST, "BANNER_FIRST above title")
    j = title_i + 1
    while j < len(base_lines) and not base_lines[j].startswith("// ---"):
        j += 1
    banner_end = j
    base_banner = base_lines[sec_start:banner_end + 1]
    s_title = [i for i, l in enumerate(settings_lines) if l == BANNER_TITLE]
    check(len(s_title) == 1, "settings banner title unique")
    s_start = s_title[0] - 1
    check(settings_lines[s_start] == BANNER_FIRST, "settings BANNER_FIRST")
    j = s_title[0] + 1
    while j < len(settings_lines) and not settings_lines[j].startswith("// ---"):
        j += 1
    settings_banner = settings_lines[s_start:j + 1]
    banner_exact = base_banner == settings_banner
    say("  banner block base 1-indexed %d..%d, settings 1-indexed %d..%d, byte-identical: %s"
        % (sec_start + 1, banner_end + 1, s_start + 1, j + 1, banner_exact))
    pg_hits = [i for i, l in enumerate(base_lines) if l.startswith("// PRACTICE-GATE-001:")]
    check(len(pg_hits) == 1, "PRACTICE-GATE-001 banner unique")
    sec_end = pg_hits[0] - 2
    check(base_lines[sec_end] == "", "section trailing blank")
    pick_ok = (sec_start + 1 == 1312 and sec_end + 1 == 1952 and sec_end - sec_start + 1 == 641)
    say("  measured pick: section 1-indexed %d..%d = %d lines (contract 1312-1952 = 641): %s"
        % (sec_start + 1, sec_end + 1, sec_end - sec_start + 1, pick_ok))
    inside = all(sec_start <= s and e <= sec_end for s, e in base_ranges.values())
    say("  all 42 base item ranges inside the measured section %d..%d: %s"
        % (sec_start + 1, sec_end + 1, inside))
    ok = ok and banner_exact and pick_ok and inside
    say("")

    # --- BLOCK 4: whole-file reconstruction + opcode classification -----------
    say("=== BLOCK 4 - whole-file reconstruction + opcode classification ===")
    anchor_mod = [i for i, l in enumerate(base_lines) if l == "mod scenarios;"]
    anchor_use = [i for i, l in enumerate(base_lines) if l.startswith("pub(crate) use packdata::{")]
    check(len(anchor_mod) == 1 and len(anchor_use) == 1, "glue anchors unique in base")
    check(base_lines[ts_b - 1] == "", "blank line before moved-test doc comment")
    delete_set = set(range(sec_start, sec_end + 1)) | set(range(ts_b - 1, te_b + 1))
    expected_head = []
    g1 = g2 = False
    for idx, l in enumerate(base_lines):
        if idx in delete_set:
            continue
        expected_head.append(l)
        if l == "mod scenarios;":
            expected_head.append("mod settings;")
            g1 = True
        elif l.startswith("pub(crate) use packdata::{"):
            expected_head.append("pub(crate) use settings::*;")
            g2 = True
    check(g1 and g2, "glue anchors seen during scan")
    recon_exact = expected_head == head_lines
    say("  two-pointer reconstruction head == base - deletions + glue: %s (%d vs %d split lines)"
        % (recon_exact, len(expected_head), len(head_lines)))
    if not recon_exact:
        ok = False
        for dline in list(difflib.unified_diff(expected_head, head_lines, lineterm=""))[:80]:
            say("    " + dline)
    say("  head glue counts: 'mod settings;' x%d, 'pub(crate) use settings::*;' x%d (want 1/1)"
        % (head_lines.count("mod settings;"), head_lines.count("pub(crate) use settings::*;")))
    ok = ok and head_lines.count("mod settings;") == 1 and head_lines.count("pub(crate) use settings::*;") == 1
    t1 = time.time()
    sm = difflib.SequenceMatcher(a=base_lines, b=head_lines, autojunk=False)
    ops = sm.get_opcodes()
    say("  SequenceMatcher (autojunk=False): %d opcodes (%.1fs)" % (len(ops), time.time() - t1))
    n_replace = 0
    bad_delete = []
    bad_insert = []
    deleted_covered = set()
    for tag, i1, i2, j1, j2 in ops:
        if tag == "equal":
            continue
        if tag == "delete":
            deleted_covered.update(range(i1, i2))
            if any(i not in delete_set for i in range(i1, i2)):
                bad_delete.append((i1, i2))
        elif tag == "insert":
            inserted = head_lines[j1:j2]
            ctx = base_lines[i1 - 1] if i1 > 0 else ""
            good = (
                (inserted == ["mod settings;"] and ctx == "mod scenarios;")
                or (inserted == ["pub(crate) use settings::*;"]
                    and ctx.startswith("pub(crate) use packdata::{"))
            )
            if not good:
                bad_insert.append((i1, inserted))
        elif tag == "replace":
            n_replace += 1
            say("  REPLACE opcode base %d..%d -> head %d..%d (RESIDUE):" % (i1, i2, j1, j2))
            for dline in list(difflib.unified_diff(base_lines[i1:i2], head_lines[j1:j2], lineterm=""))[:20]:
                say("    " + dline)
    say("  opcode detail (tag, base 1-indexed range, head 1-indexed range):")
    for tag, i1, i2, j1, j2 in ops:
        say("    %-7s base %d..%d head %d..%d" % (tag, i1 + 1, i2, j1 + 1, j2))
    uncovered = delete_set - deleted_covered
    say("  opcodes: replace=%d (want 0); delete-outside-expected=%d; insert-anomaly=%d"
        % (n_replace, len(bad_delete), len(bad_insert)))
    say("  deletion coverage (informational): expected %d lines, opcode-covered %d; SequenceMatcher's"
        % (len(delete_set), len(deleted_covered & delete_set)))
    say("    match over repeated '}'/blank lines is not unique - the deterministic")
    say("    two-pointer reconstruction above is the authoritative alignment check.")
    for i1, i2 in bad_delete:
        outside = [i for i in range(i1, i2) if i not in delete_set]
        say("    delete-outside opcode base %d..%d: outside lines %s"
            % (i1 + 1, i2, [(i + 1, base_lines[i][:40]) for i in outside[:5]]))
    sm_ok = (n_replace == 0 and not bad_insert)
    say("  opcode gate (zero replace, zero insert anomaly): %s" % sm_ok)
    ok = ok and recon_exact and sm_ok
    say("")

    # --- BLOCK 5: settings.rs structural accounting ----------------------------
    say("=== BLOCK 5 - settings.rs structural accounting ===")
    classified = {}
    li = 0
    while li < len(settings_lines) and settings_lines[li].startswith("//!"):
        classified[li] = "header"
        li += 1
    say("  module-doc header: %d lines (1..%d)" % (li, li))
    while li < len(settings_lines) and settings_lines[li] == "":
        classified[li] = "blank"
        li += 1
    use_lines = []
    while li < len(settings_lines) and settings_lines[li].startswith("use "):
        classified[li] = "use"
        use_lines.append(settings_lines[li])
        l = settings_lines[li].rstrip()
        li += 1
        if l.endswith("{"):
            while li < len(settings_lines):
                classified[li] = "use"
                use_lines.append(settings_lines[li])
                l2 = settings_lines[li].rstrip()
                li += 1
                if l2 == "};":
                    break
    use_text = "\n".join(use_lines)
    m = re.search(r"use crate::\{(.*?)\};", use_text, re.S)
    crate_names = set()
    if m:
        crate_names = {p.strip() for p in m.group(1).split(",") if p.strip()}
    std_names = set(re.findall(r"\{([^}]*)\}", use_text.split("use std::path::")[1])) if "use std::path::" in use_text else set()
    std_names = {p.strip() for p in list(std_names)[0].split(",")} if std_names else set()
    use_set = crate_names | std_names
    say("  use block: %d lines; crate names %d + std names %d; set == contract 13: %s"
        % (len(use_lines), len(crate_names), len(std_names), use_set == CONTRACT_USE_NAMES))
    if use_set != CONTRACT_USE_NAMES:
        ok = False
        say("    diff: missing=%s extra=%s" % (sorted(CONTRACT_USE_NAMES - use_set), sorted(use_set - CONTRACT_USE_NAMES)))
    # usage of every imported name outside the use lines
    body_text = "\n".join(l for i, l in enumerate(settings_lines) if i not in
                          {x for x, c in classified.items() if c == "use"})
    unused = [n for n in sorted(use_set)
              if not re.search(r"\b" + re.escape(n) + r"\b", body_text)]
    say("  imported names never referenced in the body (dead-import check): %s" % (unused or "none"))
    ok = ok and not unused
    # banner
    while li < len(settings_lines) and settings_lines[li] == "":
        classified[li] = "blank"
        li += 1
    check(settings_lines[li] == BANNER_FIRST, "settings banner starts after use block")
    check(li == s_start, "banner lands on the derived settings banner start (%d vs %d)" % (li, s_start))
    banner_last = None
    for x in range(s_start + 1, len(settings_lines)):
        if settings_lines[x].startswith("// ---"):
            banner_last = x
            break
    check(banner_last is not None, "settings banner closing line")
    for x in range(s_start, banner_last + 1):
        classified[x] = "banner"
    li = banner_last + 1
    while li < len(settings_lines) and settings_lines[li] == "":
        classified[li] = "blank"
        li += 1
    # declaration ranges + gaps
    decl_sorted = sorted(settings_ranges.items(), key=lambda kv: kv[1][0])
    base_order = [n for n, _ in sorted(base_ranges.items(), key=lambda kv: kv[1][0])]
    settings_order = [n for n, _ in decl_sorted]
    order_ok = base_order == settings_order
    say("  declaration order: settings file == base lib.rs (ground truth, both derived): %s" % order_ok)
    manifest_ok = [item_name(p) for p, _ in ITEMS] == base_order
    say("  ITEMS manifest transcription == base order: %s" % manifest_ok)
    if not order_ok:
        for a, b in zip(settings_order, base_order):
            if a != b:
                say("    first mismatch: settings=%s base=%s" % (a, b))
                break
    ok = ok and order_ok
    check(li == decl_sorted[0][1][0],
          "blank run after banner lands on first declaration (%d vs %d)" % (li, decl_sorted[0][1][0]))
    prev_end = None
    gaps_ok = True
    for name, (ss, se) in decl_sorted:
        if prev_end is not None:
            gap = settings_lines[prev_end + 1:ss]
            if gap != [""]:
                gaps_ok = False
                say("    gap before %s is %r (want exactly one blank)" % (name, gap[:3]))
            for x in range(prev_end + 1, ss):
                classified[x] = "blank"
        for x in range(ss, se + 1):
            classified[x] = "decl"
        prev_end = se
    say("  declaration region: 42 ranges, single-blank separators: %s" % gaps_ok)
    ok = ok and gaps_ok
    # tail: blank + wrapper + blank + test + final }
    li = prev_end + 1
    tail_expect = []
    while li < len(settings_lines) and settings_lines[li] == "":
        classified[li] = "blank"
        li += 1
    check(settings_lines[li] == "#[cfg(test)]", "tail: #[cfg(test)]")
    classified[li] = "wrapper"
    li += 1
    check(settings_lines[li] == "mod tests {", "tail: mod tests {")
    classified[li] = "wrapper"
    li += 1
    check(settings_lines[li] == "    use super::*;", "tail: use super::*;")
    classified[li] = "wrapper"
    li += 1
    while li < len(settings_lines) and settings_lines[li] == "":
        classified[li] = "blank"
        li += 1
    check(li == ts_s, "tail: blank lands exactly on the moved-test start (%d vs %d)" % (li, ts_s))
    for x in range(ts_s, te_s + 1):
        classified[x] = "test"
    li = te_s + 1
    while li < len(settings_lines) and settings_lines[li] == "":
        classified[li] = "blank"
        li += 1
    check(li < len(settings_lines) and settings_lines[li] == "}", "tail: final closing brace")
    classified[li] = "wrapper"
    li += 1
    while li < len(settings_lines) and settings_lines[li] == "":
        classified[li] = "blank"
        li += 1
    unclassified = [i for i in range(len(settings_lines)) if i not in classified]
    say("  forward classification: %d lines, unclassified=%d (header/use/banner/decl/test/blank/wrapper)"
        % (len(settings_lines), len(unclassified)))
    for i in unclassified[:20]:
        say("    UNCLASSIFIED line %d: %r" % (i + 1, settings_lines[i][:70]))
    ok = ok and not unclassified
    say("")

    # --- BLOCK 6: command table ------------------------------------------------
    say("=== BLOCK 6 - command table + name lists ===")

    def span_bounds(lines):
        starts = [i for i, l in enumerate(lines) if l == "macro_rules! lts_command_table {"]
        ends = [i for i, l in enumerate(lines)
                if "SERVE_COMMAND_NAMES: &[&str] = lts_command_table!(emit_serve_command_names;);" in l]
        check(len(starts) == 1 and len(ends) == 1, "command-span anchors unique")
        return starts[0], ends[0]

    bs, be = span_bounds(base_lines)
    hs, he = span_bounds(head_lines)
    say("  span base 1-indexed %d..%d = %d lines; head %d..%d = %d lines (claimed 169): %s"
        % (bs + 1, be + 1, be - bs + 1, hs + 1, he + 1, he - hs + 1, be - bs + 1 == 169))
    span_exact = base_lines[bs:be + 1] == head_lines[hs:he + 1]
    say("  span byte-identical base vs head: %s" % span_exact)
    ok = ok and span_exact and (be - bs + 1 == 169)

    def desktop_only_ids(lines):
        wi = [i for i, l in enumerate(lines) if l.startswith("fn wire_commands(")]
        check(len(wi) == 1, "wire_commands unique")
        region = "\n".join(lines[wi[0]:wi[0] + 20])
        toks = tokenize(region)
        texts = [t for (_, _, t) in toks]
        ei = texts.index("emit_generate_handler")
        check(texts[ei + 1] == ";", "emit_generate_handler; anchor")
        ids = []
        k = ei + 2
        while texts[k] != ")":
            if texts[k] != ",":
                ids.append(texts[k])
            k += 1
        return ids

    def shared_ids(lines):
        mi = [i for i, l in enumerate(lines) if l == "macro_rules! lts_command_table {"]
        check(len(mi) == 1, "macro unique")
        marker = None
        for i in range(mi[0], mi[0] + 10):
            if lines[i].strip() == "$($desktop_only,)*":
                marker = i
                break
        check(marker is not None, "shared-list marker")
        toks = tokenize("\n".join(lines[marker + 1:marker + 250]))
        ids = []
        for (_, _, t) in toks:
            if t == ")":
                break
            if t != ",":
                ids.append(t)
        return ids

    bd, hd = desktop_only_ids(base_lines), desktop_only_ids(head_lines)
    bsh, hsh = shared_ids(base_lines), shared_ids(head_lines)
    say("  desktop-only list (token-scanned): %d idents base, %d head, ordered-equal: %s"
        % (len(bd), len(hd), bd == hd))
    say("    %s" % (bd,))
    say("  shared list (token-scanned): %d idents base, %d head, ordered-equal: %s"
        % (len(bsh), len(hsh), bsh == hsh))
    say("    first/last: %s ... %s" % (bsh[:3], bsh[-3:]))
    ok = ok and bd == hd and bsh == hsh and len(bd) == 5 and len(bsh) == 111

    def tauri_cmd_count(lines):
        return sum(1 for l in lines if "#[tauri::command" in l)

    cb, ch, cs = tauri_cmd_count(base_lines), tauri_cmd_count(head_lines), tauri_cmd_count(settings_lines)
    in_section = tauri_cmd_count(base_lines[sec_start:sec_end + 1])
    say("  #[tauri::command] counts: base=%d head=%d settings=%d; conserved base==head+settings: %s"
        % (cb, ch, cs, cb == ch + cs))
    say("  tauri::command attrs inside the carved section: %d" % in_section)
    ok = ok and cb == ch + cs
    say("")

    # --- BLOCK 7: wiring / forced-rewrite census --------------------------------
    say("=== BLOCK 7 - wiring / forced-rewrite census ===")
    wh = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"],
                        capture_output=True, text=True, check=True).stdout.strip()
    hh_full = subprocess.run(["git", "-C", str(repo), "rev-parse", head_sha],
                             capture_output=True, text=True, check=True).stdout.strip()
    say("  worktree HEAD == head commit: %s (%s)" % (wh == hh_full, wh[:8]))
    ok = ok and wh == hh_full
    hits = [(i + 1, l) for i, l in enumerate(head_lines) if re.search(r"\bsettings\b", l)]
    say("  head lib.rs lines matching \\bsettings\\b: %d" % len(hits))
    for ln, l in hits:
        say("    %d: %s" % (ln, l.strip()[:80]))
    glue_lines = {"mod settings;", "pub(crate) use settings::*;"}
    non_glue = []
    code_refs = []
    for ln, l in hits:
        s = l.strip()
        if s in glue_lines:
            continue
        if s.startswith("//") or s.startswith("/*"):
            non_glue.append((ln, s))
        else:
            code_refs.append((ln, l))
    say("  non-glue \\bsettings\\b comment lines (allowed, enumerated): %d" % len(non_glue))
    for ln, s in non_glue:
        say("    %d: %s" % (ln, s[:80]))
    say("  non-glue \\bsettings\\b CODE lines (each must be a pre-existing base line,")
    say("    e.g. a local variable named 'settings' - not a reference to the module): %d" % len(code_refs))
    foreign = []
    for ln, l in code_refs:
        pre = l in base_lines
        say("    %d: %s  (pre-existing in base: %s)" % (ln, l.strip()[:70], pre))
        if not pre:
            foreign.append((ln, l))
    ok = ok and not foreign
    for pat in ["settings::", "crate::settings"]:
        r = subprocess.run(["git", "-C", str(repo), "grep", "-n", "--fixed-strings", pat, hh_full, "--", "*.rs"],
                           capture_output=True, text=True)
        all_hits = [x for x in r.stdout.splitlines() if x.strip()]
        non_glue_hits = [x for x in all_hits if "pub(crate) use settings::*;" not in x]
        say("  repo-wide git grep %r at %s: %d hits, %d excluding the glue re-export line"
            % (pat, hh_full[:8], len(all_hits), len(non_glue_hits)))
        for x in non_glue_hits[:10]:
            say("    %s" % x[:100])
        ok = ok and not non_glue_hits
    say("  forced-rewrite families: 0 - whole-file reconstruction is byte-exact (zero lib.rs bytes")
    say("  changed outside the carve) and zero settings:: paths exist (zero call-style rewrites);")
    say("  old-new pairs quoted: none exist.")
    say("")

    # --- BLOCK 8: census --------------------------------------------------------
    say("=== BLOCK 8 - test census ===")

    def mod_tests_region(lines, toks):
        hits = [i for i, l in enumerate(lines) if l == "mod tests {"]
        check(len(hits) == 1, "mod tests unique")
        start = hits[0]
        ln0 = start + 1
        d = 0
        seen = False
        for (ln, k, t) in toks:
            if ln < ln0:
                continue
            if t == "{":
                d += 1
                seen = True
                continue
            if t == "}":
                d -= 1
                if seen and d == 0:
                    return start, ln - 1
        raise Fail("mod tests closing not found")

    ms_b, me_b = mod_tests_region(base_lines, base_toks)
    ms_h, me_h = mod_tests_region(head_lines, head_toks)
    ms_s, me_s = mod_tests_region(settings_lines, settings_toks)
    cnt_b = sum(1 for l in base_lines[ms_b:me_b + 1] if FLAT_FN_RE.match(l))
    cnt_h = sum(1 for l in head_lines[ms_h:me_h + 1] if FLAT_FN_RE.match(l))
    cnt_s = sum(1 for l in settings_lines[ms_s:me_s + 1] if FLAT_FN_RE.match(l))
    say("  mod-tests flat fns: base=%d (1-indexed %d..%d), head=%d, settings=%d"
        % (cnt_b, ms_b + 1, me_b + 1, cnt_h, cnt_s))
    say("  notes anchor (228 flat test fns at base): %s; conservation head==base-1: %s; settings==1: %s"
        % (cnt_b == 228, cnt_h == cnt_b - 1, cnt_s == 1))
    ok = ok and (cnt_h == cnt_b - 1) and cnt_s == 1
    moved_names = [item_name(p) for p, _ in ITEMS]
    fn_starts = [i for i in range(ms_h, me_h + 1) if FLAT_FN_RE.match(head_lines[i])]

    def enclosing(i):
        prev = [s for s in fn_starts if s <= i]
        return head_lines[prev[-1]].strip() if prev else "<none>"

    refs = {}
    for i in range(ms_h, me_h + 1):
        l = head_lines[i]
        for name in moved_names:
            if re.search(r"\b" + re.escape(name) + r"\b", l):
                refs.setdefault(enclosing(i), set()).add(name)
    say("  head mod-tests fns referencing moved names: %d" % len(refs))
    for fn, names in sorted(refs.items()):
        say("    %-60s -> %s" % (fn[:60], sorted(names)))
    stayed_present = [t for t in STAYED_TESTS if any(t in fn for fn in refs)]
    say("  named stayers among them: %s (a stayer may stay for fixture coupling without naming a moved fn)"
        % stayed_present)
    say("")

    # --- BLOCK 9: negative control ------------------------------------------------
    say("=== BLOCK 9 - negative control (the proof is not vacuous) ===")
    anchor1 = "outside the app data directory"
    k1 = settings.rfind(anchor1)  # last occurrence = the moved test's copy
    check(k1 >= 0, "corruption-1 anchor")
    corrupt1 = settings[:k1] + anchor1 + "X" + settings[k1 + len(anchor1):]
    check(corrupt1 != settings, "corruption 1 applied")
    c1_lines = corrupt1.split("\n")
    c1_toks = tokenize(corrupt1)
    cs1, ce1 = item_range(c1_lines, c1_toks, "    " + TEST_PREFIX, "fn")
    det1 = c1_lines[cs1:ce1 + 1] != base_test
    say("  string-literal byte corruption inside the moved test DETECTED: %s (want True)" % det1)
    ok = ok and det1
    anchor2 = "let goals = std::sync::Arc::new(goals);"
    k2 = settings.rfind(anchor2)
    if k2 < 0:
        say("  SKIP: corruption-2 anchor not present (non-fatal)")
    else:
        corrupt2 = settings[:k2] + "let goals = std::sync::Arc::new(goalsX);" + settings[k2 + len(anchor2):]
        c2_lines = corrupt2.split("\n")
        c2_toks = tokenize(corrupt2)
        cs2, ce2 = item_range(c2_lines, c2_toks, "fn pack_goals(", "fn", strip=True)
        s2_lines = c2_lines[cs2:ce2 + 1]
        s2_toks = [(ln, k, t) for (ln, k, t) in c2_toks if cs2 + 1 <= ln <= ce2 + 1]
        s2s, _ = strip_prefix_toks(s2_toks)
        bs2, be2 = base_ranges["pack_goals"]
        b2_toks = [(ln, k, t) for (ln, k, t) in base_toks if bs2 + 1 <= ln <= be2 + 1]
        det2 = canonicalize([t for (_, _, t) in b2_toks]) != canonicalize([t for (_, _, t) in s2s])
        say("  identifier corruption inside a carved fn body DETECTED: %s (want True)" % det2)
        ok = ok and det2
    say("")

    say("RESULT: " + ("PURE MOVE INDEPENDENTLY RE-DERIVED" if ok else "MISMATCH"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())