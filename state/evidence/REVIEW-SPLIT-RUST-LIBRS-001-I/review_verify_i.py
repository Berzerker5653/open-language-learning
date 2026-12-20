#!/usr/bin/env python3
"""REVIEW-SPLIT-RUST-LIBRS-001-I reviewer proof (independent algorithm).

Usage: python3 review_verify_i.py --repo <worktree-or-repo> --base <BASE_SHA>

Subject: slice-I carve commit 2805ba60 (GAME-001 capability-driven world
layer -> world.rs) against the pre-carve tree at <BASE_SHA>. Head lib.rs /
world.rs are read from --repo WORKING files (so negative controls can
corrupt copies); base files come from git objects (git -C repo show base:path).

ALGORITHM FAMILY (distinct from the lane runner verify_pure_move_i.py, which
is a forward-visibility transform + reverse regex strip + byte
reconstruction with an alignment tolerance):
  1. INDEPENDENT RANGE ARITHMETIC: the carved range is re-derived from first
     principles (GAME-001 banner anchor + SPEECH-005 next-banner anchor) and a
     TWO-POINTER WALK base->head proves head lib.rs == base lib.rs with
     exactly two single-line insertions at pinned glue anchors and exactly one
     contiguous deletion at the derived range - every other byte pair-equal.
     No reconstruction, no diff parsing.
  2. A purpose-built Rust-subset LEXER (strings/char literals/line+block
     comments opaque; nested block comments; raw strings; string-continuation
     with line counting; lifetimes vs char literals) drives PER-DECLARATION
     token-stream comparison: the module's 'pub ( crate )' token groups are
     located IN THE TOKEN STREAM, classified (fn decl / struct decl / field
     inside struct body), stripped, and the remaining per-decl token streams
     must be exactly equal. Zero 'pub' tokens on the base side.
  3. PER-DECL LINE ALIGNMENT at byte level: every module line is either
     byte-equal, 'pub(crate) ' + base line, or the ONE derived rewrap
     (1 base signature line -> 4 rustfmt lines, token-equal to the prefixed
     line). Rewrap set DERIVED by char arithmetic, never assumed.
  4. difflib opcode classification of the item regions with residue dump.
  5. String/comment-aware lts_command_table! span: byte identity, line count,
     name-list membership (world_state), position shift.
  6. Conservation census: pub census base==0 / module==10x(crate),
     tauri::command attributes, carved-defs-gone, glue uniqueness +
     rustfmt-sorted positions, world.rs zero-test-content, import-resolution
     of every crate:: import at the head tree, line-width invariant.
  7. Stay-side consumption: world_state_at call-site census + enclosing-test
     spans, the 6 sanctioned field reads cited, display_name zero reads in
     those spans.

Exit 0 = proven. Exit 1 = proof failed (details printed). ASCII output only.
"""
import argparse
import difflib
import re
import subprocess
import sys

LIB = "apps/desktop/src-tauri/src/lib.rs"
MOD = "apps/desktop/src-tauri/src/world.rs"
PREFIX = "pub(crate) "
MAXW = 100
SEP = "// ---------------------------------------------------------------------------"

# Contract slice-I decls (state/notes/SPLIT-RUST-LIBRS-001.md)
WORLD_NAMES = ["world_config_at", "WorldMissing", "WorldEnvironment",
               "world_state", "pack_label_index", "world_state_at"]
SANCTION_FNS = {"world_state", "world_state_at"}
SANCTION_STRUCTS = {"WorldMissing", "WorldEnvironment"}
SANCTION_FIELDS = {
    "WorldMissing": {"target", "modality", "label"},
    "WorldEnvironment": {"id", "unlocked", "missing"},
}

NAMES = []
STATS = {"pass": 0, "fail": 0}


def ok(label, detail=""):
    STATS["pass"] += 1
    print("[ok]   %s%s" % (label, ("  -- " + detail) if detail else ""))


def bad(label, detail=""):
    STATS["fail"] += 1
    print("[FAIL] %s%s" % (label, ("  -- " + detail) if detail else ""))


def check(cond, label, detail=""):
    (ok if cond else bad)(label, detail)


def git_show(repo, sha, path):
    r = subprocess.run(["git", "-C", repo, "show", "%s:%s" % (sha, path)],
                       capture_output=True)
    if r.returncode != 0:
        print("git show failed: %s:%s: %s" % (sha, path, r.stderr.decode()))
        sys.exit(2)
    return r.stdout.decode("utf-8")


# --------------------------------------------------------------------------
# Lexer (Rust subset). Tokens: (kind, text, line) with kind in
# {ident, lifetime, string, char, comment, doc, punct, attr-hash}.
# --------------------------------------------------------------------------
CHAR_LIT = re.compile(r"'(?:\\.|[^\\'])'")
LIFETIME = re.compile(r"'[A-Za-z_][A-Za-z0-9_]*")
IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
RAWSTR = re.compile(r"r(#*)\"")


def lex(src, line0=1):
    toks = []
    i, n, line = 0, len(src), line0
    while i < n:
        c = src[i]
        if c == "\n":
            line += 1
            i += 1
            continue
        if c in " \t\r":
            i += 1
            continue
        if src.startswith("//", i):
            kind = "doc" if src.startswith("///", i) and not src.startswith("////", i) else "comment"
            j = src.find("\n", i)
            j = n if j < 0 else j
            toks.append((kind, src[i:j], line))
            i = j  # newline handled by main loop
            continue
        if src.startswith("/*", i):
            depth, j, sl = 1, i + 2, line
            while j < n and depth:
                if src.startswith("/*", j):
                    depth += 1
                    j += 2
                elif src.startswith("*/", j):
                    depth -= 1
                    j += 2
                elif src[j] == "\n":
                    line += 1
                    j += 1
                else:
                    j += 1
            toks.append(("comment", src[i:j], sl))
            continue
        if c == '"':
            j, sl = i + 1, line
            while j < n:
                if src[j] == "\\":
                    if j + 1 < n and src[j + 1] == "\n":  # string continuation
                        line += 1
                        j += 2
                    else:
                        j += 2
                elif src[j] == '"':
                    j += 1
                    break
                elif src[j] == "\n":
                    line += 1
                    j += 1
                else:
                    j += 1
            toks.append(("string", src[i:j], sl))
            i = j
            continue
        if c == "r":
            m = RAWSTR.match(src, i)
            if m and (i == 0 or not IDENT.match(src, i - 1)[-1:].isalnum() if False else True):
                hs = len(m.group(1))
                term = "\"" + "#" * hs
                j = src.find(term, m.end())
                if j >= 0:
                    j += len(term)
                    toks.append(("string", src[i:j], line))
                    line += src.count("\n", i, j)
                    i = j
                    continue
        if c == "'":
            m = CHAR_LIT.match(src, i)
            if m:
                toks.append(("char", m.group(0), line))
                i = m.end()
                continue
            m = LIFETIME.match(src, i)
            if m:
                toks.append(("lifetime", m.group(0), line))
                i = m.end()
                continue
        m = IDENT.match(src, i)
        if m:
            toks.append(("ident", m.group(0), line))
            i = m.end()
            continue
        toks.append(("punct", c, line))
        i += 1
    return toks


def sig_tokens(toks):
    """Code tokens only (no comments/doc)."""
    return [t for t in toks if t[0] not in ("comment", "doc")]


def doc_stream(toks):
    return [t[1] for t in toks if t[0] in ("comment", "doc")]


def pub_groups(toks):
    """Indices of 'pub' '(' 'crate' ')' ident/punct sequences."""
    out = []
    for k in range(len(toks) - 3):
        a, b, c, d = toks[k], toks[k + 1], toks[k + 2], toks[k + 3]
        if (a[0] == "ident" and a[1] == "pub" and b[0] == "punct" and b[1] == "("
                and c[0] == "ident" and c[1] == "crate" and d[0] == "punct" and d[1] == ")"):
            out.append(k)
    return out


def tile(toks, lines):
    """Top-level item spans over a region. lines is the region's text lines
    (0-based within the region); token lines are 1-based region-local.
    Returns list of dicts: kind, name, start (0-based line), end (0-based)."""
    items = []
    depth = 0
    sig = sig_tokens(toks)
    for k, t in enumerate(sig):
        if t[0] == "punct" and t[1] == "{":
            depth += 1
        elif t[0] == "punct" and t[1] == "}":
            depth -= 1
        elif depth == 0 and t[0] == "ident" and t[1] in ("fn", "struct"):
            kind = t[1]
            # name = next ident
            nk = k + 1
            while nk < len(sig) and sig[nk][0] not in ("ident",):
                if sig[nk][0] == "punct" and sig[nk][1] in ("{",):
                    break
                nk += 1
            if nk >= len(sig) or sig[nk][0] != "ident":
                continue
            name = sig[nk][1]
            # body: first '{' from nk, match braces
            bk = nk
            while bk < len(sig) and not (sig[bk][0] == "punct" and sig[bk][1] == "{"):
                if bk + 1 < len(sig) and sig[bk][1] == ";":
                    break
                bk += 1
            end_line = sig[nk][2] - 1  # fallback: no body (should not occur here)
            if bk < len(sig) and sig[bk][0] == "punct" and sig[bk][1] == "{":
                d2 = 0
                for q in range(bk, len(sig)):
                    if sig[q][0] == "punct" and sig[q][1] == "{":
                        d2 += 1
                    elif sig[q][0] == "punct" and sig[q][1] == "}":
                        d2 -= 1
                        if d2 == 0:
                            end_line = sig[q][2] - 1
                            break
            # extend start over preceding attribute / doc-comment lines
            start = t[2] - 1
            s = start
            while s - 1 >= 0:
                prev = lines[s - 1].strip()
                if prev.startswith("#[") or prev.startswith("///") or prev.startswith("//"):
                    s -= 1
                else:
                    break
            # don't absorb the section banner (separator-only comment run)
            while s < start and lines[s].strip() == SEP:
                s = start if s == start else s + 1
                break
            items.append({"kind": kind, "name": name, "start": s, "end": end_line,
                          "kwline": t[2] - 1, "tok": (k, nk)})
    return items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--base", required=True)
    a = ap.parse_args()
    repo, base = a.repo, a.base

    print("REVIEW-SPLIT-RUST-LIBRS-001-I reviewer proof (independent algorithm)")
    print("  repo:  %s" % repo)
    print("  base:  %s (git objects)" % base)
    print("  head:  working files in --repo\n")

    base_lib_txt = git_show(repo, base, LIB)
    head_lib_txt = open(repo + "/" + LIB, encoding="utf-8").read()
    mod_txt = open(repo + "/" + MOD, encoding="utf-8").read()

    base_lines = base_lib_txt.split("\n")
    head_lines = head_lib_txt.split("\n")
    mod_lines = mod_txt.split("\n")
    if base_lines and base_lines[-1] == "":
        base_lines.pop()
    if head_lines and head_lines[-1] == "":
        head_lines.pop()
    if mod_lines and mod_lines[-1] == "":
        mod_lines.pop()

    # ---------------- S1: wc arithmetic -------------------------------------
    check(base_lib_txt.endswith("\n"), "S1 base lib.rs ends with newline (wc == splitlines)")
    check(len(base_lines) == 22597, "S1 wc base lib.rs == 22597", "measured %d" % len(base_lines))
    check(len(head_lines) == 22459, "S1 wc head lib.rs == 22459", "measured %d" % len(head_lines))
    check(len(mod_lines) == 160, "S1 wc world.rs == 160", "measured %d" % len(mod_lines))
    check(len(base_lines) - 140 + 2 == len(head_lines), "S1 arithmetic 22597 - 140 + 2 == 22459")

    # ---------------- S2: independent range arithmetic -----------------------
    gi = [k for k, L in enumerate(base_lines) if L.startswith("// GAME-001:")]
    check(len(gi) == 1, "S2 unique GAME-001 banner title in base lib.rs", "hits %d" % len(gi))
    title = gi[0]
    b_start = title - 1
    b_end = title + 4
    carve_end = None
    ni = None
    for k in range(b_end + 1, len(base_lines)):
        if base_lines[k].startswith("// SPEECH-005"):
            ni = k
            break
    check(ni is not None, "S2 next banner SPEECH-005 found after GAME-001")
    check(base_lines[b_start] == SEP and base_lines[b_end] == SEP,
          "S2 banner = separator + 4-line comment run + closing separator")
    carve_start = b_start
    carve_end = ni - 2  # blank line before next banner separator
    check(base_lines[carve_end] == "", "S2 carved range ends on the trailing blank line")
    carve_len = carve_end - carve_start + 1
    item_a, item_b = b_end + 2, carve_end - 1
    while base_lines[item_b] == "":
        item_b -= 1
    items_len = item_b - item_a + 1
    check(carve_len == 140, "S2 carved range = 140 lines",
          "base L%d-L%d" % (carve_start + 1, carve_end + 1))
    check(carve_len == 6 + 1 + items_len + 1, "S2 layout 6 banner + 1 blank + %d items + 1 trailing blank" % items_len)
    check(base_lines[b_end + 1] == "", "S2 blank line after banner")

    base_items = base_lines[item_a:item_b + 1]

    # module layout
    mt = [k for k, L in enumerate(mod_lines) if L.startswith("// GAME-001:")]
    check(len(mt) == 1, "S2 world.rs carries the same banner block", "hits %d" % len(mt))
    mb_start, mb_end = mt[0] - 1, mt[0] + 4
    check(mod_lines[mb_start] == SEP and mod_lines[mb_end] == SEP, "S2 module banner separators")
    check(mod_lines[mb_start - 1] == "", "S2 module banner preceded by blank (header above)")
    m_item_a = mb_end + 2
    m_item_b = len(mod_lines) - 1
    while m_item_b >= m_item_a and mod_lines[m_item_b] == "":
        m_item_b -= 1
    check(mod_lines[m_item_b] == "}", "S2 module items end on a closing brace (no EOF trailing blank)")
    mod_items = mod_lines[m_item_a:m_item_b + 1]
    check(len(mod_items) == items_len + 3, "S2 module item region = base items + 3 rewrap lines",
          "%d vs %d" % (len(mod_items), items_len))

    # banner byte identity
    check(base_lines[b_start:b_end + 1] == mod_lines[mb_start:mb_end + 1],
          "S2 banner block byte-identical base vs module")

    # ---------------- S3: two-pointer walk base -> head lib.rs ---------------
    # NOTE: the section banners share the identical separator string, so a
    # purely greedy walk can shift a contiguous deletion by one line while
    # still proving content equality. The walk is pinned: at a mismatch the
    # derived carve range is preferred, then single-line glue insertions.
    # The final assertions require EXACTLY the derived ops.
    ins_ops, del_ops = [], []
    g1 = "mod world;"
    g2 = "pub(crate) use world::*;"
    i, j, nb, nh = 0, 0, len(base_lines), len(head_lines)
    walk_ok = True
    while i < nb and j < nh:
        # pin first: at the derived carve position (with all glue consumed) the
        # carve range is deleted as ONE op; every line outside is pair-equal.
        if (i == carve_start and (carve_start, carve_end) not in del_ops
                and j == i + sum(len(t) for _, t in ins_ops)):
            del_ops.append((carve_start, carve_end))
            i = carve_end + 1
            continue
        if base_lines[i] == head_lines[j]:
            i += 1
            j += 1
            continue
        moved = False
        for l in (1, 2):  # insertion run in head (glue)
            if j + l < nh and base_lines[i] == head_lines[j + l] and l <= 2 and head_lines[j] in (g1, g2):
                ins_ops.append((j, tuple(head_lines[j:j + l])))
                j += l
                moved = True
                break
        if moved:
            continue
        for d in (carve_len, 1, 2):  # generic deletion run fallback (must stay empty)
            if i + d < nb and base_lines[i + d] == head_lines[j]:
                del_ops.append((i, i + d - 1))
                i += d
                moved = True
                break
        if not moved:
            walk_ok = False
            break
    # trailing deletion (carve at EOF is impossible; still handle)
    while i < nb:
        del_ops.append((i, nb - 1))
        i = nb
    walk_ok = walk_ok and i == nb and j == nh

    g1 = "mod world;"
    g2 = "pub(crate) use world::*;"

    flat_ins = [L for _, tup in ins_ops for L in tup]
    check(walk_ok, "S3 two-pointer walk terminates cleanly",
          "i=%d/%d j=%d/%d" % (i, nb, j, nh))
    check(len(ins_ops) == 2 and set(flat_ins) == {g1, g2},
          "S3 exactly 2 single-line insertions == the two glue lines",
          str(flat_ins))
    check(len(del_ops) == 1 and del_ops[0] == (carve_start, carve_end),
          "S3 exactly 1 contiguous deletion == derived carve range",
          str([(x + 1, y + 1) for x, y in del_ops]))
    check(len(ins_ops) == sum(1 for _ in ins_ops) and all(len(t) == 1 for _, t in ins_ops),
          "S3 both insertions single-line")
    # pinned positions: glue1 after 'mod verify;', glue2 after the util re-export
    if len(ins_ops) == 2:
        p1, p2 = ins_ops[0][0], ins_ops[1][0]
        ok1 = head_lines[p1] == g1 and head_lines[p1 - 1] == "mod verify;" and head_lines[p1 + 1] == "mod writing;"
        ok2 = head_lines[p2] == g2 and head_lines[p2 - 1].startswith("pub(crate) use util::{") and head_lines[p2 + 1] == "pub(crate) use writing::*;"
        check(ok1, "S3 glue1 'mod world;' pinned rustfmt-sorted (verify < world < writing)",
              "head L%d" % (p1 + 1))
        check(ok2, "S3 glue2 'pub(crate) use world::*;' pinned rustfmt-sorted (util < world < writing)",
              "head L%d" % (p2 + 1))
    modworld = [k + 1 for k, L in enumerate(head_lines) if L == g1]
    useworld = [k + 1 for k, L in enumerate(head_lines) if L == g2]
    check(len(modworld) == 1 and len(useworld) == 1, "S3 glue lines unique in head lib.rs")

    # ---------------- S4/S5: lexer tiling + per-decl token comparison --------
    base_region_txt = "\n".join(base_items)
    mod_region_txt = "\n".join(mod_items)
    btoks = lex(base_region_txt)
    mtoks = lex(mod_region_txt)
    bitems = tile(btoks, base_items)
    mitems = tile(mtoks, mod_items)
    check([it["kind"] + " " + it["name"] for it in bitems] ==
          [("fn world_config_at"), ("struct WorldMissing"), ("struct WorldEnvironment"),
           ("fn world_state"), ("fn pack_label_index"), ("fn world_state_at")],
          "S4 base region tiles to exactly the 6 contract decls",
          str(["%s %s" % (it["kind"], it["name"]) for it in bitems]))
    check([(it["kind"], it["name"]) for it in mitems] == [(it["kind"], it["name"]) for it in bitems],
          "S4 module region tiles to the same 6 decls in the same order")

    # pub census
    bpub = sum(1 for t in btoks if t[0] == "ident" and t[1] == "pub")
    check(bpub == 0, "S5 base section has ZERO 'pub' tokens (all private at base)", "measured %d" % bpub)
    mg = pub_groups(mtoks)
    check(len(mg) == 10, "S5 module has exactly 10 'pub(crate)' token groups", "measured %d" % len(mg))

    # classify module groups + strip, then per-decl token equality
    def tok_line_index(toks, line):
        return line - 1  # region-local 1-based -> 0-based line

    stripped = [list(t) for t in mtoks]
    cls = {"fn": set(), "struct": set(), "field": set()}
    over = []
    # struct-body spans by line for field ownership
    body_span = {}
    for it in mitems:
        if it["kind"] == "struct":
            body_span[it["name"]] = (it["start"] + 1, it["end"])  # after '{' line
    for k in sorted(mg, reverse=True):
        line0 = mtoks[k][2] - 1
        nxt = mtoks[k + 4] if k + 4 < len(mtoks) else None
        if nxt and nxt[0] == "ident" and nxt[1] in ("fn", "async"):
            # fn decl
            nk = k + 5 if nxt[1] == "async" else k + 5
            nm = mtoks[k + 5][1] if mtoks[k + 5][0] == "ident" else "?"
            if nxt[1] == "fn":
                nm = mtoks[k + 5][1]
            else:
                nm = mtoks[k + 6][1] if k + 6 < len(mtoks) else "?"
            cls["fn"].add(nm)
            del stripped[k:k + 4]
        elif nxt and nxt[0] == "ident" and nxt[1] == "struct":
            nm = mtoks[k + 5][1]
            cls["struct"].add(nm)
            del stripped[k:k + 4]
        elif nxt and nxt[0] == "ident":
            fname = nxt[1]
            owner = None
            for sname, (a, b) in body_span.items():
                if a <= line0 <= b:
                    owner = sname
            if owner is None:
                over.append(("field-outside-struct", line0 + 1, fname))
            else:
                cls["field"].add((owner, fname))
            del stripped[k:k + 4]
        else:
            over.append(("unknown", line0 + 1, ""))
    check(not over, "S5 every pub(crate) group classified (no out-of-struct prefixes)", str(over[:4]))
    check(cls["fn"] == SANCTION_FNS, "S5 fn-prefix set == sanctioned {world_state, world_state_at}",
          str(sorted(cls["fn"])))
    check(cls["struct"] == SANCTION_STRUCTS, "S5 struct-prefix set == sanctioned {WorldMissing, WorldEnvironment}",
          str(sorted(cls["struct"])))
    check(cls["field"] == {(s, f) for s, fs in SANCTION_FIELDS.items() for f in fs},
          "S5 field-prefix set == sanctioned 6 lines (WorldMissing.target/.modality/.label + WorldEnvironment.id/.unlocked/.missing)",
          str(sorted(cls["field"])))
    # positive assertion: sanctioned lines all carried the prefix == set equality above
    # (a missing prefix would shrink the set and fail the equality).

    # per-decl token-stream equality (base tokens vs stripped module tokens).
    # REWRAP DERIVED independently here by width arithmetic: any fn whose base
    # signature line exceeds max_width WITH the prefix must carry exactly one
    # extra rustfmt vertical-list trailing comma in the module signature.
    def sig_first_line(it):
        for ln in base_items[it["start"]:it["end"] + 1]:
            s = ln.strip()
            if s.startswith("fn ") or s.startswith("struct "):
                return ln
        return ""

    # rewrap can only be caused by the prefix: derive over the ACTUAL prefixed
    # fn decls (token-derived cls['fn']) and measure the width arithmetic.
    REWRAP_DERIVED = {it["name"] for it in bitems
                      if it["kind"] == "fn" and it["name"] in cls["fn"]
                      and len(PREFIX + sig_first_line(it)) > MAXW}
    check(REWRAP_DERIVED == {"world_state_at"}, "S5 rewrap set DERIVED (prefixed fns, width > max_width) == {world_state_at}",
          str(sorted(REWRAP_DERIVED)))

    def norm_sig(txt):
        # canonical fn-signature token text for rewrap comparison:
        # lex -> sig tokens -> drop 'pub ( crate )' groups -> drop vertical-list
        # trailing comma
        toks = [t[1] for t in sig_tokens(lex(txt))]
        toks = _drop_pub_crate(toks)
        return _drop_paren_trailing_comma(toks)

    def _drop_pub_crate(txts):
        out, k = [], 0
        while k < len(txts):
            if txts[k:k + 4] == ["pub", "(", "crate", ")"]:
                k += 4
                continue
            out.append(txts[k])
            k += 1
        return out

    def _drop_paren_trailing_comma(txts):
        d, opens = 0, None
        for idx, txt in enumerate(txts):
            if txt == "(":
                if opens is None:
                    opens = idx
                d += 1
            elif txt == ")":
                d -= 1
                if d == 0 and opens is not None:
                    if idx > 0 and txts[idx - 1] == ",":
                        return txts[:idx - 1] + txts[idx:]
                    return txts
        return txts

    def strip_rustfmt_trailing_comma(tks):
        # structure-preserving (operates on (kind, text) tuples): remove the
        # single trailing comma before the parameter list's matching ')'.
        def tx(x):
            return x[1] if isinstance(x, tuple) else x
        d, opens = 0, None
        for idx in range(len(tks)):
            txt = tx(tks[idx])
            if txt == "(":
                if opens is None:
                    opens = idx
                d += 1
            elif txt == ")":
                d -= 1
                if d == 0 and opens is not None:
                    if idx > 0 and tx(tks[idx - 1]) == ",":
                        return tks[:idx - 1] + tks[idx:], True
                    return tks, False
        return tks, False

    def decl_tokens(toks, it):
        s0 = it["start"]
        e0 = it["end"]
        return sig_tokens([t for t in toks if s0 + 1 <= t[2] <= e0 + 1])

    token_eq = True
    for bi, mi in zip(bitems, mitems):
        bt = [(t[0], t[1]) for t in decl_tokens(btoks, bi)]
        mt = [(t[0], t[1]) for t in decl_tokens(stripped, mi)]
        if bi["kind"] == "fn" and bi["name"] in REWRAP_DERIVED:
            mt, comma_ok = strip_rustfmt_trailing_comma(mt)
            check(comma_ok, "S5 %s: exactly one rustfmt vertical-list trailing comma located in module sig" % bi["name"])
        if bt != mt:
            token_eq = False
            diff = [ln for ln in difflib.ndiff([str(x) for x in bt], [str(x) for x in mt]) if ln[:2] in ("- ", "+ ")]
            bad("S5 per-decl token stream equal: %s" % bi["name"], str(diff[:6]))
    check(token_eq, "S5 all 6 per-decl token streams EXACTLY equal after prefix strip (per-decl algorithm)")

    # per-decl comment/doc stream equality
    comment_eq = all(doc_stream([t for t in btoks if bi["start"] + 1 <= t[2] <= bi["end"] + 1]) ==
                     doc_stream([t for t in mtoks if mi["start"] + 1 <= t[2] <= mi["end"] + 1])
                     for bi, mi in zip(bitems, mitems))
    check(comment_eq, "S5 per-decl doc/comment byte streams equal (attrs + doc comments moved verbatim)")

    # ---------------- S6: per-decl LINE alignment + derived rewrap ----------
    rewrap_seen = []
    prefix_lines = []
    align_bad = []
    for bi, mi in zip(bitems, mitems):
        bl = base_items[bi["start"]:bi["end"] + 1]
        ml = mod_items[mi["start"]:mi["end"] + 1]
        p, q = 0, 0
        while p < len(bl) and q < len(ml):
            if bl[p] == ml[q]:
                p += 1
                q += 1
                continue
            ind = len(bl[p]) - len(bl[p].lstrip())
            expected = bl[p][:ind] + PREFIX + bl[p][ind:]
            if ml[q] == expected:
                prefix_lines.append((bi["name"], bi["start"] + p + 1, bl[p]))
                p += 1
                q += 1
                continue
            # derived rewrap candidate: prefixed line was over max_width
            cand = PREFIX + bl[p]
            if len(cand) > MAXW and ml[q].startswith("pub(crate) fn %s(" % bi["name"]) and len(ml) - q >= 4:
                wrapped = norm_sig(ml[q] + "\n" + ml[q + 1] + "\n" + ml[q + 2] + "\n" + ml[q + 3])
                candn = norm_sig(cand.strip())
                joinedn = norm_sig(" ".join(x.strip() for x in ml[q:q + 4]))
                if wrapped == candn == joinedn:
                    rewrap_seen.append(bi["name"])
                    p += 1
                    q += 4
                    continue
            align_bad.append((bi["name"], bi["start"] + p + 1, bl[p][:60], ml[q][:60]))
            break
        if p != len(bl) or q != len(ml):
            align_bad.append((bi["name"], "runoff", "p=%d/%d q=%d/%d" % (p, len(bl), q, len(ml)), ""))
    check(not align_bad, "S6 line alignment: every line byte-equal / prefix-only / sanctioned rewrap",
          str(align_bad[:3]))
    check(len(prefix_lines) == 9, "S6 exactly 9 single-line prefixed pairs aligned 1:1", "measured %d" % len(prefix_lines))
    check(rewrap_seen == ["world_state_at"], "S6 rewrap fired at EXACTLY world_state_at", str(rewrap_seen))

    # derived rewrap arithmetic
    sig_lines = {}
    for nm, ln, txt in [(n, l, t) for (n, l, t) in prefix_lines]:
        pass
    base_sig_at = None
    for bi in bitems:
        if bi["name"] == "world_state_at":
            for ln in base_items[bi["start"]:bi["end"] + 1]:
                if ln.startswith("fn world_state_at("):
                    base_sig_at = ln
    check(base_sig_at is not None, "S6 base world_state_at signature line located")
    if base_sig_at:
        check(len(base_sig_at) == 91, "S6 base signature width == 91 chars", "measured %d" % len(base_sig_at))
        check(len(PREFIX + base_sig_at) == 102 and len(PREFIX + base_sig_at) > MAXW,
              "S6 prefixed signature 91 + 11 = 102 > max_width 100 -> rewrap REQUIRED (derived)")
    overw = [(n, len(PREFIX + t)) for (n, _, t) in prefix_lines if len(PREFIX + t) > MAXW]
    check(not overw, "S6 all 9 single-line prefixed lines <= 100 chars when prefixed",
          "max %d" % max([len(PREFIX + t) for (_, _, t) in prefix_lines]))
    maxmod = max((len(L), k + 1) for k, L in enumerate(mod_lines))
    check(maxmod[0] <= MAXW, "S6 world.rs line-width invariant: max line %d <= 100" % maxmod[0],
          "max at L%d" % maxmod[1])

    # ---------------- S7: difflib item-region opcode classification ----------
    # Block-walk classification (indent-aware prefix; the ONE rewrap 1->4).
    sm = difflib.SequenceMatcher(None, base_items, mod_items, autojunk=False)
    residue = []
    n_pref = n_rewr = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        p, q = i1, j1
        okblock = tag == "replace"
        while okblock and p < i2 and q < j2:
            b, m = base_items[p], mod_items[q]
            ind = len(b) - len(b.lstrip())
            if b == m:
                p += 1
                q += 1
            elif m == b[:ind] + PREFIX + b[ind:]:
                n_pref += 1
                p += 1
                q += 1
            elif (b.startswith("fn world_state_at(") and m.startswith("pub(crate) fn world_state_at(")
                    and q + 4 <= j2
                    and norm_sig("\n".join(mod_items[q:q + 4])) == norm_sig(b[:ind] + PREFIX + b[ind:])):
                n_rewr += 1
                p += 1
                q += 4
            else:
                okblock = False
        if not okblock or p != i2 or q != j2:
            residue.append((tag, i1 + 1, i2, j1 + 1, j2,
                            base_items[p][:50] if p < i2 else "(base exhausted)",
                            mod_items[q][:50] if q < j2 else "(mod exhausted)"))
    check(not residue, "S7 difflib item compare: only prefix-only replaces + the 1->4 rewrap, ZERO residue",
          str(residue[:3]))
    check(n_rewr == 1, "S7 difflib rewrap block count == 1", "measured %d" % n_rewr)
    check(n_pref == 9, "S7 difflib prefix-replace count == 9", "measured %d" % n_pref)

    # ---------------- S8: lts_command_table MACRO DEFINITION span ------------
    def macro_span(lines):
        ks = [k for k, L in enumerate(lines) if re.match(r"^\s*macro_rules!\s*lts_command_table\s*\{", L)]
        if not ks:
            return None, None, None
        s = ks[0]
        toks = lex("\n".join(lines[s:s + 400]), line0=s + 1)
        d = 0
        end = None
        for t in toks:
            if t[0] == "punct" and t[1] == "{":
                d += 1
            elif t[0] == "punct" and t[1] == "}":
                d -= 1
                if d == 0:
                    end = t[2] - 1
                    break
        return s, end, len(ks)

    bs, be, _ = macro_span(base_lines)
    hs, he, _ = macro_span(head_lines)
    check(bs is not None and hs is not None, "S8 macro_rules! lts_command_table definition found both sides",
          "base L%s head L%s" % (None if bs is None else bs + 1, None if hs is None else hs + 1))
    if bs is not None and hs is not None:
        bspan = base_lines[bs:be + 1]
        hspan = head_lines[hs:he + 1]
        check(bspan == hspan, "S8 lts_command_table! span byte-identical base vs head (registration order unchanged)")
        check(be - bs + 1 == 119 == he - hs + 1, "S8 macro span == 119 lines both sides",
              "base %d head %d" % (be - bs + 1, he - hs + 1))
        nl_b = [L.strip() for L in bspan if re.match(r"^\s*world_state\s*,?\s*$", L)]
        nl_h = [L.strip() for L in hspan if re.match(r"^\s*world_state\s*,?\s*$", L)]
        check(nl_b and nl_h and nl_b == nl_h, "S8 'world_state' still listed in the macro name list")
        check(hs - bs == -138, "S8 macro position shift == -138 (+2 glue - 140 carve)",
              "base L%d -> head L%d" % (bs + 1, hs + 1))

    # ---------------- S9: conservation census -------------------------------
    tc_b = sum(1 for L in base_lines if L.strip() == "#[tauri::command]")
    tc_h = sum(1 for L in head_lines if L.strip() == "#[tauri::command]")
    tc_m = sum(1 for L in mod_lines if L.strip() == "#[tauri::command]")
    check(tc_b - tc_h == 1 and tc_m == 1, "S9 tauri::command census: lib.rs -1, world.rs carries exactly the moved 1",
          "%d -> %d ; world.rs %d" % (tc_b, tc_h, tc_m))
    gone = True
    for nm in WORLD_NAMES:
        pat = re.compile(r"^\s*(pub(crate) )?(async )?(fn %s\b|struct %s\b)" % (nm, nm))
        hits = [k + 1 for k, L in enumerate(head_lines) if pat.match(L)]
        if hits:
            gone = False
            bad("S9 carved def gone: %s" % nm, "still at head lib.rs L%s" % hits[:3])
    check(gone, "S9 all 6 carved definitions gone from head lib.rs")
    check(not any(t.startswith("#[test") or "cfg(test)" in t for t in mod_lines) and
          "#[test]" not in mod_txt and "#[cfg(test)]" not in mod_txt,
          "S9 world.rs contains no test attributes (tests stayed in lib.rs)")

    # import resolution at the head tree (crate:: imports of world.rs)
    head_files = {
        "lib.rs": head_lines,
        "onboarding.rs": open(repo + "/apps/desktop/src-tauri/src/onboarding.rs", encoding="utf-8").read().split("\n"),
        "home.rs": open(repo + "/apps/desktop/src-tauri/src/home.rs", encoding="utf-8").read().split("\n"),
        "util.rs": open(repo + "/apps/desktop/src-tauri/src/util.rs", encoding="utf-8").read().split("\n"),
    }
    def find_def(fname, name, own_vis=True):
        pats = [re.compile(r"^(pub(\(crate\))? )?((unsafe )?fn %s\b)" % name),
                re.compile(r"^mod %s;" % name)]
        for k, L in enumerate(head_files[fname]):
            for p in pats:
                if p.match(L):
                    return (k + 1, L.strip())
        return None
    res = {}
    for nm, fname in [("data_dir", "onboarding.rs"), ("lexicon_entries", "home.rs"),
                      ("derive_pairs", "lib.rs"), ("packs", "lib.rs"), ("packcache", "lib.rs"),
                      ("dimension_kebab", "util.rs"), ("now_secs", "util.rs"), ("rfc3339_utc", "util.rs")]:
        r = find_def(fname, nm)
        res[nm] = r
        check(r is not None, "S9 import resolves: crate::%s (defined %s)" % (nm, fname),
              "L%d: %s" % (r[0], r[1][:70]) if r else "NOT FOUND")
    util_re = next((L for L in head_lines if L.startswith("pub(crate) use util::")), "")
    check(all(u in util_re for u in ("dimension_kebab", "now_secs", "rfc3339_utc")),
          "S9 util re-export at root lists the 3 time/kebab helpers", util_re[:90])
    dd = res.get("data_dir")
    check(dd and dd[1].startswith("pub(crate)"), "S9 data_dir pub(crate) (reachable via crate:: path)", str(dd[1][:60]) if dd else "")
    dpar = res.get("derive_pairs")
    check(dpar and not dpar[1].startswith("pub"), "S9 derive_pairs stays PRIVATE at root (descendant access; visibility UNCHANGED)", str(dpar[1][:60]) if dpar else "")

    # ---------------- S10: stay-side consumption -----------------------------
    calls = [(k + 1, L.strip()) for k, L in enumerate(head_lines) if re.search(r"\bworld_state_at\s*\(", L)]
    check(len(calls) == 6, "S10 world_state_at: exactly 6 stay-side call sites in head lib.rs",
          "measured %d: %s" % (len(calls), [c[0] for c in calls]))
    # enclosing test fns via brace counting over the whole head (string/comment-safe via lexer on region slices)
    def enclosing_fn(lines, at_line0):
        s = at_line0
        while s >= 0:
            if re.match(r"^\s*(async )?fn ", lines[s]):
                break
            s -= 1
        if s < 0:
            return (0, len(lines))
        toks = lex("\n".join(lines[s:min(s + 600, len(lines))]), line0=s + 1)
        d = 0
        for t in toks:
            if t[0] == "punct" and t[1] == "{":
                d += 1
            elif t[0] == "punct" and t[1] == "}":
                d -= 1
                if d == 0:
                    return (s, t[2] - 1)
        return (s, min(s + 599, len(lines) - 1))

    spans = set()
    for ln, _ in calls:
        spans.add(enclosing_fn(head_lines, ln - 1))
    fields = {"WorldMissing": ["target", "modality", "label"], "WorldEnvironment": ["id", "unlocked", "missing"]}
    # region = full text of all enclosing world-test spans (kept for audit)
    region = "\n".join("\n".join(head_lines[a:b + 1]) for a, b in sorted(spans))
    dn = 0
    for sname, fs in fields.items():
        for f in fs:
            pat = re.compile(r"\.%s\b" % f)
            hits = sum(len(pat.findall(seg)) for _, seg in
                       ((a, "\n".join(head_lines[a:b + 1])) for a, b in spans))
            check(hits >= 1, "S10 stay-side read .%s (%s) cited by enclosing world tests" % (f, sname),
                  "hits %d in spans %s" % (hits, [(a + 1, b + 1) for a, b in sorted(spans)]))
    dn = sum(len(re.findall(r"\.display_name\b", "\n".join(head_lines[a:b + 1]))) for a, b in spans)
    check(dn == 0, "S10 WorldEnvironment.display_name: zero reads in the stay-side world test spans (unprefixed justified)",
          "hits %d" % dn)
    dnm = sum(len(re.findall(r"\bdisplay_name\b", m)) for m in [mod_txt])
    check(dnm >= 2, "S10 display_name consumed inside world.rs (struct field + construction)", "hits %d" % dnm)

    print("\nRESULT: %d PASS / %d FAIL" % (STATS["pass"], STATS["fail"]))
    sys.exit(0 if STATS["fail"] == 0 else 1)


if __name__ == "__main__":
    main()
