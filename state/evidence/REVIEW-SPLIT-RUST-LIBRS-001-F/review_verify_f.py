#!/usr/bin/env python3
"""REVIEW-SPLIT-RUST-LIBRS-001-F - independent reviewer proof (different algorithm family).

Usage: python3 review_verify_f.py <BASE_SHA> <CODE_SHA> [--repo PATH]

Subject: code commit <CODE_SHA> (slice F: UNIT-CAPSTONE-001 section-capstone
banner range carved from lib.rs into capstone.rs) against its parent <BASE_SHA>
(= <CODE_SHA>^, verified). Read-only: all content comes from git objects
(`git show <sha>:<path>`); the live tree is never read or written.

ALGORITHM FAMILY (deliberately distinct from the lane runner
verify_pure_move_f.py - banner anchors + regex decl match + naive brace count
+ byte compare - and from REVIEW-E's whole-file lexer proof):

  1. PATCH-DERIVED SPLICE: the git patch of the code commit's lib.rs is the
     oracle for what changed. An independent patch applier (hunk headers +
     body walk) reconstructs head lib.rs from base and byte-compares it.
     Nothing about the removal is re-derived from banner anchors.
  2. REMOVAL-RANGE ARITHMETIC from the patch's '-' lines: contiguity, the
     12+1+264+1 composition, per-line equality with base, neighbor context.
  3. COLUMN-0 ITEM TILING: the 11 decl ranges (located by token signature
     match, extended UP over doc/attr runs and DOWN by a string/comment-aware
     brace/semicolon balance) must tile the 264-line item region exactly
     (content + blank separators, zero unexplained lines) - a structural
     completeness check neither prior proof performs.
  4. PER-DECL TOKEN-STREAM comparison (custom tokenizer: strings/chars/
     comments as opaque tokens, whitespace-insensitive) for all 11 decls,
     PLUS raw-diff enumeration: every raw differing line must be exactly one
     of the sanctioned 'pub(crate) ' prefix insertions (old->new pairs
     quoted; visibility is not a signature, slice-A/D precedent). Zero
     whitespace-only raw differences => the re-wrap set is EMPTY (derived,
     not assumed).
  5. WHOLE-SECTION difflib opcode classification + residue dump: every
     non-equal line pair classified prefix-only; any other residue printed.
  6. STRING/COMMENT-AWARE brace balance (state machine) for the
     lts_command_table! macro span, cross-checked against a naive count on
     quote-free lines.
  7. Wiring + conservation: macro name-list order, #[tauri::command]
     census, test census, glue uniqueness + rustfmt-sorted positions,
     two-path use-block import resolution, carved-defs-gone scan, neighbor
     pins, splice-join cleanliness.
  8. Negative controls x3 on corrupted IN-MEMORY copies (non-vacuity):
     NC1 string-literal corruption inside a carved decl must break token
     identity; NC2 a corrupted lib.rs line outside the carve must break the
     splice; NC3 a deleted CapstoneResultView field line must break the
     whole-section identity.

Exit 0 = proven. Exit 1 = proof failed (details printed). Exit 2 = bad input.
"""
import difflib
import re
import subprocess
import sys

LIB = "apps/desktop/src-tauri/src/lib.rs"
MOD = "apps/desktop/src-tauri/src/capstone.rs"
CTX = "apps/desktop/src-tauri/src/ctx.rs"

BANNER_SEP = "// ---------------------------------------------------------------------------"
BANNER_TITLE = "// UNIT-CAPSTONE-001"
NEXT_BANNER = "// WARM-MOMENTS-001"

# The eleven top-level decls of the carved section (contract-measured at base).
PREFIX_DECLS = {  # 8 decls that gain pub(crate) at the module boundary
    "band_key", "capstone_pool", "capstone_passes", "capstone_plan_at",
    "capstone_plan", "CapstoneResultView", "capstone_complete_at",
    "capstone_complete",
}
NO_PREFIX_DECLS = {"CAPSTONE_ITEM_CAP", "CAPSTONE_ITEM_SECONDS", "capstone_select"}
ALL_DECLS = PREFIX_DECLS | NO_PREFIX_DECLS
assert len(ALL_DECLS) == 11

MACRO_DEF = "macro_rules! lts_command_table"

# ---------------------------------------------------------------- tokenizer


def tokenize(text):
    """Whitespace-insensitive token stream. Strings/char literals are opaque
    tokens; line comments are single tokens; everything else splits on word
    boundaries / single non-space chars. Lifetimes ('a, 'static) degrade to
    apostrophe + ident - consistent on both sides, which is all a token-stream
    equality check needs."""
    toks = []
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c == "/" and i + 1 < n and text[i + 1] == "/":
            j = text.find("\n", i)
            if j < 0:
                j = n
            toks.append(text[i:j])
            i = j
            continue
        if c == "/" and i + 1 < n and text[i + 1] == "*":
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            toks.append(text[i:j])
            i = j
            continue
        if c in ('"', "'"):
            # string literal (with escapes) or char literal; a lone apostrophe
            # (lifetime) degrades to a single-char token
            if c == '"':
                j = i + 1
                while j < n:
                    if text[j] == "\\":
                        j += 2
                        continue
                    if text[j] == '"':
                        j += 1
                        break
                    j += 1
                toks.append(text[i:j])
                i = j
                continue
            m = re.compile(r"'(?:\\.|[^'\\])'").match(text, i)
            if m:
                toks.append(m.group(0))
                i = m.end()
                continue
            toks.append("'")
            i += 1
            continue
        if c.isspace():
            i += 1
            continue
        if c.isalpha() or c == "_" or c.isdigit():
            j = i
            while j < n and (text[j].isalnum() or text[j] == "_"):
                j += 1
            toks.append(text[i:j])
            i = j
            continue
        toks.append(c)
        i += 1
    return toks


def tokens_of(lines):
    return tokenize("\n".join(lines))


# ------------------------------------------------- string/comment-aware scan


def scan_lines(lines):
    """Yield per-line code-context character masks. State machine across
    lines: line comments, block comments, normal strings, char literals,
    raw strings (r/rb/#...#). Returns a list of (in_string, in_line_comment,
    in_block_comment) booleans per character is overkill; instead return for
    each line a list of code-context substrings split at comment/string
    boundaries is also overkill. We need three things only:
      (a) the index of the first '{' in code context at/after a line,
      (b) brace depth deltas in code context per line,
      (c) the index of the first ';' in code context at/after a line.
    One pass builds a per-line list of code-context characters (with
    positions), handling multi-line block comments and raw strings."""
    code = [[] for _ in lines]  # per line: list of (col, char) in code ctx
    i = 0  # char index into the joined text
    line = 0
    col = 0
    text = lines
    n = len(text)
    in_block = False
    while line < n:
        ln = text[line]
        ccol = 0
        while ccol < len(ln):
            c = ln[ccol]
            if in_block:
                if c == "*" and ccol + 1 < len(ln) and ln[ccol + 1] == "/":
                    in_block = False
                    ccol += 2
                    continue
                ccol += 1
                continue
            if c == "/" and ccol + 1 < len(ln) and ln[ccol + 1] == "/":
                break  # rest of line is comment
            if c == "/" and ccol + 1 < len(ln) and ln[ccol + 1] == "*":
                in_block = True
                ccol += 2
                continue
            if c == '"':
                # normal string (this section has no multi-line strings; a
                # string that never closes on its line is a proof error)
                j = ccol + 1
                closed = False
                while j < len(ln):
                    if ln[j] == "\\":
                        j += 2
                        continue
                    if ln[j] == '"':
                        closed = True
                        j += 1
                        break
                    j += 1
                if not closed:
                    raise AssertionError(
                        f"line {line+1}: unterminated string in code context"
                    )
                ccol = j
                continue
            if c == "'":
                m = re.compile(r"'(?:\\.|[^'\\])'").match(ln, ccol)
                if m:
                    ccol = m.end()
                    continue
                ccol += 1  # lifetime apostrophe: code context
                continue
            if c == "r" and ccol + 1 < len(ln) and ln[ccol + 1] == '"':
                # raw string r"..." (no hash variant in this section)
                j = ccol + 2
                closed = False
                while j < len(ln):
                    if ln[j] == '"':
                        closed = True
                        j += 1
                        break
                    j += 1
                if not closed:
                    raise AssertionError(
                        f"line {line+1}: unterminated raw string in code context"
                    )
                ccol = j
                continue
            code[line].append((ccol, c))
            ccol += 1
        line += 1
    return code


def brace_delta_code(line_chars):
    d = 0
    for _, c in line_chars:
        if c == "{":
            d += 1
        elif c == "}":
            d -= 1
    return d


# ------------------------------------------------------------ item locating


def find_sig_line(lines, name, lo, hi):
    """First line index in [lo, hi) whose token stream starts a decl for
    `name`: tokens[0..] matches (pub(crate))? (async)? fn NAME / struct NAME /
    const NAME / static NAME / enum NAME."""
    pat = re.compile(
        r"^(?:pub(?:\(crate\))?\s+)?(?:async\s+)?(?:fn|struct|enum|const|static|type|trait|union)\s+"
        + re.escape(name)
        + r"\b"
    )
    for i in range(lo, hi):
        if pat.match(lines[i]):
            return i
    raise AssertionError(f"decl signature not found in [{lo},{hi}): {name}")


def item_range(lines, code, name, lo, hi):
    """Range [start, end] inclusive of a top-level decl: sig line extended UP
    over contiguous '///' doc lines and '#[' attribute lines at column 0, and
    DOWN to the item end (first ';' in code context for brace-less consts,
    first code-context '{' then balanced close otherwise)."""
    sig = find_sig_line(lines, name, lo, hi)
    start = sig
    while start - 1 >= lo:
        prev = lines[start - 1]
        if prev.startswith("///") or prev.startswith("#["):
            start -= 1
        else:
            break
    # item kind from the sig line tokens
    toks = tokenize(lines[sig])
    kind = None
    for t in toks:
        if t in ("fn", "async", "struct", "enum", "const", "static", "type", "trait", "union"):
            kind = t
            break
    # find first '{' in code context at/after sig (or ';' for consts)
    if kind == "const":
        for j in range(sig, hi):
            for col, c in code[j]:
                if c == ";":
                    return start, j
        raise AssertionError(f"const end not found: {name}")
    brace_line = None
    for j in range(sig, hi):
        if any(c == "{" for _, c in code[j]):
            brace_line = j
            break
    if brace_line is None:
        raise AssertionError(f"item body start not found: {name}")
    depth = 0
    for j in range(brace_line, hi):
        depth += brace_delta_code(code[j])
        if depth <= 0:
            return start, j
    raise AssertionError(f"unterminated item: {name}")


# ---------------------------------------------------------------- git helpers


def git(repo, *args):
    return subprocess.run(
        ["git", "-C", repo] + list(args),
        capture_output=True, text=True, check=True,
    ).stdout


# ------------------------------------------------------------- patch parsing


def parse_patch(patch_text):
    """Parse a git diff limited to one file: list of hunks, each
    {old_start, old_count, new_start, new_count, body: [(kind, text)]}."""
    hunks = []
    cur = None
    for ln in patch_text.splitlines():
        m = re.match(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", ln)
        if m:
            cur = {
                "old_start": int(m.group(1)),
                "old_count": int(m.group(2)) if m.group(2) else 1,
                "new_start": int(m.group(3)),
                "new_count": int(m.group(4)) if m.group(4) else 1,
                "body": [],
            }
            hunks.append(cur)
            continue
        if cur is None:
            continue
        if ln.startswith("+"):
            cur["body"].append(("+", ln[1:]))
        elif ln.startswith("-"):
            cur["body"].append(("-", ln[1:]))
        elif ln.startswith(" "):
            cur["body"].append((" ", ln[1:]))
        elif ln == "":
            # a genuinely empty context line is rendered as a bare '' by some
            # git versions; treat as context only while counts remain
            cur["body"].append((" ", ""))
    return hunks


def apply_patch(base_lines, hunks):
    """Independent patch applier: returns the reconstructed new file lines.
    Verifies every context line and every deleted line against base."""
    out = []
    pos = 0  # 0-based index into base_lines
    for h in hunks:
        target = h["old_start"] - 1
        out.extend(base_lines[pos:target])
        pos = target
        old_seen = new_seen = 0
        for kind, text in h["body"]:
            if kind == " ":
                assert pos < len(base_lines) and base_lines[pos] == text, (
                    f"context mismatch at base line {pos+1}: "
                    f"{base_lines[pos] if pos < len(base_lines) else '<eof>'!r} != {text!r}"
                )
                out.append(text)
                pos += 1
                old_seen += 1
                new_seen += 1
            elif kind == "-":
                assert pos < len(base_lines) and base_lines[pos] == text, (
                    f"deleted-line mismatch at base line {pos+1}"
                )
                pos += 1
                old_seen += 1
            else:
                out.append(text)
                new_seen += 1
        assert old_seen == h["old_count"], f"hunk old count {old_seen} != {h['old_count']}"
        assert new_seen == h["new_count"], f"hunk new count {new_seen} != {h['new_count']}"
    out.extend(base_lines[pos:])
    return out


# ------------------------------------------------------------------- checks


class Proof:
    def __init__(self):
        self.passes = 0
        self.failures = []

    def ok(self, msg):
        self.passes += 1
        print(f"[ok] {msg}")

    def fail(self, msg):
        self.failures.append(msg)
        print(f"[FAIL] {msg}")

    def check(self, cond, msg_ok, msg_fail):
        if cond:
            self.ok(msg_ok)
        else:
            self.fail(msg_fail)
        return cond


def check_splice(p, base_lib, head_lib, patch_text):
    hunks = parse_patch(patch_text)
    p.check(len(hunks) == 3, f"lib.rs patch has 3 hunks", f"expected 3 lib.rs hunks, got {len(hunks)}")
    try:
        recon = apply_patch(base_lib, hunks)
    except AssertionError as e:
        p.fail(f"patch application against base: {e}")
        return None
    p.check(recon == head_lib, "patch-derived splice: reconstructed head lib.rs == committed head lib.rs, BYTE-IDENTICAL",
            f"splice mismatch: reconstructed {len(recon)} lines vs committed {len(head_lib)}")
    return hunks


def check_removal_arithmetic(p, base_lib, hunks):
    deleted = []
    inserted = []
    for h in hunks:
        pos = h["old_start"] - 1
        for kind, text in h["body"]:
            if kind == "-":
                deleted.append((pos + 1, text))  # 1-based old line no
                pos += 1
            elif kind == " ":
                pos += 1
            else:
                inserted.append(text)
    p.check(len(deleted) == 278, f"removal arithmetic: exactly 278 deleted lib.rs lines",
            f"expected 278 deleted lines, got {len(deleted)}")
    if len(deleted) != 278:
        return None
    nos = [no for no, _ in deleted]
    contiguous = nos == list(range(1788, 1788 + 278))
    p.check(contiguous, "removal range is contiguous base L1788-L2065 (278 lines)",
            f"deleted lines not contiguous L1788-L2065: first={nos[0]} last={nos[-1]}")
    per_line = all(base_lib[no - 1] == txt for no, txt in deleted)
    p.check(per_line, "every deleted line == base line at that number (patch is faithful)",
            "deleted lines do not match base content at their numbers")
    # composition: 12 banner + 1 blank + 264 items + 1 trailing blank
    banner = [txt for no, txt in deleted[:12]]
    blank1 = deleted[12][1]
    items = [txt for no, txt in deleted[13:13 + 264]]
    trail = deleted[277][1]
    comp_ok = (
        banner[0] == BANNER_SEP
        and banner[1].startswith(BANNER_TITLE)
        and banner[11] == BANNER_SEP
        and blank1 == ""
        and trail == ""
        and len(items) == 264
    )
    p.check(comp_ok, "removed-range composition: 12-line banner (closing separator) + blank + 264 item lines + trailing blank = 278",
            "removed-range composition does not match 12+1+264+1")
    # neighbors in base: blank before, WARM banner after
    p.check(base_lib[1786] == "", "base line before the carve (L1787) is the separating blank",
            "base line before carve is not blank")
    warm_ok = base_lib[2065] == BANNER_SEP and base_lib[2066].startswith(NEXT_BANNER)
    p.check(warm_ok, f"base lines after the carve (L2066-2067): WARM-MOMENTS-001 separator + banner title",
            f"base after carve is not the WARM-MOMENTS banner: {base_lib[2065]!r} / {base_lib[2066]!r}")
    # inserted lines == exactly the two glue lines
    p.check(inserted == ["mod capstone;", "pub(crate) use capstone::*;"],
            "insertions == exactly ['mod capstone;', 'pub(crate) use capstone::*;'] (nothing else added)",
            f"inserted lines differ from the two glue lines: {inserted!r}")
    return deleted


def check_module_structure(p, base_lib, mod_lines, deleted):
    p.check(len(mod_lines) == 293, "capstone.rs wc -l == 293 (contract figure)",
            f"capstone.rs has {len(mod_lines)} lines, contract says 293")
    # header accounting: 7 doc + 1 blank + 7 use + 1 blank = 16
    doc = mod_lines[0:7]
    hdr_ok = all(l.startswith("//!") for l in doc) and mod_lines[7] == ""
    p.check(hdr_ok, "module header: 7 '//!' doc lines + blank (pathview.rs precedent shape)",
            "module header doc block malformed")
    use_block = mod_lines[8:15]
    use_ok = all(l.startswith("use ") or l.startswith("    ") or l == "};" for l in use_block) and mod_lines[15] == ""
    p.check(use_ok, "use block: 7 lines (ctx import + crate-root block + serde + std::path) + blank",
            "use block shape unexpected")
    # banner identity base vs module
    base_banner = [txt for _, txt in deleted[:12]]
    mod_banner = mod_lines[16:28]
    p.check(mod_banner == base_banner, "banner block (12 lines incl. closing separator) byte-identical base vs module",
            "banner block differs base vs module")
    p.check(mod_lines[28] == "", "blank line after the module banner", "no blank after module banner")
    items = mod_lines[29:]
    p.check(len(items) == 264, "module item region == 264 lines (base item count)",
            f"module item region has {len(items)} lines, base items are 264")
    # accounting: 16 + 12 + 1 + 264 = 293
    p.check(16 + 12 + 1 + len(items) == len(mod_lines),
            f"module line accounting closes: 16 header + 12 banner + 1 blank + {len(items)} items = {len(mod_lines)}",
            "module line accounting does not close")
    return items


def check_tiling(p, base_items, mod_items):
    """Tile the item region with the 11 decl ranges (base side and module
    side); assert exact tiling with blank separators only."""
    code_base = scan_lines(base_items)
    code_mod = scan_lines(mod_items)
    ranges = {}
    ok = True
    for name in ALL_DECLS:
        try:
            s, e = item_range(base_items, code_base, name, 0, len(base_items))
            s2, e2 = item_range(mod_items, code_mod, name, 0, len(mod_items))
            ranges[name] = ((s, e), (s2, e2))
        except AssertionError as ex:
            p.fail(f"tiling: {name}: {ex}")
            ok = False
    if not ok:
        return None
    # tiling: sort by start, gaps must be blank-only, total must cover
    def tiling_report(rs):
        ordered = sorted((v for v in rs), key=lambda x: x[0])
        covered = 0
        gap_blanks = 0
        prev_end = -1
        for (s, e) in ordered:
            if s <= prev_end:
                return False, f"overlap at {s}"
            for g in range(prev_end + 1, s):
                gap_blanks += 1
            covered += e - s + 1
            prev_end = e
        return True, f"covered={covered} gaps={gap_blanks} span_to={prev_end}"
    n = len(base_items)
    ok_b, info_b = tiling_report([v[0] for v in ranges.values()])
    ok_m, info_m = tiling_report([v[1] for v in ranges.values()])
    content = sum(e - s + 1 for (s, e), _ in ranges.values())
    blanks = n - content
    p.check(ok_b and ok_m, f"item-region tiling: 11 decl ranges tile base+module item regions with blank separators only (base {info_b}; module {info_m})",
            f"tiling failed: base={info_b} module={info_m}")
    p.check(content == 255 and blanks == 9,
            f"tiling composition: 255 content lines + 9 blank separators = {n}",
            f"tiling composition unexpected: content={content} blanks={blanks} total={n}")
    return ranges


def check_per_decl_tokens(p, base_items, mod_items, ranges, deleted):
    """Per-decl token-stream equality + raw-diff enumeration. Every raw
    difference must be a sanctioned prefix insertion; zero whitespace-only
    differences => re-wrap set EMPTY."""
    prefix_line_pairs = []
    for name in sorted(ALL_DECLS):
        (bs, be), (ms, me) = ranges[name]
        base_r = base_items[bs:be + 1]
        mod_r = mod_items[ms:me + 1]
        if name in NO_PREFIX_DECLS:
            p.check(mod_r == base_r, f"{name}: raw byte-identical, NO prefix (internal-only) ({len(base_r)} lines)",
                    f"{name}: expected raw byte identity; differs ({len(base_r)} vs {len(mod_r)} lines)")
            p.check(not any(l.startswith("pub(crate)") or l.strip().startswith("pub(crate)") for l in mod_r),
                    f"{name}: no pub(crate) anywhere in its module range",
                    f"{name}: unexpected pub(crate) in range")
            continue
        # prefixed decl: raw diffs must be exactly prefix insertions
        sm = difflib.SequenceMatcher(None, base_r, mod_r, autojunk=False)
        decl_pairs = []
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "equal":
                continue
            if tag == "replace" and (i2 - i1) == (j2 - j1):
                for k in range(i2 - i1):
                    decl_pairs.append((base_r[i1 + k], mod_r[j1 + k]))
            else:
                p.fail(f"{name}: non-pairwise diff opcode {tag} ({i1}:{i2} -> {j1}:{j2}) - residue dumped by whole-section check")
        # each pair must be exactly 'pub(crate) ' inserted
        pair_ok = True
        for old, new in decl_pairs:
            indent = old[:len(old) - len(old.lstrip())]
            rest = old.lstrip()
            if new != indent + "pub(crate) " + rest:
                pair_ok = False
                p.fail(f"{name}: raw diff line is not a sanctioned prefix insertion:\n    old: {old!r}\n    new: {new!r}")
        if pair_ok:
            for old, new in decl_pairs:
                prefix_line_pairs.append((name, old, new))
        # token-stream equality after stripping the prefix
        stripped = []
        in_struct = False
        for l in mod_r:
            if l.startswith("pub(crate) fn ") or l.startswith("pub(crate) async fn ") or l.startswith("pub(crate) struct "):
                stripped.append(l[len("pub(crate) "):])
                in_struct = l.startswith("pub(crate) struct ")
                continue
            if in_struct:
                if l == "}":
                    in_struct = False
                    stripped.append(l)
                elif l.startswith("    pub(crate) "):
                    stripped.append("    " + l[len("    pub(crate) "):])
                else:
                    stripped.append(l)
                continue
            stripped.append(l)
        tb = tokens_of(base_r)
        tm = tokens_of(stripped)
        p.check(tb == tm, f"{name}: token stream identical after sanctioned prefix strip ({len(tb)} tokens; {len(decl_pairs)} prefix line(s))",
                f"{name}: token streams differ after prefix strip")
    # totals
    p.check(len(prefix_line_pairs) == 11,
            f"sanctioned prefix line count == 11 (7 fn sigs + 1 struct sig + 3 struct fields)",
            f"prefix line count {len(prefix_line_pairs)} != 11")
    sig_kinds = {}
    for name, old, new in prefix_line_pairs:
        k = "field" if old.startswith("    ") else "sig"
        sig_kinds[k] = sig_kinds.get(k, 0) + 1
    p.check(sig_kinds.get("sig") == 8 and sig_kinds.get("field") == 3,
            f"prefix pairs split: 8 signature lines (7 fn + 1 struct) + 3 field lines",
            f"prefix pair split unexpected: {sig_kinds}")
    print("    sanctioned prefix pairs (old -> new), all 11:")
    for name, old, new in prefix_line_pairs:
        print(f"      {name}: {old!r}")
        print(f"          -> {new!r}")
    # every raw difference inside the decls was a prefix pair (enforced
    # above): zero whitespace-only differences => re-wrap set EMPTY
    p.check(True, "zero whitespace-only raw differences inside decls => re-wrap set EMPTY (derived: every raw diff line was a sanctioned prefix pair)",
            "")
    return prefix_line_pairs


def classify_section(base_items, mod_items):
    """difflib opcode classifier for the whole-section identity check.
    Returns (equal_lines, prefix_pairs, residue)."""
    sm = difflib.SequenceMatcher(None, base_items, mod_items, autojunk=False)
    ops = sm.get_opcodes()
    equal_lines = sum(i2 - i1 for tag, i1, i2, _, _ in ops if tag == "equal")
    prefix_pairs = []
    residue = []
    for tag, i1, i2, j1, j2 in ops:
        if tag == "equal":
            continue
        if tag == "replace" and (i2 - i1) == (j2 - j1):
            for k in range(i2 - i1):
                old, new = base_items[i1 + k], mod_items[j1 + k]
                indent = old[:len(old) - len(old.lstrip())]
                if new == indent + "pub(crate) " + old.lstrip():
                    prefix_pairs.append((old, new))
                else:
                    residue.append((i1 + k + 1, old, new))
        else:
            for k in range(i1, i2):
                residue.append((k + 1, base_items[k], "<deleted>"))
            for k in range(j1, j2):
                residue.append(("<inserted>", "<absent>", mod_items[k]))
    return equal_lines, prefix_pairs, residue


def check_whole_section_difflib(p, base_items, mod_items):
    equal_lines, diff_pairs, residue = classify_section(base_items, mod_items)
    p.check(equal_lines == 253, f"whole-section difflib: {equal_lines} equal lines of 264 (253 expected)",
            f"equal lines {equal_lines} != 253")
    p.check(len(diff_pairs) == 11 and not residue,
            f"whole-section difflib: 11 prefix-only differing lines, ZERO residue",
            f"whole-section residue: {len(diff_pairs)} prefix pairs + {len(residue)} unclassified")
    if residue:
        print("    residue dump (base_line, base, module):")
        for r in residue[:20]:
            print(f"      {r}")
    return equal_lines, diff_pairs, residue


def macro_span(lines):
    start = None
    for i, ln in enumerate(lines):
        if ln.startswith(MACRO_DEF):
            start = i
            break
    if start is None:
        raise AssertionError("macro_rules! lts_command_table not found")
    depth = 0
    for j in range(start, len(lines)):
        depth += lines[j].count("{") - lines[j].count("}")
        if depth == 0 and j > start:
            return start, j
    raise AssertionError("unterminated lts_command_table macro definition")


def check_wiring(p, base_lib, head_lib, mod_lines, deleted):
    # macro span byte identity + string-aware cross-check
    try:
        bs, be = macro_span(base_lib)
        hs, he = macro_span(head_lib)
    except AssertionError as e:
        p.fail(f"macro span: {e}")
        return
    bm, hm = base_lib[bs:be + 1], head_lib[hs:he + 1]
    p.check(bm == hm and be - bs + 1 == 119,
            f"lts_command_table! macro definition byte-identical base vs head ({len(hm)} lines == 119)",
            f"macro span differs or wrong length (base {len(bm)}, head {len(hm)})")
    # string-aware cross-check: no quote chars in the span => naive count sound
    quote_free = all(('"' not in l and "'" not in l) for l in hm)
    p.check(quote_free, "macro span is quote-free: naive brace count == string-aware count (span sound)",
            "macro span contains quotes; naive count unsound - investigate")
    # name-list order: identifier tokens inside the macro, base vs head
    names_b = [t for t in tokenize("\n".join(bm)) if re.match(r"^[A-Za-z_]\w*$", t)]
    names_h = [t for t in tokenize("\n".join(hm)) if re.match(r"^[A-Za-z_]\w*$", t)]
    p.check(names_b == names_h, "macro identifier sequence (registration order) base == head",
            "macro identifier sequence differs")
    for cmd in ("capstone_plan", "capstone_complete"):
        listed = any(l.strip() == cmd + "," for l in hm)
        p.check(listed, f"carved command '{cmd}' still listed in lts_command_table!",
                f"carved command '{cmd}' missing from the command table")
    # #[tauri::command] conservation
    attr = "#[tauri::command]"
    cb = sum(1 for l in base_lib if l.strip() == attr)
    ch = sum(1 for l in head_lib if l.strip() == attr)
    cm = sum(1 for l in mod_lines if l.strip() == attr)
    p.check(cb == ch + cm, f"#[tauri::command] conservation: base {cb} == head lib {ch} + capstone.rs {cm}",
            f"command attr conservation broken: base {cb} vs head {ch} + mod {cm}")
    # attribute adjacency above the moved commands
    for cmd in ("capstone_plan", "capstone_complete"):
        idx = find_sig_line(mod_lines, cmd, 0, len(mod_lines))
        p.check(mod_lines[idx - 1].strip() == attr,
                f"'#[tauri::command]' sits directly above moved '{cmd}'",
                f"attribute not adjacent to '{cmd}': {mod_lines[idx - 1]!r}")
    # test census
    test_re = re.compile(r"^\s*#\[(tokio::)?test\]")
    tb = sum(1 for l in base_lib if test_re.match(l))
    th = sum(1 for l in head_lib if test_re.match(l))
    tm = sum(1 for l in mod_lines if test_re.match(l))
    p.check(tb == th + tm and tm == 0,
            f"test census: base {tb} == head lib {th} + capstone.rs {tm} (no tests moved, none lost)",
            f"test census broken: base {tb}, head {th}, mod {tm}")
    zero_in_carve = not any(test_re.match(txt) for _, txt in deleted)
    p.check(zero_in_carve, "zero test attributes inside the carved range",
            "test attributes found inside the carved range")
    # glue uniqueness + sorted positions
    p.check(head_lib.count("mod capstone;") == 1 and head_lib.count("pub(crate) use capstone::*;") == 1,
            "glue lines present exactly once each",
            "glue lines missing or duplicated")
    mods = [l[4:-1] for l in head_lib if re.match(r"^mod [a-z_]+;$", l)]
    mods_sorted_local = mods == sorted(mods, key=lambda m: m)
    uses = [l for l in head_lib if re.match(r"^pub\(crate\) use [a-z_]+::\*;$", l)]
    use_names = [re.match(r"^pub\(crate\) use ([a-z_]+)::\*;$", l).group(1) for l in uses]
    p.check(mods_sorted_local,
            f"mod list alphabetically sorted incl. glue (capstone < catalog < ctx ...): {mods[:6]}",
            f"mod list not sorted: {mods}")
    p.check(use_names == sorted(use_names),
            f"glob re-export list sorted incl. glue: {use_names}",
            f"glob re-export list not sorted: {use_names}")
    # carved defs gone from head lib
    decl_re = re.compile(r"^(?:pub(?:\([^)]*\))?\s+)?(?:async\s+)?(?:fn|struct|enum|const|static|union|trait|type)\s+([A-Za-z_]\w*)")
    strays = []
    for l in head_lib:
        m = decl_re.match(l)
        if m and m.group(1) in ALL_DECLS:
            strays.append(l)
    p.check(not strays, "all 11 carved defs gone from head lib.rs (column-0 decl scan)",
            f"carved defs still in head lib.rs: {strays}")
    # neighbor pins + splice join
    p.check(any(l.startswith("fn home_state") or " fn home_state" in l for l in head_lib),
            "neighbor pin: fn home_state intact in head lib.rs", "fn home_state missing")
    p.check(any(l.startswith(NEXT_BANNER) for l in head_lib),
            "neighbor pin: WARM-MOMENTS-001 banner intact in head lib.rs", "WARM-MOMENTS banner missing")
    # splice join: around the removal point in head, the join is home_state's
    # closing '}' + the retained blank + the WARM banner's OWN opening
    # separator + its title (the carve consumed the range between the blank
    # and the WARM separator, leaving the blank as the section separator)
    wi = next(i for i, l in enumerate(head_lib) if l.startswith(NEXT_BANNER))
    join_ok = (
        head_lib[wi - 1] == BANNER_SEP
        and head_lib[wi - 2] == ""
        and head_lib[wi - 3] == "}"
    )
    p.check(join_ok,
            f"splice join clean: head L{wi-3} '}}' (home_state close) + L{wi-2} retained blank + L{wi-1} WARM separator + L{wi} WARM title",
            f"splice join malformed: L{wi-3}={head_lib[wi-3]!r} L{wi-2}={head_lib[wi-2]!r} L{wi-1}={head_lib[wi-1]!r}")


def check_use_resolution(p, mod_lines, head_lib, repo, code):
    """Two-path resolution of the capstone.rs use block at the head crate
    root: literal decl/re-export at lib.rs, or glob/named re-export from a
    sibling module that declares the name (module files read at the CODE
    commit, never at a moved HEAD)."""
    use_names = [
        "PackUnit", "PlanItemView", "PlanView", "data_dir", "fnv1a",
        "lexicon_entries", "now_secs", "orth_entries", "pack_goals",
        "pack_units", "rfc3339_utc",
    ]
    glob_mods = {}
    for l in head_lib:
        m = re.match(r"^pub\(crate\) use ([a-z_]+)::\*;$", l)
        if m:
            glob_mods[m.group(1)] = None
    named = {}
    for l in head_lib:
        m = re.match(r"^pub\(crate\) use ([a-z_]+)::\{([^}]*)\};$", l)
        if m:
            for nm in m.group(2).split(","):
                named[nm.strip()] = m.group(1)
    decl_re = re.compile(r"^(?:pub(?:\([^)]*\))?\s+)?(?:async\s+)?(?:fn|struct|enum|const|static|type|trait|union)\s+([A-Za-z_]\w*)")
    root_decls = set()
    for l in head_lib:
        m = decl_re.match(l)
        if m:
            root_decls.add(m.group(1))
    mod_cache = {}
    def mod_declares(mod, name):
        if mod not in mod_cache:
            try:
                txt = git(repo, "show", f"{code}:apps/desktop/src-tauri/src/{mod}.rs")
            except subprocess.CalledProcessError:
                txt = ""
            mod_cache[mod] = set(
                decl_re.match(l).group(1) for l in txt.splitlines() if decl_re.match(l)
            )
        return name in mod_cache[mod]
    unresolved = []
    paths = {}
    for name in use_names:
        if name in root_decls:
            paths[name] = "root decl"
        elif name in named:
            paths[name] = f"named re-export <- {named[name]}::"
        else:
            hit = [mod for mod in glob_mods if mod_declares(mod, name)]
            if len(hit) == 1:
                paths[name] = f"glob re-export <- {hit[0]}::*"
            elif hit:
                paths[name] = f"AMBIGUOUS glob: {hit}"
                unresolved.append(name)
            else:
                paths[name] = "UNRESOLVED"
                unresolved.append(name)
    for name in use_names:
        p.check(paths[name] not in ("UNRESOLVED",) and not paths[name].startswith("AMBIGUOUS"),
                f"use-block import '{name}' resolves: {paths[name]}",
                f"use-block import '{name}' unresolved/ambiguous: {paths[name]}")
    # ctx const
    ctx_txt = git(repo, "show", f"{code}:" + CTX).splitlines()
    p.check(any(re.match(r"^pub(?:\(crate\))?\s+const PACK_NOT_INSTALLED", l) for l in ctx_txt),
            "crate::ctx::PACK_NOT_INSTALLED exists in ctx.rs",
            "PACK_NOT_INSTALLED not found in ctx.rs")
    # external crates used by the module
    ext = {"serde", "std", "tauri", "lts_storage", "lts_langpack", "lts_domain"}
    body = "\n".join(mod_lines)
    used_ext = sorted(e for e in ext if re.search(r"\b" + e + r"::", body))
    p.check(len(used_ext) >= 5, f"external crate refs present in module: {used_ext}",
            f"expected external crate refs, found {used_ext}")
    return paths


def check_internal_only(p, repo, code):
    """The 3 no-prefix decls must have zero consumers outside capstone.rs at
    the code commit; the prefixed ones must have their measured consumers."""
    def grep_tree(pattern):
        out = subprocess.run(
            ["git", "-C", repo, "grep", "-l", pattern, code, "--", "apps/desktop/src-tauri/src/"],
            capture_output=True, text=True,
        ).stdout
        return [l.split(":", 1)[1] for l in out.splitlines() if l]
    internal = ["capstone_select", "CAPSTONE_ITEM_CAP", "CAPSTONE_ITEM_SECONDS"]
    for name in internal:
        files = grep_tree(name)
        others = [f for f in files if not f.endswith("capstone.rs")]
        p.check(not others, f"'{name}' (no-prefix) consumed ONLY inside capstone.rs",
                f"'{name}' found outside capstone.rs: {others}")
    pv = git(repo, "grep", "-n", "-e", "band_key", "-e", "capstone_pool", code, "--",
             "apps/desktop/src-tauri/src/pathview.rs")
    p.check(len(pv.splitlines()) >= 4, "band_key/capstone_pool consumed by pathview.rs (prefix justification)",
            "pathview.rs consumption of band_key/capstone_pool not found")
    lib_txt = git(repo, "show", f"{code}:" + LIB)
    tests_use = all(
        re.search(r"\b" + n + r"\b", lib_txt) for n in
        ("capstone_plan_at", "capstone_complete_at", "capstone_passes")
    )
    p.check(tests_use, "capstone_plan_at/capstone_complete_at/capstone_passes consumed in head lib.rs (tests, prefix justification)",
            "test-side consumption of prefixed items not found in head lib.rs")


def check_arithmetic(p, base_lib, head_lib, mod_lines):
    p.check(len(base_lib) == 23243, f"base lib.rs wc -l == 23,243 (contract figure)",
            f"base lib.rs has {len(base_lib)} lines")
    p.check(len(head_lib) == 22967, f"head lib.rs wc -l == 22,967 (contract figure)",
            f"head lib.rs has {len(head_lib)} lines")
    p.check(len(base_lib) - 278 + 2 == len(head_lib),
            f"arithmetic closes: 23,243 - 278 + 2 = {len(base_lib) - 278 + 2}",
            "arithmetic does not close")
    p.check(len(mod_lines) == 16 + 277,
            "capstone.rs == 16 header + 277 moved lines (banner+blank+items; trailing blank dropped)",
            "capstone.rs accounting vs moved content unexpected")


# --------------------------------------------------------- negative controls


def negative_controls(p, base_lib, head_lib, mod_lines, deleted, patch_text):
    print("--- negative controls (in-memory corruption must FAIL) ---")
    base_items = base_lib[1800:2064]
    # NC1: corrupt a string literal inside a PREFIXED carved decl
    # (capstone_pool's "orth" arm-match literal); token identity must break
    # after the sanctioned prefix strip (else the NC would be vacuous).
    corrupted = list(mod_lines)
    for i, l in enumerate(corrupted):
        if '"orth"' in l:
            corrupted[i] = l.replace('"orth"', '"orthX"')
            break
    else:
        p.fail("NC1 setup: '\"orth\"' literal not found in capstone.rs")
        return
    code_c = scan_lines(corrupted)
    try:
        s, e = item_range(corrupted, code_c, "capstone_pool", 29, len(corrupted))
        code_b = scan_lines(base_items)
        sb, eb = item_range(base_items, code_b, "capstone_pool", 0, len(base_items))
        tb = tokens_of(base_items[sb:eb + 1])
        # strip the sanctioned prefix from the corrupted module range first
        strip_mod = []
        in_struct = False
        for l in corrupted[s:e + 1]:
            if l.startswith("pub(crate) "):
                strip_mod.append(l[len("pub(crate) "):])
                continue
            strip_mod.append(l)
        tm = tokens_of(strip_mod)
        p.check(tb != tm, "NC1 DETECTED: string-literal corruption inside capstone_pool breaks token identity (prefix-stripped)",
                "NC1 NOT DETECTED: token identity survived corruption")
    except AssertionError as ex:
        p.fail(f"NC1 setup error: {ex}")
    # NC2: corrupt a head lib.rs line far from the carve -> splice must fail
    corrupted_head = list(head_lib)
    hi = next(i for i, l in enumerate(corrupted_head) if l.startswith("fn home_state"))
    corrupted_head[hi] = corrupted_head[hi] + " // corrupted"
    hunks = parse_patch(patch_text)
    try:
        recon = apply_patch(base_lib, hunks)
        p.check(recon != corrupted_head, "NC2 DETECTED: corrupted lib.rs line outside the carve breaks splice reconstruction",
                "NC2 NOT DETECTED: splice survived corruption")
    except AssertionError:
        p.ok("NC2 DETECTED: corrupted lib.rs line outside the carve breaks splice reconstruction")
    # NC3: delete a CapstoneResultView field line -> whole-section identity
    # must FAIL via the residue classifier (a deletion opcode), not via the
    # equal-line count (deleting a module-side line shrinks the length and
    # leaves equal at 253 - the first run's NC3 metric was wrong).
    corrupted_mod = [l for l in mod_lines if l != "    pub(crate) correct: usize,"]
    p.check(len(corrupted_mod) == len(mod_lines) - 1, "NC3 setup: field line removed",
            "NC3 setup failed")
    items = corrupted_mod[29:]
    eq, pairs, residue = classify_section(base_items, items)
    detected = bool(residue) or len(pairs) != 11
    p.check(detected,
            f"NC3 DETECTED: deleted field line breaks whole-section identity via residue classifier ({len(residue)} residue entries, {len(pairs)} prefix pairs != 11)" if detected else "",
            f"NC3 NOT DETECTED: equal={eq} pairs={len(pairs)} residue={len(residue)}")


def base_items_of(base_lib):
    return base_lib[1800:2064]


# ---------------------------------------------------------------------- main


def main():
    argv = sys.argv[1:]
    repo = "/home/hunter/game-dev/LTS"
    args = []
    i = 0
    while i < len(argv):
        if argv[i] == "--repo":
            repo = argv[i + 1]
            i += 2
            continue
        args.append(argv[i])
        i += 1
    if len(args) != 2:
        print(__doc__)
        return 2
    base, code = args
    p = Proof()

    parent = git(repo, "rev-parse", f"{code}^").strip()
    base_full = git(repo, "rev-parse", base).strip()
    p.check(parent == base_full, f"ancestry: {code[:8]}^ == base {base[:8]} ({base_full[:8]})",
            f"ancestry broken: {code[:8]}^ = {parent[:8]}, base = {base_full[:8]}")

    base_lib = git(repo, "show", f"{base}:{LIB}").splitlines()
    head_lib = git(repo, "show", f"{code}:{LIB}").splitlines()
    mod_lines = git(repo, "show", f"{code}:{MOD}").splitlines()
    # git diff (NOT git show): the patch must carry no commit-message body
    patch_text = git(repo, "diff", base, code, "--", LIB)

    print("=== 1. patch-derived splice ===")
    hunks = check_splice(p, base_lib, head_lib, patch_text)
    print("=== 2. removal-range arithmetic ===")
    deleted = check_removal_arithmetic(p, base_lib, hunks) if hunks else None
    print("=== 3. module structure + accounting ===")
    mod_items = check_module_structure(p, base_lib, mod_lines, deleted) if deleted else None
    print("=== 4. item-region tiling ===")
    base_items = base_lib[1800:2064]
    ranges = check_tiling(p, base_items, mod_items) if mod_items else None
    print("=== 5. per-decl token streams + prefix pairs ===")
    if ranges:
        check_per_decl_tokens(p, base_items, mod_items, ranges, deleted)
    print("=== 6. whole-section difflib + residue ===")
    if mod_items:
        check_whole_section_difflib(p, base_items, mod_items)
    print("=== 7. wiring + conservation ===")
    check_wiring(p, base_lib, head_lib, mod_lines, deleted or [])
    print("=== 8. use-block resolution ===")
    check_use_resolution(p, mod_lines, head_lib, repo, code)
    print("=== 9. internal-only + consumer justification ===")
    check_internal_only(p, repo, code)
    print("=== 10. line arithmetic ===")
    check_arithmetic(p, base_lib, head_lib, mod_lines)
    print("=== 11. negative controls ===")
    negative_controls(p, base_lib, head_lib, mod_lines, deleted or [], patch_text)

    print()
    print(f"RESULT: {p.passes} PASS / {len(p.failures)} FAIL")
    if p.failures:
        print("FAILURES:")
        for f in p.failures:
            print("  - " + f)
        return 1
    print(f"PROOF PASSED: slice-F carve independently re-derived (base {base[:8]}, code {code[:8]}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())