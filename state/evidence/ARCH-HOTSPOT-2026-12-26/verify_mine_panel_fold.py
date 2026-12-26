#!/usr/bin/env python3
"""ARCH-HOTSPOT-2026-12-26 — proof runner for the MyWordsPanel stub fold.

    python3 state/evidence/ARCH-HOTSPOT-2026-12-26/verify_mine_panel_fold.py <base_sha> [repo_dir]

Exit 0 = fold proven: every base core line survives in the tip fixture default
block modulo strip (declared equivalence: the `draft,` shorthand maps to
`draft: emptyMineDraft,`), the noop-handler declaration census collapses 4->1,
all four call sites import the shared builder, per-file items arrays and
add-hint's stateful handler bodies survive verbatim, and the test-assertion
count per file is unchanged. Runs read git objects + [repo_dir] only; the live
tree is never mutated. A negative control (one tampered fixture default in a
scratch worktree) must flip this to exit 1.
"""
import re
import subprocess
import sys

BASE = sys.argv[1] if len(sys.argv) > 1 else None
REPO = sys.argv[2] if len(sys.argv) > 2 else "."
if not BASE:
    print("usage: verify_mine_panel_fold.py <base_sha> [repo_dir]")
    raise SystemExit(2)

CORE = "onStartNewReview: () => undefined"
FIX = "apps/desktop/src/mine-fixture.ts"
FILES = [f"apps/desktop/src/mywords-{n}.test.tsx" for n in ("undo", "feel", "add-compact", "add-hint")]

fails = []


def show(rev):
    return subprocess.run(["git", "-C", REPO, "show", rev], capture_output=True, text=True).stdout


def tip(rel):
    with open(f"{REPO}/{rel}" if REPO != "." else rel) as fh:
        return fh.read()


def check(name, ok, detail=""):
    print(("PASS" if ok else "FAIL"), name, detail)
    if not ok:
        fails.append(name)


# --- base core blocks -------------------------------------------------------
NOOPS = ["onDraftChange", "onAdd", "onRemove", "onGrade", "onReviewNow",
         "onStartNewReview", "onStartReview", "onReveal"]
base_src = {f: show(f"{BASE}:{f}") for f in FILES + [FIX]}


def core_lines(src):
    """Extract the shared stub core: the null trio plus draft plus every
    `handler: () => undefined,` line between them (sites.txt census: add-hint's
    superset block carries local stateful onDraftChange/onAdd + kanaInput —
    declared T5 overrides, survival asserted separately under (c))."""
    lines = src.splitlines()
    trio = [i for i, l in enumerate(lines) if l.strip() == "review: null,"]
    assert len(trio) == 1, src[:80]
    s = trio[0]
    end = [i for i, l in enumerate(lines[s:], s) if l.strip() == "onReveal: () => undefined,"][0]
    stub = re.compile(r"^(review|error|notice): null,$|^draft,$|^on\w+: \(\) => undefined,$")
    return [l.strip() for l in lines[s : end + 1] if stub.match(l.strip()) or l.strip() == "...over,"]


# --- tip fixture default block ----------------------------------------------
tfix = tip(FIX)
fstart = tfix.index("export const minePanelStubProps")
block = tfix[fstart:]
dbody = [l.strip() for l in block[: block.index("});")].splitlines() if l.strip()]
dset = set(dbody)

# (a) every base core line survives in the fixture defaults (declared mapping:
#     `draft,` -> `draft: emptyMineDraft,`; `...over,` is the wrapper tail, not core)
base_cores = {}
for f in FILES:
    core = core_lines(base_src[f])
    base_cores[f] = core
    missing = []
    for ln in core:
        if ln == "...over,":
            continue
        mapped = "draft: emptyMineDraft," if ln == "draft," else ln
        if mapped not in dset:
            missing.append(ln)
    check(f"(a) {f.split('/')[-1]}: {len(core)} core lines all survive in fixture defaults", not missing, str(missing))

# (b) census: the noop handler declares exactly once tree-wide (in the fixture)
hits = subprocess.run(
    ["git", "-C", REPO, "grep", "-l", CORE, "--", "apps/", "packages/", "data-server/"],
    capture_output=True, text=True).stdout.strip().splitlines()
check("(b) noop-handler declaration census == 1 file (mine-fixture.ts)", hits == [FIX], str(hits))
check("(b2) fixture carries all 8 noop handlers", all(f"{n}: () => undefined," in dset for n in NOOPS))

# (c) call sites: import + items arrays + add-hint stateful handlers verbatim
for f in FILES:
    t = tip(f)
    check(f"(c) {f.split('/')[-1]}: imports minePanelStubProps", "minePanelStubProps" in t)
    b_items = [l.strip() for l in base_src[f].splitlines() if "item({ id:" in l]
    t_items = [l.strip() for l in t.splitlines() if "item({ id:" in l]
    check(f"(c) {f.split('/')[-1]}: items item() lines verbatim ({len(b_items)})", b_items == t_items)
    if f.endswith("add-hint.test.tsx"):
        for keep in ["setDraft((d) => ({ ...d, [field]: value })),",
                     "addCalls += 1;", "setDraft(emptyDraft);", "kanaInput: kana === true,"]:
            check(f"(c) add-hint keeps `{keep[:28]}...`", keep in t)

# (d) zero test-assertion touches: expect( count identical base vs tip per file
for f in FILES:
    b, t = base_src[f].count("expect("), tip(f).count("expect(")
    check(f"(d) {f.split('/')[-1]}: expect( count base==tip ({b})", b == t)

print("RESULT:", "PROVEN (exit 0)" if not fails else f"{len(fails)} FAIL(S)")
raise SystemExit(0 if not fails else 1)
