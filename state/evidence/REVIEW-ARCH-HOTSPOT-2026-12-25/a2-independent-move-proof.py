#!/usr/bin/env python3
"""REVIEW-ARCH-HOTSPOT-2026-12-25 reviewer probes A1 + A2.

A1: independent re-measurement of the duplication premise at base
    cc9ae40a from git blobs, under the LANE's declared block normalization
    (span = the line starting `const WRITE_COMMANDS = [` through the line
    `];` inclusive, joined by newlines + a trailing newline): line count,
    character count, sha256 for BOTH journey copies, plus the tree-wide
    declaration census at base.

A2: VERBATIM-MOVE proof by an ALGORITHM FAMILY DIFFERENT from the lane's
    verify_write_commands_fold.py (which line-prefix-slices on
    startswith(decl) .. rstrip()==`];` and compares raw lists + sha256):
      * every version is read from a GIT BLOB pinned to a commit (the lane
        read the tip file from the working disk);
      * the array literal is located by a string-aware BRACKET-DEPTH scan
        from the `const WRITE_COMMANDS` binding occurrence (quote- and
        escape-aware, no line-prefix assumption);
      * the literal is parsed at JSON level into the ordered list of string
        elements; equality against BOTH base copies is asserted
        ELEMENT-BY-ELEMENT (index, order, and every string literal), plus a
        byte comparison of the bracket spans themselves;
      * the diff of the WHOLE base->tip file for each of the three files is
        classified line-by-line and every changed line must belong to the
        declared transform set (export prefix; doc comments; import line);
        anything else is reported as an UNDECLARED deviation;
      * negative control (reviewer-side, in-memory): tamper one element of
        the tip copy -> the element equality MUST redden.

Exit 0 = every assertion held. No repo file is modified by this probe.
"""
import difflib
import hashlib
import json
import subprocess
import sys

NL = chr(10)
BS = chr(92)
R = "/home/hunter/game-dev/LTS"
BASE = "cc9ae40a"
TIP = "f0b4ecfe"
FS = "apps/desktop/src/journeys/free-speaking.journey.tsx"
FW = "apps/desktop/src/journeys/free-writing.journey.tsx"
HA = "apps/desktop/src/journeys/harness.tsx"
DECL = "const WRITE_COMMANDS = ["
EXPORT_DECL = "export " + DECL
CENSUS_SHA = "a7b05b1a5e65163e82ffedbb14a69bb64bfdeb6386be5c78b8d005f5f8b79cc4"

fails = []


def note(msg):
    print(msg)


def fail(msg):
    fails.append(msg)
    print("FAIL: " + msg)


def git_show(sha, path):
    r = subprocess.run(
        ["git", "-C", R, "show", sha + ":" + path],
        capture_output=True, text=True, check=True)
    return r.stdout


def git_grep_f(commit, fixed):
    r = subprocess.run(
        ["git", "-C", R, "grep", "-n", "-F", fixed, commit],
        capture_output=True, text=True)
    return [l for l in r.stdout.split(NL) if l.strip()]


# ---------- A1 ----------
def lane_block(text):
    """Lane-declared normalization: line-prefix slice decl .. '];'."""
    lines = text.split(NL)
    si = next(i for i, l in enumerate(lines) if l.startswith(DECL))
    ei = next(i for i in range(si, len(lines)) if lines[i].rstrip() == "];")
    return lines[si:ei + 1]


fs_blob = git_show(BASE, FS)
fw_blob = git_show(BASE, FW)
b_fs = lane_block(fs_blob)
b_fw = lane_block(fw_blob)
tx_fs = NL.join(b_fs) + NL
tx_fw = NL.join(b_fw) + NL
h_fs = hashlib.sha256(tx_fs.encode()).hexdigest()
h_fw = hashlib.sha256(tx_fw.encode()).hexdigest()
note("A1 base copies under the lane normalization (git blobs, reviewer run):")
note("  free-speaking: %d lines, %d chars, sha256 %s" % (len(b_fs), len(tx_fs), h_fs))
note("  free-writing : %d lines, %d chars, sha256 %s" % (len(b_fw), len(tx_fw), h_fw))
if h_fs != h_fw or tx_fs != tx_fw:
    fail("A1 base copies NOT byte-identical")
if h_fs != CENSUS_SHA:
    fail("A1 sha256 != banked claim " + CENSUS_SHA)
if len(tx_fs) != 321:
    fail("A1 char count %d != claimed 321" % len(tx_fs))
if len(b_fs) != 16:
    fail("A1 line count %d != claimed 16" % len(b_fs))
SRC_EXT = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs")


def is_decl_line(line):
    s = line.rstrip()
    return s == DECL or s == EXPORT_DECL


def is_source(path):
    return path.endswith(SRC_EXT) and "/state/" not in path and "/docs/" not in path


def census(commit):
    lines = [l for l in git_grep_f(commit, "const WRITE_COMMANDS")
             if is_decl_line(l.split(":", 3)[3])]
    decls = [l for l in lines if is_source(l.split(":")[1])]
    quotes = [l for l in lines if not is_source(l.split(":")[1])]
    return decls, quotes


base_decls, base_quote_hits = census(BASE)
base_files = sorted(set(l.split(":")[1] for l in base_decls))
note("A1 tree-wide declaration census at base (declaration-shaped lines;")
note("   source code files = .ts/.tsx/.js outside state|docs; banks/probes listed as quotes):")
note("  %d declaration lines in %d source files: %s" % (len(base_decls), len(base_files), base_files))
for l in base_decls:
    note("    " + l)
note("  non-declaration quote hits (banks/probes quoting the text, excluded):")
for l in base_quote_hits:
    note("    " + l)
if len(base_files) != 2:
    fail("A1 declaration census expected exactly 2 declaring files")

# ---------- A2: bracket-depth extraction ----------
def bracket_literal(src, decl):
    """String-aware bracket-depth scan from the decl occurrence.

    Returns (decl_line_index, span_from_decl_to_close_bracket, literal).
    Independent of line-prefix assumptions about the closing line.
    """
    i = src.find(decl)
    assert i >= 0, "declaration not found: " + decl
    if src[:i].find("WRITE_COMMANDS") != -1 and not decl.startswith("export"):
        # a usage/import occurrence precedes; find the real declaration line
        start = 0
        while True:
            i = src.find(decl, start)
            if i == -1:
                raise AssertionError("declaration not found")
            line_start = src.rfind(NL, 0, i) + 1
            if src[line_start:i].strip() in ("", "export"):
                break
            start = i + 1
    line_no = src.count(NL, 0, i)
    lb = src.find("[", i)
    depth = 0
    q = None
    k = lb
    while k < len(src):
        c = src[k]
        if q:
            if c == BS:
                k += 2
                continue
            if c == q:
                q = None
        elif c in ('"', "'", chr(96)):
            q = c
        elif c == "[":
            depth += 1
        elif c == "]":
            depth -= 1
            if depth == 0:
                return line_no, src[i:k + 1], src[lb:k + 1]
        k += 1
    raise AssertionError("unbalanced bracket scan")


def json_elements(literal):
    """JSON-level parse with JSON5-style trailing-comma tolerance.

    The shipped literal carries prettier's trailing comma before ']'
    (measured here, disclosed); no other non-JSON syntax is present.
    """
    flat = " ".join(literal.split())
    # after whitespace collapse the trailing comma renders as ", ]"
    tc = flat.count(", ]") + flat.count(",]")
    if tc != 1:
        fail("A2 expected exactly one trailing comma in the literal, saw %d" % tc)
    flat = flat.replace(", ]", "]").replace(",]", "]")
    parsed = json.loads(flat)
    if not all(isinstance(e, str) for e in parsed):
        fail("A2 literal contains a non-string element")
    return parsed


ha_tip = git_show(TIP, HA)
fs_tip = git_show(TIP, FS)
fw_tip = git_show(TIP, FW)

ln_ha, span_ha, lit_ha = bracket_literal(ha_tip, EXPORT_DECL)
ln_fs, span_fs, lit_fs = bracket_literal(fs_blob, DECL)
ln_fw, span_fw, lit_fw = bracket_literal(fw_blob, DECL)

# declared transform 1: export prefix only on the const line
if not span_ha.startswith(EXPORT_DECL) or span_ha[len("export "):] != span_fs:
    fail("A2 tip span != base span after removing the export prefix")
if span_fs != span_fw:
    fail("A2 base spans differ between the two journeys")

el_ha = json_elements(lit_ha)
el_fs = json_elements(lit_fs)
el_fw = json_elements(lit_fw)
note("A2 JSON-level element lists (order + every literal):")
note("  tip harness elements   : " + json.dumps(el_ha))
note("  base free-speaking     : " + json.dumps(el_fs))
note("  base free-writing      : " + json.dumps(el_fw))
for name, els in (("free-speaking", el_fs), ("free-writing", el_fw)):
    if el_ha != els:
        fail("A2 element list mismatch vs " + name)
        for i in range(max(len(el_ha), len(els))):
            a = el_ha[i] if i < len(el_ha) else "<missing>"
            b = els[i] if i < len(els) else "<missing>"
            if a != b:
                fail("   index %d: tip=%r %s=%r" % (i, a, name, b))
    else:
        note("  element-by-element equality (order+values) vs %s: OK (%d elements)"
             % (name, len(els)))

# ---------- A2: whole-file transform-set classification ----------
def classify(line, decl_span_lines, comment_prev):
    s = line.strip()
    if not s:
        return "blank"
    if s.startswith("//") or s.startswith("/*") or s.startswith("*"):
        return "doc-comment"
    if s.startswith("./harness") or "./harness" in s or s.startswith("import"):
        return "import"
    if line in decl_span_lines:
        return "declaration"
    return "UNDECLARED"


def statement_regions(txt):
    """Per-line classification regions: import statements and doc comments."""
    lines = txt.split(NL)
    regions = {}
    for n, l in enumerate(lines):
        s = l.strip()
        if s.startswith("import"):
            end = n
            while end < len(lines) and ";" not in lines[end]:
                end += 1
            for k in range(n, min(end + 1, len(lines))):
                regions[k] = "import"
    return lines, regions


def whole_file_report(path, base_txt, tip_txt):
    bl, br = statement_regions(base_txt)
    tl, tr = statement_regions(tip_txt)
    # declaration spans (with the doc comment block directly above) per side
    def decl_regions(lines):
        out = {}
        for n, l in enumerate(lines):
            if l.rstrip() in (DECL, EXPORT_DECL):
                k = n
                while k < len(lines) and lines[k].rstrip() != "];":
                    k += 1
                m = n - 1
                while m >= 0 and lines[m].strip().startswith("//"):
                    out[m] = "doc-comment"
                    m -= 1
                for k2 in range(n, k + 1):
                    out[k2] = "declaration"
        return out

    dr_b, dr_t = decl_regions(bl), decl_regions(tl)
    sm = difflib.SequenceMatcher(None, bl, tl, autojunk=False)
    tally = {}
    undeclared = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        for n in range(i1, i2):
            k = dr_b.get(n) or br.get(n) or ("blank" if not bl[n].strip() else "UNDECLARED")
            tally[k] = tally.get(k, 0) + 1
            if k == "UNDECLARED" and len(undeclared) < 40:
                undeclared.append(("base-side line %d" % (n + 1), bl[n]))
        for n in range(j1, j2):
            k = dr_t.get(n) or tr.get(n) or ("blank" if not tl[n].strip() else "UNDECLARED")
            tally[k] = tally.get(k, 0) + 1
            if k == "UNDECLARED" and len(undeclared) < 40:
                undeclared.append(("tip-side line %d" % (n + 1), tl[n]))
    note("  changed-line tally (autojunk=False, per-side regions): " + json.dumps(tally))
    for side, l in undeclared:
        fail("A2 UNDECLARED changed line (%s) in %s: %r" % (side, path, l))


if ha_tip.count(EXPORT_DECL) != 1:
    fail("A2 harness tip does not carry exactly 1 export declaration")
whole_file_report(FS, fs_blob, fs_tip)
whole_file_report(FW, fw_blob, fw_tip)
# harness: base->tip added lines must all be declaration/doc-comment/blank/import
whole_file_report(HA, git_show(BASE, HA), ha_tip)

# transform-set content claims on the doc comments
def comments_above(txt, decl):
    ln0, _, _ = bracket_literal(txt, decl)
    lines = txt.split(NL)
    out = []
    j = ln0 - 1
    while j >= 0:
        s = lines[j].strip()
        if s.startswith("//") or s.startswith("/*") or s.startswith("*"):
            out.append(s)
            j -= 1
        else:
            break
    return list(reversed(out))


cf = comments_above(fs_blob, DECL)
cw = comments_above(fw_blob, DECL)
ch = comments_above(ha_tip, EXPORT_DECL)
note("A2 doc comments above the declaration (base free-speaking)  : " + json.dumps(cf))
note("A2 doc comments above the declaration (base free-writing)    : " + json.dumps(cw))
note("A2 doc comments above the export   (tip harness)             : " + json.dumps(ch))
if not (len(cf) == 2 and len(cw) == 2 and len(ch) == 2):
    note("A2 NOTE: doc-comment line counts %d/%d/%d (shape is prose, whitelisted)"
         % (len(cf), len(cw), len(ch)))

# ---------- A2: declaration census at tip ----------
tip_decls, tip_quote_hits = census(TIP)
tip_files = sorted(set(l.split(":")[1] for l in tip_decls))
note("A2 tree-wide declaration census at tip (same criterion): %d lines in %d source files: %s"
     % (len(tip_decls), len(tip_files), tip_files))
for l in tip_decls:
    note("    " + l)
note("  non-declaration quote hits at tip (excluded): %d" % len(tip_quote_hits))
if len(tip_decls) != 1 or not tip_decls[0].split(":")[1].endswith("harness.tsx"):
    fail("A2 tip declaration census != exactly 1 in harness.tsx")

# ---------- A2: both journeys import from ./harness ----------
for name, tip in ((FS, fs_tip), (FW, fw_tip)):
    idx = tip.find("./harness")
    stmt_start = tip.rfind("import", 0, idx)
    stmt_end = tip.find(";", idx)
    stmt = tip[stmt_start:stmt_end + 1]
    ok = "WRITE_COMMANDS" in stmt
    note("A2 %s imports from ./harness carrying WRITE_COMMANDS: %s"
         % (name, "OK" if ok else "MISSING"))
    note("   " + stmt.replace(NL, " | "))
    if not ok:
        fail("A2 %s import does not carry WRITE_COMMANDS" % name)

# ---------- A2: negative control ----------
mut = list(el_ha)
mut[1] = mut[1] + "_TAMPERED"
redden = (mut != el_fs)
note("A2 negative control (single-entry tamper of the tip element list): "
     + ("REDDENS (OK)" if redden else "DOES NOT REDDEN"))
if not redden:
    fail("A2 negative control failed to redden")

print("")
print("RESULT: " + ("FAIL (%d problem(s))" % len(fails) if fails else "PASS (0 problems)"))
sys.exit(1 if fails else 0)
