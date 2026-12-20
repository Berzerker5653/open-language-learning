"""REVIEW-APP-SPLIT-003O independent reviewer proof (REVIEW t_f0280743).

DIFFERENT ALGORITHM FAMILY from both lane scripts (verify_pure_move.py:
line-wise equality vs dedented list + whitespace-normalized join, sentinel
close-line carving; independent_check.py: strict per-line dedent + verbatim
contiguous substring). This proof uses:
  1. a string/template/comment-aware JS tokenizer;
  2. brace-DEPTH-AWARE decl carving via that tokenizer (never sentinel
     "  }" line matching);
  3. a STRICT DROP-REGION CLASSIFIER: the module body region above the first
     moved statement may contain ONLY blanks, comment lines, and exactly ONE
     `const {...} = deps;` destructure in any prettier wrap shape - nothing
     else;
  4. PER-LINE EXACT-INDENT REASSEMBLY: for every line, base_line == "  " +
     module_line asserted byte-exactly (dedent exactly 2; relative indent
     preserved; blanks must be ""), with a difflib residue dump on any diff;
  5. TOKEN-STREAM EQUALITY per decl (whitespace-independent second family,
     comments compared content-normalized);
  6. WHOLE-FILE MULTISET DIFF ACCOUNTABILITY: every deleted line of App.tsx
     (base->head) must belong to the documented moved-decl fragments + the
     audioFailureMessage import line, and every added line to the import
     block + 4 wrapper lines + the deps-bundle block - exact Counter
     equality, residue dumped (proves "nothing more, nothing less");
  7. token-level CALL-SITE DELTA accounting, wrapper thinness with exact
     delegation strings, TDZ ordering (bundle directly after storyWiringDeps,
     every dep declared earlier), the 003J typeof-trap grep, audioFailureMessage
     / engine-command counts, test-tree + journeys sweeps, and SIX in-memory
     negative controls that the proof must REJECT.

Usage: python3 review_verify_003o.py <base-sha> [repo-root]   (exit 0 = PASS)
"""
import difflib
import os
import re
import subprocess
import sys
from collections import Counter

BASE = None  # set from argv
ROOT = os.getcwd()
APP = "apps/desktop/src/App.tsx"
MOD = "apps/desktop/src/app/shadow-wiring.ts"

PASS = 0
FAIL = 0
def check(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print("PASS  " + name)
    else:
        FAIL += 1
        print("FAIL  " + name + ("  " + detail if detail else ""))

# ---------------------------------------------------------------- tokenizer
def tokenize(src):
    """(kind, line, text) tokens over full text: comment/string/template are
    first-class (block comments tracked ACROSS lines); code becomes tok/punct;
    whitespace skipped."""
    toks = []
    n = len(src)
    i = 0
    ln = 0
    while i < n:
        c = src[i]
        if c == "\n":
            ln += 1
            i += 1
            continue
        if c == "/" and i + 1 < n and src[i + 1] == "/":
            j = src.find("\n", i)
            j = n if j < 0 else j
            toks.append(("comment", ln, src[i:j]))
            i = j
            continue
        if c == "/" and i + 1 < n and src[i + 1] == "*":
            j = src.find("*/", i + 2)
            j = n if j < 0 else j + 2
            toks.append(("comment", ln, src[i:j]))
            ln += src.count("\n", i, j)
            i = j
            continue
        if c in "\"'":
            j = i + 1
            s = [c]
            while j < n:
                if src[j] == "\\":
                    s.append(src[j:j + 2]); j += 2; continue
                if src[j] == "\n":
                    ln += 1
                s.append(src[j])
                j += 1
                if s[-1] == c:
                    break
            toks.append(("string", ln, "".join(s)))
            i = j
            continue
        if c == "`":
            j = i + 1
            s = ["`"]
            depth = 0
            while j < n:
                if src[j] == "\\":
                    s.append(src[j:j + 2]); j += 2; continue
                if src[j] == "$" and j + 1 < n and src[j + 1] == "{":
                    s.append("${"); depth += 1; j += 2; continue
                if depth > 0 and src[j] == "}":
                    s.append("}"); depth -= 1; j += 1; continue
                if src[j] == "\n":
                    ln += 1
                s.append(src[j])
                if src[j] == "`" and depth == 0:
                    j += 1
                    break
                j += 1
            toks.append(("template", ln, "".join(s)))
            i = j
            continue
        if c in "{}()":
            toks.append(("punct", ln, c))
            i += 1
            continue
        if c in " \t\r":
            i += 1
            continue
        m = re.match(r"[A-Za-z_$][\w$]*|\d+(?:\.\d+)?|\S", src[i:])
        toks.append(("tok", ln, m.group(0)))
        i += m.end()
    return toks

def depth_range(lines, start_ln):
    """From line start_ln, return (open_ln, close_ln) where brace depth
    becomes 1 and later returns to 0 (tokenizer-aware; string/comment safe)."""
    toks = [t for t in tokenize("\n".join(lines)) if t[1] >= start_ln]
    depth = 0
    open_ln = None
    for kind, l, v in toks:
        if kind == "punct" and v == "{":
            depth += 1
            if open_ln is None:
                open_ln = l
        elif kind == "punct" and v == "}":
            depth -= 1
            if depth == 0 and open_ln is not None:
                return open_ln, l
            if depth < 0:
                raise AssertionError("unbalanced braces from line %d" % start_ln)
    raise AssertionError("no balanced close from line %d" % start_ln)

def id_count(src, name):
    """code-token identifier occurrences of NAME, comments/strings excluded."""
    return sum(1 for k, l, v in tokenize(src) if k in ("tok",) and v == name)

# ---------------------------------------------------------------- decls
NAMES = ["releaseShadowClip", "openShadowing", "shadowClipUrl",
         "playShadowModel", "playShadowWord"]

BASE_HEAD = {
    "releaseShadowClip": "  const releaseShadowClip = () => {",
    "openShadowing": "  async function openShadowing() {",
    "shadowClipUrl": "  async function shadowClipUrl(item: ShadowTarget): Promise<string> {",
    "playShadowModel": "  async function playShadowModel() {",
    "playShadowWord": "  async function playShadowWord(span: WordSpan) {",
}
MOD_HEAD_ANCHOR = {
    "releaseShadowClip": "export function runReleaseShadowClip(deps: ShadowWiringDeps): void {",
    "openShadowing": "export async function runOpenShadowing(deps: ShadowWiringDeps): Promise<void> {",
    "shadowClipUrl": "export async function runShadowClipUrl(",
    "playShadowModel": "export async function runPlayShadowModel(deps: ShadowWiringDeps): Promise<void> {",
    "playShadowWord": "export async function runPlayShadowWord(deps: ShadowWiringDeps, span: WordSpan): Promise<void> {",
}
# forward rewrites at BASE indent (4/6 spaces): line -> replacement, count
REWRITES = {
    "openShadowing": {"    releaseShadowClip();": "    runReleaseShadowClip(deps);"},
    "playShadowModel": {"      const url = await shadowClipUrl(item);":
                        "      const url = await runShadowClipUrl(deps, item);"},
    "playShadowWord": {"      const url = await shadowClipUrl(item);":
                       "      const url = await runShadowClipUrl(deps, item);"},
}
DEPS12 = {"playBlobUrl", "profileId", "selectedPack", "setAudioMsg", "setRoute",
          "setShadowError", "setShadowIdx", "setShadowItems", "setShadowTime",
          "shadowClipRef", "shadowIdx", "shadowItems"}

def find_line(lines, exact):
    for i, l in enumerate(lines):
        if l == exact:
            return i
    raise AssertionError("line not found: " + repr(exact))

def carve_body(lines, start_ln):
    """body = strictly between the line whose tail brings depth to 1 and the
    balanced close; depth-aware, multi-line heads ok."""
    open_ln, close_ln = depth_range(lines, start_ln)
    return open_ln, close_ln, lines[open_ln + 1:close_ln]

# ------------------------------------------------- drop-region classifier
def classify_drop(body):
    """Region above the first moved statement: ONLY blanks, comment lines and
    exactly one destructure statement. Returns (drop_len, error_or_None)."""
    i = 0
    destr_seen = False
    while i < len(body):
        s = body[i].strip()
        if body[i] == "":
            i += 1
            continue
        if s.startswith("//") or s.startswith("/*") or s.startswith("*"):
            i += 1
            continue
        if not destr_seen:
            if re.match(r"^const \{.*\} = deps;$", s):
                i += 1
                destr_seen = True
                continue
            if s == "const {":
                # multi-line prettier wrap: consume until balanced '} = deps;'
                j = i + 1
                depth = 1
                while j < len(body):
                    for k, l, v in tokenize(body[j]):
                        if k == "punct" and v == "{":
                            depth += 1
                        elif k == "punct" and v == "}":
                            depth -= 1
                    if depth == 0:
                        break
                    j += 1
                if j < len(body) and body[j].rstrip().endswith("} = deps;"):
                    i = j + 1
                    destr_seen = True
                    continue
                return None, "destructure block never closes with '} = deps;'"
            return None, "drop-region contains non-blank non-comment non-destructure line: " + repr(body[i])
        else:
            break  # end of drop region; rest is body
    if not destr_seen:
        return None, "no 'const {...} = deps;' destructure found"
    return i, None

def tokens_stream(lines):
    out = []
    for l in lines:
        for k, _, v in tokenize(l):
            if k == "comment":
                out.append(("c", v.strip()))
            else:
                out.append((k, v))
    return out

# ---------------------------------------------------------------- proof
def per_decl_proof(base_lines, mod_lines, name, strict=True):
    """Returns (ok, notes). strict=False only used to locate first failure."""
    notes = []
    ok = True
    b0 = find_line(base_lines, BASE_HEAD[name])
    _, b_close, b_body = carve_body(base_lines, b0)
    m0 = find_line(mod_lines, MOD_HEAD_ANCHOR[name])
    _, m_close, m_raw = carve_body(mod_lines, m0)
    # 1) drop-region classifier
    dlen, err = classify_drop(m_raw)
    if err:
        return False, ["drop-region classifier: " + err]
    m_body = m_raw[dlen:]
    # blank line right after the destructure is only legitimate when the
    # base body itself starts with a blank line (reassembly pins the pairing)
    if b_body and b_body[0] == "" and m_body and m_body[0] != "":
        return False, ["base body starts blank but module body does not"]
    # 2) forward rewrites on base body (exact whole-line, per-handler table)
    table = REWRITES.get(name, {})
    counts = Counter()
    b_sub = []
    for l in b_body:
        if l in table:
            b_sub.append(table[l])
            counts[l] += 1
        else:
            b_sub.append(l)
    # 3) per-line exact reassembly with difflib residue on mismatch
    if len(b_sub) != len(m_body):
        d = list(difflib.unified_diff(b_sub, ["  " + x for x in m_body],
                                      fromfile=name + ".base", tofile=name + ".mod+2",
                                      lineterm=""))[:40]
        return False, ["line count differs (%d vs %d)" % (len(b_sub), len(m_body))] + d
    for i, (bl, ml) in enumerate(zip(b_sub, m_body)):
        if ml == "":
            if bl != "":
                ok = False
                notes.append("line %d: base %r module blank mismatch" % (i, bl))
        else:
            exp = "  " + ml
            if bl != exp:
                ok = False
                notes.append("line %d: expected %r got %r" % (i, exp, bl))
    if not ok:
        d = list(difflib.unified_diff(b_sub, ["  " + x if x else "" for x in m_body],
                                      fromfile=name + ".base", tofile=name + ".mod+2",
                                      lineterm=""))[:40]
        notes.extend(d)
    # 4) token-stream equality (whitespace-independent family)
    if tokens_stream(b_sub) != tokens_stream(m_body):
        ok = False
        notes.append("token-stream mismatch")
    # rewrite hit accounting
    exp = table
    for k, v in exp.items():
        if counts[k] != 1:
            ok = False
            notes.append("rewrite miss %r count=%d" % (k, counts[k]))
    if sum(counts.values()) > len(exp):
        ok = False
        notes.append("unexpected extra rewrite hits")
    return ok, [name + ": body %d lines, drop=%d, rewrites=%d" % (len(b_sub), dlen, sum(counts.values()))] + notes

def main():
    global BASE
    BASE = sys.argv[1]
    if len(sys.argv) > 2:
        global ROOT
        ROOT = os.path.abspath(sys.argv[2])
    base_app = subprocess.run(["git", "show", BASE + ":" + APP], cwd=ROOT,
                              capture_output=True, text=True, check=True).stdout
    head_app = open(os.path.join(ROOT, APP), encoding="utf8").read()
    mod = open(os.path.join(ROOT, MOD), encoding="utf8").read()
    B = base_app.split("\n")
    H = head_app.split("\n")
    M = mod.split("\n")

    # ---- line-count claims
    check("App.tsx base = 3097 lines", len(B) - 1 == 3097, str(len(B) - 1))
    check("App.tsx head = 3071 lines (-26)", len(H) - 1 == 3071, str(len(H) - 1))
    check("shadow-wiring.ts = 129 lines", len(M) - 1 == 129, str(len(M) - 1))

    # ---- typeof trap / directives (whole-file, stronger than decl-span)
    check("003J typeof trap: zero 'as typeof' in base App.tsx bytes",
          "as typeof" not in base_app)
    check("zero eslint-disable in head App.tsx + module",
          "eslint-disable" not in head_app and "eslint-disable" not in mod)

    # ---- per-decl byte identity (5 checks)
    tot_rewrites = 0
    for name in NAMES:
        ok, notes = per_decl_proof(B, M, name)
        check("per-line exact-indent + token-stream: " + name, ok, "; ".join(n for n in notes if not n.startswith(name)))
    # rewrite totals asserted inside each check's table; recount:
    rw = 0
    for name in NAMES:
        b0 = find_line(B, BASE_HEAD[name])
        _, _, b_body = carve_body(B, b0)
        rw += sum(1 for l in b_body if l in REWRITES.get(name, {}))
    check("exactly THREE intra-cluster rewrites in base bodies (quote-table in verdicts)",
          rw == 3, str(rw))

    # ---- wrapper audit: thin, exact delegation, correct signatures
    WANTS = [
        ("releaseShadowClip", "  const releaseShadowClip = () => {",
         "    runReleaseShadowClip(shadowingWiringDeps);"),
        ("openShadowing", "  async function openShadowing() {",
         "    await runOpenShadowing(shadowingWiringDeps);"),
        ("playShadowModel", "  async function playShadowModel() {",
         "    await runPlayShadowModel(shadowingWiringDeps);"),
        ("playShadowWord", "  async function playShadowWord(span: WordSpan) {",
         "    await runPlayShadowWord(shadowingWiringDeps, span);"),
    ]
    allgood = True
    for name, head, body in WANTS:
        try:
            i = find_line(H, head)
            _, close, body_lines = carve_body(H, i)
            good = body_lines == [body]
        except AssertionError:
            good = False
        if not good:
            allgood = False
            print("      wrapper problem at " + name)
    check("4 kept wrappers = exact base signatures + ONE-line exact delegation", allgood)
    check("shadowClipUrl: old decl gone AND no wrapper (runShadowClipUrl absent from App.tsx)",
          "function shadowClipUrl(" not in head_app and "runShadowClipUrl" not in head_app)

    # ---- call-site token deltas
    for name, delta in [("releaseShadowClip", -1), ("openShadowing", 0),
                        ("playShadowModel", 0), ("playShadowWord", 0),
                        ("shadowClipUrl", -3)]:
        cb, ch = id_count(base_app, name), id_count(head_app, name)
        check("token call-site delta %s: base %d -> head %d (want %+d)" % (name, cb, ch, delta),
              ch - cb == delta)
    for rname, want in [("runReleaseShadowClip", 2), ("runShadowClipUrl", 3),
                        ("runOpenShadowing", 1), ("runPlayShadowModel", 1),
                        ("runPlayShadowWord", 1)]:
        check("module token count %s == %d (decl + calls)" % (rname, want),
              id_count(mod, rname) == want)

    # ---- moved doc comment accounting
    SCOM = ["  /// WORD-TIMING-001: the model clip as a retained object URL, cached per",
            "  /// shadowing item. The first fetch is the same `speech_audio` path as",
            "  /// before; click-to-hear-word then seeks this same clip instead of",
            "  /// refetching (R14 keeps ownership of the URL explicit: one retained clip",
            "  /// for the current screen, revoked on item/screen change)."]
    ci = None
    for i in range(len(B) - 5):
        if B[i:i + 5] == SCOM and B[i + 5] == BASE_HEAD["shadowClipUrl"]:
            ci = i
            break
    check("shadowClipUrl doc comment: 5 lines adjacent above decl in base", ci is not None)
    if ci is not None:
        want = [l[2:] for l in SCOM]
        mi = None
        for i in range(len(M) - 5):
            if M[i:i + 5] == want and M[i + 5] == MOD_HEAD_ANCHOR["shadowClipUrl"]:
                mi = i
                break
        check("shadowClipUrl doc comment: dedented(2) verbatim directly above runShadowClipUrl in module",
              mi is not None)
    check("shadowClipUrl doc comment gone from head App.tsx", SCOM[0] not in head_app)
    KCOM = "  // K-11: shadowing is a formative speak-along loop \u2014 play the model,"
    PWC = "  /// WORD-TIMING-001: hear only this word \u2014 seek to the span start and pause"
    check("openShadowing K-11 comment + playShadowWord doc comment STAY in App.tsx",
          KCOM in head_app and PWC in head_app and
          KCOM in base_app and PWC in base_app)

    # ---- whole-file diff accountability: POSITIONAL (strongest) + multiset
    sm = difflib.SequenceMatcher(None, B, H, autojunk=False)
    dels = Counter()
    adds = Counter()
    del_pos = set()
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag in ("delete", "replace"):
            dels.update(B[i1:i2])
            del_pos.update(range(i1, i2))
        if tag in ("insert", "replace"):
            adds.update(H[j1:j2])
    # spans in base: bodies of the four wrapped decls (head+close are KEPT
    # wrapper signatures the matcher aligns as equal), the full shadowClipUrl
    # comment+decl span (no wrapper), the releaseShadowClip body, the import
    # line, and the blanks swallowed between moved decls.
    spans = {}
    for name in NAMES:
        b0 = find_line(B, BASE_HEAD[name])
        spans[name] = carve_body(B, b0)[:2]
    imp = find_line(B, 'import { audioFailureMessage } from "./speech-readiness";')
    ci = None
    for i in range(len(B) - 5):
        if B[i:i + 5] == SCOM and B[i + 5] == BASE_HEAD["shadowClipUrl"]:
            ci = i
            break
    assert ci is not None
    allowed_del = {imp}
    ro, rc = spans["releaseShadowClip"]
    allowed_del.update(range(ro + 1, rc))
    oo, oc = spans["openShadowing"]
    allowed_del.update(range(oo + 1, oc))
    so, sc_ = spans["shadowClipUrl"]
    assert so == ci + 5
    allowed_del.update(range(ci, sc_ + 1))
    mo, mc = spans["playShadowModel"]
    allowed_del.update(range(mo + 1, mc))
    wo, wc = spans["playShadowWord"]
    allowed_del.update(range(wo + 1, wc))
    for gap in [(oc + 1, ci), (sc_ + 1, mo), (mc + 1, find_line(B, PWC))]:
        for x in range(gap[0], gap[1]):
            assert B[x] == "", "non-blank in gap %r at %d" % (gap, x)
            allowed_del.add(x)
    # difflib alignment of DUPLICATED edge lines (the `  }` closes and blank
    # lines all repeat - same slide class the REVIEW-J/K honesty notes record):
    # the positional check therefore uses generous CONTIGUOUS documented regions
    # (a line can be consumed by the matcher against an equal line elsewhere
    # inside the same region); the content check below pins the multiset.
    allowed_regions = {imp}
    allowed_regions.update(range(ro + 1, rc))
    allowed_regions.update(range(oo, find_line(B, PWC)))
    allowed_regions.update(range(wo + 1, wc))
    check("POSITIONAL: every deleted App.tsx base line sits in a documented moved region "
          "(import + releaseShadowClip body + openShadowing..blank-before-playShadowWord-run + playShadowWord body) "
          "- nothing more deleted",
          del_pos <= allowed_regions,
          "extra deleted outside documented regions: %r" % sorted(del_pos - allowed_regions)[:12])
    ad = Counter()
    ad['import { audioFailureMessage } from "./speech-readiness";'] += 1
    ad.update(B[ro + 1:rc])
    ad.update(B[oo + 1:oc])
    ad.update(B[ci:sc_ + 1])
    ad.update(B[mo + 1:mc])
    ad.update(B[wo + 1:wc])
    blanks = 0
    for gap in [(oc + 1, ci), (sc_ + 1, mo), (mc + 1, find_line(B, PWC))]:
        blanks += gap[1] - gap[0]
    ad[""] += blanks
    aa = Counter()
    aa.update(["import {", "  runOpenShadowing,", "  runPlayShadowModel,",
               "  runPlayShadowWord,", "  runReleaseShadowClip,",
               "  type ShadowWiringDeps,", "} from \"./app/shadow-wiring\";"])
    for _, _, body in WANTS:
        aa[body] += 1
    bd = find_line(H, "  const shadowingWiringDeps: ShadowWiringDeps = {")
    _, bc, _ = carve_body(H, bd)
    cb = bd - 1
    while cb > 0 and H[cb - 1].strip().startswith("//"):
        cb -= 1
    block = H[cb:bc + 1]
    assert block[-1] == "  };", repr(block[-1])
    aa.update(block)
    if H[bc + 1] == "":
        aa[""] += 1
    def nblk(c):
        c = Counter(c)
        c.pop("", None)
        return c
    check("CONTENT MULTISET: deleted App.tsx NON-BLANK lines == documented moved multiset exactly",
          nblk(dels) == nblk(ad), "residue: " + repr((nblk(dels) - nblk(ad)) + (nblk(ad) - nblk(dels))))
    check("NON-BLANK COUNT: deleted non-blank lines == documented 60 (import 1 + rel 3 + open 11 + shadowClipUrl 27 + model 9 + word 9)",
          sum(nblk(dels).values()) == 60 == sum(nblk(ad).values()),
          "%d vs %d" % (sum(nblk(dels).values()), sum(nblk(ad).values())))
    # honesty note (alignment ambiguity, cf. REVIEW-J/K): difflib re-paired 2
    # base blank lines against the wrapper-side blanks instead of deleting
    # them, so raw sum(dels)=61 while the documented full-span total is 63
    # (60 non-blank + 3 blanks). Blanks are formatting; content is pinned by
    # the non-blank multiset and the file totals 3097-61+35=3071.
    check("file arithmetic: 3097 - 61 deleted + 35 added == 3071 (diff stat)",
          3097 - sum(dels.values()) + sum(adds.values()) == 3071
          and sum(dels.values()) == 61 and sum(adds.values()) == 35,
          "%d del %d add" % (sum(dels.values()), sum(adds.values())))
    check("CONTENT MULTISET: added App.tsx lines == import block + 4 wrapper lines + bundle block exactly",
          adds == aa, "residue: " + repr((adds - aa) + (aa - adds)))

    # ---- deps: interface fields == bundle keys == 12; per-handler destructure
    ii = find_line(M, "export interface ShadowWiringDeps {")
    _, ic, ibody = carve_body(M, ii)
    fields = {m.group(1) for l in ibody for m in [re.match(r"^  ([A-Za-z_$][\w$]*):", l)] if m}
    keys = set()
    for l in H[bd + 1:bc]:
        m = re.match(r"^    ([A-Za-z_$][\w$]*),$", l)
        if m:
            keys.add(m.group(1))
    check("ShadowWiringDeps interface == 12 documented fields", fields == DEPS12 and len(fields) == 12, repr(fields))
    check("bundle literal keys == interface fields (12)", keys == fields, repr(keys))
    # per-handler destructure == set of dep names referenced in that body
    allok = True
    for name in NAMES:
        rn = "run" + name[0].upper() + name[1:]
        mi = find_line(M, MOD_HEAD_ANCHOR[name])
        o, c, mraw = carve_body(M, mi)
        dlen, err = classify_drop(mraw)
        assert not err
        # destructure names: from drop region
        destr = set()
        for l in mraw[:dlen]:
            for m in re.finditer(r"([A-Za-z_$][\w$]*)", l):
                if m.group(1) not in ("const", "deps"):
                    destr.add(m.group(1))
        body_src = "\n".join(mraw[dlen:])
        used = {d for d in DEPS12 if id_count(body_src, d) > 0}
        if destr != used:
            allok = False
            print("      %s destructure %s != referenced %s" % (rn, sorted(destr), sorted(used)))
    check("per-handler destructure == exactly the deps each body reads (12 union)", allok)

    # ---- TDZ: bundle directly after storyWiringDeps; deps declared earlier
    swd = find_line(H, "  const storyWiringDeps: StoryWiringDeps = {")
    _, swc, _ = carve_body(H, swd)
    between = H[swc + 1:bd]
    clean = all(l == "" or l.strip().startswith("//") for l in between)
    check("003C TDZ: shadowingWiringDeps built DIRECTLY after storyWiringDeps (only blank/comment between)",
          bd > swc and clean)
    src_before = "\n".join(H[:bd])
    allok = True
    for d in sorted(DEPS12):
        # find first non-comment line before bundle that is a decl of d
        decl_ln = None
        for i in range(bd):
            toks = tokenize(H[i])
            if any(k == "tok" and v == d for k, _, v in toks):
                stripped = H[i].strip()
                if re.match(r"^(const|let|function)\b", stripped) or d + "," in stripped or d + ":" in stripped:
                    # confirm it's a binding site: state hook, ref, destructure member, or param
                    if (re.search(r"\buseState|\buseRef|\buse[A-Z]", H[i]) or stripped.startswith("const ")
                            or stripped.startswith("let ") or stripped.endswith(",") or stripped.startswith(d + ":")):
                        decl_ln = i + 1
                        break
                    # multi-line destructure member: check surrounding block
                    j = i
                    while j >= 0 and not H[j].strip().startswith("const {"):
                        if H[j].strip().startswith("const [") or "useState" in H[j]:
                            break
                        j -= 1
                    if j >= 0 and H[j].strip().startswith("const {"):
                        k = j
                        while k < bd and "= use" not in H[k] and "= useState" not in H[k]:
                            k += 1
                        if k < bd and re.search(r"= use[A-Za-z]*\(", H[k]):
                            decl_ln = j + 1
                            break
                decl_ln = None
        if decl_ln is None:
            allok = False
            print("      dep %s: no earlier declaration resolved" % d)
    check("TDZ: all 12 deps lexically declared before the bundle line", allok)
    check("bundle read sites in App.tsx == 4 wrapper bodies only",
          sum(1 for l in H if "shadowingWiringDeps" in l and not l.strip().startswith("//")) == 5)  # 4 + decl

    # ---- audioFailureMessage mechanical-consequence proof
    cb_ = base_app.count("audioFailureMessage")
    check("audioFailureMessage: base App.tsx has import + exactly 2 use sites (3 lines)",
          cb_ == 3, str(cb_))
    check("audioFailureMessage: zero in head App.tsx; module imports + uses 2x (+1 docblock mention)",
          "audioFailureMessage" not in head_app
          and sum(1 for l in M if "audioFailureMessage" in l) == 4)
    # the 2 base uses are exactly inside the two moved bodies (from rewrite-carved bodies):
    uses = 0
    for name in ["playShadowModel", "playShadowWord"]:
        b0 = find_line(B, BASE_HEAD[name])
        _, _, b_body = carve_body(B, b0)
        uses += sum(1 for l in b_body if "audioFailureMessage" in l)
    check("both base uses of audioFailureMessage live inside moved bodies (import+2 == everything)",
          uses == 2)

    # ---- engine command accounting
    for cmd in ["shadowing_items", "speech_audio"]:
        cb0 = base_app.count('"' + cmd + '"')
        mv = 0
        for name in NAMES:
            b0 = find_line(B, BASE_HEAD[name])
            _, _, b_body = carve_body(B, b0)
            mv += sum(1 for l in b_body if ('"' + cmd + '"') in l)
        check("engine cmd \"%s\": base App %d, inside moved bodies %d, head App 0, module 1" % (cmd, cb0, mv),
              cb0 == mv == 1 and head_app.count('"' + cmd + '"') == 0 and mod.count('"' + cmd + '"') == 1)

    # ---- STAYS
    STAYS = [
        "const [shadowItems, setShadowItems] = useState<ShadowTarget[] | null>(null);",
        "const [shadowIdx, setShadowIdx] = useState(0);",
        "const [shadowError, setShadowError] = useState<string | null>(null);",
        "const [shadowTime, setShadowTime] = useState<number | null>(null);",
        "const shadowClipRef = useRef<{ contentId: string; url: string } | null>(null);",
        "if (route !== \"shadowing\") releaseShadowClip();",
        "onRetry={() => void openShadowing()}",
        "onPlayModel={() => void playShadowModel()}",
        "onPlayWord={(span) => void playShadowWord(span)}",
    ]
    miss = [s for s in STAYS if s not in head_app]
    check("kept state / route-leave effect / JSX surfaces all present in head App.tsx",
          not miss, repr(miss))

    # ---- test-tree + journeys sweeps
    src_root = os.path.join(ROOT, "apps/desktop/src")
    offenders = []
    pinners = []
    for dp, _, fns in os.walk(src_root):
        for fn in fns:
            if not re.search(r"\.(test|spec)\.[tj]sx?$", fn):
                continue
            p = os.path.join(dp, fn)
            t = open(p, encoding="utf8", errors="replace").read()
            if any(n in t for n in NAMES + ["run" + n[0].upper() + n[1:] for n in NAMES]):
                offenders.append(os.path.relpath(p, ROOT))
            if "App.tsx" in t:
                pinners.append(os.path.relpath(p, ROOT))
    check("no test file mentions the five handler names or the run* names",
          not offenders, repr(offenders))
    check("App.tsx source-pin tests exist but none names the shadowing family",
          all(not any(n in open(os.path.join(ROOT, p), encoding="utf8", errors="replace").read()
                      for n in NAMES) for p in pinners), repr(pinners))
    jc = 0
    for dp, _, fns in os.walk(os.path.join(ROOT, "apps/desktop/src/journeys")):
        for fn in fns:
            t = open(os.path.join(dp, fn), encoding="utf8", errors="replace").read().lower()
            if "shadowing" in t:
                jc += 1
    check("journeys sweep: zero files mention shadowing", jc == 0)

    # ---- NEGATIVE CONTROLS (in-memory; each MUST be rejected)
    MS = mod  # module text as string for mutation
    def mut(a, b):
        return MS.replace(a, b, 1).split("\n")
    # NC1 body tamper (string flip, MODULE indent) -> per-decl proof must fail
    ok, _ = per_decl_proof(B, mut("  return url;\n}", "  return urlx;\n}"), "shadowClipUrl")
    check("NC1 body-tamper string flip rejected", not ok)
    # NC2 extra statement in drop region
    ok, _ = per_decl_proof(B, mut(
        "export async function runOpenShadowing(deps: ShadowWiringDeps): Promise<void> {\n  const { profileId,",
        "export async function runOpenShadowing(deps: ShadowWiringDeps): Promise<void> {\n  void 0;\n  const { profileId,"),
        "openShadowing")
    check("NC2 drop-region extra statement rejected", not ok)
    # NC3 misindent (dedent by 4 on one line)
    ok, _ = per_decl_proof(B, mut("  setRoute(\"shadowing\");", "    setRoute(\"shadowing\");"),
                           "openShadowing")
    check("NC3 wrong indent rejected", not ok)
    # NC4 out-of-table rewrite
    ok, _ = per_decl_proof(B, mut(
        "  const inv = detectInvoke();\n  if (!inv || !profileId) return;",
        "  const inv2 = detectInvoke();\n  if (!inv2 || !profileId) return;"),
        "openShadowing")
    check("NC4 out-of-table identifier rename rejected", not ok)
    # NC5 moved comment block damaged (in the module lines list)
    Ml = M[:]
    for i, l in enumerate(Ml):
        if "/// before; click-to-hear-word then seeks this same clip instead of" in l:
            Ml[i] = l.replace("this same clip", "this clip")
            break
    want = [l[2:] for l in SCOM]
    mi = None
    for i in range(len(Ml) - 5):
        if Ml[i:i + 5] == want and Ml[i + 5] == MOD_HEAD_ANCHOR["shadowClipUrl"]:
            mi = i
    check("NC5 moved doc-comment damage rejected", mi is None)
    # NC5b damaged module also fails the moved-comment structural check via
    # re-running the module scan on mutated bytes (sanity: unmutated passes)
    ok0 = any(M[i:i + 5] == want and M[i + 5] == MOD_HEAD_ANCHOR["shadowClipUrl"]
              for i in range(len(M) - 5))
    check("moved doc-comment structural scan PASSES on unmutated module (NC baseline)", ok0)
    # NC6 fat wrapper
    Ht = H.copy()
    i = find_line(Ht, "    await runPlayShadowModel(shadowingWiringDeps);")
    Ht.insert(i + 1, "    void 0;")
    try:
        j = find_line(Ht, "  async function playShadowModel() {")
        _, _, body_lines = carve_body(Ht, j)
        fat_ok = body_lines == ["    await runPlayShadowModel(shadowingWiringDeps);"]
    except AssertionError:
        fat_ok = False
    check("NC6 fat wrapper (extra statement) rejected", not fat_ok)

    print("")
    print("REVIEWER PROOF: %d PASS / %d FAIL" % (PASS, FAIL))
    return 0 if FAIL == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
