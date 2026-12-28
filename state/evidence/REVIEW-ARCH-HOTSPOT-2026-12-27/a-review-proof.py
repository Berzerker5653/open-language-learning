#!/usr/bin/env python3
"""REVIEW-ARCH-HOTSPOT-2026-12-27 axis-A reviewer proof (different algorithm).

The lane runner verify_scenario_fixture_fold.py reads tip files from the
WORKING TREE and matches eleven declared core lines by strip-normalization.
This proof is deliberately different:
  * blob-vs-blob, sha-pinned (git show BASE:path vs git show TIP:path);
  * a string/comment-aware bracket-depth object-literal parser (the lane
    scans for a line equal to the closer);
  * per-key EFFECTIVE-props equivalence: call-site argument literal merged
    with the fixture return literal under the fixture spread order
    ({...props, ...defaults}, defaults win), compared against the base
    literal's ordered key/value map;
  * EXHAUSTIVE changed-line classification: every deleted/added line of
    each test file must fall in one declared transform class, so zero
    assertion or behaviour change is proven by exhaustion, not by an
    expect(...) substring census.

Usage:
  a-review-proof.py census <sha>
  a-review-proof.py proof <base-sha> <tip-sha> [--fixture-file P] [--testdir D]

Exit 0 = proven. Any FAIL prints and exits 1, naming the failing key/line.
"""
import difflib
import re
import subprocess
import sys

REPO = "/home/hunter/game-dev/LTS"
NL = chr(10)
SL = chr(47)
ST = chr(42)
SQ = chr(39)
DQ = chr(34)
BQ = chr(96)
BS = chr(92)
SCENARIO = "apps/desktop/src/scenario.test.tsx"
A11Y = "apps/desktop/src/a11y.test.tsx"
FIXTURE = "apps/desktop/src/scenario-test-fixture.ts"
INERT_KEYS = ["lastStep", "outcome", "error", "onStart", "onAttempt",
              "onSupport", "onRecovery", "onTransfer", "onTransferAnswer",
              "onFinish", "onBack"]

fails = []


def check(ok, msg):
    tag = "PASS" if ok else "FAIL"
    print(tag + ": " + msg)
    if not ok:
        fails.append(msg)


def git(*args):
    return subprocess.run(["git"] + list(args), cwd=REPO, check=True,
                          capture_output=True, text=True).stdout


def strip_comments(text):
    out = []
    i = 0
    state = None
    n = len(text)
    while i < n:
        c = text[i]
        if state:
            out.append(c)
            if c == BS:
                if i + 1 < n:
                    out.append(text[i + 1])
                    i += 2
                    continue
            elif c == state:
                state = None
            i += 1
            continue
        if c in (SQ, DQ, BQ):
            state = c
            out.append(c)
            i += 1
            continue
        if c == SL and i + 1 < n and text[i + 1] == SL:
            j = text.find(NL, i)
            i = n if j < 0 else j
            continue
        if c == SL and i + 1 < n and text[i + 1] == ST:
            j = text.find(ST + SL, i + 2)
            i = n if j < 0 else j + 2
            continue
        out.append(c)
        i += 1
    return "".join(out)


def extract_object(text, brace_pos):
    depth = 0
    i = brace_pos
    state = None
    n = len(text)
    while i < n:
        c = text[i]
        if state:
            if c == BS:
                i += 2
                continue
            if c == state:
                state = None
            i += 1
            continue
        if c in (SQ, DQ, BQ):
            state = c
        elif c == SL and i + 1 < n and text[i + 1] == SL:
            j = text.find(NL, i)
            i = n if j < 0 else j
            continue
        elif c == SL and i + 1 < n and text[i + 1] == ST:
            j = text.find(ST + SL, i + 2)
            i = n if j < 0 else j + 2
            continue
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return text[brace_pos:i + 1]
        i += 1
    raise ValueError("unbalanced literal")


def top_level_entries(obj):
    body = obj[1:-1]
    entries = []
    depth = 0
    start = 0
    state = None
    i = 0
    n = len(body)
    while i < n:
        c = body[i]
        if state:
            if c == BS:
                i += 2
                continue
            if c == state:
                state = None
            i += 1
            continue
        if c in (SQ, DQ, BQ):
            state = c
        elif c in "{[(":
            depth += 1
        elif c in "}])":
            depth -= 1
        elif c == "," and depth == 0:
            entries.append(body[start:i])
            start = i + 1
        i += 1
    tail = body[start:]
    if tail.strip():
        entries.append(tail)
    return entries


def parse_literal(text, header):
    clean = strip_comments(text)
    m = re.search(re.escape(header), clean)
    if m is None:
        raise ValueError("header missing: " + header)
    brace = clean.find("{", m.end() - 1)
    raw = extract_object(clean, brace)
    pairs = []
    spread = []
    for e in top_level_entries(raw):
        s = e.strip()
        if not s:
            continue
        if s[:3] == "." + SL[:0] + "..":
            spread.append(s[3:].strip())
            continue
        ci = s.find(":")
        key = re.match("[A-Za-z0-9_$]+", s).group(0)
        if ci >= 0 and ci == key_end(s, key):
            value = s[ci + 1:].strip()
            pairs.append((key, value))
        else:
            pairs.append((key, key))
    return pairs, spread


def key_end(s, key):
    pre = s[:len(key)]
    if pre == key and len(s) > len(key) and s[len(key)] == ":":
        return len(key)
    # spaced key: value
    j = s.find(":")
    if j > 0 and s[:j].strip() == key:
        return j
    return -1


def norm(v):
    return " ".join(v.split())


def blob(sha, path):
    return git("show", sha + ":" + path)


def decl_census(sha):
    print("== declaration-shaped census at " + sha[:8])
    print("criterion: every module-level 'const NAME: TYPE = {' in a")
    print("git-blob .ts/.tsx under apps/desktop/src whose TYPE contains")
    print("'Props' (string/comment-aware bracket-depth literal parse); inert")
    print("subset = keys whose normalized value is 'null' or an arrow stub")
    print("starting '() =>'; duplicate group = same (TYPE, inert-pair set)")
    print("declared in >= 2 files.")
    files = git("ls-tree", "-r", "--name-only", sha, "--", "apps/desktop/src")
    groups = {}
    for path in files.splitlines():
        if not (path.endswith(".tsx") or path.endswith(".ts")):
            continue
        text = blob(sha, path)
        for m in re.finditer("(?m)^const ([A-Za-z0-9_$]+): ([A-Za-z0-9_$.]+) = {", text):
            typ = m.group(2)
            if "Props" not in typ:
                continue
            try:
                pairs, spread = parse_literal(text, m.group(0))
            except Exception as exc:
                print("PARSE-SKIP " + path + " :: " + m.group(1) + " :: " + str(exc))
                continue
            inert = tuple((k, norm(v)) for k, v in pairs if norm(v) == "null" or norm(v)[:5] == "() =>")
            print("decl " + path + " :: const " + m.group(1) + ": " + typ +
                  " :: " + str(len(pairs)) + " keys, " + str(len(inert)) + " inert")
            groups.setdefault((typ, inert), []).append((path, m.group(1)))
    bytype = {}
    for (typ, inert), fs in groups.items():
        bytype.setdefault(typ, []).append((inert, fs))
    for typ, entries in sorted(bytype.items()):
        if len(entries) < 2:
            continue
        core = None
        for inert, _ in entries:
            s = set(inert)
            core = s if core is None else (core & s)
        files = [f for _, fs in entries for f in fs]
        print("TYPE-CORE type=" + typ + " decls=" + str(len(entries)) +
              " common_inert_core=" + str(len(core)) + " files=" +
              str([f[0] for f in files]))
    dups = [(t, i, fs) for (t, i), fs in groups.items() if len(fs) >= 2]
    for typ, inert, fs in dups:
        print("DUPLICATE-GROUP type=" + typ + " inert_keys=" +
              str(len(inert)) + " files=" + str([f[0] for f in fs]))
    print("duplicate_groups=" + str(len(dups)))
    return groups, dups


def main():
    mode = sys.argv[1]
    if mode == "census":
        decl_census(sys.argv[2])
        sys.exit(1 if fails else 0)
    base, tip = sys.argv[2], sys.argv[3]
    fixture_file = None
    testdir = None
    if "--fixture-file" in sys.argv:
        fixture_file = sys.argv[sys.argv.index("--fixture-file") + 1]
    if "--testdir" in sys.argv:
        testdir = sys.argv[sys.argv.index("--testdir") + 1]

    def tpath(p):
        return p.replace("apps/desktop/src/", testdir.rstrip("/") + "/") if testdir else p

    def tipfile(p):
        if testdir:
            return open(tpath(p), encoding="utf-8").read()
        return blob(tip, p)

    print("== blob pins (git rev-parse sha:path)")
    for sha, p in [(base, SCENARIO), (base, A11Y)]:
        print("base " + p + " " + git("rev-parse", sha + ":" + p).strip())
    absent = subprocess.run(["git", "rev-parse", base + ":" + FIXTURE], cwd=REPO,
                            capture_output=True, text=True)
    check(absent.returncode != 0, "fixture " + FIXTURE + " ABSENT at base (new file at tip)")
    for p in (SCENARIO, A11Y):
        print("tip  " + p + " " + git("rev-parse", tip + ":" + p).strip())
    fx_pin = git("rev-parse", tip + ":" + FIXTURE).strip()
    fixture_text = open(fixture_file, encoding="utf-8").read() if fixture_file else blob(tip, FIXTURE)
    print("tip  " + FIXTURE + " (blob " + fx_pin + "; source: " +
          ("OVERRIDE " + fixture_file if fixture_file else "blob") + ")")

    numstat = git("diff", "--numstat", base, tip).strip().splitlines()
    touched = [l.split() for l in numstat]
    check(len(touched) == 3,
          "exactly 3 files touched: " + str([t[2] for t in touched]))
    adds = sum(int(t[0]) for t in touched)
    dels = sum(int(t[1]) for t in touched)
    check(adds == 28 and dels == 27, "+28/-27 holds: +" + str(adds) + "/-" + str(dels))

    # --- fixture structure ---
    check("scenarioPanelStubProps" in fixture_text and
          'Pick<ScenarioPanelProps, "scenarios" | "active">' in fixture_text and
          "): ScenarioPanelProps" in fixture_text,
          "fixture exports scenarioPanelStubProps(Pick<ScenarioPanelProps, scenarios|active>): ScenarioPanelProps")
    fx_pairs, fx_spread = parse_literal(fixture_text, "return {")
    check(fx_spread == ["props"], "fixture return literal spreads 'props' first, defaults after")
    defaults = dict((k, norm(v)) for k, v in fx_pairs)
    check([k for k, _ in fx_pairs] == INERT_KEYS,
          "fixture defaults are exactly the 11 inert keys in order")

    for path, bhead,thead in [
        (SCENARIO, "const base: ScenarioPanelProps = {", "const base = scenarioPanelStubProps({"),
        (A11Y, "const scenario: ScenarioPanelProps = {", "const scenario = scenarioPanelStubProps({"),
    ]:
        bt = blob(base, path)
        tt = tipfile(path)
        b_pairs, _ = parse_literal(bt, bhead)
        t_pairs, t_spread = parse_literal(tt, thead)
        check(t_spread == [], "no spread inside " + path + " call-site argument")
        eff = dict((k, norm(v)) for k, v in t_pairs)
        eff_order = [k for k, _ in t_pairs]
        for k, v in fx_pairs:
            if k in eff:
                eff[k] = norm(v)
            else:
                eff_order.append(k)
                eff[k] = norm(v)
        b_map = dict((k, norm(v)) for k, v in b_pairs)
        b_order = [k for k, _ in b_pairs]
        check(eff_order == b_order, path + " effective key ORDER identical base vs tip (" +
              str(len(b_order)) + " keys)")
        bad = [k for k in b_order if eff.get(k) != b_map.get(k)]
        if bad:
            for k in bad:
                print("  key " + k + ": base=" + repr(b_map.get(k)) + " tip=" + repr(eff.get(k)))
            check(False, path + " per-key effective-props equivalence; BROKEN KEYS: " +
                  ", ".join(bad))
        else:
            check(True, path + " per-key effective-props equivalence (" +
                  str(len(b_order)) + "/" + str(len(b_order)) + " keys identical value text)")

        # exhaustive changed-line classification
        inert_lines = set()
        for k, v in b_pairs:
            if k in INERT_KEYS and (norm(v) == "null" or norm(v)[:5] == "() =>"):
                inert_lines.add(norm(k + ": " + v).rstrip(","))
        counts = {"import": 0, "decl-head": 0, "inert-delete": 0, "closer": 0}
        stray = []
        dl = difflib.unified_diff(bt.splitlines(), tt.splitlines(), lineterm="", n=0)
        for l in dl:
            if l[:1] not in ("+", "-") or l[:3] in ("+++", "---"):
                continue
            s = l[1:]
            if s.strip().startswith("import ") or (s.strip() and s.strip().startswith("import {") and "from" in s):
                counts["import"] += 1
            elif s.strip() in (bhead, thead.replace("({", "({")) or s.strip() in (bhead.rstrip("{").rstrip() + "{", thead):
                counts["decl-head"] += 1
            elif l[0] == "-" and norm(s.strip().rstrip(",")) in inert_lines:
                counts["inert-delete"] += 1
            elif (l[0] == "-" and s.strip() == "};") or (l[0] == "+" and s.strip() == "});"):
                counts["closer"] += 1
            else:
                stray.append(l)
        check(not stray, path + " every changed line classified (no stray): " + str(counts))
        for s in stray:
            print("  STRAY " + repr(s))
        ebc = [l.strip() for l in bt.splitlines() if "expect(" in l]
        etc = [l.strip() for l in tt.splitlines() if "expect(" in l]
        check(sorted(ebc) == sorted(etc) and len(ebc) == len(etc),
              path + " assertion multiset identical base vs tip (" + str(len(ebc)) + " lines)")
        check(tt.count("scenarioPanelStubProps({") == 1 and
              "lastStep: null," not in tt,
              path + " exactly one shared-builder call, no inert residue")
    check(fixture_text.count("lastStep: null,") == 1, "fixture declares each default exactly once")
    print("PROVEN" if not fails else "NOT PROVEN: " + str(len(fails)) + " FAILs")
    sys.exit(1 if fails else 0)


INERT_KEY_SET = set(INERT_KEYS)
main()
