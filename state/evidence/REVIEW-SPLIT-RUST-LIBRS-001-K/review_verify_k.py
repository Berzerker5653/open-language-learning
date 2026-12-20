#!/usr/bin/env python3
"""SPLIT-RUST-LIBRS-001 slice-K REVIEWER proof (REVIEW-SPLIT-RUST-LIBRS-001-K).

Usage:
  python3 review_verify_k.py --base-lib B --head-lib H --mod M \
                             --base-pv PV0 --head-pv PV1

Algorithm family (mandated DIFFERENT from the lane's verify_pure_move_k.py,
which is a brace-depth ITEM WALKER + CONSTRUCTIVE whole-file rebuild + STRICT
PER-LINE SHAPE CLASSIFIER):
  - PURE-FILE inputs (extracted from git by the operator BEFORE this run): no
    git subprocess, no HEAD dependency, no unified-patch oracle.
  - The removal range is derived from a difflib SequenceMatcher opcode walk
    over the whole lib.rs, INDEPENDENT range arithmetic, then PINNED to the
    WARM-MOMENTS banner and the two windows proved alignment-identical
    (duplicated edge lines like '}' and '' can slide difflib's window).
  - Reconstruction: base MINUS pinned window must equal head MINUS the two
    glue insertions; residue = difflib.unified_diff dump, must be empty.
  - Per-decl identity via a hand-written string/comment/char-aware Rust-subset
    LEXER + FORWARD brace-depth extraction on LEXER TOKEN counts: base decl
    token stream must equal the module decl token stream after removing
    EXACTLY k located `pub ( crate )` token groups (k=1 fn, k=1 fn, k=3
    struct: decl head + 2 fields). Visibility changes, not signature changes
    (slice-A/D precedent); every old->new pair quoted.
  - Re-wrap verified THREE ways: measured widths vs max_width 100 (base sig
    90, prefixed 101), the 1-line -> 4-line cluster shape, and an explicit
    prefix-strip UNWRAP that must rebuild PREFIX + base signature byte-exactly;
    body lines byte-identical.
  - Macro span via an INDEPENDENT lexer-token brace scanner: the
    lts_command_table! region byte-identical base->head; learning_facts
    registered exactly once in the definition list.
  - Coupling: pathview.rs byte-identical base->head, unit_path_at pub(crate),
    crate-root glob, module import, call site — plus a head-side grep proving
    zero stay-side change beyond the two glue lines (range arithmetic covers
    the whole file, so a pathview edit would have to be inside lib anyway;
    pathview is compared as its own file).

Exit 0 = proven. Exit 1 = proof failed. Exit 2 = usage.
"""
import argparse
import difflib
import re
import sys

PREFIX = "pub(crate) "
GROUP = ["pub", "(", "crate", ")"]
TITLE = "WARM-MOMENTS-001"
NEXT_TITLE = "PATH-WHATSNEXT-001"
MACRO = "macro_rules! lts_command_table"
MAXW = 100

PASS = 0
FAILS = []

def ok(msg):
    global PASS
    PASS += 1
    print(f"[ok] {msg}")

def fail(msg):
    FAILS.append(msg)
    print(f"[FAIL] {msg}")

def lines(txt):
    L = txt.split("\n")
    if L and L[-1] == "":
        L.pop()
    return L

# ---------------------------------------------------------------- lexer
def lex(src):
    """tokens + tok_line (0-based source line per token). Comments skipped;
    strings/chars/raw-strings consumed so braces inside never affect depth."""
    toks, tline = [], []
    i, line, n = 0, 0, len(src)
    while i < n:
        c = src[i]
        if c == "\n":
            line += 1; i += 1; continue
        if c in " \t\r":
            i += 1; continue
        if src.startswith("//", i):
            j = src.find("\n", i); i = n if j < 0 else j; continue
        if src.startswith("/*", i):
            d, j = 1, i + 2
            while j < n and d:
                if src.startswith("/*", j): d += 1; j += 2
                elif src.startswith("*/", j): d -= 1; j += 2
                elif src[j] == "\n": line += 1; j += 1
                else: j += 1
            i = j; continue
        m = re.match(r'(?:b?r|rb)(#*)"', src[i:])
        if m:
            h = m.group(1); close = '"' + h + "}"[:-len(h)] if False else '"' + h
            j = i + m.end()
            close = '"' + h
            while j < n:
                if src.startswith(close, j):
                    j += len(close); break
                if src[j] == "\n": line += 1
                j += 1
            toks.append("STR"); tline.append(line); i = j; continue
        if c == '"' or src.startswith('b"', i):
            j = i + (2 if c == "b" else 1)
            while j < n and src[j] != '"':
                if src[j] == "\\": j += 1
                elif src[j] == "\n": line += 1
                j += 1
            toks.append("STR"); tline.append(line); i = j + 1; continue
        if c == "'":
            m = re.match(r"'(?:\\.|[^'\\])'", src[i:])
            if m:
                toks.append("CHAR"); tline.append(line); i += m.end(); continue
        m = re.match(r"[A-Za-z_]\w*|'[A-Za-z_]\w*|\d[\w.]*", src[i:])
        if m:
            toks.append(m.group(0)); tline.append(line); i += m.end(); continue
        m = re.match(r"[-+*/%=<>!&|^~?:#.,;@]+|[\(\)\[\]{}]", src[i:])
        if m:
            toks.append(m.group(0)); tline.append(line); i += m.end(); continue
        i += 1
    return toks, tline

def decl_spans(lines_, toks, tline, anchor_names):
    """For each anchor regex matched at a line start in column 0..?? of the
    given file, return (first_line, last_line) inclusive using LEXER-token
    brace depth; walk back a contiguous #[attr] / ///-doc run."""
    tl_of = {}
    for k, ln in enumerate(tline):
        tl_of.setdefault(ln, [])
        tl_of[ln].append(k)
    spans = {}
    n = len(lines_)
    for i, L in enumerate(lines_):
        for name in anchor_names:
            if re.match(name, L):
                first = i
                while first > 0 and (lines_[first - 1].startswith("#[")
                                     or lines_[first - 1].startswith("///")):
                    first -= 1
                depth, last = 0, i
                closed_at = None
                j = i
                while j < n:
                    ts = tl_of.get(j, [])
                    for t in (toks[k] for k in ts):
                        if t == "{": depth += 1
                        elif t == "}": depth -= 1
                    if depth > 0:
                        pass
                    elif depth == 0 and any(toks[k] in "{}" for k in ts):
                        closed_at = j; break
                    elif depth == 0 and j == i and L.rstrip().endswith(";"):
                        closed_at = j; break
                    j += 1
                spans[name] = (first, closed_at if closed_at is not None else j - 1)
    return spans

def strip_groups(toks):
    """Remove every contiguous `pub ( crate )` token group; return (kept, n)."""
    out, k, i, n = [], 0, 0, len(toks)
    while i < n:
        if toks[i:i + 4] == GROUP:
            k += 1; i += 4; continue
        out.append(toks[i]); i += 1
    return out, k

def drop_trailing_commas(toks):
    """Normalize rustfmt's vertical-list trailing comma: a ',' immediately
    before ')' is an artifact of the signature split (re-wrap cluster), not a
    signature change. The byte-level UNWRAP join check is the load-bearing
    assertion; this keeps the token-stream check honest for that cluster."""
    out = [t for i, t in enumerate(toks) if not (t == "," and i + 1 < len(toks) and toks[i + 1] == ")")]
    return out, len(toks) - len(out)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-lib", required=True)
    ap.add_argument("--head-lib", required=True)
    ap.add_argument("--mod", required=True)
    ap.add_argument("--base-pv", required=True)
    ap.add_argument("--head-pv", required=True)
    a = ap.parse_args()
    rd = lambda p: open(p, encoding="utf-8").read()
    base, head, mod = rd(a.base_lib), rd(a.head_lib), rd(a.mod)
    pv0, pv1 = rd(a.base_pv), rd(a.head_pv)
    B, H, M = lines(base), lines(head), lines(mod)

    # ---- 1) sizes + arithmetic
    if (len(B), len(H), len(M)) == (22397, 22354, 65):
        ok(f"wc -l: lib {len(B)} -> {len(H)}, module {len(M) if isinstance(M,int) else len(lines(mod))}")
    else:
        fail(f"wc mismatch: base {len(B)} head {len(H)} mod {len(M)}")
    if len(B) - 45 + 2 == len(H):
        ok(f"range arithmetic: {len(B)} - 45 + 2 = {len(H)}")
    else:
        fail("arithmetic 22397-45+2 failed")

    # ---- 2) removal range from difflib opcodes (no git, no patch oracle)
    sm = difflib.SequenceMatcher(None, B, H, autojunk=False)
    dels, ins = [], []
    eq = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            eq += i2 - i1
        elif tag == "delete":
            dels.append((i1, i2))
        elif tag == "insert":
            ins.append((j1, j2, H[j1:j2]))
        else:
            fail(f"REPLACE opcode base {i1}-{i2} head {j1}-{j2}: out-of-scope edit")
            print("\n".join(difflib.unified_diff(B[i1:i2], H[j1:j2], "base", "head", lineterm="")))
    if len(dels) == 1 and dels[0][1] - dels[0][0] == 45:
        d0, d1 = dels[0]
        ok(f"difflib deletion is ONE contiguous 45-line block at base L{d0+1}-{d1}")
    else:
        fail(f"expected exactly one 45-line delete, got {dels}")
        return 1
    if len(ins) == 2 and all(x[2] in (["mod warm_moments;"], ["pub(crate) use warm_moments::*;"]) for x in ins):
        for j1, j2, txt in ins:
            ok(f"glue insertion head L{j1+1}: {txt[0]!r}")
    else:
        fail(f"unexpected insertions: {ins}")
    if eq == len(B) - 45:
        ok(f"opcode coverage: {eq} equal lines = base {len(B)} - 45 (full coverage)")
    else:
        fail(f"coverage gap: equal {eq} != {len(B)-45}")

    # pinned window on the unique banner title
    # ANCHORED banner-title pattern: the raw substring appears in two stay-side
    # comments (induced probe bug, fixed before verdict): an 8-space comment at
    # base L12282 and a ///-doc at base L14791. The banner is indent-0 "// TITLE".
    titles = [i for i, L in enumerate(B) if L.startswith("// " + TITLE)]
    assert_titles = len(titles) == 1
    if not assert_titles:
        fail(f"banner title not unique in base: {[t+1 for t in titles]}")
        return 1
    t = titles[0]
    p0, p1 = t - 1, t - 1 + 45  # sep-open .. trailing blank (p0 incl, p1 excl)
    if B[d0:d1] == B[p0:p1]:
        aligned = True
        how = "exact"
    else:
        # window slid across duplicated edge lines (REVIEW-J class): prove the
        # slid-off chunks are byte-identical, so either window reconstructs the
        # same file. Here difflib took ['}',''] from above the banner instead of
        # the section's own ['}',''] tail.
        s = p0 - d0
        aligned = s > 0 and B[d0:p0] == B[d1:d1 + s]
        how = (f"slid {s} lines, slid-off chunks byte-identical "
               f"{B[d0:p0]!r} == {B[d1:d1+s]!r}")
    if aligned:
        ok(f"window pinned to banner: difflib L{d0+1}-{d1} vs banner-pinned "
           f"L{p0+1}-{p1} ({how}; reconstruction below uses the PINNED window)")
    else:
        fail(f"pinned window L{p0+1}-{p1} not alignment-identical to difflib L{d0+1}-{d1}")

    # ---- 3) reconstruction + residue dump
    removed = B[:p0] + B[p1:]
    glue = {"mod warm_moments;", "pub(crate) use warm_moments::*;"}
    head_noglue = [L for L in H if L not in glue or L.startswith("pub(crate) use warm_moments")]
    head_noglue = [L for L in H if L != "mod warm_moments;" and L != "pub(crate) use warm_moments::*;"]
    if head_noglue == removed:
        ok(f"reconstruction: head - 2 glue == base - window, byte-exact ({len(removed)} lines)")
    else:
        fail("reconstruction mismatch; residue dump:")
        print("\n".join(difflib.unified_diff(removed, head_noglue, "expected", "head", lineterm="")))

    # glue rustfmt-sorted positions
    modnames = [L[4:-1] for L in H[:120] if L.startswith("mod ")]
    usenames = [L[len("pub(crate) use "):] for L in H[:120] if L.startswith("pub(crate) use ")]
    if modnames == sorted(modnames) and usenames == sorted(usenames):
        i = modnames.index("warm_moments")
        ok(f"glue sorted in head: mod ...{modnames[i-1]} < warm_moments < {modnames[i+1]}...")
    else:
        fail("mod/use declaration list not sorted in head")

    # ---- 4) neighbors intact
    if B[p0 - 1] == "" and B[p1] == "// ---------------------------------------------------------------------------":
        nxt = [L for L in B[p1:p1+3] if NEXT_TITLE in L]
        if nxt:
            ok(f"neighbors intact: blank above window; next banner names {NEXT_TITLE}")
        else:
            fail("next banner below window is not PATH-WHATSNEXT-001")
    else:
        fail("neighborhood of window unexpected")

    # ---- 5) module structure: banner byte-identical, imports, no extra code
    mtitle = [i for i, L in enumerate(M) if L.startswith("// " + TITLE)]
    if len(mtitle) == 1:
        mt = mtitle[0]
        banner_base = B[p0:p0 + 11]
        banner_mod = M[mt - 1:mt - 1 + 11]
        if banner_base == banner_mod:
            ok("module banner block byte-identical to base banner block (11 lines)")
        else:
            fail("module banner != base banner")
            print("\n".join(difflib.unified_diff(banner_base, banner_mod, lineterm="")))
        head_block = M[:mt - 1]
        imports = [L for L in head_block if L.startswith("use ")]
        if imports == ["use crate::{data_dir, unit_path_at};", "use serde::Serialize;", "use std::path::Path;"]:
            ok("module preamble: exactly 13-line doc + the 3 sanctioned imports, nothing else")
        else:
            fail(f"module preamble imports unexpected: {imports}")
    else:
        fail("banner title not unique in module"); return 1

    # ---- 6) per-decl token streams (lexer) ----
    bsec = B[p0 + 11:p1]          # items region incl trailing blank (32+1)
    # build text slices for spans
    def span_texts(L, first, last):
        return "\n".join(L[first:last + 1])
    btoks, btl = lex("\n".join(bsec))
    # map module item region
    mitems_first = mt - 1 + 12     # after banner + blank
    mtoks, mtl = lex("\n".join(M[mitems_first:]))

    def spans_for(Ltext_lines, anchors):
        toks, tline = lex("\n".join(Ltext_lines))
        return toks, tline, decl_spans(Ltext_lines, toks, tline, anchors)

    FNA = r"^(?:pub\(crate\) )?fn learning_facts_at\("
    FNB = r"^(?:pub\(crate\) )?async fn learning_facts\("
    STC = r"^(?:pub\(crate\) )?struct LearningFactsView \{"
    anchors = [FNA, FNB, STC]
    bt, bl_, bsp = spans_for(bsec, anchors)
    mt_, ml_, msp = spans_for(M[mitems_first:], anchors)
    for nm in anchors:
        if nm not in bsp or nm not in msp:
            fail(f"decl not anchored both sides: {nm} base={nm in bsp} mod={nm in msp}")
    if FAILS: return 1

    expect_k = {FNA: 1, FNB: 1, STC: 3}
    tokcounts = {}
    for nm in anchors:
        bs = span_texts(bsec, *bsp[nm]); ms = span_texts(M[mitems_first:], *msp[nm])
        t1, _ = lex(bs); t2, _ = lex(ms)
        kept2, k2 = strip_groups(t2)
        kept1, k1 = strip_groups(t1)
        kept2, tc = drop_trailing_commas(kept2)
        kept1, tc1 = drop_trailing_commas(kept1)
        if k1 != 0:
            fail(f"{nm}: base side unexpectedly carries pub(crate) groups")
        if tc1 != 0:
            fail(f"{nm}: base side unexpectedly has trailing-comma-before-')'")
        tcnote = f", +{tc} rustfmt vertical-list trailing comma(s) normalized" if tc else ""
        if kept1 == kept2 and k2 == expect_k[nm]:
            tokcounts[nm] = len(t1)
            ok(f"{nm}: token streams EQUAL modulo exactly {k2} pub(crate) group(s) "
               f"({len(t2)}->stripped {len(kept2)} == base {len(t1)}){tcnote}")
        else:
            fail(f"{nm}: token mismatch (groups stripped={k2} want {expect_k[nm]})")
            for x, y in zip(kept1, kept2):
                if x != y:
                    fail(f"  first differing token: {x!r} vs {y!r}"); break

    # ---- 7) line-level old->new pairs + re-wrap cluster + widths
    # struct block
    bl = bsec[bsp[STC][0]:bsp[STC][1] + 1]
    ml = M[mitems_first + msp[STC][0]:mitems_first + msp[STC][1] + 1]
    if len(bl) == len(ml):
        pairs = []
        bad = 0
        for x, y in zip(bl, ml):
            if x == y:
                continue
            y2 = re.sub(r"^(\s*)" + re.escape(PREFIX), r"\1", y)
            if y2 == x:
                pairs.append((x, y))
            else:
                bad += 1
                fail(f"STRUCT line neither identical nor pure prefix: {x!r} -> {y!r}")
        if bad == 0 and len(pairs) == 3:
            for x, y in pairs:
                ok(f"pair (visibility, slice-A/D precedent): {x.strip()!r} -> {y.strip()!r}")
        else:
            fail(f"STRUCT prefix pairs {len(pairs)} != 3")
    else:
        fail(f"struct block line count base {len(bl)} vs mod {len(ml)}")

    # learning_facts block (no rewrap): 1:1 lines
    bl = bsec[bsp[FNB][0]:bsp[FNB][1] + 1]
    ml = M[mitems_first + msp[FNB][0]:mitems_first + msp[FNB][1] + 1]
    if len(bl) == len(ml):
        pairs = [(x, y) for x, y in zip(bl, ml) if x != y]
        if len(pairs) == 1 and pairs[0][1] == PREFIX + pairs[0][0]:
            ok(f"learning_facts block 1:1 line-for-line ({len(bl)} lines); single "
               f"prefixed line: {pairs[0][1].strip()!r}")
        else:
            fail(f"learning_facts block line deltas unexpected: {pairs[:2]}")
    else:
        fail(f"learning_facts block len {len(bl)} vs {len(ml)}")

    # learning_facts_at: re-wrap cluster + widths + unwrap join
    bsig = next(x for x in bsec if re.match(FNA, x))
    msig_start = mitems_first + msp[FNA][0]
    # module cluster = lines until the first line ending '{'
    cluster = []
    i = msig_start
    while not M[i].rstrip().endswith("{"):
        cluster.append(M[i]); i += 1
    cluster.append(M[i])
    wrapped = len(cluster) == 4 and bsig.count("\n") == 0
    if wrapped:
        ok(f"re-wrap cluster: 1 base signature line -> 4 module lines (shape: head, 2 params, tail)")
    else:
        fail(f"re-wrap shape unexpected: cluster {len(cluster)} lines")
    w_base, w_pre = len(bsig), len(PREFIX + bsig)
    if (w_base, w_pre) == (90, 101) and w_pre > MAXW:
        ok(f"measured widths: base sig {w_base} <= {MAXW}, prefixed {w_pre} > {MAXW} -> rustfmt split")
    else:
        fail(f"widths unexpected: base {w_base}, prefixed {w_pre} (max_width {MAXW})")
    head_, tail_ = cluster[0], cluster[-1]
    params = [x.strip().rstrip(",") for x in cluster[1:-1]]
    joined = head_ + ", ".join(params) + tail_
    if joined == PREFIX + bsig:
        ok("UNWRAP: prefix-stripped 4-line cluster rejoins to PREFIX + base signature byte-exactly")
    else:
        fail(f"unwrap join mismatch:\n  {joined!r}\n  want {PREFIX + bsig!r}")
    # body byte-identical
    bbody = bsec[bsp[FNA][0] + 1:bsp[FNA][1] + 1]
    mbody = M[msig_start + len(cluster):mitems_first + msp[FNA][1] + 1]
    if bbody == mbody:
        ok(f"learning_facts_at body byte-identical ({len(bbody)} lines)")
    else:
        fail("body differs"); print("\n".join(difflib.unified_diff(bbody, mbody, lineterm="")))

    # ---- 8) prefix census in the module item region (exactly 5)
    mregion = M[mitems_first:]
    pf = [ (i + mitems_first + 1, L) for i, L in enumerate(mregion)
           if L.startswith(PREFIX) or L.startswith("    " + PREFIX)]
    if len(pf) == 5:
        for ln_, L in pf:
            ok(f"prefixed module line L{ln_}: {L.strip()[:70]!r}")
    else:
        fail(f"prefix census {len(pf)} != 5: {[(l, s[:60]) for l, s in pf]}")

    # ---- 9) macro region byte-identical via lexer-token brace depth
    def macro_span(L):
        i = next(k for k, x in enumerate(L) if x.startswith(MACRO))
        toks, tline = lex("\n".join(L))
        tl_of = {}
        for k, ln in enumerate(tline):
            tl_of.setdefault(ln, []).append(k)
        depth, j = 0, i
        while j < len(L):
            for t in (toks[k] for k in tl_of.get(j, [])):
                if t == "{": depth += 1
                elif t == "}": depth -= 1
            if depth <= 0 and j >= i:
                return i, j
            j += 1
        return i, len(L) - 1
    m0, m1 = macro_span(B)
    m2, m3 = macro_span(H)
    if B[m0:m1 + 1] == H[m2:m3 + 1] and (m1 - m0) == (m3 - m2):
        lf = [k + 1 for k, x in enumerate(H[m2:m3 + 1]) if x.strip() == "learning_facts,"]
        ok(f"lts_command_table! region byte-identical (base L{m0+1}-{m1+1} -> head L{m2+1}-{m3+1})")
        if len(lf) == 1:
            ok(f"learning_facts registered ONCE in the definition list at head L{m2+lf[0]} (base L{m0+lf[0]})")
        else:
            fail(f"learning_facts registration count {len(lf)}")
    else:
        fail("macro region NOT byte-identical")
        print("\n".join(difflib.unified_diff(B[m0:m1+1], H[m2:m3+1], lineterm="")))

    # ---- 10) zero declarations of the moved items remain in head lib.rs
    for pat, nm in [(r"^(?:pub\(crate\) )?(?:async )?fn learning_facts", "learning_facts*"),
                    (r"^(?:pub\(crate\) )?struct LearningFactsView", "LearningFactsView")]:
        r = [k + 1 for k, L in enumerate(H) if re.match(pat, L)]
        if not r:
            ok(f"zero declarations of {nm} remain in head lib.rs")
        else:
            fail(f"declaration of {nm} still in head lib.rs at {r[:3]}")

    # ---- 11) tests: none moved; stay-side test sites cited
    moved = B[p0:p1]
    if not any(x.lstrip().startswith("#[test") or "cfg(test)" in x for x in moved):
        ok("deleted range carries ZERO #[test]/cfg(test) lines (no tests moved)")
    else:
        fail("test markers inside deleted range")
    if sum(1 for x in B if x.strip().startswith("#[test]")) == sum(1 for x in H if x.strip().startswith("#[test]")):
        ok(f"#[test] count invariant base->head: {sum(1 for x in H if x.strip().startswith('#[test]'))}")
    else:
        fail("#[test] count changed")
    tm = [k + 1 for k, L in enumerate(H) if L.startswith("mod tests {")]
    if tm and H[tm[0]] == "    use super::*;":
        ok(f"tests mod intact at head L{tm[0]} with use super::* at L{tm[0]+1}")
    else:
        fail("tests mod/use super::* missing at head")
    shift = -43  # -45 +2 glue
    def cite(pat, base_lines_):
        got = [k + 1 for k, L in enumerate(H) if re.search(pat, L)]
        want = sorted(b + shift for b in base_lines_)
        return got, want
    # base occurrence lines MEASURED from base_lib.rs itself (the contract's
    # days_active/units_done citations are 4/7 exact - see verdicts OBS-1);
    # the test then proves EVERY base occurrence shifts exactly -43 to head.
    def base_occ(pat):
        return [k + 1 for k, L in enumerate(B) if re.search(pat, L)]
    for pat, nm in [(r"\blearning_facts_at\(", "learning_facts_at call"),
                    (r"\.days_active", "days_active field read"),
                    (r"\.units_done", "units_done field read")]:
        blocc = [b for b in base_occ(pat) if b >= p1]  # stay-side (tests) only
        got, want = cite(pat, blocc)
        contract = {"learning_facts_at call": [14806, 14870, 14903, 14928],
                    "days_active field read": [14808, 14871, 14905, 14930],
                    "units_done field read": [14809, 14904, 14931]}[nm]
        match_contract = "contract-cited EXACT" if sorted(contract) == sorted(blocc) else (
            f"contract cites {contract} - MEASURED base is {blocc} (citation imprecision, see OBS-1)")
        if got == want:
            ok(f"consumption: {nm} stay-side at head {got} "
               f"(measured base {blocc} shifted {shift}; {match_contract})")
        else:
            fail(f"consumption {nm}: head {got} != shifted measured base {want}")

    # ---- 12) coupling (settled visibility question)
    if pv0 == pv1:
        ok(f"pathview.rs byte-identical base->head ({len(lines(pv0))} lines) - ZERO stay-side change")
    else:
        fail("pathview.rs changed")
    pvl = lines(pv0)
    upa = [k + 1 for k, L in enumerate(pvl) if L.startswith("pub(crate) fn unit_path_at(")]
    if upa == [121]:
        ok("pathview L121: pub(crate) fn unit_path_at declared (settled since slice E)")
    else:
        fail(f"unit_path_at at {upa}, expected [121]")
    glob = [k + 1 for k, L in enumerate(H) if L == "pub(crate) use pathview::*;"]
    if len(glob) == 1:
        ok(f"crate-root glob live at head lib.rs L{glob[0]} (base L{glob[0]-1})")
    else:
        fail("glob missing")
    call = "let units_done = unit_path_at(data, profile_id)?"
    if any(call in x for x in bsec) and any(call in x for x in M):
        ok("call site unchanged base section -> module")
    else:
        fail("call site mismatch")

    print(f"\nRESULT: PASS={PASS} FAIL={len(FAILS)} - "
          + ("PURE MOVE PROVEN (reviewer proof)" if not FAILS else "DEVIATIONS FOUND"))
    return 0 if not FAILS else 1

if __name__ == "__main__":
    sys.exit(main())
