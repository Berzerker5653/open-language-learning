#!/usr/bin/env python3
"""REVIEW-ARCH-HOTSPOT-2026-12-26 AXIS A reviewer proof (independent algorithm).

The lane proved the fold with per-line survival modulo strip over DECLARED LINE
SPANS (verify_mine_panel_fold.py). This reviewer proof instead PARSES the props
object literals out of git blobs by bracket-depth scanning and compares EFFECTIVE
PROPS MAPS (fixture defaults overlaid by the call-site literal, later key wins -
exactly the JS spread semantics) key-by-key on whitespace-normalized value text.

Usage: python3 a_props_equivalence.py            -> base-vs-tip equivalence
       PROBE_TAMPER=1 python3 a_props_equivalence.py  -> tamper control (red)
"""
import hashlib
import os
import re
import subprocess
import sys

REPO = "/home/hunter/game-dev/LTS"
BASE = "075c7388"
TIP = "cadcc1f5"
FILES = [
    "apps/desktop/src/mywords-undo.test.tsx",
    "apps/desktop/src/mywords-feel.test.tsx",
    "apps/desktop/src/mywords-add-compact.test.tsx",
    "apps/desktop/src/mywords-add-hint.test.tsx",
]
FIX = "apps/desktop/src/mine-fixture.ts"
CORE = ["review", "error", "notice", "draft",
        "onDraftChange", "onAdd", "onRemove", "onGrade",
        "onReviewNow", "onStartNewReview", "onStartReview", "onReveal"]
BS = chr(92)
NL = chr(10)
SQ = chr(39)
fails = []
lines_out = []


def log(s):
    lines_out.append(s)
    print(s)


def fail(s):
    fails.append(s)
    log("FAIL " + s)


def ok(s):
    log("PASS " + s)


def blob(sha, path, worktree=None):
    if worktree:
        return open(os.path.join(worktree, path)).read()
    r = subprocess.run(["git", "-C", REPO, "show", sha + ":" + path],
                       capture_output=True, text=True, check=True)
    return r.stdout


def obj_spans(src):
    """All balanced {...} spans (object-literal candidates), strings/comments skipped."""
    out = []
    stack = []
    i = 0
    n = len(src)
    while i < n:
        c = src[i]
        if c == "/" and i + 1 < n and src[i + 1] == "/":
            j = src.find(NL, i)
            i = n if j < 0 else j
            continue
        if c == "/" and i + 1 < n and src[i + 1] == "*":
            j = src.find("*/", i + 2)
            i = n if j < 0 else j + 2
            continue
        if c in ('"', SQ, "`"):
            q = c
            i += 1
            while i < n:
                if src[i] == BS:
                    i += 2
                    continue
                if src[i] == q:
                    i += 1
                    break
                i += 1
            continue
        if c == "{":
            stack.append(i)
        elif c == "}":
            if stack:
                out.append((stack.pop(), i))
        i += 1
    return out


def top_entries(body):
    """Split an object-literal body into top-level entries; returns (entries, spread_at)."""
    parts = []
    cur = []
    depth = 0
    spread_at = []
    i = 0
    n = len(body)
    start = 0
    while i < n:
        c = body[i]
        if c == "/" and i + 1 < n and body[i + 1] == "/":
            j = body.find(NL, i)
            i = n if j < 0 else j
            continue
        if c == "/" and i + 1 < n and body[i + 1] == "*":
            j = body.find("*/", i + 2)
            i = n if j < 0 else j + 2
            continue
        if c in ('"', SQ, "`"):
            q = c
            i += 1
            while i < n:
                if body[i] == BS:
                    i += 2
                    continue
                if body[i] == q:
                    i += 1
                    break
                i += 1
            continue
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif c == "," and depth == 0:
            parts.append(body[start:i])
            start = i + 1
        elif c == "." and depth == 0 and body[i:i + 3] == "..." :
            spread_at.append(len(parts))
        i += 1
    if body[start:].strip():
        parts.append(body[start:])
    return parts, spread_at


def key_value(entry):
    """(key, value_text) or (None, '...spread') for a spread entry."""
    e = entry.strip()
    if e.startswith("..."):
        return None, e
    depth = 0
    i = 0
    n = len(e)
    while i < n:
        c = e[i]
        if c in ('"', SQ, "`"):
            q = c
            i += 1
            while i < n:
                if e[i] == BS:
                    i += 2
                    continue
                if e[i] == q:
                    i += 1
                    break
                i += 1
            continue
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif c == ":" and depth == 0:
            return e[:i].strip().strip('"').strip(SQ), e[i + 1:].strip()
        i += 1
    # shorthand property `{ draft }` is exactly `{ draft: draft }`
    return e.strip(), e.strip()


def norm(v):
    return re.sub(r"\s+", " ", v).strip().rstrip(",").strip()


def aliases(src):
    """const NAME = IDENT;  ->  NAME: IDENT  (resolves the base `draft` alias)."""
    a = {}
    for m in re.finditer(r"const ([A-Za-z_$][\w$]*) = ([A-Za-z_$][\w$.]*) ;".replace(" ;", ";"), src):
        a[m.group(1)] = m.group(2)
    return a


def resolve(v, al):
    v = norm(v)
    seen = 0
    while v in al and seen < 5:
        v = al[v]
        seen += 1
    return v


def parse_obj_with_keys(src, needle):
    """All object literals in src whose key set contains needle -> list of dicts."""
    res = []
    for (s, e) in obj_spans(src):
        body = src[s + 1:e]
        entries, spread_at = top_entries(body)
        kv = [key_value(x) for x in entries]
        keys = [k for k, _ in kv if k]
        if needle in keys:
            d = {}
            dup = []
            for k, v in kv:
                if k is None:
                    continue
                if k in d:
                    dup.append(k)
                d[k] = v
            res.append({"keys": keys, "map": d, "dup": dup,
                        "spread": len(spread_at), "spread_last": bool(spread_at) and spread_at[-1] == len(entries) - (1 if entries[-1].strip() == "" else 0),
                        "span": (s, e), "src": src})
    return res


def eff(map_a, map_b, al):
    """map_b overlays map_a (later wins), values normalized + alias-resolved."""
    out = {}
    for k, v in map_a.items():
        out[k] = resolve(v, al)
    for k, v in map_b.items():
        out[k] = resolve(v, al)
    return out


def show(m):
    return ", ".join(sorted(m.keys()))


# ---------------- A1: premise re-derived at base from git blobs ----------------
log("== A1 duplication premise at base " + BASE + " (bracket-depth props parse) ==")
base_lit = {}
for p in FILES:
    src = blob(BASE, p)
    hits = parse_obj_with_keys(src, "onStartNewReview")
    if len(hits) != 1:
        fail("A1 " + p + ": expected exactly 1 props literal containing onStartNewReview, got " + str(len(hits)))
        continue
    h = hits[0]
    if h["dup"]:
        fail("A1 " + p + ": duplicate keys in props literal " + str(h["dup"]))
    base_lit[p] = h
    missing = [k for k in CORE if k not in h["map"]]
    log("  " + p + ": " + str(len(h["map"])) + " props keys [" + show(h["map"]) + "]"
        + (" MISSING_CORE=" + str(missing) if missing else " all-12-core-present"))

# measured core-line / char / sha reproduction of sites.txt (12 core lines, no items)
log("")
log("== A1b sites.txt span reproduction (12 core lines = the 12 keys minus items) ==")
for p in FILES:
    src = blob(BASE, p)
    h = base_lit.get(p)
    if not h:
        continue
    body_lines = src[h["span"][0] + 1:h["span"][1]].split(NL)
    core_lines = [ln for ln in body_lines if norm(ln).rstrip(",").split(":")[0].strip() in CORE]
    raw_txt = NL.join(core_lines)
    strip_txt = NL.join(ln.strip() for ln in core_lines)
    def sha(t, trail):
        t2 = t + NL if trail else t
        return hashlib.sha256(t2.encode()).hexdigest()[:16]
    log("  " + p + ": core_lines=" + str(len(core_lines))
        + " raw_chars=" + str(len(raw_txt)) + " (with trailing EOL, the sites.txt convention: "
        + str(len(raw_txt) + 1) + ") raw_sha(nl)=" + sha(raw_txt, True)
        + " raw_sha(no-nl)=" + sha(raw_txt, False)
        + " strip_sha(nl)=" + sha(strip_txt, True))
    if len(core_lines) != 12:
        fail("A1b " + p + ": core line count " + str(len(core_lines)) + " != 12")

log("")
log("== A1c indent-normalized core identity across the quartet ==")
core_norm = {}
for p in FILES:
    h = base_lit.get(p)
    if not h:
        continue
    core_norm[p] = {k: norm(h["map"][k]) for k in CORE if k in h["map"]}
ref = FILES[0]
for p in FILES[1:]:
    if p not in core_norm or ref not in core_norm:
        continue
    a, b = core_norm[ref], core_norm[p]
    diff = {k: (a.get(k), b.get(k)) for k in set(a) | set(b) if a.get(k) != b.get(k)}
    if diff:
        log("  DIFF " + ref + " vs " + p + ": " + str(diff))
    else:
        log("  IDENTICAL core (normalized value text) " + ref + " == " + p)

# declaring-file census at base and single-declaration at tip
def census(sha):
    r = subprocess.run(["git", "-C", REPO, "grep", "-l", "onStartNewReview: () => undefined", sha,
                        "--", "apps/", "packages/", "data-server/"],
                       capture_output=True, text=True)
    return sorted(x.split(":", 1)[1] for x in r.stdout.split(NL) if x.strip())

log("")
base_census = census(BASE)
tip_census = census(TIP)
log("== A1d declaring-file census (git grep onStartNewReview: () => undefined) ==")
log("  base " + BASE + ": " + str(len(base_census)) + " " + str(base_census))
log("  tip  " + TIP + ": " + str(len(tip_census)) + " " + str(tip_census))
if len(base_census) != 4:
    fail("A1d base census " + str(len(base_census)) + " != 4")
if len(tip_census) != 1 or tip_census[0] != FIX:
    fail("A1d tip census expected exactly [" + FIX + "], got " + str(tip_census))

# ---------------- A3: effective-props equivalence ----------------
log("")
log("== A3 effective props maps: base literal  vs  (fixture defaults <- call-site literal) ==")
fix_src = blob(TIP, FIX)
m = re.search(r"export const minePanelStubProps = \(([^)]*)\)", fix_src)
if not m:
    fail("A3 minePanelStubProps signature not found")
    rest = fix_src[fix_src.index("minePanelStubProps"):]
else:
    log("  signature: " + norm(m.group(0)))
    rest = fix_src[m.end():]
    idx = rest.index("=>")
    rest = rest[idx + 2:]
    span = None
    for (s, e) in obj_spans(rest):
        body = rest[s + 1:e]
        kv = [key_value(x) for x in top_entries(body)[0]]
        keys = [k for k, _ in kv if k]
        if "onStartNewReview" in keys:
            span = (s, e)
            break
    if span is None:
        fail("A3 fixture defaults object not found")
    else:
        entries, spread_at = top_entries(rest[span[0] + 1:span[1]])
        defs = {}
        for x in entries:
            k, v = key_value(x)
            if k is None:
                continue
            defs[k] = v
        n_spread = len(spread_at)
        last_entry = entries[-1].strip() if entries else ""
        log("  fixture defaults: " + str(len(defs)) + " keys [" + show(defs) + "]"
            + " spreads=" + str(n_spread) + " last_entry=" + repr(norm(last_entry)))
        if n_spread != 1 or "...over" not in last_entry:
            fail("A3 fixture must end with exactly one `...over` spread, got spreads="
                 + str(n_spread) + " last=" + repr(norm(last_entry)))
        missing = [k for k in CORE if k not in defs]
        if missing:
            fail("A3 fixture defaults missing core keys " + str(missing))
        else:
            ok("A3 fixture carries all 12 core defaults + an items anchor "
               + ("(items anchor present)" if "items" in defs else "(NO items anchor)"))

        # the tip call sites
        for p in FILES:
            src = blob(TIP, p)
            spans_by_start = {s: e for (s, e) in obj_spans(src)}
            calls = []
            idx = 0
            while True:
                k = src.find("minePanelStubProps(", idx)
                if k < 0:
                    break
                after = k + len("minePanelStubProps(")
                seg = src[after:]
                stripped = seg.lstrip()
                if not stripped.startswith("{"):
                    idx = after
                    continue
                brace = after + (len(seg) - len(stripped))
                if brace not in spans_by_start:
                    fail("A3 " + p + ": unbalanced props literal at offset " + str(brace))
                    idx = after
                    continue
                body = src[brace + 1:spans_by_start[brace]]
                ent, sp = top_entries(body)
                calls.append(({kk: vv for kk, vv in (key_value(x) for x in ent) if kk}, len(sp)))
                idx = after
            if len(calls) != 1:
                fail("A3 " + p + ": expected exactly 1 minePanelStubProps call site, got " + str(len(calls)))
                continue
            over, nsp = calls[0]
            base_spreads = base_lit.get(p, {}).get("spread", -1)
            if nsp != base_spreads:
                fail("A3 " + p + ": call-site ...over spread count " + str(nsp)
                     + " != base props-literal spread count " + str(base_spreads))
            al = aliases(src)
            tip_eff = eff(defs, over, al)
            bh = base_lit.get(p)
            if not bh:
                continue
            bal = aliases(blob(BASE, p))
            base_eff = eff({k: v for k, v in bh["map"].items()}, {}, bal)
            diff = {k: (base_eff.get(k), tip_eff.get(k))
                    for k in set(base_eff) | set(tip_eff) if base_eff.get(k) != tip_eff.get(k)}
            log("  " + p + ": base keys=" + str(len(base_eff)) + " tip keys=" + str(len(tip_eff))
                + " call-site overrides=[" + ", ".join(sorted(over.keys())) + "]")
            if diff:
                fail("A3 " + p + ": effective props differ " + str(diff))
            else:
                ok("A3 " + p + ": effective props maps IDENTICAL key-by-key ("
                   + str(len(base_eff)) + " keys) base literal vs fixture+call-site")

# ---------------- tamper control ----------------
if os.environ.get("PROBE_TAMPER") == "1":
    log("")
    log("== TAMPER CONTROL: fixture default onReveal mutated to `() => null` ==")
    tampered = fix_src.replace("onReveal: () => undefined,", "onReveal: () => null,", 1)
    if tampered == fix_src:
        fail("TAMPER could not locate the fixture default to mutate (probe-side)")
    defs_t = {}
    for (s, e) in obj_spans(tampered):
        body = tampered[s + 1:e]
        kv = [key_value(x) for x in top_entries(body)[0]]
        keys = [k for k, _ in kv if k]
        if "onStartNewReview" in keys:
            defs_t = {k: v for k, v in kv if k}
            break
    p = FILES[0]
    src = blob(TIP, p)
    spans_by_start = {s: e for (s, e) in obj_spans(src)}
    k = src.find("minePanelStubProps(")
    after = k + len("minePanelStubProps(")
    seg = src[after:]
    stripped = seg.lstrip()
    brace = after + (len(seg) - len(stripped))
    body = src[brace + 1:spans_by_start[brace]]
    over = {kk: vv for kk, vv in (key_value(x) for x in top_entries(body)[0]) if kk}
    tip_eff = eff(defs_t, over, aliases(src))
    bh = base_lit[p]
    base_eff = eff(bh["map"], {}, aliases(blob(BASE, p)))
    diff = {k: (base_eff.get(k), tip_eff.get(k))
            for k in set(base_eff) | set(tip_eff) if base_eff.get(k) != tip_eff.get(k)}
    if not diff:
        fail("TAMPER control did NOT redden the reviewer proof -> proof is VACUOUS")
    else:
        log("  REDDENS as required: " + str(sorted(diff.keys())) + " "
            + str({k: diff[k] for k in sorted(diff)}))
    log("")
    log("RESULT: TAMPER CONTROL REDDENED (exit 1 by design - this run MUST be red)")
    sys.exit(1)

log("")
if fails:
    log("RESULT: " + str(len(fails)) + " FAIL(S)")
    sys.exit(1)
log("RESULT: PROVEN (exit 0)")
