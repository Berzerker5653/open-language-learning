#!/usr/bin/env python3
"""REVIEW-SPLIT-RUST-LIBRS-001-H reviewer proof (independent algorithm).

Usage: python3 review_verify_h.py --repo <worktree-or-repo> --base <BASE_SHA>

Subject: slice-H carve commit (PROGRESS-STATS memory stats strip -> stats.rs)
against the pre-carve tree at <BASE_SHA>. Head lib.rs / stats.rs are read from
--repo working files (so negative controls can corrupt copies); base files come
from git objects (git -C repo show base:path).

ALGORITHM FAMILY (distinct from the lane runner verify_pure_move_h.py, which
is a regex line-state-machine + byte reconstruction, and from REVIEW-G's
lexer-tiling + patch-splice proof):
  1. A purpose-built Rust-subset lexer (strings/char literals/line+block
     comments opaque) drives a WHOLE-SECTION token-stream equality: the base
     item region vs the module item region after exactly the 12 derived
     'pub ( crate )' token groups are located IN THE TOKEN STREAM, classified
     against the sanctioned set (2 fn decls + 3 struct decls + 7 field lines),
     and stripped. Comment tokens are compared as a separate byte stream.
  2. INDEPENDENT RANGE ARITHMETIC on the lib.rs removal: the carved range is
     re-derived from first principles (banner title anchor + next-banner
     anchor), and a TWO-POINTER WALK base->head proves head == base with
     exactly two single-line insertions at pinned anchors and exactly one
     contiguous 144-line deletion at the derived range - every other byte
     pair-equal. No reconstruction, no diff parsing.
  3. difflib opcode classification of the item regions (prefix-only replaces,
     zero inserts/deletes, residue dump) plus the whole-section compare
     (sanctioned EOF trailing-blank boundary).
  4. Per-declaration spans via lexer-aware brace matching (string/comment
     content cannot perturb depth), per-decl token equality, attribute-line
     byte identity.
  5. Rewrap set DERIVED by char-length arithmetic (never assumed).
  6. String/comment-aware lts_command_table! macro span, byte identity,
     name-list membership, position shift.
  7. Wiring/conservation census: tauri::command attributes, carved-defs-gone
     scan, stay-side consumption of every sanctioned prefix (2 call sites +
     7 field reads), stats.rs module accounting, use-block import resolution
     at the code commit, glue uniqueness + rustfmt-sorted positions.

Exit 0 = proven. Exit 1 = proof failed (details printed). ASCII output only.
"""
import argparse
import difflib
import re
import subprocess
import sys

LIB = "apps/desktop/src-tauri/src/lib.rs"
MOD = "apps/desktop/src-tauri/src/stats.rs"

BANNER_SEP = "// " + "-" * 75
BANNER_TITLE = "// PROGRESS-STATS-001 (market audit U7/U14): the memory stats strip."
NEXT_BANNER_TITLE = "// GAME-001"

STATS_NAMES = ["BandRetention", "ActivityDay", "MemoryStats", "memory_stats_at", "memory_stats"]
PREFIX_FNS = {"memory_stats_at", "memory_stats"}
PREFIX_STRUCTS = {"BandRetention", "ActivityDay", "MemoryStats"}
PREFIX_FIELDS = {
    "BandRetention": {"retention_pct"},
    "ActivityDay": {"date", "events"},
    "MemoryStats": {"due_today", "est_minutes", "band_retention", "activity_days"},
}
PRIVATE_FIELDS = {"BandRetention": {"band", "scheduled_items"}}
SANCTIONED_FIELD_TOTAL = 7
SANCTIONED_TOTAL = 12
MAX_WIDTH = 100
EXPECTED_MAX_WIDTH = 93
MACRO_DEF = "macro_rules! lts_command_table"
CARVE_LINES = 144
GLUE1 = "mod stats;"
GLUE2 = "pub(crate) use stats::*;"
BASE_WC = 22739
HEAD_WC = 22597
MOD_WC = 158
ITEM_LINES = 136

results = []


def check(name, ok, detail=""):
    results.append((name, ok, detail))
    tag = "[ok]  " if ok else "[FAIL]"
    print(tag + " " + name + (("  -- " + detail) if detail else ""))
    return ok


def git(repo, *args):
    r = subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit("git " + " ".join(args) + " failed: " + r.stderr)
    return r.stdout


def read_head(repo, path):
    with open(repo + "/" + path, encoding="utf-8") as f:
        return f.read()


# --------------------------------------------------------------------------
# Rust-subset lexer. Kinds: comment (line), bcomment (block), string, char,
# ident, number, punct. Comments/strings are opaque; nothing inside them can
# perturb brace depth or token equality.
# --------------------------------------------------------------------------
def lex(text):
    toks = []  # (kind, value, line)
    i = 0
    n = len(text)
    line = 1
    while i < n:
        c = text[i]
        if c == "\n":
            line += 1
            i += 1
            continue
        if c in " \t\r":
            i += 1
            continue
        if text.startswith("//", i):
            j = text.find("\n", i)
            if j < 0:
                j = n
            toks.append(("comment", text[i:j], line))
            i = j
            continue
        if text.startswith("/*", i):
            depth = 1
            j = i + 2
            while j < n and depth > 0:
                if text.startswith("/*", j):
                    depth += 1
                    j += 2
                elif text.startswith("*/", j):
                    depth -= 1
                    j += 2
                else:
                    if text[j] == "\n":
                        line += 1
                    j += 1
            toks.append(("bcomment", text[i:j], line))
            i = j
            continue
        if c == '"':
            # raw string? r"..." or r#"..."#
            if i > 0 and text[i - 1] in "rR" and (i < 2 or not (text[i - 2].isalnum() or text[i - 2] == "_")):
                k = i - 1
                hashes = 0
                while k + 1 < n and text[k + 1] == "#":
                    hashes += 1
                    k += 1
                # k points at the opening quote; find closing '"' + hashes
                j = k + 1
                close = '"' + "#" * hashes
                p = text.find(close, j)
                end = (p + len(close)) if p >= 0 else n
            else:
                j = i + 1
                while j < n:
                    if text[j] == "\\":
                        # string continuation: backslash + newline (or \r\n)
                        if j + 1 < n and text[j + 1] == "\n":
                            line += 1
                        elif j + 2 < n and text[j + 1] == "\r" and text[j + 2] == "\n":
                            line += 1
                        j += 2
                        continue
                    if text[j] == '"':
                        j += 1
                        break
                    if text[j] == "\n":
                        line += 1
                    j += 1
                else:
                    end = n
                end = j
            toks.append(("string", text[i:end], line))
            i = end
            continue
        if c == "'":
            # char literal vs lifetime: 'X', '\n', '\'', etc.
            lit = None
            if i + 2 < n and text[i + 1] == "\\" and text[i + 2] == "'":
                lit = text[i : i + 4]
            elif (
                i + 2 < n
                and text[i + 2] == "'"
                and (not text[i + 1].isalnum())
            ):
                lit = text[i : i + 3]
            if lit:
                toks.append(("char", lit, line))
                i += len(lit)
                continue
            toks.append(("punct", "'", line))
            i += 1
            continue
        if c.isalpha() or c == "_":
            j = i
            while j < n and (text[j].isalnum() or text[j] == "_"):
                j += 1
            toks.append(("ident", text[i:j], line))
            i = j
            continue
        if c.isdigit():
            j = i
            while j < n and (text[j].isdigit() or text[j] == "_"):
                j += 1
            if j < n and text[j] == "." and j + 1 < n and text[j + 1].isdigit():
                j += 1
                while j < n and (text[j].isdigit() or text[j] == "_"):
                    j += 1
            while j < n and text[j].isalpha():
                j += 1
            toks.append(("number", text[i:j], line))
            i = j
            continue
        toks.append(("punct", c, line))
        i += 1
    return toks


def code_tokens(toks):
    return [(k, v) for (k, v, ln) in toks if k not in ("comment", "bcomment")]


def comment_tokens(toks):
    return [(k, v) for (k, v, ln) in toks if k in ("comment", "bcomment")]


def find_prefix_groups(toks):
    """Return indices of 'pub' tokens forming pub(crate) groups."""
    idxs = []
    for i in range(len(toks) - 3):
        if (
            toks[i][0] == "ident"
            and toks[i][1] == "pub"
            and toks[i + 1][0] == "punct"
            and toks[i + 1][1] == "("
            and toks[i + 2][0] == "ident"
            and toks[i + 2][1] == "crate"
            and toks[i + 3][0] == "punct"
            and toks[i + 3][1] == ")"
        ):
            idxs.append(i)
    return idxs


def strip_prefix_groups(toks, idxs):
    drop = set()
    for i in idxs:
        drop.update((i, i + 1, i + 2, i + 3))
    return [t for k, t in enumerate(toks) if k not in drop]


# --------------------------------------------------------------------------
# Section discovery (independent anchors)
# --------------------------------------------------------------------------
def unique_hit(lines, pred, why):
    hits = [i for i, ln in enumerate(lines) if pred(ln)]
    if len(hits) != 1:
        raise AssertionError("anchor not unique (%d hits): %s" % (len(hits), why))
    return hits[0]


def derive_section(lines):
    """Return dict with banner_start, banner_end(incl), items_start,
    items_end_excl (item region, excludes trailing blank), trailing_blank_idx,
    next_banner_sep_idx. 0-based."""
    title_i = unique_hit(lines, lambda ln: ln == BANNER_TITLE, "PROGRESS-STATS banner title")
    banner_start = title_i - 1
    if lines[banner_start] != BANNER_SEP:
        raise AssertionError("banner opening separator missing")
    j = title_i + 1
    while j < len(lines) and lines[j] != BANNER_SEP:
        j += 1
    if j >= len(lines):
        raise AssertionError("banner closing separator not found")
    banner_end = j  # closing separator index
    blank_after = banner_end + 1
    if lines[blank_after] != "":
        raise AssertionError("expected blank after closing separator")
    items_start = blank_after + 1
    next_title = unique_hit(
        lines[banner_end:], lambda ln: ln.startswith(NEXT_BANNER_TITLE), "GAME-001 title"
    ) + banner_end
    next_sep = next_title - 1
    if lines[next_sep] != BANNER_SEP:
        raise AssertionError("GAME-001 opening separator missing before title")
    trailing_blank = next_sep - 1
    if lines[trailing_blank] != "":
        raise AssertionError("expected trailing blank before GAME-001 separator, got %r" % lines[trailing_blank])
    items_end = trailing_blank  # item region is [items_start, trailing_blank)
    return {
        "banner_start": banner_start,
        "banner_end": banner_end,
        "items_start": items_start,
        "items_end": items_end,
        "trailing_blank": trailing_blank,
        "next_sep": next_sep,
    }


def decl_span(lines, name, toks, allow_prefix):
    """Lexer-aware span of a top-level decl named `name`: from the decl line
    through the line of its matching closing brace. Returns (start_line_0based,
    end_line_0based_inclusive)."""
    pat = re.compile("^(?:pub[(]crate[)][ ]+)?(?:async[ ]+)?(?:fn|struct)[ ]+" + re.escape(name) + "[ ]*[{(]")
    hits = [i for i, ln in enumerate(lines) if pat.match(ln)]
    if len(hits) != 1:
        raise AssertionError("decl anchor not unique for %s: %d hits" % (name, len(hits)))
    start = hits[0]
    # brace depth from tokens on/after the decl line
    depth = 0
    seen = 0
    for (k, v, ln) in toks:
        if ln < start + 1:
            continue
        if k == "punct" and v == "{":
            depth += 1
            seen += 1
        elif k == "punct" and v == "}":
            depth -= 1
            if depth == 0 and seen > 0:
                return start, ln - 1  # 0-based index of the closing-brace line
    raise AssertionError("unterminated decl span for %s" % name)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--base", required=True)
    ap.add_argument("--code", default="(worktree head)")
    args = ap.parse_args()
    repo = args.repo
    base_sha = args.base

    base_lib_text = git(repo, "show", base_sha + ":" + LIB)
    head_lib_text = read_head(repo, LIB)
    mod_text = read_head(repo, MOD)
    base_lib = base_lib_text.splitlines()
    head_lib = head_lib_text.splitlines()
    mod_lines = mod_text.splitlines()

    print("REVIEW-SPLIT-RUST-LIBRS-001-H reviewer proof")
    print("  repo:  " + repo)
    print("  base:  " + base_sha + " (git objects)")
    print("  head:  worktree files (" + args.code + ")")
    print("")

    # ---- S1: line-count arithmetic --------------------------------------
    check("S1 wc base lib.rs == 22739", len(base_lib) == BASE_WC, "measured %d" % len(base_lib))
    check("S1 wc head lib.rs == 22597", len(head_lib) == HEAD_WC, "measured %d" % len(head_lib))
    check("S1 wc stats.rs == 158", len(mod_lines) == MOD_WC, "measured %d" % len(mod_lines))
    check(
        "S1 arithmetic 22739 - 144 + 2 == 22597",
        BASE_WC - CARVE_LINES + 2 == HEAD_WC == len(head_lib),
    )

    # ---- S2: carve range derivation (independent anchors) ----------------
    sec = derive_section(base_lib)
    removed = base_lib[sec["banner_start"] : sec["trailing_blank"] + 1]
    n_removed = len(removed)
    banner_n = sec["banner_end"] - sec["banner_start"] + 1
    items_n = sec["items_end"] - sec["items_start"]
    check(
        "S2 carved range = 144 lines (6 banner + 1 blank + 136 items + 1 trailing blank)",
        n_removed == CARVE_LINES
        and banner_n == 6
        and items_n == ITEM_LINES
        and removed[0] == BANNER_SEP
        and removed[banner_n - 1] == BANNER_SEP
        and removed[banner_n] == ""
        and removed[-1] == "",
        "measured removed=%d banner=%d items=%d (base L%d-L%d)"
        % (n_removed, banner_n, items_n, sec["banner_start"] + 1, sec["trailing_blank"] + 1),
    )
    check(
        "S2 banner title line is the PROGRESS-STATS title, 4-line comment run",
        removed[1] == BANNER_TITLE
        and all(removed[k].startswith("//") for k in range(1, 5)),
    )
    # neighbors: blank line before banner; GAME-001 separator right after
    check(
        "S2 neighbors: blank before banner, GAME-001 separator after trailing blank",
        base_lib[sec["banner_start"] - 1] == ""
        and base_lib[sec["next_sep"]] == BANNER_SEP
        and base_lib[sec["next_sep"] + 1].startswith(NEXT_BANNER_TITLE),
    )
    base_items = base_lib[sec["items_start"] : sec["items_end"]]
    # Module bounds: the module section runs to EOF (no GAME-001 neighbor,
    # no trailing blank at EOF) - derive independently of the base anchors.
    m_title = unique_hit(mod_lines, lambda ln: ln == BANNER_TITLE, "module banner title")
    mod_banner_start = m_title - 1
    if mod_lines[mod_banner_start] != BANNER_SEP:
        raise AssertionError("module banner opening separator missing")
    mj = m_title + 1
    while mj < len(mod_lines) and mod_lines[mj] != BANNER_SEP:
        mj += 1
    mod_banner_end = mj
    if mod_lines[mod_banner_end + 1] != "":
        raise AssertionError("module: expected blank after closing separator")
    mod_items_start = mod_banner_end + 2
    mod_items = mod_lines[mod_items_start:]
    check(
        "S2 module item region == 136 lines to EOF (no trailing blank at EOF)",
        len(mod_items) == ITEM_LINES and mod_items[-1] == "}",
        "measured %d" % len(mod_items),
    )

    # ---- S12 (early): banner block byte identity -------------------------
    base_banner = base_lib[sec["banner_start"] : sec["banner_end"] + 1]
    mod_banner = mod_lines[mod_banner_start : mod_banner_end + 1]
    check("S12 banner block (6 lines) byte-identical base vs module", base_banner == mod_banner)

    # ---- S3: two-pointer walk base -> head -------------------------------
    i = j = 0
    glue1 = glue2 = carve_skipped = False
    walk_fail = None
    while i < len(base_lib) and j < len(head_lib):
        b = base_lib[i]
        h = head_lib[j]
        # (a) contiguous carved-range deletion at the derived position
        if not carve_skipped and i == sec["banner_start"]:
            i += CARVE_LINES
            carve_skipped = True
            continue
        if b == h:
            i += 1
            j += 1
            continue
        # (b) glue insertion 1: 'mod stats;' right after 'mod settings;'
        if not glue1 and h == GLUE1 and i > 0 and j > 0 and base_lib[i - 1] == "mod settings;" and head_lib[j - 1] == "mod settings;":
            glue1 = True
            j += 1
            continue
        # (c) glue insertion 2: glob re-export right after the settings re-export
        if not glue2 and h == GLUE2 and i > 0 and j > 0 and base_lib[i - 1] == "pub(crate) use settings::*;":
            glue2 = True
            j += 1
            continue
        walk_fail = "base L%d != head L%d: %r vs %r" % (i + 1, j + 1, b, h)
        break
    if walk_fail is None and (i != len(base_lib) or j != len(head_lib)):
        walk_fail = "length mismatch: base consumed %d/%d, head consumed %d/%d" % (
            i, len(base_lib), j, len(head_lib),
        )
    check(
        "S3 two-pointer walk: head == base + 2 pinned glue insertions - 1 contiguous 144-line carve, nothing else",
        walk_fail is None and glue1 and glue2 and carve_skipped,
        walk_fail or "glue1=%s glue2=%s carve_skipped=%s" % (glue1, glue2, carve_skipped),
    )
    # glue uniqueness + rustfmt-sorted positions in head
    g1_hits = [k for k, ln in enumerate(head_lib) if ln == GLUE1]
    g2_hits = [k for k, ln in enumerate(head_lib) if ln == GLUE2]
    sorted_ok = False
    if len(g1_hits) == 1:
        k = g1_hits[0]
        sorted_ok = (
            head_lib[k - 1] == "mod settings;"
            and head_lib[k + 1] == "mod util;"
            and "settings" < "stats" < "util"
        )
    check("S3 glue 'mod stats;' unique, between 'mod settings;' and 'mod util;' (rustfmt-sorted)", sorted_ok and len(g1_hits) == 1)
    g2_sorted = False
    if len(g2_hits) == 1:
        k = g2_hits[0]
        g2_sorted = head_lib[k - 1] == "pub(crate) use settings::*;" and head_lib[k + 1].startswith("pub(crate) use util::{")
    check("S3 glue 'pub(crate) use stats::*;' unique, after the settings re-export, before util (rustfmt-sorted)", g2_sorted and len(g2_hits) == 1)

    # ---- S4: whole-section token-stream equality -------------------------
    # region-local sanity: no line-continuation backslashes inside the item
    # regions (they would desync region-local line numbering)
    check(
        "S4 no string-continuation backslashes at EOL inside either item region",
        not any(ln.endswith("\\") for ln in base_items) and not any(ln.endswith("\\") for ln in mod_items),
    )
    base_toks = lex(chr(10).join(base_items))
    mod_toks = lex(chr(10).join(mod_items))
    base_groups = find_prefix_groups(base_toks)
    mod_groups = find_prefix_groups(mod_toks)
    check("S4 base item region carries ZERO pub(crate) groups", len(base_groups) == 0, "measured %d" % len(base_groups))
    check("S4 module item region carries exactly 12 pub(crate) groups", len(mod_groups) == SANCTIONED_TOTAL, "measured %d" % len(mod_groups))
    # classify each module prefix group by its source line (region-relative)
    fn_names_seen = set()
    struct_names_seen = set()
    field_names_seen = []
    classify_fail = []
    for g in mod_groups:
        ln_no = mod_toks[g][2]  # line within the item-region text (1-based)
        raw = mod_items[ln_no - 1]
        stripped = raw.replace("pub(crate) ", "", 1)
        m = re.match("^(?:async )?fn ([A-Za-z_][A-Za-z0-9_]*)", stripped)
        if m:
            fn_names_seen.add(m.group(1))
            continue
        m = re.match("^struct ([A-Za-z_][A-Za-z0-9_]*)[ ]*[{]", stripped)
        if m:
            struct_names_seen.add(m.group(1))
            continue
        m = re.match("^    ([a-z_][a-z0-9_]*)[:]", stripped)
        if m:
            field_names_seen.append(m.group(1))
            continue
        classify_fail.append("line %d: %r" % (ln_no, raw))
    sanctioned_fn = fn_names_seen == PREFIX_FNS
    sanctioned_struct = struct_names_seen == PREFIX_STRUCTS
    sanctioned_fields = sorted(field_names_seen) == sorted(
        f for s in PREFIX_FIELDS.values() for f in s
    )
    check(
        "S4 the 12 prefix groups classify as 2 sanctioned fn decls + 3 sanctioned struct decls + 7 sanctioned field lines",
        sanctioned_fn and sanctioned_struct and sanctioned_fields and not classify_fail,
        "fn=%s struct=%s fields=%s unclassified=%s" % (sorted(fn_names_seen), sorted(struct_names_seen), sorted(field_names_seen), classify_fail),
    )
    # private fields must NOT be prefixed anywhere in the module item region
    priv_bad = []
    for ln in mod_items:
        m = re.match("^    (pub[(]crate[)][ ]+)?([a-z_][a-z0-9_]*)[:]", ln)
        if m and m.group(2) in PRIVATE_FIELDS["BandRetention"] and m.group(1):
            priv_bad.append(ln)
    check("S4 BandRetention.band/.scheduled_items carry NO prefix (internal-only, byte-identical)", not priv_bad, str(priv_bad))
    # token-stream equality after stripping the 12 derived groups
    base_code = code_tokens(base_toks)
    mod_code_stripped = code_tokens(strip_prefix_groups(mod_toks, mod_groups))
    check(
        "S4 whole-section token streams EXACTLY equal after stripping the 12 derived prefix groups",
        base_code == mod_code_stripped,
        "" if base_code == mod_code_stripped else "base %d tokens vs module %d tokens; first diff at %s" % (
            len(base_code), len(mod_code_stripped),
            next((k for k in range(min(len(base_code), len(mod_code_stripped))) if base_code[k] != mod_code_stripped[k]), "length"),
        ),
    )
    base_comments = comment_tokens(base_toks)
    mod_comments = comment_tokens(mod_toks)
    check("S4 comment stream (doc comments) byte-identical base vs module", base_comments == mod_comments, "%d vs %d comments" % (len(base_comments), len(mod_comments)))

    # ---- S5: per-decl spans + token equality -----------------------------
    per_decl_fail = []
    decl_line_counts = {}
    group_counts = {}
    for name in STATS_NAMES:
        try:
            b_start, b_end = decl_span(base_items, name, base_toks, False)
            m_start, m_end = decl_span(mod_items, name, mod_toks, True)
            b_span = base_items[b_start : b_end + 1]
            m_span = mod_items[m_start : m_end + 1]
            decl_line_counts[name] = (len(b_span), len(m_span))
            b_toks = lex(chr(10).join(b_span))
            m_toks = lex(chr(10).join(m_span))
            b_groups = find_prefix_groups(b_toks)
            m_groups = find_prefix_groups(m_toks)
            group_counts[name] = (len(b_groups), len(m_groups))
            b_code = code_tokens(b_toks)
            m_code = code_tokens(strip_prefix_groups(m_toks, m_groups))
            if b_code != m_code:
                per_decl_fail.append("%s: token streams differ after prefix strip" % name)
            if comment_tokens(b_toks) != comment_tokens(m_toks):
                per_decl_fail.append("%s: comment streams differ" % name)
            if b_span != m_span and m_groups:
                # spans may differ only by the prefix insertions; verify line-wise
                if len(b_span) != len(m_span):
                    per_decl_fail.append("%s: span line counts differ (%d vs %d)" % (name, len(b_span), len(m_span)))
        except AssertionError as e:
            per_decl_fail.append("%s: %s" % (name, e))
    check(
        "S5 all 5 decls: lexer-aware spans, token+comment streams equal after sanctioned strip",
        not per_decl_fail,
        "; ".join(per_decl_fail),
    )
    expected_counts = {
        "BandRetention": (9, 9),
        "ActivityDay": (5, 5),
        "MemoryStats": (11, 11),
        "memory_stats_at": (98, 98),
        "memory_stats": (5, 5),
    }
    check(
        "S5 decl span line counts match the banked slice-h.log (9/5/11/98/5, equal both sides)",
        decl_line_counts == expected_counts,
        str(decl_line_counts),
    )
    expected_group_counts = {"BandRetention": (0, 2), "ActivityDay": (0, 3), "MemoryStats": (0, 5), "memory_stats_at": (0, 1), "memory_stats": (0, 1)}
    check(
        "S5 per-decl prefix-group counts: base 0 each; module 2/3/5/1/1 = 12 total",
        group_counts == expected_group_counts,
        str(group_counts),
    )
    # attribute lines
    attr_fail = []
    for name in ("BandRetention", "ActivityDay", "MemoryStats"):
        b_start = decl_span(base_items, name, base_toks, False)[0]
        m_start = decl_span(mod_items, name, mod_toks, True)[0]
        if b_start == 0 or m_start == 0:
            attr_fail.append("%s: no attribute line above decl" % name)
            continue
        if base_items[b_start - 1] != "#[derive(Serialize, Debug)]" or mod_items[m_start - 1] != "#[derive(Serialize, Debug)]":
            attr_fail.append("%s: derive attribute differs" % name)
    b_ms = decl_span(base_items, "memory_stats", base_toks, False)[0]
    m_ms = decl_span(mod_items, "memory_stats", mod_toks, True)[0]
    if base_items[b_ms - 1] != "#[tauri::command]" or mod_items[m_ms - 1] != "#[tauri::command]":
        attr_fail.append("memory_stats: tauri::command attribute differs")
    check(
        "S6 attribute lines byte-identical and directly above each decl (3x derive + tauri::command moved with the section)",
        not attr_fail,
        "; ".join(attr_fail),
    )

    # ---- S7: difflib opcode classification + residue dump ----------------
    sm = difflib.SequenceMatcher(a=base_items, b=mod_items, autojunk=False)
    ops = sm.get_opcodes()
    prefix_only = 0
    residue = []

    def prefix_only_pair(old, new):
        # prefix insertion either at column 0 (decl lines) or after the
        # leading indent (field lines)
        if new == "pub(crate) " + old:
            return True
        ind = len(old) - len(old.lstrip(" "))
        return new == old[:ind] + "pub(crate) " + old[ind:]

    for tag, i1, i2, j1, j2 in ops:
        if tag == "equal":
            continue
        if tag == "replace" and (i2 - i1) == (j2 - j1):
            if all(prefix_only_pair(base_items[i1 + d], mod_items[j1 + d]) for d in range(i2 - i1)):
                prefix_only += i2 - i1
                continue
        residue.append((tag, base_items[i1:i2], mod_items[j1:j2]))
    check(
        "S7 difflib item compare: exactly 12 prefix-only replaces, zero inserts/deletes, ZERO residue",
        prefix_only == SANCTIONED_TOTAL and not residue,
        "prefix_only=%d residue=%s" % (prefix_only, residue[:3]),
    )
    # whole-section compare: base section (incl trailing blank) vs module section (EOF)
    base_section = base_lib[sec["banner_start"] : sec["trailing_blank"] + 1]
    mod_section = mod_lines[mod_banner_start:]
    sm2 = difflib.SequenceMatcher(a=base_section, b=mod_section, autojunk=False)
    ops2 = sm2.get_opcodes()
    ws_boundary = 0
    residue2 = []
    for tag, i1, i2, j1, j2 in ops2:
        if tag == "equal":
            continue
        if tag == "replace" and (i2 - i1) == (j2 - j1):
            if all(prefix_only_pair(base_section[i1 + d], mod_section[j1 + d]) for d in range(i2 - i1)):
                continue
            residue2.append(("replace", base_section[i1:i2], mod_section[j1:j2]))
            continue
        if tag == "delete" and (i2 - i1) == 1 and base_section[i1] == "" and i2 == len(base_section):
            ws_boundary += 1
            continue
        residue2.append((tag, base_section[i1:i2], mod_section[j1:j2]))
    check(
        "S7 whole-section difflib: 12 prefix-only replaces + exactly 1 sanctioned EOF trailing-blank delete, ZERO residue",
        ws_boundary == 1 and not residue2,
        "eof_blank=%d residue=%s" % (ws_boundary, residue2[:3]),
    )

    # ---- S8: rewrap derivation by char arithmetic ------------------------
    prefixed_lines = []
    for ln in mod_items:
        if "pub(crate) " in ln:
            prefixed_lines.append(ln)
    widths = [(len(ln), ln) for ln in prefixed_lines]
    over = [ln for w, ln in widths if w > MAX_WIDTH]
    max_w = max((w for w, _ in widths), default=0)
    check(
        "S8 rewrap set DERIVED EMPTY: all 12 prefixed lines <= 100 chars, max == 93",
        len(prefixed_lines) == SANCTIONED_TOTAL and not over and max_w == EXPECTED_MAX_WIDTH,
        "prefixed=%d over=%d max=%d" % (len(prefixed_lines), len(over), max_w),
    )
    # base sig widths quoted by the lane docstring: memory_stats_at 82, memory_stats 74
    b_at = [ln for ln in base_items if ln.startswith("fn memory_stats_at")]
    b_ms2 = [ln for ln in base_items if ln.startswith("async fn memory_stats(")]
    check(
        "S8 base signature widths: memory_stats_at 82, memory_stats 74 (+11 prefix = 93/85 <= 100)",
        len(b_at) == 1 and len(b_ms2) == 1 and len(b_at[0]) == 82 and len(b_ms2[0]) == 74,
        "measured %d / %d" % (len(b_at[0]) if b_at else -1, len(b_ms2[0]) if b_ms2 else -1),
    )

    # ---- S9: command-table macro span ------------------------------------
    def macro_span(lines):
        toks = lex(chr(10).join(lines))
        start = None
        for (k, v, ln) in toks:
            if k == "ident" and v == "macro_rules" and ln:
                # confirm the next ident token on the same line is lts_command_table
                pass
        # simpler: locate the line, then brace-match with lexer tokens from there
        start_line = None
        for idx, ln in enumerate(lines):
            if ln.startswith(MACRO_DEF):
                start_line = idx
                break
        if start_line is None:
            raise AssertionError("macro_rules! lts_command_table not found")
        depth = 0
        seen = 0
        for (k, v, ln) in toks:
            if ln < start_line + 1:
                continue
            if k == "punct" and v == "{":
                depth += 1
                seen += 1
            elif k == "punct" and v == "}":
                depth -= 1
                if depth == 0 and seen > 0:
                    return start_line, ln - 1  # 0-based index of the closing-brace line
        raise AssertionError("unterminated macro span")

    try:
        b_ms_line, b_me_line = macro_span(base_lib)
        h_ms_line, h_me_line = macro_span(head_lib)
        b_macro = base_lib[b_ms_line : b_me_line + 1]
        h_macro = head_lib[h_ms_line : h_me_line + 1]
        check("S9 lts_command_table! macro span 119 lines base == head, byte-identical", len(b_macro) == 119 and len(h_macro) == 119 and b_macro == h_macro, "base %d lines L%d, head %d lines L%d" % (len(b_macro), b_ms_line + 1, len(h_macro), h_ms_line + 1))
        listed = any(ln.strip() == "memory_stats," for ln in h_macro)
        check("S9 carved command 'memory_stats' still listed in the macro name list", listed)
        check("S9 macro position shift == -142 (glue +2, carve -144)", h_ms_line == b_ms_line - 142, "base L%d -> head L%d" % (b_ms_line + 1, h_ms_line + 1))
    except AssertionError as e:
        check("S9 lts_command_table! macro span", False, str(e))

    # ---- S10: wiring / conservation census -------------------------------
    base_cmds = sum(1 for ln in base_lib if ln.strip() == "#[tauri::command]")
    head_cmds = sum(1 for ln in head_lib if ln.strip() == "#[tauri::command]")
    mod_cmds = sum(1 for ln in mod_lines if ln.strip() == "#[tauri::command]")
    check(
        "S10 tauri::command census: head == base - 1 (memory_stats moved with the section), stats.rs carries exactly 1",
        head_cmds == base_cmds - 1 and mod_cmds == 1,
        "base=%d head=%d stats.rs=%d" % (base_cmds, head_cmds, mod_cmds),
    )
    msat_hits = [ln for ln in head_lib if "memory_stats_at" in ln]
    check("S10 memory_stats_at stay-side consumption: exactly 2 call sites in head lib.rs (tests via use super::*)", len(msat_hits) == 2, str([l.strip() for l in msat_hits]))
    field_reads = {
        "due_today": "fresh.due_today",
        "est_minutes": "fresh.est_minutes",
        "band_retention": "fresh.band_retention",
        "retention_pct": "retention_pct",
        "activity_days": "activity_days",
        "date": "d.date ==",
        "events": "d.events ==",
    }
    head_text = chr(10).join(head_lib)
    missing_reads = [k for k, pat in field_reads.items() if pat not in head_text]
    check(
        "S10 all 7 sanctioned field lines consumed by stay-side tests (field-read expressions present in head lib.rs)",
        not missing_reads,
        "missing: %s" % missing_reads,
    )
    # carved defs gone from head lib.rs
    gone_fail = []
    decl_pat = re.compile("^(?:pub[(]crate[)][ ]+)?(?:async[ ]+)?(?:fn|struct|enum|const|static)[ ]+([A-Za-z_][A-Za-z0-9_]*)")
    for name in STATS_NAMES:
        for ln in head_lib:
            m = decl_pat.match(ln)
            if m and m.group(1) == name:
                gone_fail.append("%s still declared in head lib.rs: %r" % (name, ln))
    check("S10 all 5 carved defs gone from head lib.rs (no duplicate declarations)", not gone_fail, "; ".join(gone_fail))

    # ---- S11: stats.rs module accounting + use-block resolution ----------
    doc_n = sum(1 for ln in mod_lines[:20] if ln.startswith("//!"))
    acct_ok = (
        doc_n == 10
        and mod_lines[10] == ""
        and mod_lines[11].startswith("use crate::{")
        and mod_lines[12] == "use serde::Serialize;"
        and mod_lines[13] == "use std::path::Path;"
        and mod_lines[14] == ""
        and mod_lines[15] == BANNER_SEP
        and mod_lines[mod_items_start - 1] == ""
        and doc_n + 1 + 3 + 1 + 6 + 1 + ITEM_LINES == MOD_WC
    )
    check(
        "S11 stats.rs accounting closes: 10 doc + 1 blank + 3 use + 1 blank + 6 banner + 1 blank + 136 items = 158, zero unexplained lines",
        acct_ok,
        "doc=%d items=%d" % (doc_n, ITEM_LINES),
    )
    use_crate = mod_lines[11]
    imported = re.search("use crate::[{][ ]*([^}]+)[}];", use_crate)
    names = [s.strip() for s in imported.group(1).split(",")] if imported else []
    check("S11 crate-root import list parsed: 6 names", names == ["PackGoals", "band_sort_key", "data_dir", "now_secs", "pack_goal_files", "rfc3339_utc"], str(names))
    # resolve each at the code commit (worktree files)
    onb = read_head(repo, "apps/desktop/src-tauri/src/onboarding.rs")
    util = read_head(repo, "apps/desktop/src-tauri/src/util.rs")
    packdata = read_head(repo, "apps/desktop/src-tauri/src/packdata.rs")
    resolve = {
        "PackGoals": ("pub(crate) use packdata::{PackGoals," in head_text) or ("PackGoals" in packdata),
        "band_sort_key": bool(re.search("fn band_sort_key[(]", head_text)),
        "data_dir": bool(re.search("pub[(]crate[)] fn data_dir[(]", onb)) and "pub(crate) use onboarding::*;" in head_text,
        "now_secs": bool(re.search("pub[(]crate[)] fn now_secs[(]", util)),
        "rfc3339_utc": bool(re.search("pub[(]crate[)] fn rfc3339_utc[(]", util)),
        "pack_goal_files": bool(re.search("fn pack_goal_files[(]", head_text)),
    }
    unresolved = [k for k, v in resolve.items() if not v]
    check(
        "S11 all 6 crate-root imports resolve at the code commit (definitions/re-exports located)",
        not unresolved,
        "unresolved: %s" % unresolved,
    )
    check("S11 util re-export line names now_secs + rfc3339_utc explicitly", "pub(crate) use util::{dimension_kebab, fnv1a, now_secs, rfc3339_utc};" in head_text)

    # ---- summary ----------------------------------------------------------
    fails = [r for r in results if not r[1]]
    print("")
    print("REVIEW PROOF %s: %d PASS / %d FAIL" % ("PASSED" if not fails else "FAILED", len(results) - len(fails), len(fails)))
    for name, ok, detail in fails:
        print("  FAIL " + name + (("  -- " + detail) if detail else ""))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())