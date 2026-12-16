#!/usr/bin/env python3
"""REVIEW-FIX-ERROR-TEXT-HOME-002 reviewer recount: re-derives the F-3 arithmetic
with a DIFFERENT ALGORITHM than the lane's (the lane used grep line-counts; this
parses `git diff` hunk-runs in Python, counts OCCURRENCES not lines, and cross-
checks both measures). Read-only: shells out to `git show` / `git diff` only.

Claims under test (state/evidence/FIX-ERROR-TEXT-HOME-002/gates.log, MEASUREMENTS):
  base 787b7b36 = 100 non-test String(e); removed 91; added errorMessage( calls 92;
  per-file removed == added on every converted file (19,7,2,2,11,16,5,8,8,3,6,4);
  11 remaining split 7 code + 4 comment, primitives.ts x4.
"""
import re
import subprocess
from collections import defaultdict

REPO = "/home/hunter/game-dev/LTS"
NEEDLES = (".test.", ".journey", "__tests__", "/journeys/")


def git(*args):
    r = subprocess.run(
        ["git", "-C", REPO] + list(args), capture_output=True, text=True, check=True
    )
    return r.stdout


def files_at(rev):
    out = git("ls-tree", "-r", "--name-only", rev)
    return [
        p
        for p in out.splitlines()
        if (p.startswith("apps/desktop/src") or p.startswith("packages"))
        and (p.endswith(".ts") or p.endswith(".tsx"))
        and not any(n in p for n in NEEDLES)
    ]


def string_e_lines(rev):
    per = defaultdict(list)
    for p in files_at(rev):
        text = git("show", f"{rev}:{p}")
        for i, line in enumerate(text.splitlines(), 1):
            if "String(e)" in line:
                per[p].append((i, line.strip()))
    return per


def classify(line):
    s = line.lstrip()
    return "comment" if s.startswith(("*", "//", "/*")) else "code"


def main():
    ok = True

    def check(label, got, want):
        nonlocal ok
        flag = "OK " if got == want else "MISMATCH"
        if got != want:
            ok = False
        print(f"[{flag}] {label}: measured {got!r}, claimed {want!r}")

    # 1) base count at 787b7b36 (= da72d903^), line-count AND occurrence-count
    base = string_e_lines("787b7b36")
    base_lines = sum(len(v) for v in base.values())
    base_occ = sum(git("show", f"787b7b36:{p}").count("String(e)") for p in base)
    check("base String(e) lines at 787b7b36", base_lines, 100)
    print(f"[info] base String(e) OCCURRENCES (independent measure): {base_occ}")

    # 2) hunk-pair recount of the parent lane commit da72d903
    diff = git("diff", "--unified=0", "da72d903^", "da72d903", "--", "apps/desktop/src", "packages")
    removed = defaultdict(int)
    cur = None
    for line in diff.splitlines():
        if line.startswith("--- a/"):
            cur = line[6:]
        if cur is None or any(n in cur for n in NEEDLES):
            continue
        if line.startswith("-") and not line.startswith("---"):
            if "String(e)" in line:
                removed[cur] += line.count("String(e)")
    # the function DEFINITION line contains "errorMessage(" but is not a call;
    # recount keeping the actual line text so the definition can be excluded.
    added_calls = defaultdict(int)
    def_lines = []
    cur = None
    for line in diff.splitlines():
        if line.startswith("+++ b/"):
            cur = line[6:]
        if cur is None or any(n in cur for n in NEEDLES):
            continue
        if line.startswith("+") and not line.startswith("+++"):
            if "errorMessage(" in line and not re.match(r"^\+\s*import\b", line):
                if re.match(r"^\+\s*export function errorMessage\(", line):
                    def_lines.append(cur)
                    continue
                added_calls[cur] += line.count("errorMessage(")
    check("removed String(e) occurrences", sum(removed.values()), 91)
    check("added errorMessage( CALL occurrences (definition line excluded)", sum(added_calls.values()), 92)
    print(f"[info] definition line(s) excluded: {def_lines}")

    # 3) per-file 1:1 for every file that removed String(e)
    per = {f: (removed.get(f, 0), added_calls.get(f, 0)) for f in set(removed) | set(added_calls)}
    equal = all(r == a for f, (r, a) in per.items() if r > 0)
    zero_rem = {f: a for f, (r, a) in per.items() if r == 0}
    check("per-file removed==added on every converted file", equal, True)
    print(f"[info] per-file pairs sorted: {[per[f] for f in sorted(per)]}")
    print(f"[info] files with added calls but ZERO removals: {zero_rem}")

    # 4) remaining sites at 2872cdbb / 95356221 / HEAD
    for rev in ("2872cdbb", "95356221", "HEAD"):
        sites = string_e_lines(rev)
        total = sum(len(v) for v in sites.values())
        com = sum(1 for v in sites.values() for _, l in v if classify(l) == "comment")
        prim = len(sites.get("apps/desktop/src/app/primitives.ts", []))
        check(f"{rev}: remaining String(e) lines", total, 11)
        check(f"{rev}: code / comment split", (total - com, com), (7, 4))
        check(f"{rev}: primitives.ts contribution", prim, 4)

    print(f"\n{'RECOUNT CLEAN' if ok else 'RECOUNT MISMATCHES PRESENT'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
