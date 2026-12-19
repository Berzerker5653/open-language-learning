#!/usr/bin/env python3
"""APP-SPLIT-003P mechanical function inventory of App.tsx.

Counting convention (same as the 003O lane): non-blank non-comment BODY
statement lines per declaration, bodies measured strictly between the
declaration's own braces (brace lines excluded).

Declaration kinds:
- block:      function/async-function decl, or `const NAME = (...) => {`
              arrow with its own braced body -> body statement lines counted.
- callback:   `const NAME = call({ ... })` where the braces belong to a call
              argument (object literal), not the decl's own body -> span
              reported, flagged NOT a handler body.
- computed:   brace-less decl (`const NAME = expr;`, useMemo/useRef chains,
              derived values) -> span reported, flagged DERIVED.

Indent filter <= 4 catches App()-body-level decls and decls nested one level
inside an effect/memo callback; the kind labels plus the notes contract
prose carry the classification (e.g. an effect-local handler is still a
`block` but is effect glue, not a family member).

Usage: python3 inventory.py <App.tsx path>
Exit 0 always (measurement tool, not a gate).
"""
import re
import sys

path = sys.argv[1] if len(sys.argv) > 1 else "apps/desktop/src/App.tsx"
lines = open(path, encoding="utf-8").read().split("\n")
if lines and lines[-1] == "":
    lines.pop()  # trailing newline is not a physical line (wc -l convention)

DECL_RE = re.compile(r"^(\s{0,4})(async\s+function|function|const)\s+([A-Za-z0-9_]+)")


def is_comment_or_blank(ln):
    s = ln.strip()
    return (not s) or s.startswith("//") or s.startswith("/*") or s.startswith("*")


def scan_decl(i):
    """Scan the decl starting at line i. Returns
    (kind, end_line, body_start, body_end); kind in
    {block, callback, computed, unterminated}; body_* only for block.
    """
    depth_p = depth_b = depth_c = 0
    saw_arrow = False
    in_block = False
    body_start = None
    keyword = lines[i].lstrip().startswith(("function", "async function"))
    j = i
    while j < len(lines):
        ln = lines[j]
        for k, ch in enumerate(ln):
            if ch == "(":
                depth_p += 1
            elif ch == ")":
                depth_p -= 1
            elif ch == "[":
                depth_c += 1
            elif ch == "]":
                depth_c -= 1
            elif ch == "{":
                depth_b += 1
                if depth_b == 1 and not in_block:
                    # Own body iff a `=>` preceded this brace (arrow with a
                    # block body) or the decl uses the `function` keyword;
                    # otherwise the brace belongs to a call argument.
                    if keyword or saw_arrow:
                        in_block = True
                        body_start = j
                    else:
                        return ("callback", j, None, None)
            elif ch == "}":
                depth_b -= 1
                if in_block and depth_b == 0:
                    return ("block", j, body_start, j)
            elif ch == "=" and k + 1 < len(ln) and ln[k + 1] == ">":
                saw_arrow = True
            elif ch == ";":
                if depth_p == 0 and depth_b == 0 and depth_c == 0:
                    return ("computed", j, None, None)
        j += 1
    return ("unterminated", len(lines) - 1, None, None)


def stmt_count(a, b):
    """Non-blank non-comment lines in lines[a..b] inclusive."""
    return sum(1 for l in lines[a : b + 1] if not is_comment_or_blank(l))


decls = []
for i, ln in enumerate(lines):
    m = DECL_RE.match(ln)
    if m:
        kind, end, bs, be = scan_decl(i)
        decls.append((m.group(3), i, end, kind, bs, be))

print(f"App.tsx inventory (file: {path}, {len(lines)} physical lines)")
print("convention: non-blank non-comment body statement lines; indent <= 4 decls")
print()
print("=== BLOCK decls (own braced body), by body stmt lines desc ===")
blocks = [d for d in decls if d[3] == "block"]
for name, s, e, kind, bs, be in sorted(blocks, key=lambda d: -stmt_count(d[4] + 1, d[5] - 1)):
    n = stmt_count(bs + 1, be - 1)
    print(f"{n:4d}  {name}  L{s+1}-L{e+1}  (body L{bs+2}-L{be})")
print()
print("=== OBJECT/CALLBACK decls (braces belong to an object literal or callback argument; NOT a handler body) ===")
for name, s, e, kind, bs, be in sorted((d for d in decls if d[3] == "callback"), key=lambda d: d[1]):
    print(f"{stmt_count(s, e):4d}  {name}  L{s+1}-L{e+1}")
print()
print("=== COMPUTED decls (brace-less; derived values / memos / refs) ===")
for name, s, e, kind, bs, be in sorted((d for d in decls if d[3] == "computed"), key=lambda d: d[1]):
    print(f"{stmt_count(s, e):4d}  {name}  L{s+1}-L{e+1}")
print()
print("=== KNOWN FAMILY CHECK (003O residual ranking must reproduce) ===")
by_name = {}
for d in blocks:
    by_name.setdefault(d[0], []).append(d)


def fam(members):
    tot = 0
    detail = []
    for m in members:
        for name, s, e, kind, bs, be in by_name.get(m, []):
            n = stmt_count(bs + 1, be - 1)
            tot += n
            detail.append(f"{m} {n}")
    return tot, " + ".join(detail)


for label, members in [
    ("switchLearning", ["switchLearning"]),
    ("openMode", ["openMode"]),
    ("session-bridge", ["showSessionBridge", "cancelSessionBridge", "sessionBridgeLabel"]),
]:
    tot, detail = fam(members)
    print(f"{tot:4d}  {label}: {detail}")