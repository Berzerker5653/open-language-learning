#!/usr/bin/env python3
"""FIX-TEST-TREEWALK-DEDUPE-001 fold proof: run as

    python3 verify_treewalk_fold.py <base-sha> [repo-root]

repo-root defaults to the live tree; pass a scratch worktree root for the
negative-control probe (the live tree is never mutated).

Proves, exit 0 = PASS:
  a) at <base-sha> (git blobs — the base tree, not the working tree) the two
     helper-pair copies are byte-identical under the DECLARED normalization:
     every non-blank line of the home copy starts with exactly two extra
     spaces and the per-line dedent-by-2 reproduces the onboarding copy
     byte-for-byte (premise check — the fold would be falsified otherwise);
  b) the helper-pair block in the CURRENT apps/desktop/src/test-tree-walk.ts
     (minus the declared `export ` prefix transform on the two declaration
     lines) is byte-identical to the base onboarding copy (and hence to the
     dedented base home copy);
  c) zero residual local declarations: exactly one `function childNodes(` and
     one `function collectButtons(` exist under git tracking, both in
     test-tree-walk.ts;
  d) both test files import both symbols from "./test-tree-walk" and still
     carry exactly one `collectButtons(` and one `childNodes(` call site each,
     and their react import no longer carries the helpers' private imports
     (isElement/ReactNode have zero remaining uses).
Declared transform set (exhausts the diff, per state/notes/FIX-TEST-TREEWALK-DEDUPE-001.md):
  1. the home copy is dedented by exactly 2 spaces on every non-blank line;
  2. the two `function` declaration lines gain the `export ` prefix;
  the compared span is `function childNodes...` through the closing `}` of
  `collectButtons` inclusive of the single blank line between them; the prose
  comments above each copy are declaration-site context outside the span.
Negative control (in-memory, never on disk): a one-token body mutation
(`"button"` to `"pushbutton"`) must redden check (b) — reported as
`negcontrol OK/FAIL`.
"""

import hashlib
import subprocess
import sys

BASE = sys.argv[1]
ROOT = sys.argv[2] if len(sys.argv) > 2 else "/home/hunter/game-dev/LTS"
LIVE = "/home/hunter/game-dev/LTS"
OB = "apps/desktop/src/onboarding.test.tsx"
HM = "apps/desktop/src/home.test.tsx"
TW = "apps/desktop/src/test-tree-walk.ts"
NL = chr(10)


def sha(lines):
    return hashlib.sha256((NL.join(lines) + NL).encode("utf-8")).hexdigest()


def git_show(sha_, path):
    out = subprocess.run(
        ["git", "-C", LIVE, "show", f"{sha_}:{path}"],
        capture_output=True, text=True, check=True).stdout
    return out


def span(lines, indent):
    """Extract the helper-pair span (declarations + inner blank line).

    indent is the nesting indent of the declarations ('' or two spaces).
    Closing braces are matched at the declaration indent; the blank line
    between the two declarations is asserted, not assumed."""
    decl = indent + "function childNodes(el: ReactElement): ReactNode[] {"
    decl2 = indent + "function collectButtons(node: ReactNode, out: ReactElement[] = []): ReactElement[] {"
    si = next(i for i, l in enumerate(lines) if l == decl)
    c1 = next(i for i in range(si + 1, len(lines)) if lines[i] == indent + "}")
    assert lines[c1 + 1] == "", "no blank line between the two declarations"
    assert lines[c1 + 2] == decl2, "second declaration not at expected place"
    c2 = next(i for i in range(c1 + 3, len(lines)) if lines[i] == indent + "}")
    return lines[si : c2 + 1]


def dedent2(lines):
    out = []
    for l in lines:
        if l == "":
            out.append("")
        else:
            assert l.startswith("  "), f"line lacks the 2-space nest: {l!r}"
            out.append(l[2:])
    return out


fails = []
ob_base = git_show(BASE, OB).split(NL)
hm_base = git_show(BASE, HM).split(NL)
ob_span = span(ob_base, "")
hm_span = dedent2(span(hm_base, "  "))
print(f"base spans: onboarding {len(ob_span)} lines sha256 {sha(ob_span)[:16]}, "
      f"home-dedented {len(hm_span)} lines sha256 {sha(hm_span)[:16]}")
if ob_span != hm_span:
    fails.append("a: base copies byte-DIFFERENT under the declared normalization — nothing to fold")

with open(ROOT + "/" + TW, encoding="utf-8") as f:
    tw = f.read().split(NL)
tip_span = span([l[len("export "):] if l.startswith("export function") else l for l in tw], "")
print(f"tip module span: {len(tip_span)} lines, export-stripped sha256 {sha(tip_span)[:16]}")
if tip_span != ob_span:
    fails.append("b: tip module span NOT byte-identical to the base onboarding copy")


def ripgrep(pattern):
    # Source-code domain only: state/evidence/** logs QUOTE the helper tokens
    # as immutable provenance records (deep-measure.txt etc.) and are not
    # declarations — the banked S1 census used the same source-domain scope.
    out = subprocess.run(
        ["git", "-C", ROOT, "grep", "-n", "-F", pattern, "--",
         "apps", "packages", "data-server"],
        capture_output=True, text=True)
    return [l for l in out.stdout.split(NL) if l.strip()]


for fn in ("function childNodes(", "function collectButtons("):
    decls = ripgrep(fn)
    tw_decls = [d for d in decls if d.split(":")[0].endswith("test-tree-walk.ts")]
    if len(decls) != 1 or len(tw_decls) != 1:
        fails.append(f"c: residual declarations for {fn!r}: {decls}")

for path in (OB, HM):
    text = open(ROOT + "/" + path, encoding="utf-8").read()
    flat = " ".join(text.split())
    if 'import { childNodes, collectButtons } from "./test-tree-walk";' not in flat:
        fails.append(f"d1: {path} does not import both helpers from ./test-tree-walk")
    if text.count("collectButtons(") != 1 or text.count("childNodes(") != 1:
        fails.append(f"d2: {path} call sites collectButtons( x"
                     f"{text.count('collectButtons(')} childNodes( x"
                     f"{text.count('childNodes(')} — expected 1 and 1")
    react_line = next(l for l in text.split(NL) if l.startswith('import ') and '"react"' in l)
    if "isElement" in react_line or "ReactNode" in react_line:
        fails.append(f"d3: {path} react import still carries helpers' privates: {react_line!r}")

mut = [l.replace('"button"', '"pushbutton"') for l in tip_span]
neg = (mut != ob_span)
print(f"negcontrol {'OK' if neg else 'FAIL'}: one-token body mutation of the "
      f"module copy {'reddens' if neg else 'does NOT redden'} the byte check")

print(f"{'FAIL' if fails else 'PASS'} ({len(fails)} problem(s))")
for f in fails:
    print(" -", f)
sys.exit(1 if fails else 0)
