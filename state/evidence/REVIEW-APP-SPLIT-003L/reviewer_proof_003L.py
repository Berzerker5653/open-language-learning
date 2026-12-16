"""REVIEW-APP-SPLIT-003L: independent pure-move proof (reviewer algorithm).

Usage: python3 reviewer_proof_003L.py <base-sha> <code-sha>

Different algorithm than the lane runner (verify_pure_move.py):
  * BOTH sides read exclusively from git blobs (`git show <sha>:<path>`) — no
    working-tree reads, so the claim is audited at the exact commits.
  * brace-depth matcher with string/comment stripping finds every function
    body (the lane's `while line != "  }"` end-marker is naive);
  * STRICT DROP-REGION CLASSIFIER: every module-body line before the first
    statement must classify as blank / comment / member of exactly ONE
    `const { ... } = deps;` destructure in one of the three prettier shapes
    (A one-line, B block closed `} = deps;`, C opener ends `=` + `deps;`);
    any other line shape, or a second destructure, is a FAIL with a difflib
    dump of the residue;
  * per-line EXACT-INDENT dedent assertion: leading-spaces(mod) ==
    leading-spaces(base) - 2 AND mod == base[2:] byte-for-byte — no
    whitespace-normalization fallback (the lane's ws_equal norm() is a
    tolerance this proof does not grant);
  * intra-cluster call census: every base body scanned for calls to the four
    family handlers, every module body line scanned for run* rewrites; every
    pair counted and quoted (tolerance exists but must be zero here);
  * moved comment blocks above the signature compared modulo dedent(2);
  * wrapper check: App.tsx wrapper signature line must be BYTE-IDENTICAL to
    the base handler signature line, and the wrapper body must be EXACTLY one
    line equal to the expected delegation string (no startswith slack);
  * full App.tsx change census via difflib: every added line must belong to
    the import block / deps bundle / wrapper delegation / new slice comment;
    every removed line must lie inside the four moved handler regions or the
    replaced 003B comment block;
  * family ranking re-measured at the base blob with the lane metric (handler
    body lines) plus a stricter statement-only metric (comment/blank-free).

Exit 0 = independent proof PASSES.
"""
import difflib
import re
import subprocess
import sys

APP = "apps/desktop/src/App.tsx"
MOD = "apps/desktop/src/app/progress-writing-wiring.ts"
FAMILY = {
    "progress+writing": ["openProgress", "openWriting", "showWritingHint", "submitWriting"],
    "placement": ["openPlacement", "answerPlacement", "nextPlacement"],
    "switchLearning": ["switchLearning"],
    "kanji": ["openKanji", "startKanji", "chooseKanji", "nextKanji"],
    "shadowing": ["openShadowing", "shadowClipUrl", "playShadowModel", "playShadowWord"],
    "session-bridge": ["showSessionBridge", "cancelSessionBridge", "sessionBridgeLabel", "activeSessionId"],
}
HANDLERS = FAMILY["progress+writing"]
AWAIT = {"openProgress": True, "openWriting": True, "showWritingHint": False, "submitWriting": True}
WRAP_ONE_LINER = {
    "openProgress": "    await runOpenProgress(progressWritingWiringDeps);",
    "openWriting": "    await runOpenWriting(progressWritingWiringDeps);",
    "showWritingHint": "    runShowWritingHint(progressWritingWiringDeps, kind);",
    "submitWriting": "    await runSubmitWriting(progressWritingWiringDeps);",
}


def blob(sha, path):
    out = subprocess.run(["git", "show", sha + ":" + path], capture_output=True, text=True, check=True)
    return out.stdout.split("\n")


def strip_strings(line):
    line = re.sub(r'"(?:\\.|[^"\\])*"', '""', line)
    line = re.sub(r"'(?:\\.|[^'\\])*'", "''", line)
    line = re.sub(r"//.*$", "", line)
    return line


def find_fn(lines, pattern):
    """Return (sig_index, open_index, close_index) of first fn whose decl matches regex."""
    rx = re.compile(pattern)
    for k, l in enumerate(lines):
        if rx.match(l):
            j = k
            while not strip_strings(lines[j]).rstrip().endswith("{"):
                j += 1
            depth = 0
            for m in range(j, len(lines)):
                depth += strip_strings(lines[m]).count("{") - strip_strings(lines[m]).count("}")
                if depth == 0:
                    return k, j, m
            raise AssertionError("unbalanced braces from line %d" % k)
    return None


def body_of(lines, span):
    _, o, c = span
    return lines[o + 1 : c]


def classify_drop_region(body):
    """Strict classifier; returns (stmt_index, destructure_shape, errors)."""
    errors = []
    i = 0
    shapes = []
    while i < len(body):
        s = body[i].strip()
        if s == "":
            i += 1
            continue
        if s.startswith("//") or s.startswith("/*") or s.startswith("*"):
            i += 1
            continue
        if re.match(r"^const \{.*\} = deps;$", s):
            shapes.append("A")
            i += 1
            continue
        if s == "const {":
            j = i + 1
            closed = False
            while j < len(body):
                t = body[j].strip()
                if t == "} = deps;":
                    shapes.append("B")
                    closed = True
                    break
                if t == "deps;":
                    shapes.append("C")
                    closed = True
                    break
                if t == "" or t.startswith("//") or t.startswith("/*"):
                    errors.append("blank/comment inside destructure block at line %d" % j)
                j += 1
            if not closed:
                errors.append("destructure block never closes with '= deps;'")
                return i, shapes, errors
            i = j + 1
            continue
        if s.startswith("const {") and s.endswith("= deps;"):
            shapes.append("A")
            i += 1
            continue
        break  # first statement
    if len(shapes) != 1:
        errors.append("expected exactly one deps destructure, found shapes %r" % (shapes,))
    return i, shapes, errors


def dedent_cmp(base_body, mod_rest, name, out):
    """Exact per-line dedent(2) assertion; returns list of divergent line pairs."""
    bad = []
    if len(base_body) != len(mod_rest):
        bad.append(("LEN", "%d vs %d" % (len(base_body), len(mod_rest))))
    for i in range(min(len(base_body), len(mod_rest))):
        b, m = base_body[i], mod_rest[i]
        if b.strip() == "" and m.strip() == "":
            continue
        ib = len(b) - len(b.lstrip(" "))
        im = len(m) - len(m.lstrip(" "))
        if ib < 2 or im != ib - 2 or not b.startswith("  ") or b[2:] != m:
            bad.append((i, repr(b), repr(m), "indent %d->%d" % (ib, im)))
    if bad:
        out.append("  %s RESIDUE (%d lines):" % (name, len(bad)))
        for rec in bad[:40]:
            out.append("    " + repr(rec))
        for d in list(difflib.unified_diff(base_body, mod_rest, lineterm=""))[:30]:
            out.append("    " + d)
    return bad


def main():
    base_sha, code_sha = sys.argv[1], sys.argv[2]
    base_app = blob(base_sha, APP)
    mod = blob(code_sha, MOD)
    app_now = blob(code_sha, APP)
    ok = True
    out = []
    out.append("base App.tsx: %s:%s" % (base_sha, APP))
    out.append("code  module: %s:%s" % (code_sha, MOD))
    out.append("App.tsx wc before = %d, after = %d, delta = %+d" % (
        len(base_app) - 1, len(app_now) - 1, len(app_now) - len(base_app)))
    out.append("module wc = %d" % (len(mod) - 1))

    out.append("\n== per-handler strict proof (drop-region classifier + exact-indent dedent) ==")
    moved_bodies = []
    for name in HANDLERS:
        run = "run" + name[0].upper() + name[1:]
        bs = find_fn(base_app, r"^  (async )?function " + name + r"\(")
        ms = find_fn(mod, r"^export (async )?function " + run + r"\(")
        bb = body_of(base_app, bs)
        mb = body_of(mod, ms)
        si, shapes, derr = classify_drop_region(mb)
        moved_bodies.append(bb)
        bad = dedent_cmp(bb, mb[si:], name, out)
        status = "PASS" if not bad and not derr else "FAIL"
        ok = ok and not bad and not derr
        out.append("  %-16s base_body=%3d mod_body=%3d stmt@%d destructure=%s drop-errors=%s -> %s" % (
            name, len(bb), len(mb) - si, si, shapes or "-", derr or "[]", status))

    out.append("\n== intra-cluster call census ==")
    pairs = []
    other_names = [h for h in HANDLERS]
    for name in HANDLERS:
        bs = find_fn(base_app, r"^  (async )?function " + name + r"\(")
        for i, l in enumerate(body_of(base_app, bs)):
            for other in other_names:
                if other == name:
                    continue
                if re.search(r"\b" + other + r"\s*\(", l):
                    pairs.append((name, i, "base", l.strip()))
    run_names = ["run" + h[0].upper() + h[1:] for h in HANDLERS]
    for h in HANDLERS:
        ms = find_fn(mod, r"^export (async )?function run" + h[0].upper() + h[1:] + r"\(")
        for i, l in enumerate(body_of(mod, ms)):
            for rn in run_names:
                if re.search(r"\b" + rn + r"\s*\(", l):
                    pairs.append((h, i, "mod", l.strip()))
    out.append("  intra-cluster call-rewrite pairs found: %d" % len(pairs))
    for p in pairs:
        out.append("    PAIR " + repr(p))
    ok = ok and not pairs

    out.append("\n== moved comment blocks above the signature (dedent(2) exact) ==")
    for name in HANDLERS:
        bs = find_fn(base_app, r"^  (async )?function " + name + r"\(")
        ms = find_fn(mod, r"^export (async )?function run" + name[0].upper() + name[1:] + r"\(")
        def cmts(lines, head):
            i = head - 1
            c = []
            while i >= 0 and lines[i].strip().startswith("//"):
                c.append(lines[i])
                i -= 1
            return list(reversed(c))
        cb, cm = cmts(base_app, bs[0]), cmts(mod, ms[0])
        same = all(b.startswith("  ") and b[2:] == m for b, m in zip(cb, cm)) and len(cb) == len(cm)
        out.append("  %-16s base_cmt=%d mod_cmt=%d identical_modulo_dedent=%s" % (name, len(cb), len(cm), same))
        if cb:
            out.append("    first base comment: " + cb[0].strip())

    out.append("\n== wrapper census in App.tsx (signature byte-identity + exact one-liner) ==")
    for name in HANDLERS:
        bsg = find_fn(base_app, r"^  (async )?function " + name + r"\(")[0]
        ws = find_fn(app_now, r"^  (async )?function " + name + r"\(")
        if ws is None:
            out.append("  %-16s WRAPPER MISSING" % name)
            ok = False
            continue
        wsg, wopen, wclose = ws
        sig_same = base_app[bsg] == app_now[wsg]
        wbody = [l for l in app_now[wopen + 1 : wclose] if l.strip() != ""]
        exact = wbody == [WRAP_ONE_LINER[name]]
        out.append("  %-16s sig_identical=%s body=%r exact=%s" % (name, sig_same, wbody, exact))
        ok = ok and sig_same and exact

    out.append("\n== App.tsx change census (every +/- line classified) ==")
    added, removed, unc_add, unc_rem = [], [], [], []
    dm = difflib.SequenceMatcher(None, base_app, app_now, autojunk=False)
    moved_span = []
    for name in HANDLERS:
        _, _, c = find_fn(base_app, r"^  (async )?function " + name + r"\(")
        h = find_fn(base_app, r"^  (async )?function " + name + r"\(")[0]
        # include the comment block above the signature
        i = h - 1
        while i >= 0 and base_app[i].strip().startswith("//"):
            i -= 1
        moved_span.append((i + 1, c))
    def in_moved(k):
        return any(a <= k <= b for a, b in moved_span)
    for tag, i1, i2, j1, j2 in dm.get_opcodes():
        if tag == "equal":
            continue
        for k in range(i1, i2):
            removed.append((k, base_app[k]))
            if not in_moved(k):
                unc_rem.append((k, base_app[k]))
        for k in range(j1, j2):
            l = app_now[k]
            added.append((k, l))
            s = l.strip()
            is_ok = (
                s == ""
                or s.startswith("//")
                or l in (WRAP_ONE_LINER["openProgress"], WRAP_ONE_LINER["openWriting"], WRAP_ONE_LINER["showWritingHint"], WRAP_ONE_LINER["submitWriting"])
                or l == "import {"
                or l in ("  runOpenProgress,", "  runOpenWriting,", "  runShowWritingHint,", "  runSubmitWriting,", "  type ProgressWritingWiringDeps,", "} from \"./app/progress-writing-wiring\";")
                or l.startswith("  const progressWritingWiringDeps: ProgressWritingWiringDeps = {")
                or l == "  };"
                or re.match(r"^[A-Za-z][A-Za-z0-9]*,$", s)  # deps-bundle specifier
            )
            if not is_ok:
                unc_add.append((k, l))
    out.append("  added=%d removed=%d" % (len(added), len(removed)))
    out.append("  removed OUTSIDE the four moved handler regions (incl. their comment blocks): %d" % len(unc_rem))
    for k, l in unc_rem[:15]:
        out.append("    ? -%d %r" % (k, l))
    out.append("  added lines NOT classifiable as import/bundle/delegation/comment/blank: %d" % len(unc_add))
    for k, l in unc_add[:15]:
        out.append("    ? +%d %r" % (k, l))
    ok = ok and not unc_rem and not unc_add

    out.append("\n== family ranking re-measured at base (lane metric = body lines; strict metric = stmt lines) ==")
    for fam, names in FAMILY.items():
        lane_n, strict_n = 0, 0
        for n in names:
            sp = find_fn(base_app, r"^  (async )?function " + n + r"\(")
            if sp is None:
                out.append("  %-16s HANDLER %s NOT FOUND" % (fam, n))
                ok = False
                continue
            b = body_of(base_app, sp)
            lane_n += len(b)
            strict_n += sum(1 for l in b if l.strip() != "" and not l.strip().startswith("//"))
        out.append("  %-16s lane_metric=%3d stmt_only=%3d" % (fam, lane_n, strict_n))

    out.append("\nRESULT: " + ("INDEPENDENT PROOF PASS" if ok else "INDEPENDENT PROOF FAIL"))
    print("\n".join(out))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
