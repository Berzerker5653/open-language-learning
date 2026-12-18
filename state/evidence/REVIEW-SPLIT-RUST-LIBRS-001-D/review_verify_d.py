"""REVIEW-SPLIT-RUST-LIBRS-001-D - reviewer proof (INDEPENDENT algorithm).

Usage:
  python3 review_verify_d.py --worktree <path> --base <sha> --code <sha> --ledger <sha>
  python3 review_verify_d.py ... --negctl    (run negative controls too)

This is the reviewer's cross-check of the slice-D pure-move claim (code
commit <code>, base <base>, head files read from a worktree checked out at
<ledger>; the apps/ tree of <ledger> is proven identical to <code> first).

The algorithm is deliberately DIFFERENT from the lane proof
(verify_pure_move_d.py), which uses a hardcoded 39-prefix item list,
startswith signature search, walk_up attributes, indent-0 closing-brace
search, a recomputed transform, and line-marker span extraction. This
reviewer proof uses:

  1. a depth-based top-level declaration scanner (brace/paren counting that
     is string-, char-, raw-string- and comment-aware, zero regex literals);
  2. per-declaration identity in three stages: raw bytes -> expected
     pub(crate)-transform bytes -> hand-rolled content-sensitive token
     stream; the deviation set is DERIVED from the data and then asserted
     == the claimed rewrap set {resolve_data_dir, install_pack};
  3. lib.rs removal proven by splice reconstruction (base - family range +
     4 glue lines, byte-compared) PLUS difflib opcode classification
     (every opcode must be equal / the single 724-line family delete /
     exactly the 4 glue inserts);
  4. full module-file reconstruction: header + banner + transformed base
     body must account for EVERY line of onboarding.rs and catalog.rs
     (residue dumped with difflib if nonzero);
  5. brace-balance command-table span extraction + token-scanned ordered
     name lists + #[tauri::command] conservation;
  6. three negative controls on renamed corrupted copies (string corruption
     in a carved decl, out-of-range lib corruption, carved-struct field
     deletion) - each must be DETECTED.

Exit code 0 = pure move independently proven (and controls detected).
"""
import argparse
import difflib
import subprocess
import sys

NL = chr(10)
BS = chr(92)          # backslash
SRC = "apps/desktop/src-tauri/src"
LIB = SRC + "/lib.rs"
ONB = SRC + "/onboarding.rs"
CAT = SRC + "/catalog.rs"

# The contract's claimed rewrap set (measured expectation to assert against).
REWRAPS_CLAIMED = ["install_pack", "resolve_data_dir"]

# The 15 moved tauri commands per the notes (3 onboarding + 12 catalog).
MOVED_COMMANDS = [
    "privacy_notice", "available_packs", "install_pack",
    "catalog_packs", "cancel_pack_install", "install_catalog_pack",
    "import_pack", "installed_packs", "active_pack", "switch_pack",
    "create_profile", "set_profile_hidden", "list_profiles",
    "resume_profile", "complete_onboarding",
]

NEIGHBORS_STAY = [
    "smoke_ack", "orth_confusable_pair", "practice_eligible",
    "pack_goal_files", "band_sort_key", "claims_for",
]

UX_TITLE = "// UX-001: privacy-first onboarding"
CAT_TITLE = "// Community language packs: GitHub-release catalog + local import"
PG_TITLE_PREFIX = "// PRACTICE-GATE-001:"
DASH_PREFIX = "// " + "-" * 20

# Expected kind breakdown from the notes contract.
ONB_KINDS = {"fn": 12, "struct": 4, "static": 1, "const": 1}   # 18
CAT_KINDS = {"fn": 18, "struct": 2, "static": 1}               # 21


def run_git(args, cwd):
    out = subprocess.run(["git"] + args, capture_output=True, text=True, cwd=cwd)
    if out.returncode != 0:
        raise RuntimeError("git " + " ".join(args) + " failed: " + out.stderr)
    return out.stdout


def read_file_lines(path):
    with open(path, encoding="utf-8") as f:
        return f.read().split(NL)


# --------------------------------------------------------------------------
# Content-sensitive line scanner (no regex): net brace/paren delta outside
# strings, char literals, raw strings and comments. Rust block comments nest.
# --------------------------------------------------------------------------

def line_delta(line):
    """Return (brace_delta, paren_delta) for one line, content-aware."""
    depth_b = 0
    depth_p = 0
    i = 0
    n = len(line)
    while i < n:
        c = line[i]
        if c == "/" and i + 1 < n and line[i + 1] == "/":
            break  # rest of line is a line comment
        if c == "/" and i + 1 < n and line[i + 1] == "*":
            # block comment (may not close on this line - approximate with
            # the nesting scan; single-line blocks handled)
            j = i + 2
            depth = 1
            while j < n and depth > 0:
                if line[j] == "/" and j + 1 < n and line[j + 1] == "*":
                    depth += 1
                    j += 2
                elif line[j] == "*" and j + 1 < n and line[j + 1] == "/":
                    depth -= 1
                    j += 2
                else:
                    j += 1
            i = j
            continue
        if c == "r" and i + 1 < n and (line[i + 1] == '"' or
                (line[i + 1] == "#" )):
            # raw string r"..." or r#"..."# (b"..." also possible)
            j = i + 1
            if line[j] == "b" or line[j] == "r":
                j += 1
            hashes = 0
            while j < n and line[j] == "#":
                hashes += 1
                j += 1
            if j < n and line[j] == '"':
                j += 1
                closer = '"' + "#" * hashes
                k = line.find(closer, j)
                if k < 0:
                    i = n  # unterminated on this line; ignore rest
                    break
                i = k + len(closer)
                continue
            i = j
            continue
        if c == "b" and i + 1 < n and line[i + 1] == '"':
            i += 1
            c = '"'
        if c == '"':
            i += 1
            while i < n:
                if line[i] == BS:
                    i += 2
                    continue
                if line[i] == '"':
                    i += 1
                    break
                i += 1
            continue
        if c == "'":
            # char literal or lifetime: 'a', '\n', '\u{1F600}', b'x', 'static
            j = i + 1
            if j < n:
                if line[j] == BS:
                    j += 1
                    if j < n and line[j] == "u" and j + 1 < n and line[j + 1] == "{":
                        k = line.find("}", j)
                        j = (k + 1) if k >= 0 else n
                    else:
                        j += 1
                else:
                    j += 1
                if j < n and line[j] == "'":
                    i = j + 1
                    continue
            # lifetime (e.g. 'a, 'static) - skip the quote only
            i += 1
            continue
        if c == "{":
            depth_b += 1
        elif c == "}":
            depth_b -= 1
        elif c == "(":
            depth_p += 1
        elif c == ")" :
            depth_p -= 1
        i += 1
    return depth_b, depth_p


# --------------------------------------------------------------------------
# Hand-rolled content-sensitive tokenizer (no regex). Returns a list of
# (kind, text) tokens; whitespace skipped; strings/raw strings/char
# literals/comments are single opaque tokens.
# --------------------------------------------------------------------------

def tokenize(text):
    toks = []
    i = 0
    n = len(text)
    while i < n:
        c = text[i]
        if c in " " + chr(9) + chr(13) + NL:
            i += 1
            continue
        if c == "/" and i + 1 < n and text[i + 1] == "/":
            j = text.find(NL, i)
            j = n if j < 0 else j
            toks.append(("comment", text[i:j]))
            i = j
            continue
        if c == "/" and i + 1 < n and text[i + 1] == "*":
            j = i + 2
            depth = 1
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
        # raw / byte-raw strings: [b]?r"..."# or [b]?r#"..."# - ONLY at a
        # token start whose next char is " or # (an identifier beginning
        # with 'r' like resolve_data_dir must NOT trigger this)
        prev_ok = (i == 0) or not (text[i - 1].isalnum() or text[i - 1] == "_")
        if prev_ok and c == "r" and i + 1 < n and text[i + 1] in ('"', "#"):
            j = i + 1
            hashes = 0
            while j < n and text[j] == "#":
                hashes += 1
                j += 1
            if j < n and text[j] == '"':
                j += 1
                closer = '"' + "#" * hashes
                k = text.find(closer, j)
                if k >= 0:
                    toks.append(("str", text[i:k + len(closer)]))
                    i = k + len(closer)
                    continue
            if hashes > 0:
                # r# raw identifier (e.g. r#type): emit as one id token
                k = j
                while k < n and (text[k].isalnum() or text[k] == "_"):
                    k += 1
                toks.append(("id", text[i:k]))
                i = k
                continue
            toks.append(("str", text[i:]))
            break
        if prev_ok and c == "b" and i + 1 < n and text[i + 1] == '"':
            i += 1
            continue  # re-scan the quote as a normal string
        if c == '"':
            j = i + 1
            while j < n:
                if text[j] == BS:
                    j += 2
                    continue
                if text[j] == '"':
                    j += 1
                    break
                if text[j] == NL:
                    break  # unterminated; be lenient
                j += 1
            toks.append(("str", text[i:j]))
            i = j
            continue
        if c == "'":
            j = i + 1
            if j < n:
                if text[j] == BS:
                    j += 1
                    if j < n and text[j] == "u" and j + 1 < n and text[j + 1] == "{":
                        k = text.find("}", j)
                        j = (k + 1) if k >= 0 else n
                    else:
                        j += 1
                else:
                    j += 1
                if j < n and text[j] == "'":
                    toks.append(("char", text[i:j + 1]))
                    i = j + 1
                    continue
            # lifetime
            k = i + 1
            while k < n and (text[k].isalnum() or text[k] == "_"):
                k += 1
            toks.append(("lifetime", text[i:k]))
            i = k
            continue
        if c.isalpha() or c == "_":
            j = i
            while j < n and (text[j].isalnum() or text[j] == "_"):
                j += 1
            toks.append(("id", text[i:j]))
            i = j
            continue
        if c.isdigit():
            j = i
            while j < n and (text[j].isalnum() or text[j] in "._" or
                    (text[j] in "+-" and j > i and text[j - 1] in "eE")):
                j += 1
            toks.append(("num", text[i:j]))
            i = j
            continue
        toks.append(("p", c))
        i += 1
    return toks


def tokens_equal_with_trailing_comma_norm(a, b):
    """Compare token streams, normalizing a comma immediately before a
    closing paren/bracket (rustfmt adds it when wrapping a signature)."""
    def norm(toks):
        out = []
        for idx, t in enumerate(toks):
            if t[0] == "p" and t[1] == ",":
                nxt = toks[idx + 1] if idx + 1 < len(toks) else None
                if nxt is not None and nxt[0] == "p" and nxt[1] in (")", "]"):
                    continue
            out.append(t)
        return out
    return norm(a) == norm(b)


# --------------------------------------------------------------------------
# Depth-based top-level declaration scanner.
# --------------------------------------------------------------------------

DECL_KEYWORDS = ("fn ", "async fn ", "struct ", "enum ", "union ",
                 "const ", "static ", "type ", "trait ", "impl ", "mod ")


def decl_kind_at(lines, idx):
    """If lines[idx] starts a top-level declaration, return (kind, name).
    Handles the pub(crate)/pub visibility prefix the carved modules carry."""
    line = lines[idx]
    if not line or line[0] in (" ", chr(9)):
        return None
    probe = line
    for pfx in ("pub(crate) ", "pub "):
        if probe.startswith(pfx):
            probe = probe[len(pfx):]
    for kw in DECL_KEYWORDS:
        if probe.startswith(kw):
            rest = probe[len(kw):]
            if kw in ("fn ", "async fn "):
                paren = rest.find("(")
                if paren < 0:
                    return None
                name = rest[:paren].strip()
                if not name or not (name[0].isalpha() or name[0] == "_"):
                    return None
                return ("fn", name)
            if kw in ("struct ", "enum ", "union "):
                brace = rest.find("{")
                lt = rest.find("<")
                end = brace if (brace >= 0 and (lt < 0 or brace < lt)) else lt
                if end < 0:
                    end = len(rest)
                name = rest[:end].strip()
                if not name:
                    return None
                return (kw.strip(), name)
            # const / static / type / trait / impl / mod
            tok = rest.replace(":", " ").split()
            if not tok:
                return None
            name = tok[0]
            if not (name[0].isalpha() or name[0] == "_"):
                return None
            return (kw.strip(), name)
    return None


def leading_item_start(lines, idx):
    """Walk up from a declaration keyword line over contiguous doc-comment /
    attribute / plain-comment lines (stopping at blanks)."""
    start = idx
    i = idx - 1
    while i >= 0:
        s = lines[i].lstrip()
        if s.startswith("///") or s.startswith("//!") or s.startswith("#["):
            start = i
            i -= 1
            continue
        if s.startswith("//") and lines[i].startswith("//"):
            # plain comment directly above: only absorb if it is NOT a
            # banner separator (banners sit behind a blank line in this
            # codebase; absorb conservatively - column-0 only)
            start = i
            i -= 1
            continue
        break
    return start


def scan_decls(lines, lo, hi):
    """Scan top-level declarations in lines[lo:hi] (0-based, hi exclusive).
    Returns list of dicts: name, kind, start, end (0-based inclusive),
    plus a list of 'other' top-level items (comment blocks, blanks runs)."""
    decls = []
    others = []
    i = lo
    while i < hi:
        line = lines[i]
        if line.strip() == "":
            others.append(("blank", i, i))
            i += 1
            continue
        if line.startswith("//"):
            j = i
            while j < hi and lines[j].startswith("//"):
                j += 1
            others.append(("comment", i, j - 1))
            i = j
            continue
        if line.startswith("#["):
            # attribute line: find the declaration it precedes
            j = i
            while j < hi and lines[j].startswith("#["):
                j += 1
            if j < hi:
                d = decl_kind_at(lines, j)
                if d is not None:
                    kind, name = d
                    start = i
                    end = find_decl_end(lines, j, hi)
                    decls.append({"name": name, "kind": kind,
                                  "start": start, "end": end})
                    i = end + 1
                    continue
            others.append(("attr-orphan", i, i))
            i += 1
            continue
        d = decl_kind_at(lines, i)
        if d is not None:
            kind, name = d
            end = find_decl_end(lines, i, hi)
            decls.append({"name": name, "kind": kind, "start": i, "end": end})
            i = end + 1
            continue
        others.append(("other", i, i))
        i += 1
    return decls, others


def find_decl_end(lines, kw_idx, hi):
    """From the keyword line, find the declaration's last line via depth
    tracking. Brace items (fn/struct/enum/...) end at the line that closes
    the body AFTER the body has opened (multi-line signatures included).
    Semicolon items (const/static/type) end at the first depth-0 line
    ending in ';' (after any block initializer closes)."""
    stripped_kw = lines[kw_idx].lstrip()
    probe = stripped_kw
    for pfx in ("pub(crate) ", "pub "):
        if probe.startswith(pfx):
            probe = probe[len(pfx):]
    semicolon_item = any(probe.startswith(k) for k in
                         ("const ", "static ", "type "))
    depth_b = 0
    depth_p = 0
    body_opened = False
    i = kw_idx
    while i < hi:
        db, dp = line_delta(lines[i])
        depth_b += db
        depth_p += dp
        rline = lines[i].rstrip()
        if db > 0:
            body_opened = True
        if i > kw_idx:
            if semicolon_item:
                if depth_b == 0 and depth_p == 0 and rline.endswith(";"):
                    return i
            else:
                if body_opened and depth_b == 0 and depth_p == 0:
                    return i
        else:
            # the keyword line itself: single-line item?
            if depth_b == 0 and depth_p == 0:
                if semicolon_item and rline.endswith(";"):
                    return i
                if not semicolon_item and "{" in rline and "}" in rline:
                    return i
        i += 1
    raise AssertionError("declaration end not found for line " + str(kw_idx + 1))


# --------------------------------------------------------------------------
# The pub(crate) transform (the contract's rule: signature lines + struct
# field lines gain the prefix; visibility is not a signature).
# --------------------------------------------------------------------------

def transform_decl(base_lines):
    out = []
    in_struct = False
    struct_depth_seen = False
    for line in base_lines:
        if not in_struct:
            if (line.startswith("fn ") or line.startswith("async fn ") or
                    line.startswith("struct ") or line.startswith("enum ") or
                    line.startswith("const ") or line.startswith("static ") or
                    line.startswith("type ") or line.startswith("trait ")):
                out.append("pub(crate) " + line)
                if line.startswith("struct ") or line.startswith("enum ") or line.startswith("union "):
                    in_struct = True
                    struct_depth_seen = False
                continue
            out.append(line)
            continue
        # inside a struct/enum body
        if line == "}":
            in_struct = False
            out.append(line)
            continue
        s = line[4:] if line.startswith("    ") else None
        if s is not None and not s.startswith("#["):
            colon = s.find(":")
            if colon > 0:
                name = s[:colon]
                if (name[0].isalpha() or name[0] == "_") and all(
                        ch.isalnum() or ch == "_" for ch in name):
                    out.append("    " + "pub(crate) " + s)
                    continue
        out.append(line)
    return out


# --------------------------------------------------------------------------
# Main proof
# --------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--worktree", required=True)
    ap.add_argument("--base", required=True)
    ap.add_argument("--code", required=True)
    ap.add_argument("--ledger", required=True)
    ap.add_argument("--negctl", action="store_true")
    args = ap.parse_args()
    wt = args.worktree

    fails = []

    def check(cond, label):
        status = "PASS" if cond else "FAIL"
        print("  [" + status + "] " + label)
        if not cond:
            fails.append(label)

    # ---- worktree sanity: HEAD == ledger; apps/ identical code..ledger ----
    head_sha = run_git(["rev-parse", "HEAD"], wt).strip()
    ledger_sha = run_git(["rev-parse", args.ledger], wt).strip()
    check(head_sha == ledger_sha,
          "worktree HEAD == ledger commit " + args.ledger[:8])
    apps_diff = run_git(["diff", "--stat", args.code, args.ledger, "--", "apps/"], wt)
    check(apps_diff.strip() == "",
          "apps/ tree at ledger == code commit (empty diff)")

    base_lib = run_git(["show", args.base + ":" + LIB], wt).split(NL)
    head_lib = read_file_lines(wt + "/" + LIB)
    onb = read_file_lines(wt + "/" + ONB)
    cat = read_file_lines(wt + "/" + CAT)

    print("=" * 78)
    print("BLOCK 0 - line counts (wc -l convention; split = wc + 1)")
    print("=" * 78)
    counts = {
        "base lib.rs": len(base_lib) - 1,
        "head lib.rs": len(head_lib) - 1,
        "onboarding.rs": len(onb) - 1,
        "catalog.rs": len(cat) - 1,
    }
    for k, v in counts.items():
        print("  " + k + ": wc=" + str(v) + " split=" + str(v + 1))
    check(counts["base lib.rs"] == 24351, "base lib.rs wc == 24,351 (contract)")
    check(counts["head lib.rs"] == 23631, "head lib.rs wc == 23,631 (contract)")
    check(counts["onboarding.rs"] == 438, "onboarding.rs wc == 438 (contract)")
    check(counts["catalog.rs"] == 322, "catalog.rs wc == 322 (contract)")

    print("=" * 78)
    print("BLOCK 1 - independent range discovery (banner titles, no hardcoded ranges)")
    print("=" * 78)
    ux_title_idx = None
    cat_title_idx = None
    pg_dash_idx = None
    for i, line in enumerate(base_lib):
        if line == UX_TITLE and ux_title_idx is None:
            ux_title_idx = i
        if line == CAT_TITLE and cat_title_idx is None:
            cat_title_idx = i
        if line.startswith(PG_TITLE_PREFIX) and pg_dash_idx is None:
            pg_dash_idx = i - 1
    check(ux_title_idx is not None, "UX-001 banner title found in base")
    check(cat_title_idx is not None, "catalog banner title found in base")
    check(pg_dash_idx is not None, "PRACTICE-GATE banner dash found in base")
    ux_dash_start = ux_title_idx - 1
    cat_dash_start = cat_title_idx - 1
    check(base_lib[ux_dash_start] == base_lib[ux_title_idx + 1] and
          base_lib[ux_dash_start].startswith(DASH_PREFIX),
          "UX-001 banner is a 3-line dash/title/dash block")
    check(base_lib[cat_dash_start] == base_lib[cat_title_idx + 1] and
          base_lib[cat_dash_start].startswith(DASH_PREFIX),
          "catalog banner is a 3-line dash/title/dash block")
    check(base_lib[pg_dash_idx].startswith(DASH_PREFIX),
          "PRACTICE-GATE banner starts with a dash line")

    fam_lo = ux_dash_start                      # 0-based inclusive
    fam_hi = pg_dash_idx                        # 0-based exclusive
    fam_len = fam_hi - fam_lo
    ux_len = cat_dash_start - fam_lo
    cat_len = fam_hi - cat_dash_start
    print("  family 1-based [" + str(fam_lo + 1) + ".." + str(fam_hi) + "] = " +
          str(fam_len) + " lines")
    print("  UX-001  1-based [" + str(fam_lo + 1) + ".." + str(cat_dash_start) + "] = " +
          str(ux_len) + " lines")
    print("  catalog  1-based [" + str(cat_dash_start + 1) + ".." + str(fam_hi) + "] = " +
          str(cat_len) + " lines")
    check(fam_len == 724, "family == 724 lines (contract)")
    check(ux_len == 418, "UX-001 range == 418 lines (contract)")
    check(cat_len == 306, "catalog range == 306 lines (contract; slice-d.log "
          "prints 305 - display off-by-one, ranges consistent)")
    check(fam_lo == 105 and fam_hi == 829,
          "family 0-based [105..829) == 1-based L106-829 (contract)")

    print("=" * 78)
    print("BLOCK 2 - base-range declaration inventory (depth-based scanner)")
    print("=" * 78)
    fam_lines = base_lib[fam_lo:fam_hi]
    decls, others = scan_decls(fam_lines, 0, fam_len)
    kinds = {}
    for d in decls:
        kinds[d["kind"]] = kinds.get(d["kind"], 0) + 1
    print("  decls=" + str(len(decls)) + " kinds=" + str(kinds))
    onb_decls = [d for d in decls if d["start"] < cat_dash_start - fam_lo]
    cat_decls = [d for d in decls if d["start"] >= cat_dash_start - fam_lo]
    onb_kinds = {}
    for d in onb_decls:
        onb_kinds[d["kind"]] = onb_kinds.get(d["kind"], 0) + 1
    cat_kinds = {}
    for d in cat_decls:
        cat_kinds[d["kind"]] = cat_kinds.get(d["kind"], 0) + 1
    print("  onboarding side: " + str(len(onb_decls)) + " decls " + str(onb_kinds))
    print("  catalog side:    " + str(len(cat_decls)) + " decls " + str(cat_kinds))
    check(len(decls) == 39, "39 top-level decls in family range")
    check(len(onb_decls) == 18 and onb_kinds == ONB_KINDS,
          "onboarding side: 18 decls, kinds == contract (12fn+4struct+1static+1const)")
    check(len(cat_decls) == 21 and cat_kinds == CAT_KINDS,
          "catalog side: 21 decls, kinds == contract (18fn+2struct+1static)")
    # non-decl top-level content: banners + blanks only
    nondecl = [o for o in others if o[0] not in ("blank", "comment")]
    check(not nondecl, "no non-decl, non-blank, non-comment top-level items in range"
          + ("" if not nondecl else " -> " + str(nondecl[:5])))
    comment_blocks = [o for o in others if o[0] == "comment"]
    print("  comment blocks in range: " + str(len(comment_blocks)) +
          " (expect 2 banner blocks + doc-comments absorbed by scanner: see BLOCK 5)")
    # test census in range
    test_marks = 0
    for i in range(fam_len):
        s = fam_lines[i].strip()
        if s.startswith("#[test]") or s.startswith("#[tokio::test]"):
            test_marks += 1
    check(test_marks == 0, "zero test functions in family range (contract)")

    print("=" * 78)
    print("BLOCK 3 - per-declaration identity (raw -> transform -> token stream)")
    print("=" * 78)
    # locate each decl in the module files with the same scanner
    onb_mod_decls = scan_decls(onb, 0, len(onb))[0]
    cat_mod_decls = scan_decls(cat, 0, len(cat))[0]
    onb_decl_map = {}
    for d in onb_mod_decls:
        onb_decl_map.setdefault(d["name"], []).append(d)
    cat_decl_map = {}
    for d in cat_mod_decls:
        cat_decl_map.setdefault(d["name"], []).append(d)

    exact = []
    prefix_only = []
    rewraps = []
    mismatches = []
    rewrap_sig_lens = {}
    for d in decls:
        side = "onb" if d["start"] < cat_dash_start - fam_lo else "cat"
        base_text = fam_lines[d["start"]:d["end"] + 1]
        mod_list = onb if side == "onb" else cat
        cand = (onb_decl_map if side == "onb" else cat_decl_map).get(d["name"], [])
        if len(cand) != 1:
            mismatches.append((d["name"], "decl not uniquely found in module (" +
                              str(len(cand)) + " candidates)"))
            continue
        m = cand[0]
        mod_text = mod_list[m["start"]:m["end"] + 1]
        # order preservation within the side
        transformed = transform_decl(base_text)
        if base_text == mod_text:
            exact.append(d["name"])
            mode = "exact"
        elif len(base_text) == len(mod_text) and transformed == mod_text:
            prefix_only.append(d["name"])
            mode = "prefix-transform-exact"
        else:
            tb = tokenize(NL.join(transformed))
            tm = tokenize(NL.join(mod_text))
            if tokens_equal_with_trailing_comma_norm(tb, tm):
                rewraps.append(d["name"])
                mode = "rewrap-token-identical"
                # justification: prefixed signature length over max_width 100
                sig = transformed[0] if transformed else ""
                # find the signature line (first line starting with pub(crate))
                for tl in transformed:
                    if tl.startswith("pub(crate) "):
                        sig = tl
                        break
                rewrap_sig_lens[d["name"]] = len(sig)
            else:
                mismatches.append((d["name"], "token streams differ"))
                mode = "MISMATCH"
        print("  " + d["name"].ljust(28) + side + "  " + str(len(base_text)).rjust(3) +
              " -> " + str(len(mod_text)).rjust(3) + "  " + mode)
    print("  raw-exact=" + str(len(exact)) + " prefix-transform-exact=" +
          str(len(prefix_only)) + " rewrap=" + str(len(rewraps)) +
          " mismatch=" + str(len(mismatches)))
    check(not mismatches, "no declaration mismatches: " + str(mismatches))
    check(sorted(rewraps) == sorted(REWRAPS_CLAIMED),
          "rewrap set == claimed {resolve_data_dir, install_pack} exactly: " +
          str(sorted(rewraps)))
    for name, ln in sorted(rewrap_sig_lens.items()):
        print("  rewrap justification: " + name + " prefixed signature = " +
              str(ln) + " chars (> 100 rustfmt max_width: " +
              str(ln > 100) + ")")
        check(ln > 100, "rewrap " + name + " prefixed sig > 100 chars (justification measured)")
    check(len(exact) + len(prefix_only) == 37,
          "37 decls byte-ident modulo the pub(crate) transform")

    # order preservation: module-file decl order == base order per side
    onb_order_base = [d["name"] for d in onb_decls]
    onb_order_mod = [d["name"] for d in onb_mod_decls
                     if d["name"] in set(onb_order_base)]
    cat_order_base = [d["name"] for d in cat_decls]
    cat_order_mod = [d["name"] for d in cat_mod_decls
                     if d["name"] in set(cat_order_base)]
    check(onb_order_base == onb_order_mod, "onboarding decl order preserved")
    check(cat_order_base == cat_order_mod, "catalog decl order preserved")

    print("=" * 78)
    print("BLOCK 4 - lib.rs removal exactness (splice reconstruction + difflib)")
    print("=" * 78)
    # locate glue anchors in base
    explain_idx = None
    netfetch_idx = None
    use_home_idx = None
    for i, line in enumerate(base_lib):
        if line == "mod explain;" and explain_idx is None:
            explain_idx = i
        if line == "mod netfetch;" and netfetch_idx is None:
            netfetch_idx = i
        if line == "pub(crate) use home::*;" and use_home_idx is None:
            use_home_idx = i
    check(explain_idx is not None and netfetch_idx is not None and
          use_home_idx is not None, "glue anchors found in base")
    check(explain_idx < fam_lo and netfetch_idx < fam_lo and use_home_idx < fam_lo,
          "all glue anchors sit before the family range")
    reconstructed = []
    for i, line in enumerate(base_lib):
        if fam_lo <= i < fam_hi:
            continue  # carved family range
        if i == explain_idx:
            reconstructed.append("mod catalog;")
        if i == netfetch_idx:
            reconstructed.append(line)
            reconstructed.append("mod onboarding;")
            continue
        if i == use_home_idx:
            reconstructed.append("pub(crate) use catalog::*;")
            reconstructed.append(line)
            reconstructed.append("pub(crate) use onboarding::*;")
            continue
        reconstructed.append(line)
    same = reconstructed == head_lib
    check(same, "splice reconstruction (base - family + 4 glue) == head lib.rs byte-for-byte")
    if not same:
        diff = list(difflib.unified_diff(reconstructed, head_lib,
                                         lineterm="", n=2))
        print("  RESIDUE DUMP (first 40 diff lines):")
        for dl in diff[:40]:
            print("    " + dl[:110])
    # difflib opcode classification (independent witness)
    sm = difflib.SequenceMatcher(None, base_lib, head_lib, autojunk=False)
    opcodes = sm.get_opcodes()
    del_total = 0
    ins_total = 0
    bad_ops = []
    deleted_lines = []
    inserted_lines = []
    glue_set = {"mod catalog;", "mod onboarding;",
                "pub(crate) use catalog::*;", "pub(crate) use onboarding::*;"}
    for tag, i1, i2, j1, j2 in opcodes:
        if tag == "equal":
            continue
        if tag == "delete":
            del_total += i2 - i1
            deleted_lines.extend(base_lib[i1:i2])
        elif tag == "insert":
            ins_total += j2 - j1
            inserted_lines.extend(head_lib[j1:j2])
        else:  # replace
            del_total += i2 - i1
            ins_total += j2 - j1
            deleted_lines.extend(base_lib[i1:i2])
            inserted_lines.extend(head_lib[j1:j2])
    family_set = base_lib[fam_lo:fam_hi]
    check(del_total == 724, "difflib total deleted == 724 (got " + str(del_total) + ")")
    check(ins_total == 4, "difflib total inserted == 4 glue lines (got " + str(ins_total) + ")")
    check(sorted(inserted_lines) == sorted(glue_set),
          "inserted lines == exactly the 4 glue lines")
    # deleted content must equal the family (boundary shifts across repeated
    # blank/dash lines are the known benign class; multiset + total must hold)
    check(sorted(deleted_lines) == sorted(family_set),
          "deleted content multiset == family range content")
    print("  opcodes: " + str(len(opcodes)) + " total; deletes=" + str(del_total) +
          " inserts=" + str(ins_total))

    print("=" * 78)
    print("BLOCK 5 - banner identity + full module-file reconstruction")
    print("=" * 78)
    # banners: find title in each module, compare 3-line block
    def find_banner(lines, title):
        for i, line in enumerate(lines):
            if line == title:
                return i - 1
        return None
    onb_banner = find_banner(onb, UX_TITLE)
    cat_banner = find_banner(cat, CAT_TITLE)
    check(onb_banner is not None and
          onb[onb_banner:onb_banner + 3] == base_lib[ux_dash_start:ux_dash_start + 3],
          "UX-001 banner block byte-identical in onboarding.rs")
    check(cat_banner is not None and
          cat[cat_banner:cat_banner + 3] == base_lib[cat_dash_start:cat_dash_start + 3],
          "catalog banner block byte-identical in catalog.rs")

    # full-body reconstruction: every line of each module accounted for.
    # Layout hypothesis (measured, then asserted):
    #   module = header (file start .. banner start - 1)
    #          + banner 3 lines (byte-identical)
    #          + transformed base body from banner-end+1 to sub-range end - 1
    #            (the trailing separator blank of each sub-range is NOT moved)
    def account_module(mod_lines, mod_name, banner_idx, body_base_lo,
                       body_base_hi, expected_rewraps):
        header = mod_lines[:banner_idx]
        rest = mod_lines[banner_idx + 3:]
        if rest and rest[-1] == "":
            rest = rest[:-1]  # split artifact (file ends with a newline)
        base_body = base_lib[body_base_lo:body_base_hi]
        transformed_body = transform_decl(base_body)
        ok = rest == transformed_body
        print("  " + mod_name + ": header=" + str(len(header)) + " banner=3 rest=" +
              str(len(rest)) + " base_body=" + str(len(base_body)) +
              " transformed_body=" + str(len(transformed_body)))
        if not ok:
            # classify every non-equal opcode: only the claimed rewrap
            # signatures (token-identical per hunk) and blank-only hunks
            # may differ
            sm = difflib.SequenceMatcher(None, transformed_body, rest,
                                         autojunk=False)
            rewrap_hunks = 0
            blank_hunks = 0
            bad = []
            for tag, i1, i2, j1, j2 in sm.get_opcodes():
                if tag == "equal":
                    continue
                deleted = transformed_body[i1:i2]
                inserted = rest[j1:j2]
                if all(l.strip() == "" for l in deleted + inserted):
                    blank_hunks += 1
                    continue
                is_rewrap = (
                    len(deleted) == 1 and
                    any(deleted[0].startswith("pub(crate) fn " + nm + "(") or
                        deleted[0].startswith("pub(crate) async fn " + nm + "(")
                        for nm in REWRAPS_CLAIMED) and
                    tokens_equal_with_trailing_comma_norm(
                        tokenize(deleted[0]), tokenize(NL.join(inserted))))
                if is_rewrap:
                    rewrap_hunks += 1
                    continue
                bad.append((tag, deleted[:2], inserted[:2]))
            print("  " + mod_name + " residue opcodes: rewrap_hunks=" +
                  str(rewrap_hunks) + " blank_hunks=" + str(blank_hunks) +
                  " bad=" + str(len(bad)))
            for tag, d, ins in bad[:10]:
                print("    BAD " + tag + ": -" + str(d)[:90] + " +" + str(ins)[:90])
            ok = (not bad) and rewrap_hunks == expected_rewraps
        else:
            print("  " + mod_name + " residue: EXACT (byte-ident body)")
        return ok
    # onboarding body: base idx [ux_dash_start+3, cat_dash_start-1)
    #   (banner end +1 .. sub-range trailing blank excluded)
    onb_body_lo = ux_dash_start + 3
    onb_body_hi = cat_dash_start - 1
    cat_body_lo = cat_dash_start + 3
    cat_body_hi = fam_hi - 1
    onb_ok = account_module(onb, "onboarding.rs", onb_banner,
                            onb_body_lo, onb_body_hi, 2)
    cat_ok = account_module(cat, "catalog.rs", cat_banner,
                            cat_body_lo, cat_body_hi, 0)
    check(onb_ok, "onboarding.rs fully accounted: header + banner + transformed base body")
    check(cat_ok, "catalog.rs fully accounted: header + banner + transformed base body")
    # the two dropped separator blanks
    dropped = [base_lib[cat_dash_start - 1], base_lib[fam_hi - 1]]
    print("  dropped separator lines (in carved range, in neither module nor head lib):")
    print("    base L" + str(cat_dash_start) + " = " + repr(dropped[0])[:60])
    print("    base L" + str(fam_hi) + " = " + repr(dropped[1])[:60])
    check(dropped[0].strip() == "" and dropped[1].strip() == "",
          "both unaccounted carved lines are blank separators (formatting-only)")
    # header content: //! doc + use lines only (new content, documented)
    for mod_lines, mod_name, banner_idx, use_expect in (
            (onb, "onboarding.rs", onb_banner,
             ["claims_for", "lexicon_index", "media_ids", "now_secs",
              "pack_assessments", "pack_units", "packcache", "packs",
              "progress", "rfc3339_utc", "writing_tasks"]),
            (cat, "catalog.rs", cat_banner,
             ["PackGoals", "band_sort_key", "data_dir", "now_secs",
              "pack_goal_files", "packs", "progress", "rfc3339_utc"])):
        header_text = NL.join(mod_lines[:banner_idx])
        missing = [u for u in use_expect if u not in header_text]
        check(not missing, mod_name + " header use-set contains all expected imports"
              + ("" if not missing else " missing: " + str(missing)))
        doc_lines = [l for l in mod_lines[:banner_idx] if l.startswith("//!")]
        check(len(doc_lines) >= 3,
              mod_name + " header carries the //! module-doc block (slice-C/home.rs convention)")

    print("=" * 78)
    print("BLOCK 6 - command table (brace-balance span + token-scanned lists)")
    print("=" * 78)
    def command_span(lines):
        start = None
        for i, line in enumerate(lines):
            if line.startswith("macro_rules! lts_command_table {"):
                start = i
                break
        if start is None:
            raise AssertionError("macro_rules! lts_command_table not found")
        depth = 0
        macro_close = None
        end = None
        i = start
        while i < len(lines):
            db, dp = line_delta(lines[i])
            depth += db
            if macro_close is None and depth == 0 and i > start:
                macro_close = i
            if "SERVE_COMMAND_NAMES: &[&str] = lts_command_table!(emit_serve_command_names;);" in lines[i]:
                end = i
                break
            i += 1
        if end is None:
            raise AssertionError("SERVE_COMMAND_NAMES terminator not found")
        # sanity: the macro body must close BEFORE the SERVE_COMMAND_NAMES line
        if macro_close is None or macro_close >= end:
            raise AssertionError("macro body does not close before the SERVE line")
        return lines[start:end + 1], end - start + 1
    base_span, base_span_len = command_span(base_lib)
    head_span, head_span_len = command_span(head_lib)
    check(base_span == head_span, "command-table span byte-identical base vs head")
    print("  span length: base=" + str(base_span_len) + " head=" + str(head_span_len))
    check(base_span_len == 170, "command-table span == 170 lines (contract)")

    def desktop_only_list(lines):
        wi = None
        for i, line in enumerate(lines):
            if line.startswith("fn wire_commands("):
                wi = i
                break
        if wi is None:
            raise AssertionError("wire_commands not found")
        marker = "lts_command_table!("
        j = wi
        while j < len(lines) and marker not in lines[j]:
            j += 1
        if j >= len(lines):
            raise AssertionError("lts_command_table! call not found in wire_commands")
        k = lines[j].index(marker) + len(marker)
        region = lines[j][k:] + NL + NL.join(lines[j + 1:j + 40])
        toks = tokenize(region)
        # the macro matcher is ($emit:ident; $($desktop_only:ident),* ...):
        # skip the emit generator (before the ';'), then the desktop-only
        # idents until the closing paren
        ids = []
        semi_seen = False
        for t in toks:
            if t[0] == "p" and t[1] == ")":
                break
            if t[0] == "p" and t[1] == ";":
                semi_seen = True
                continue
            if semi_seen and t[0] == "id":
                ids.append(t[1])
        return ids
    def shared_list(lines):
        mi = None
        for i, line in enumerate(lines):
            if line.startswith("macro_rules! lts_command_table {"):
                mi = i
                break
        j = mi
        while j < len(lines) and "$($desktop_only,)*" not in lines[j]:
            j += 1
        region = NL.join(lines[j + 1:j + 160])
        toks = tokenize(region)
        idents = []
        for t in toks:
            if t[0] == "p" and t[1] == ")":
                break
            if t[0] == "id":
                idents.append(t[1])
        return idents
    base_desktop = desktop_only_list(base_lib)
    head_desktop = desktop_only_list(head_lib)
    base_shared = shared_list(base_lib)
    head_shared = shared_list(head_lib)
    check(base_desktop == head_desktop,
          "desktop-only ordered name list equal (n=" + str(len(base_desktop)) + ")")
    check(len(base_desktop) == 5, "desktop-only list == 5 idents")
    check(base_shared == head_shared,
          "shared ordered name list equal (n=" + str(len(base_shared)) + ")")
    check(len(base_shared) == 112, "shared list == 112 idents")

    # tauri command conservation + the 15 moved commands carry the attribute
    def tauri_count(lines):
        return sum(1 for l in lines if l.strip().startswith("#[tauri::command"))
    base_tauri = tauri_count(base_lib)
    head_tauri = tauri_count(head_lib) + tauri_count(onb) + tauri_count(cat)
    check(base_tauri == head_tauri,
          "#[tauri::command] conservation: base " + str(base_tauri) +
          " == head(lib+modules) " + str(head_tauri))
    missing_attr = []
    for name in MOVED_COMMANDS:
        mod_list = onb if name in ("privacy_notice", "available_packs", "install_pack") else cat
        found = False
        for d in scan_decls(mod_list, 0, len(mod_list))[0]:
            if d["name"] == name:
                lead = mod_list[d["start"]:d["start"] + 1]
                # attribute sits in the leading lines: check the line above
                # the signature within the decl block
                block = mod_list[d["start"]:d["end"] + 1]
                if any(l.strip().startswith("#[tauri::command") for l in block):
                    found = True
                break
        if not found:
            missing_attr.append(name)
    check(not missing_attr, "all 15 moved commands carry #[tauri::command] in their module"
          + ("" if not missing_attr else " missing: " + str(missing_attr)))

    print("=" * 78)
    print("BLOCK 7 - carved defs gone / neighbours stay / glue anchors")
    print("=" * 78)
    # name-only presence scan (NO end tracking): head lib.rs carries the
    # 13k-line mod tests whose multi-line raw strings defeat line-based
    # depth tracking; an existence check only needs the decl header line.
    head_decl_names = set()
    for i in range(len(head_lib)):
        d = decl_kind_at(head_lib, i)
        if d is not None:
            head_decl_names.add(d[1])
    carved_names = set(d["name"] for d in decls)
    still_present = carved_names & head_decl_names
    check(not still_present, "all 39 carved defs gone from head lib.rs"
          + ("" if not still_present else " still present: " + str(sorted(still_present))))
    missing_neighbors = [n for n in NEIGHBORS_STAY if n not in head_decl_names]
    check(not missing_neighbors, "neighbours stay in head lib.rs"
          + ("" if not missing_neighbors else " missing: " + str(missing_neighbors)))
    glue_lines = ["mod catalog;", "mod onboarding;",
                  "pub(crate) use catalog::*;", "pub(crate) use onboarding::*;"]
    for g in glue_lines:
        check(g in head_lib, "glue line present: " + g)
    # anchor adjacency in head
    def idx_of(lines, text):
        for i, l in enumerate(lines):
            if l == text:
                return i
        return None
    mc = idx_of(head_lib, "mod catalog;")
    me = idx_of(head_lib, "mod explain;")
    no = idx_of(head_lib, "mod onboarding;")
    nf = idx_of(head_lib, "mod netfetch;")
    check(mc is not None and me is not None and mc + 1 == me,
          "mod catalog; sits immediately before mod explain;")
    check(no is not None and nf is not None and no == nf + 1,
          "mod onboarding; sits immediately after mod netfetch;")
    uc = idx_of(head_lib, "pub(crate) use catalog::*;")
    uh = idx_of(head_lib, "pub(crate) use home::*;")
    uo = idx_of(head_lib, "pub(crate) use onboarding::*;")
    check(uc is not None and uh == uc + 1 and uo == uh + 1,
          "glob re-exports in rustfmt-sorted run: catalog, home, onboarding")

    print("=" * 78)
    print("BLOCK 8 - test census whole-file")
    print("=" * 78)
    def test_count(lines):
        c = 0
        for l in lines:
            s = l.strip()
            if s.startswith("#[test]") or s.startswith("#[tokio::test]"):
                c += 1
        return c
    bt = test_count(base_lib)
    ht = test_count(head_lib) + test_count(onb) + test_count(cat)
    check(bt == ht, "test-function census equal base vs head(lib+modules): " +
          str(bt) + " == " + str(ht) + " (no tests moved, none added)")

    # ---- negative controls ----
    if args.negctl:
        print("=" * 78)
        print("BLOCK 9 - negative controls (renamed corrupted copies, scratch)")
        print("=" * 78)
        import os
        import shutil
        ncdir = wt + "/.review-negctl-d"
        os.makedirs(ncdir, exist_ok=True)
        detected = 0
        total = 0

        # NC1: corrupt a string literal inside a carved decl in onboarding.rs
        nc1_path = ncdir + "/nc1_onboarding.rs"
        shutil.copyfile(wt + "/" + ONB, nc1_path)
        nc1 = read_file_lines(nc1_path)
        # find decl privacy_notice, corrupt the first string token in it
        target = None
        for d in scan_decls(nc1, 0, len(nc1))[0]:
            if d["name"] == "privacy_notice":
                target = d
                break
        corrupted = False
        for i in range(target["start"], target["end"] + 1):
            toks = tokenize(nc1[i])
            for t in toks:
                if t[0] == "str" and len(t[1]) > 3:
                    s = t[1]
                    # flip one char inside the string content
                    q = s.find('"')
                    pos = q + 1
                    if pos < len(s) - 1:
                        ch = s[pos]
                        newch = "Z" if ch != "Z" else "Q"
                        s2 = s[:pos] + newch + s[pos + 1:]
                        nc1[i] = nc1[i].replace(s, s2, 1)
                        corrupted = True
                    break
            if corrupted:
                break
        check(corrupted, "NC1: string corruption applied to privacy_notice")
        # re-run the per-decl comparison against the corrupted copy
        nc1_map = {}
        for d in scan_decls(nc1, 0, len(nc1))[0]:
            nc1_map.setdefault(d["name"], []).append(d)
        base_decl = None
        for d in decls:
            if d["name"] == "privacy_notice":
                base_decl = d
                break
        base_text = fam_lines[base_decl["start"]:base_decl["end"] + 1]
        m = nc1_map["privacy_notice"][0]
        mod_text = nc1[m["start"]:m["end"] + 1]
        transformed = transform_decl(base_text)
        nc1_detected = not (base_text == mod_text or
                            (len(base_text) == len(mod_text) and transformed == mod_text) or
                            tokens_equal_with_trailing_comma_norm(
                                tokenize(NL.join(transformed)), tokenize(NL.join(mod_text))))
        total += 1
        if nc1_detected:
            detected += 1
        print("  NC1 string corruption in carved decl: " +
              ("DETECTED" if nc1_detected else "NOT DETECTED"))

        # NC2: corrupt one byte in head lib.rs OUTSIDE the family range
        nc2_path = ncdir + "/nc2_lib.rs"
        shutil.copyfile(wt + "/" + LIB, nc2_path)
        nc2 = read_file_lines(nc2_path)
        # pick a line well past the family region, containing a lowercase letter
        corr_idx = None
        for i in range(fam_hi + 200, len(nc2)):
            if any("a" <= ch <= "z" for ch in nc2[i]):
                corr_idx = i
                break
        ch = nc2[corr_idx]
        first_lower = None
        for k, c in enumerate(ch):
            if "a" <= c <= "z":
                first_lower = k
                break
        nc2[corr_idx] = ch[:first_lower] + "z" + ch[first_lower + 1:]
        nc2_same = reconstructed == nc2
        nc2_detected = not nc2_same
        total += 1
        if nc2_detected:
            detected += 1
        print("  NC2 out-of-range lib corruption: " +
              ("DETECTED" if nc2_detected else "NOT DETECTED"))

        # NC3: delete a struct field line from a carved struct in catalog.rs
        nc3_path = ncdir + "/nc3_catalog.rs"
        shutil.copyfile(wt + "/" + CAT, nc3_path)
        nc3 = read_file_lines(nc3_path)
        target3 = None
        for d in scan_decls(nc3, 0, len(nc3))[0]:
            if d["kind"] == "struct":
                target3 = d
                break
        field_idx = None
        for i in range(target3["start"] + 1, target3["end"]):
            if nc3[i].startswith("    pub(crate) ") and ":" in nc3[i]:
                field_idx = i
                break
        del nc3[field_idx]
        # re-scan; the struct decl now ends differently -> compare tokens
        nc3_map = {}
        for d in scan_decls(nc3, 0, len(nc3))[0]:
            nc3_map.setdefault(d["name"], []).append(d)
        base_decl3 = None
        for d in decls:
            if d["name"] == target3["name"]:
                base_decl3 = d
                break
        base_text3 = fam_lines[base_decl3["start"]:base_decl3["end"] + 1]
        m3 = nc3_map[target3["name"]][0]
        mod_text3 = nc3[m3["start"]:m3["end"] + 1]
        transformed3 = transform_decl(base_text3)
        nc3_detected = not (base_text3 == mod_text3 or
                            (len(base_text3) == len(mod_text3) and transformed3 == mod_text3) or
                            tokens_equal_with_trailing_comma_norm(
                                tokenize(NL.join(transformed3)), tokenize(NL.join(mod_text3))))
        total += 1
        if nc3_detected:
            detected += 1
        print("  NC3 carved-struct field deletion: " +
              ("DETECTED" if nc3_detected else "NOT DETECTED"))
        check(detected == total, "all 3 negative controls DETECTED (" +
              str(detected) + "/" + str(total) + ")")
        shutil.rmtree(ncdir, ignore_errors=True)

    print("=" * 78)
    if fails:
        print("RESULT: REVIEWER PROOF FAILED (" + str(len(fails)) + " checks)")
        for f in fails:
            print("  FAIL: " + f)
        return 1
    print("RESULT: REVIEWER PROOF PASSED - slice-D pure move independently proven")
    return 0


if __name__ == "__main__":
    sys.exit(main())