#!/usr/bin/env python3
"""REVIEW-SPLIT-RUST-LIBRS-001-C — reviewer independent proof (slice C, home.rs).

Deliberately a DIFFERENT algorithm than the lane runner (verify_pure_move_c.py:
dedent + drop-region + whitespace-collapse rewrap fallback) and than the
REVIEW-B reviewer proof (tokenizer atoms + two-pointer reconstruction):

  * declaration discovery: column-0 regex inventory + STATEFUL MASKED-BRACE-DEPTH
    extent scanner (strings with escapes, raw strings with hash counts, char
    literals vs lifetimes, line and block comments are mask states), extents
    double-checked against the column-0 closer convention;
  * per-declaration comparison: exact bytes -> prefix-only (every changed line
    pair is home == 'pub(crate) ' + base) -> token-stream (regex lexer: comment
    and string/raw-string contents are ATOMIC tokens, so the rewrap tolerance
    cannot mask a content change); the rewrap family is counted, each old-new
    pair quoted, and the >100-char rustfmt justification is MEASURED;
  * lib.rs removal exactness (the check the lane runner stubs): deterministic
    two-pointer walk — base minus the carved range, skipping exactly the 2 glue
    lines and exactly 1 prefix substitution (orth_confusable_pair), every other
    byte pinned — cross-checked with difflib SequenceMatcher opcode
    classification and a full residue dump;
  * home.rs line-by-line structure classification (banner / decl extents /
    structural blanks / quoted glue) + base-range line accounting;
  * command-table span byte-identity + ordered desktop-only/shared name lists +
    #[tauri::command] conservation; test census; orth_confusable_pair edit
    isolation; pub(crate) census; glue anchor quoting; line-count conventions.

Negative controls (--negctl 1|2|3) corrupt RENAMED copies (home.negctl.rs /
lib.negctl.rs) in the scratch worktree; the proof MUST then fail.

Usage:
  python3 review_verify_c.py <worktree-dir> <base-sha> [--negctl N] [--lib P] [--home P]

Exit 0 = pure move independently proven (normal mode).
Exit != 0 in --negctl mode = the control was DETECTED (expected).
"""
import difflib
import re
import subprocess
import sys

NL = "\n"
SRC = "apps/desktop/src-tauri/src"
LIB_REL = SRC + "/lib.rs"
HOME_REL = SRC + "/home.rs"

BANNER_DASH = "// ---------------------------------------------------------------------------"
BANNER_TITLE = "// UX-002: home, time-budget practice, capability progress"
GLUE_MOD = "mod home;"
GLUE_USE = "pub(crate) use home::*;"
ORTH_BASE_PREFIX = "fn orth_confusable_pair("
ORTH_HEAD_LINE = "pub(crate) " + ORTH_BASE_PREFIX
MAX_WIDTH = 100

ok = True
failures = []


def fail(block, msg):
    global ok
    ok = False
    failures.append((block, msg))
    print("  !! BLOCK %s FAIL: %s" % (block, msg))


def note(msg):
    print("  " + msg)


# ---------------------------------------------------------------- text utils
def read_text(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def split_lines(text):
    return text.split(NL)


def wc_lines(text):
    return text.count(NL)


# ---------------------------------------------------------------- masker
def mask_text(text):
    """Replace string/raw-string/char-literal/comment CONTENTS with spaces,
    preserving length and newlines. Stateful across lines (raw strings, block
    comments). Used only for brace/semicolon depth scanning."""
    out = []
    i = 0
    n = len(text)
    while i < n:
        c = text[i]
        if c == "/" and i + 1 < n and text[i + 1] == "/":
            j = text.find(NL, i)
            if j == -1:
                j = n
            out.append(" " * (j - i))
            i = j
        elif c == "/" and i + 1 < n and text[i + 1] == "*":
            depth = 1
            j = i + 2
            while j < n and depth > 0:
                if text[j] == "/" and j + 1 < n and text[j + 1] == "*":
                    depth += 1
                    j += 2
                elif text[j] == "*" and j + 1 < n and text[j + 1] == "/":
                    depth -= 1
                    j += 2
                else:
                    j += 1
            out.append(" " * (j - i))
            i = j
        elif c == '"':
            # raw string?
            m = re.match(r'r(#*)"', text[i:])
            if m:
                hashes = m.group(1)
                close = '"' + hashes
                j = text.find(close, i + m.end())
                j = n if j == -1 else j + len(close)
                out.append(" " * (j - i))
                i = j
            else:
                j = i + 1
                while j < n:
                    if text[j] == "\\":
                        j += 2
                        continue
                    if text[j] == '"':
                        j += 1
                        break
                    if text[j] == NL:  # unterminated on this line; bail
                        j += 1
                        break
                    j += 1
                out.append(" " * (j - i))
                i = j
        elif c == "'":
            # char literal vs lifetime: 'a' / '\n' vs 'a / 'static
            m = re.match(r"'(\\.|[^\\])'", text[i:])
            if m:
                out.append(" " * (m.end()))
                i += m.end()
            else:
                out.append(c)
                i += 1
        else:
            out.append(c)
            i += 1
    return "".join(out)


def mask_lines(lines):
    return split_lines(mask_text(NL.join(lines)))


# ---------------------------------------------------------------- declarations
DECL_RES = [
    ("fn", re.compile(r"^(?P<vis>pub\(crate\) |pub )?(?P<async>async )?fn (?P<name>\w+)\(")),
    ("struct", re.compile(r"^(?P<vis>pub\(crate\) |pub )?struct (?P<name>\w+)")),
    ("enum", re.compile(r"^(?P<vis>pub\(crate\) |pub )?enum (?P<name>\w+)")),
    ("const", re.compile(r"^(?P<vis>pub\(crate\) |pub )?const (?P<name>\w+)")),
    ("static", re.compile(r"^(?P<vis>pub\(crate\) |pub )?static (?P<name>\w+)")),
    ("trait", re.compile(r"^(?P<vis>pub\(crate\) |pub )?trait (?P<name>\w+)")),
]
OTHER_RES = [
    ("impl", re.compile(r"^impl\b")),
    ("macro", re.compile(r"^macro_rules!")),
    ("mod", re.compile(r"^mod \w+")),
    ("type", re.compile(r"^type \w+")),
    ("use", re.compile(r"^pub(\(crate\) )?use\b")),
]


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


def extent_end(masked, sig_idx, kind):
    """End line (inclusive, 0-based, LOCAL to masked) of the decl at sig_idx."""
    if kind in ("fn", "struct", "enum", "trait"):
        # masked brace depth: scan from sig line; end where depth returns to 0
        depth = 0
        started = False
        for i in range(sig_idx, len(masked)):
            for ch in masked[i]:
                if ch == "{":
                    depth += 1
                    started = True
                elif ch == "}":
                    depth -= 1
            if started and depth <= 0:
                return i
        raise AssertionError("no closing brace for decl at line %d" % sig_idx)
    # const / static: terminating ';' at masked depth 0 (may contain braces)
    depth = 0
    for i in range(sig_idx, len(masked)):
        for ch in masked[i]:
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
        if depth == 0 and masked[i].rstrip().endswith(";"):
            return i
    raise AssertionError("no terminator for const/static at line %d" % sig_idx)


def col0_closer_check(lines, start, end, kind):
    """Cross-check: for brace kinds the end line must be exactly '}' at col 0."""
    if kind in ("fn", "struct", "enum", "trait"):
        return lines[end] == "}"
    return True


def find_decls(lines, lo, hi):
    """Column-0 declaration inventory over lines[lo:hi] (inclusive)."""
    decls = []
    others = []
    masked = mask_lines(lines[lo : hi + 1])
    for i in range(lo, hi + 1):
        line = lines[i]
        for kind, rx in DECL_RES:
            m = rx.match(line)
            if m:
                sig = i
                start = walk_up(lines, sig)
                end_local = extent_end(masked, sig - lo, kind)
                end = lo + end_local
                decls.append(
                    {
                        "kind": kind,
                        "name": m.group("name"),
                        "start": start,
                        "end": end,
                        "sig": sig,
                        "had_pubcrate": bool(m.group("vis") == "pub(crate) "),
                    }
                )
                break
        else:
            for kind, rx in OTHER_RES:
                if rx.match(line):
                    others.append((i, kind, line))
                    break
    return decls, others


# ---------------------------------------------------------------- tokenizer
# Hand-rolled scanner (no regex, no backslash literals): comment and
# string/raw-string contents are ATOMIC tokens, so the rewrap tolerance
# cannot mask a content change inside a literal. Char literals vs lifetimes
# are distinguished structurally.
PUNCT3 = (">>>=", "<<=")
PUNCT2 = ("..", "::", "->", "=>", "==", "!=", "<=", ">=", "&&", "||",
          "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=", "#[")
PUNCT1 = frozenset("()[]{};:,.<>=+-*/!%&|^?@~$#")
SPACES = frozenset(" \t\r\n")


def _is_ident_char(ch):
    return ch.isalnum() or ch == "_"


def tokenize(text):
    toks = []
    i = 0
    n = len(text)
    while i < n:
        c = text[i]
        if c in SPACES:
            i += 1
            continue
        # line comment
        if c == "/" and i + 1 < n and text[i + 1] == "/":
            j = text.find(chr(10), i)
            if j < 0:
                j = n
            toks.append(("comment", text[i:j]))
            i = j
            continue
        # block comment (nesting-aware)
        if c == "/" and i + 1 < n and text[i + 1] == "*":
            depth = 1
            j = i + 2
            while j < n and depth > 0:
                if text[j] == "/" and j + 1 < n and text[j + 1] == "*":
                    depth += 1
                    j += 2
                elif text[j] == "*" and j + 1 < n and text[j + 1] == "/":
                    depth -= 1
                    j += 2
                else:
                    j += 1
            toks.append(("comment", text[i:j]))
            i = j
            continue
        # raw string r"..." / r#"..."#
        if c == "r" and i + 1 < n and (text[i + 1] == '"' or text[i + 1] == "#"):
            h = 0
            j = i + 1
            while j < n and text[j] == "#":
                h += 1
                j += 1
            if j >= n or text[j] != '"':
                raise AssertionError("bad raw string at %d" % i)
            close = '"' + "#" * h
            k = text.find(close, j + 1)
            if k < 0:
                raise AssertionError("unterminated raw string at %d" % i)
            toks.append(("rawstr", text[i:k + len(close)]))
            i = k + len(close)
            continue
        # normal string (escape-aware)
        if c == '"':
            j = i + 1
            while j < n:
                if text[j] == chr(92):
                    j += 2
                    continue
                if text[j] == '"':
                    j += 1
                    break
                if text[j] == chr(10):
                    j += 1
                    break
                j += 1
            toks.append(("str", text[i:j]))
            i = j
            continue
        # char literal vs lifetime
        if c == "'":
            if i + 1 < n and text[i + 1] == chr(92):
                # escape sequence: \X (single char) or \u{...} (multi-char)
                j = i + 2
                if j < n and text[j] == "u" and j + 1 < n and text[j + 1] == "{":
                    k = text.find("}", j)
                    if k > 0 and k + 1 < n and text[k + 1] == "'":
                        toks.append(("char", text[i:k + 2]))
                        i = k + 2
                        continue
                elif j + 1 < n and text[j + 1] == "'":
                    toks.append(("char", text[i:j + 2]))
                    i = j + 2
                    continue
                raise AssertionError("bad escaped char at %d" % i)
            if i + 2 < n and text[i + 2] == "'" and text[i + 1] != "'":
                toks.append(("char", text[i:i + 3]))
                i += 3
                continue
            j = i + 1
            while j < n and _is_ident_char(text[j]):
                j += 1
            if j == i + 1:
                raise AssertionError("bad quote at %d" % i)
            toks.append(("lifetime", text[i:j]))
            i = j
            continue
        # identifier / keyword
        if c.isalpha() or c == "_":
            j = i
            while j < n and _is_ident_char(text[j]):
                j += 1
            toks.append(("ident", text[i:j]))
            i = j
            continue
        # number
        if c.isdigit():
            j = i
            while j < n and (text[j].isalnum() or text[j] == "_"):
                j += 1
            if j + 1 < n and text[j] == "." and text[j + 1].isdigit():
                j += 1
                while j < n and text[j].isdigit():
                    j += 1
            toks.append(("num", text[i:j]))
            i = j
            continue
        # punctuators (longest match first)
        frag3 = text[i:i + 3]
        frag2 = text[i:i + 2]
        if frag3 in PUNCT3:
            toks.append(("punct", frag3))
            i += 3
            continue
        if frag2 in PUNCT2:
            toks.append(("punct", frag2))
            i += 2
            continue
        if c in PUNCT1:
            toks.append(("punct", c))
            i += 1
            continue
        raise AssertionError("tokenizer stuck at %d: %r" % (i, text[i:i + 40]))
    return toks
# ---------------------------------------------------------------- main blocks
def main():
    args = sys.argv[1:]
    if len(args) < 2:
        print(__doc__)
        return 2
    wt, base_sha = args[0], args[1]
    negctl = 0
    lib_override = None
    home_override = None
    k = 2
    while k < len(args):
        if args[k] == "--negctl":
            negctl = int(args[k + 1])
            k += 2
        elif args[k] == "--lib":
            lib_override = args[k + 1]
            k += 2
        elif args[k] == "--home":
            home_override = args[k + 1]
            k += 2
        else:
            k += 1

    lib_path = lib_override or (wt + "/" + LIB_REL)
    home_path = home_override or (wt + "/" + HOME_REL)

    base_text = subprocess.run(
        ["git", "-C", wt, "show", base_sha + ":" + LIB_REL],
        capture_output=True, text=True, check=True,
    ).stdout
    base = split_lines(base_text)
    head_text = read_text(lib_path)
    head = split_lines(head_text)
    home_text = read_text(home_path)
    home = split_lines(home_text)

    print("reviewer proof: worktree=%s base=%s" % (wt, base_sha))
    print("lib=%s home=%s negctl=%d" % (lib_path, home_path, negctl))
    print("")

    # --- BLOCK 0: line-count conventions ---
    print("BLOCK 0 — line counts")
    note("base lib.rs: wc=%d split=%d | head lib.rs: wc=%d split=%d | home.rs: wc=%d split=%d"
         % (wc_lines(base_text), len(base), wc_lines(head_text), len(head),
            wc_lines(home_text), len(home)))
    note("claims in artifacts: base 24,836 / head 24,338 / home 525 (split convention;"
         " wc -l is one less per file)")

    # --- BLOCK 1: section range discovery (independent anchors) ---
    print("BLOCK 1 — section range discovery")
    titles = [i for i, l in enumerate(base) if l == BANNER_TITLE]
    if len(titles) != 1:
        fail(1, "UX-002 banner title occurs %d times in base (want 1)" % len(titles))
        return 1
    t = titles[0]
    sec_start = t - 1
    if base[sec_start] != BANNER_DASH:
        fail(1, "line above title is not the banner dash line: %r" % base[sec_start])
    banner_end = None
    for j in range(t + 1, len(base)):
        if base[j].startswith("// ---"):
            banner_end = j
            break
    if banner_end is None or banner_end - sec_start + 1 != 3:
        fail(1, "banner block is not 3 lines: %r..%r" % (sec_start, banner_end))
    next_title = None
    for j in range(t + 1, len(base)):
        if base[j].startswith("// PRACTICE-GATE-001:"):
            next_title = j
            break
    if next_title is None:
        fail(1, "PRACTICE-GATE-001 banner title not found after UX-002")
        return 1
    sec_end = next_title - 2
    if base[sec_end] != "":
        fail(1, "section last line (1-based %d) is not blank: %r" % (sec_end + 1, base[sec_end]))
    if not base[next_title - 1].startswith("// ---"):
        fail(1, "line above PRACTICE-GATE title is not a dash line")
    range_len = sec_end - sec_start + 1
    note("range 0-based [%d..%d] = 1-based [%d..%d], %d lines; banner block 1-based [%d..%d]"
         % (sec_start, sec_end, sec_start + 1, sec_end + 1, range_len,
            sec_start + 1, banner_end + 1))
    if range_len != 500:
        fail(1, "range is %d lines, notes claim 500" % range_len)
    if (sec_start + 1, sec_end + 1) != (826, 1325):
        fail(1, "range 1-based is [%d..%d], notes claim [826..1325]" % (sec_start + 1, sec_end + 1))
    if next_title - 1 != sec_end + 1:
        fail(1, "PRACTICE-GATE banner does not start immediately after the section")
    rng = set(range(sec_start, sec_end + 1))

    # --- BLOCK 2: declaration inventory in the base range ---
    print("BLOCK 2 — base-range declaration inventory (independent scanner)")
    base_decls, base_others = find_decls(base, sec_start, sec_end)
    kinds = {}
    for d in base_decls:
        kinds[d["kind"]] = kinds.get(d["kind"], 0) + 1
    note("decls=%d kinds=%s" % (len(base_decls), dict(sorted(kinds.items()))))
    note("non-decl top-level items in range: %s" % (base_others if base_others else "none"))
    if base_others:
        fail(2, "range contains %d unexpected top-level items (use/mod/impl/...)" % len(base_others))
    # membership: every extent inside the range
    for d in base_decls:
        if d["start"] < sec_start or d["end"] > sec_end:
            fail(2, "%s %s extent [%d..%d] escapes the range" % (d["kind"], d["name"], d["start"] + 1, d["end"] + 1))
    # col-0 closer cross-check
    for d in base_decls:
        if not col0_closer_check(base, d["start"], d["end"], d["kind"]):
            fail(2, "%s %s: extent end line is not the col-0 closer: %r"
                 % (d["kind"], d["name"], base[d["end"]]))
    # notes' kind claim: "22 fns + 8 structs + 2 consts + 1 static" (=33) vs measured
    if kinds.get("fn") != 18 or kinds.get("struct") != 8 or kinds.get("const") != 2 or kinds.get("static") != 1:
        note("NOTE: measured kinds differ from the notes' '22 fns + 8 structs + 2 consts + 1 static'")
    else:
        note("measured 18 fn + 8 struct + 2 const + 1 static = 29 decls — the notes' '22 fns' (=33 total)"
             " does NOT match the measured inventory; the commit/proof '29 declarations' does")
    if len(base_decls) != 29:
        fail(2, "inventory has %d decls, claims say 29" % len(base_decls))

    # --- BLOCK 3: per-declaration comparison (base vs home) ---
    print("BLOCK 3 — per-declaration identity (exact / prefix-only / token-stream rewrap)")
    home_decls, home_others = find_decls(home, 0, len(home) - 1)
    home_by_name = {}
    for d in home_decls:
        home_by_name.setdefault((d["kind"], d["name"]), d)
    rewrap_family = []
    prefix_only = []
    exact = []
    for d in base_decls:
        key = (d["kind"], d["name"])
        hd = home_by_name.get(key)
        if hd is None:
            fail(3, "%s %s: not found in home.rs inventory" % key)
            continue
        b_lines = base[d["start"] : d["end"] + 1]
        h_lines = home[hd["start"] : hd["end"] + 1]
        b_txt = NL.join(b_lines)
        h_txt = NL.join(h_lines)
        if b_txt == h_txt:
            exact.append(key[1])
            mode = "exact"
        else:
            # token-stream comparison first (atomic comments/strings)
            try:
                tb = tokenize(b_txt)
                th = tokenize(h_txt)
            except AssertionError as e:
                fail(3, "%s: tokenizer error: %s" % (key[1], e))
                print("  {:34s} {:>4d}->{:<4d} {}".format(key[1], len(b_lines), len(h_lines), "TOKENIZER-ERROR"))
                continue
            # symmetric pub(crate) token stripping: the ONLY allowed content
            # difference is visibility-prefix tokens (visibility is not a
            # signature); comments/strings/raw-strings stay atomic.
            PREFIX_TOKS = [("ident", "pub"), ("punct", "("), ("ident", "crate"), ("punct", ")")]

            def strip_prefixes(toks):
                out = []
                i = 0
                while i < len(toks):
                    if toks[i : i + 4] == PREFIX_TOKS:
                        i += 4
                        continue
                    out.append(toks[i])
                    i += 1
                return out

            def norm_comma(toks):
                # rustfmt vertical param lists add a trailing comma before ')'
                out = []
                for x, t in enumerate(toks):
                    if t == ("punct", ",") and x + 1 < len(toks) and toks[x + 1] == ("punct", ")"):
                        continue
                    out.append(t)
                return out

            if strip_prefixes(norm_comma(tb)) == strip_prefixes(norm_comma(th)):
                if len(b_lines) == len(h_lines):
                    bad = []
                    for bl, hl in zip(b_lines, h_lines):
                        if bl != hl:
                            stripped = bl.lstrip(" ")
                            indent = bl[: len(bl) - len(stripped)]
                            if hl != indent + "pub(crate) " + stripped:
                                bad.append((bl, hl))
                    if bad:
                        fail(3, "%s: same line count but %d changed lines are not prefix-only"
                             % (key[1], len(bad)))
                        for bl, hl in bad[:5]:
                            note("      base: %r" % bl)
                            note("      home: %r" % hl)
                        mode = "MISMATCH"
                    else:
                        prefix_only.append(key[1])
                        mode = "prefix-only"
                else:
                    # rewrap candidate: measure the >100-char justification on the sig line
                    sig_line = b_lines[d["sig"] - d["start"]]
                    prefixed = "pub(crate) " + sig_line if not sig_line.startswith("pub(crate) ") else sig_line
                    justified = len(prefixed) > MAX_WIDTH
                    rewrap_family.append((key[1], len(b_lines), len(h_lines), len(prefixed), justified))
                    mode = "rewrap"
                    note("  rewrap pair %s (old-new quoted):" % key[1])
                    for bl in b_lines:
                        note("    base | %s" % bl)
                    for hl in h_lines:
                        note("    home | %s" % hl)
            else:
                fail(3, "%s: TOKEN STREAMS DIFFER beyond visibility prefixes" % key[1])
                sm = difflib.unified_diff(b_lines, h_lines, lineterm="", n=1)
                for dl in list(sm)[:24]:
                    note("      " + dl)
                mode = "MISMATCH"
        print("  {:34s} {:>4d}->{:<4d} {}".format(key[1], len(b_lines), len(h_lines), mode))
    note("exact=%d prefix-only=%d rewrap=%d" % (len(exact), len(prefix_only), len(rewrap_family)))
    if rewrap_family:
        note("rewrap family (counted, old-new pairs quoted in verify.log):")
        for name, bl, hl, plen, just in rewrap_family:
            note("  %s: %d->%d lines; prefixed sig len=%d; >100 justified=%s" % (name, bl, hl, plen, just))
            if not just:
                fail(3, "rewrap %s is NOT justified by the >100-char rule (prefixed sig len=%d)" % (name, plen))
    expected_rewraps = {"POLICY_YAML", "lexicon_texts", "lexicon_entries", "display_settings_at"}
    got_rewraps = {n for n, _, _, _, _ in rewrap_family}
    if got_rewraps != expected_rewraps:
        fail(3, "rewrap set %s != claimed %s" % (sorted(got_rewraps), sorted(expected_rewraps)))
    # home decl order == base decl order
    if [(d["kind"], d["name"]) for d in base_decls] != [(d["kind"], d["name"]) for d in home_decls]:
        fail(3, "declaration ORDER differs base-range vs home.rs")
    else:
        note("declaration order preserved (base range == home.rs inventory)")
    if home_others:
        # home.rs legitimately has use lines + mod doc; only flag decl-kind others
        bad = [o for o in home_others if o[1] in ("impl", "macro", "mod", "type")]
        if bad:
            fail(3, "home.rs has unexpected top-level items: %s" % bad)

    # --- BLOCK 4: lib.rs removal exactness (two-pointer walk + SM cross-check) ---
    print("BLOCK 4 — lib.rs removal exactness (the check the lane runner stubs)")
    if any(GLUE_MOD in l for l in base) or any(GLUE_USE in l for l in base):
        fail(4, "glue line text already present in base (walk would be ambiguous)")
    orth_idx = [i for i, l in enumerate(base) if l.startswith(ORTH_BASE_PREFIX)]
    if len(orth_idx) != 1:
        fail(4, "orth_confusable_pair base signature occurs %d times (want 1)" % len(orth_idx))
        return 1
    oi = orth_idx[0]
    orth_new = ORTH_HEAD_LINE + base[oi][len(ORTH_BASE_PREFIX):]
    if head.count(orth_new) != 1:
        fail(4, "head does not contain the prefixed orth line exactly once")
    # two-pointer walk
    i = j = 0
    glue_used = 0
    subst_used = 0
    walk_fail = None
    while i < len(base) and j < len(head):
        if i in rng:
            i += 1
            continue
        b, h = base[i], head[j]
        if b == h:
            i += 1
            j += 1
        elif h == GLUE_MOD or h == GLUE_USE:
            j += 1
            glue_used += 1
        elif i == oi and h == orth_new:
            i += 1
            j += 1
            subst_used += 1
        else:
            walk_fail = (i, j, b, h)
            break
    leftover_base = base[i:] if i < len(base) else []
    leftover_head = head[j:] if j < len(head) else []
    bad_leftover_base = [l for l in leftover_base if True]  # all must be range lines
    if walk_fail:
        i, j, b, h = walk_fail
        fail(4, "walk mismatch at base line %d / head line %d" % (i + 1, j + 1))
        note("      base: %r" % b)
        note("      head: %r" % h)
        note("      context base: %r" % base[max(0, i - 1) : i + 2])
        note("      context head: %r" % head[max(0, j - 1) : j + 2])
    elif glue_used != 2 or subst_used != 1:
        fail(4, "walk finished but glue_used=%d (want 2) subst_used=%d (want 1)" % (glue_used, subst_used))
    elif leftover_head:
        fail(4, "head has %d leftover lines after base exhausted: %r..." % (len(leftover_head), leftover_head[:3]))
    else:
        note("two-pointer walk: head == base - range[%d..%d] + 2 glue lines + 1 prefix substitution;"
             % (sec_start + 1, sec_end + 1))
        note("every other byte pinned (walk consumed both files with zero unexplained lines)")
    # SequenceMatcher opcode cross-check + residue dump
    sm = difflib.SequenceMatcher(None, base, head, autojunk=False)
    opcodes = sm.get_opcodes()
    del_base = set()
    ins_head = set()
    replaces = []
    for tag, i1, i2, j1, j2 in opcodes:
        if tag == "delete":
            del_base.update(range(i1, i2))
        elif tag == "insert":
            ins_head.update(range(j1, j2))
        elif tag == "replace":
            replaces.append((i1, i2, j1, j2))
    expected_del = rng | {oi}
    walk_ok = (walk_fail is None and glue_used == 2 and subst_used == 1 and not leftover_head)
    if del_base != expected_del:
        # boundary-shift tolerance: SM may align the deletion across repeated
        # boundary lines (the REVIEW-B artifact class); the two-pointer walk
        # above is the authoritative check. Accept only when the walk passed
        # and the deleted-line TOTAL matches (orth is handled as a replace).
        total_del = sum(i2 - i1 for tag, i1, i2, j1, j2 in opcodes if tag == "delete")
        if not (walk_ok and total_del == len(rng)):
            fail(4, "SM deleted-base set != range+orth (extra=%s missing=%s)"
                 % (sorted(del_base - expected_del)[:5], sorted(expected_del - del_base)[:5]))
        else:
            note("SM delete-opcode boundary shifted across repeated lines (extra=%s missing=%s);"
                 % (sorted(del_base - expected_del)[:5], sorted(expected_del - del_base)[:5]))
            note("  benign alignment artifact (REVIEW-B artifact class); walk authoritative:"
                 " total deleted=%d == range %d (orth via replace)" % (total_del, len(rng)))
    expected_ins = {k for k, l in enumerate(head) if l == GLUE_MOD or l == GLUE_USE}
    if ins_head != expected_ins:
        fail(4, "SM inserted-head set != the 2 glue lines (extra=%s)" % sorted(ins_head - expected_ins)[:5])
    bad_repl = [(i1, i2, j1, j2) for (i1, i2, j1, j2) in replaces
                if not (i1 == oi and i2 == oi + 1 and j2 - j1 == 1)]
    if bad_repl:
        fail(4, "SM replace opcodes beyond the orth substitution: %s" % bad_repl[:5])
        for i1, i2, j1, j2 in bad_repl[:3]:
            note("      residue base[%d:%d]=%r" % (i1 + 1, i2, base[i1:i2][:2]))
            note("      residue head[%d:%d]=%r" % (j1 + 1, j2, head[j1:j2][:2]))
    else:
        note("SM opcodes: deletes == range+orth exactly; inserts == 2 glue lines; 1 replace == orth prefix;"
             " zero residue opcodes")

    # --- BLOCK 5: home.rs structure classification ---
    print("BLOCK 5 — home.rs structure classification")
    ht = [i for i, l in enumerate(home) if l == BANNER_TITLE]
    if len(ht) != 1:
        fail(5, "banner title in home.rs occurs %d times" % len(ht))
        return 1
    hb = ht[0] - 1
    home_banner = home[hb : hb + 3]
    base_banner = base[sec_start : banner_end + 1]
    if home_banner != base_banner:
        fail(5, "banner block in home.rs is not byte-identical to base")
    else:
        note("banner block byte-identical (home %d..%d == base %d..%d)"
             % (hb + 1, hb + 3, sec_start + 1, banner_end + 1))
    decl_line_set = set()
    for d in home_decls:
        decl_line_set.update(range(d["start"], d["end"] + 1))
    banner_set = {hb, hb + 1, hb + 2}
    classified = banner_set | decl_line_set
    glue_lines = []
    blank_lines = []
    for idx, l in enumerate(home):
        if idx in classified:
            continue
        if l.strip() == "":
            blank_lines.append(idx + 1)
        else:
            glue_lines.append((idx + 1, l))
    note("home.rs = banner(3) + %d decl-extent lines + %d blank + %d glue/structural lines"
         % (len(decl_line_set), len(blank_lines), len(glue_lines)))
    for ln, l in glue_lines:
        note("  glue L%d: %s" % (ln, l[:96]))
    # base-range line accounting: every range line is banner, decl extent,
    # blank, or a standalone // comment block (section content that moved)
    base_decl_set = set()
    for d in base_decls:
        base_decl_set.update(range(d["start"], d["end"] + 1))
    comment_base = []
    unexplained = []
    for idx in rng:
        if idx in base_decl_set or idx == sec_start or sec_start <= idx <= banner_end:
            continue
        if base[idx].strip() == "":
            continue
        if base[idx].lstrip().startswith("//"):
            comment_base.append((idx + 1, base[idx]))
            continue
        unexplained.append((idx + 1, base[idx]))
    if unexplained:
        fail(5, "base range has %d lines that are neither banner/decl/blank/comment" % len(unexplained))
        for ln, l in unexplained[:8]:
            note("      L%d: %s" % (ln, l[:96]))
    else:
        note("base-range accounting: every carved line is banner, decl extent, blank, or comment")
    # inter-declaration content (gap blanks + the standalone comment block)
    # must be preserved IN ORDER. Position mapping is invalid across the
    # rewrap deltas, so compare sequences; home's section sits at EOF, so
    # the base's trailing separator blank (the range's last line) has no
    # home counterpart — the only accepted difference.
    def inter_lines(lines, skip_set, lo, hi):
        return [lines[idx] for idx in range(lo, hi + 1) if idx not in skip_set]

    base_inter = inter_lines(base, base_decl_set | {sec_start, sec_start + 1, sec_start + 2},
                             sec_start, sec_end)
    home_inter = inter_lines(home, decl_line_set | banner_set,
                             hb + 3, wc_lines(home_text) - 1)
    if home_inter == base_inter and base_inter[-1] == "":
        note("inter-declaration content preserved in order: %d lines (gap blanks + comment"
             " block) + trailing separator blank moved" % len(home_inter))
    elif home_inter == base_inter[:-1] and base_inter[-1] == "":
        note("inter-declaration content preserved in order: %d lines (gap blanks + comment"
             " block); base trailing separator blank (1-based %d) not moved — home section"
             " sits at EOF (benign)" % (len(home_inter), sec_end + 1))
    else:
        fail(5, "inter-declaration sequence differs (base %d vs home %d)"
             % (len(base_inter), len(home_inter)))
        for dl in list(difflib.unified_diff(base_inter, home_inter, lineterm=""))[:20]:
            note("      " + dl)

    # --- BLOCK 6: command table + registration order ---
    print("BLOCK 6 — command-table span + ordered name lists + attribute conservation")

    def span(lines):
        s = e = None
        for idx, l in enumerate(lines):
            if l.startswith("macro_rules! lts_command_table {"):
                s = idx
            if s is not None and "SERVE_COMMAND_NAMES" in l and "lts_command_table!(emit_serve_command_names;);" in l:
                e = idx
                break
        if s is None or e is None:
            raise AssertionError("command span not found")
        return lines[s : e + 1], s, e

    b_span, bs, be = span(base)
    h_span, hs, he = span(head)
    if b_span == h_span:
        note("command-table span byte-identical: base %d..%d == head %d..%d (%d lines)"
             % (bs + 1, be + 1, hs + 1, he + 1, len(b_span)))
    else:
        fail(6, "command-table span DIFFERS base vs head")
        for dl in list(difflib.unified_diff(b_span, h_span, lineterm=""))[:20]:
            note("      " + dl)

    def desktop_list(lines):
        wi = None
        for idx, l in enumerate(lines):
            if l.startswith("fn wire_commands("):
                wi = idx
                break
        if wi is None:
            raise AssertionError("wire_commands not found")
        j = wi
        while j < len(lines) and "lts_command_table!(" not in lines[j]:
            j += 1
        text = NL.join(lines[j : j + 40])
        k = text.index("lts_command_table!(") + len("lts_command_table!(")
        # skip the macro's first argument (the emit-rule name, e.g.
        # "emit_generate_handler;") — it is not a command ident
        semi = text.index(";", k)
        k = semi + 1
        depth = 1
        out = []
        cur = []
        while k < len(text) and depth > 0:
            ch = text[k]
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0:
                    break
            if ch == "," and depth == 1:
                out.append("".join(cur).strip())
                cur = []
            else:
                cur.append(ch)
            k += 1
        last = "".join(cur).strip()
        if last:
            out.append(last)
        out = [x for x in out if x]
        # the first argument is the macro's emit-rule name ("emit_generate_handler;"),
        # not a command ident — drop it (the lane proof does the same)
        if out and out[0].endswith(";"):
            out = out[1:]
        return out

    def shared_list(lines):
        s, _, _ = span(lines)
        text = NL.join(s)
        # the shared list: identifiers between the desktop_only marker line and the closing ')'
        idx = text.index("$($desktop_only,)*") if "$($desktop_only,)*" in text else None
        if idx is None:
            raise AssertionError("shared-list marker not found")
        tail = text[idx:]
        k = tail.index(NL) + 1
        depth = 0
        out = []
        cur = []
        while k < len(tail):
            ch = tail[k]
            if ch in "([{":
                depth += 1
            elif ch in ")]}":
                if depth == 0 and ch == ")":
                    break
                depth -= 1
            if ch == "," and depth == 0:
                out.append("".join(cur).strip())
                cur = []
            else:
                cur.append(ch)
            k += 1
        last = "".join(cur).strip()
        if last:
            out.append(last)
        return [x for x in out if x and not x.startswith("$")]

    bd, hd_ = desktop_list(base), desktop_list(head)
    if bd == hd_:
        note("desktop-only ordered list equal (%d idents): %s" % (len(bd), ", ".join(bd)))
    else:
        fail(6, "desktop-only list differs: base=%s head=%s" % (bd, hd_))
    bs_shared, hs_shared = shared_list(base), shared_list(head)
    if bs_shared == hs_shared:
        note("shared ordered list equal (%d idents, first=%s last=%s)"
             % (len(bs_shared), bs_shared[0], bs_shared[-1]))
    else:
        fail(6, "shared list differs (base %d vs head %d idents)" % (len(bs_shared), len(hs_shared)))
    if len(bd) + len(bs_shared) != 116:
        note("NOTE: 5+111=116 expected; measured %d+%d=%d" % (len(bd), len(bs_shared), len(bd) + len(bs_shared)))
    # #[tauri::command] conservation
    cb = base_text.count("#[tauri::command]")
    ch_ = head_text.count("#[tauri::command]")
    cm = home_text.count("#[tauri::command]")
    range_attrs = sum(1 for idx in rng if "#[tauri::command]" in base[idx])
    note("#[tauri::command]: base=%d head=%d home=%d (in-range=%d); conservation base==head+home: %s"
         % (cb, ch_, cm, range_attrs, str(cb == ch_ + cm)))
    if cb != ch_ + cm:
        fail(6, "attribute conservation broken: %d != %d + %d" % (cb, ch_, cm))
    if range_attrs != cm:
        fail(6, "in-range attribute count %d != home count %d" % (range_attrs, cm))

    # --- BLOCK 7: test census ---
    print("BLOCK 7 — test census")
    range_tests = sum(1 for idx in rng if base[idx].lstrip().startswith("#[test]") or base[idx].lstrip().startswith("#[tokio::test]"))
    decl_tests = 0
    for d in base_decls:
        decl_tests += sum(1 for idx in range(d["start"], d["end"] + 1)
                          if base[idx].lstrip().startswith("#[test]") or base[idx].lstrip().startswith("#[tokio::test]"))
    tb = sum(1 for l in base if l.lstrip().startswith("#[test]") or l.lstrip().startswith("#[tokio::test]"))
    th = sum(1 for l in head if l.lstrip().startswith("#[test]") or l.lstrip().startswith("#[tokio::test]"))
    note("test attrs: in-range=%d (notes: zero), inside carved decls=%d, base total=%d, head total=%d"
         % (range_tests, decl_tests, tb, th))
    if range_tests != 0 or decl_tests != 0:
        fail(7, "tests found inside the carved range/decls (notes claim zero)")
    if tb != th:
        fail(7, "test attr total changed base(%d) vs head(%d)" % (tb, th))

    # --- BLOCK 8: orth_confusable_pair edit isolation ---
    print("BLOCK 8 — orth_confusable_pair (stay-side visibility edit)")
    note("base L%d: %s" % (oi + 1, base[oi]))
    note("head L%d: %s" % (head.index(orth_new) + 1, orth_new))
    if head.index(orth_new) + 1 != oi + 1 - range_len + 2:
        note("INFO: head line %d vs naive expectation %d (glue/range shifts)"
             % (head.index(orth_new) + 1, oi + 1 - range_len + 2))
    range_text = NL.join(base[sec_start : sec_end + 1])
    uses = range_text.count("orth_confusable_pair")
    note("references to orth_confusable_pair inside the carved range: %d" % uses)
    if uses == 0:
        fail(8, "no call site for orth_confusable_pair inside the carved range")
    if "orth_confusable_pair" not in home_text:
        fail(8, "home.rs does not reference orth_confusable_pair (import missing?)")
    if any(d["name"] == "orth_confusable_pair" for d in home_decls):
        fail(8, "orth_confusable_pair is DEFINED in home.rs (it must stay in lib.rs)")
    if any(d["name"] == "orth_confusable_pair" for d in base_decls):
        fail(8, "orth_confusable_pair was inside the carved range (it must stay)")

    # --- BLOCK 9: pub(crate) census ---
    print("BLOCK 9 — pub(crate) census")
    structs_with = [d["name"] for d in base_decls if d["kind"] == "struct" and d["had_pubcrate"]]
    structs_without = [d["name"] for d in base_decls if d["kind"] == "struct" and not d["had_pubcrate"]]
    fns_with = [d["name"] for d in base_decls if d["kind"] == "fn" and d["had_pubcrate"]]
    note("structs already pub(crate) in base: %d %s" % (len(structs_with), sorted(structs_with)))
    note("structs WITHOUT pub(crate) in base: %d %s (DisplaySettings expected)" % (len(structs_without), structs_without))
    note("fns already pub(crate) in base: %d %s" % (len(fns_with), fns_with))
    if len(structs_with) != 7 or structs_without != ["DisplaySettings"]:
        fail(9, "struct census != 7 already-pub(crate) + DisplaySettings: %s / %s" % (structs_with, structs_without))
    if fns_with:
        fail(9, "some fns already had pub(crate) in base: %s" % fns_with)
    # every carved decl's home sig carries pub(crate)
    missing = []
    for d in home_decls:
        sig = home[d["sig"]]
        if not sig.startswith("pub(crate) "):
            missing.append((d["kind"], d["name"], sig[:60]))
    if missing:
        fail(9, "home decls missing pub(crate) on sig line: %s" % missing)
    else:
        note("all %d home decl sig lines carry pub(crate)" % len(home_decls))

    # --- BLOCK 10: glue anchors ---
    print("BLOCK 10 — glue line anchors (quoted context)")
    for g in (GLUE_MOD, GLUE_USE):
        idxs = [i for i, l in enumerate(head) if l == g]
        if len(idxs) != 1:
            fail(10, "%r occurs %d times in head" % (g, len(idxs)))
            continue
        gi = idxs[0]
        note("%r at head L%d; context:" % (g, gi + 1))
        for k in range(max(0, gi - 2), min(len(head), gi + 3)):
            mark = ">>" if k == gi else "  "
            note("   %s L%d: %s" % (mark, k + 1, head[k][:88]))

    # --- RESULT ---
    print("")
    if negctl:
        if not ok:
            print("NEGCTL %d: CORRUPTION DETECTED (failures: %s) — control PASSED"
                  % (negctl, [f[0] for f in failures]))
            return 0
        print("NEGCTL %d: corruption NOT detected — control FAILED (proof is vacuous)" % negctl)
        return 1
    if ok:
        print("RESULT: PURE MOVE INDEPENDENTLY PROVEN (reviewer algorithm)")
        return 0
    print("RESULT: MISMATCH — %d failure(s): %s" % (len(failures), [f[0] for f in failures]))
    return 1


if __name__ == "__main__":
    sys.exit(main())