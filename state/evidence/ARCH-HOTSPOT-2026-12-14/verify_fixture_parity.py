#!/usr/bin/env python3
"""ARCH-HOTSPOT-2026-12-14 fixture-parity proof.

Usage: python3 verify_fixture_parity.py <base-sha>

Proves, from the bytes on disk and at <base-sha>, that the MineItem fixture
dedup moved a value-identical default object:

  1. the per-file `item()` builder was byte-identical across the four
     mywords-*.test.tsx copies at <base-sha> (one sha256 over all four);
  2. every default field of the shared builder in apps/desktop/src/
     mine-fixture.ts equals the per-file default, with source_citation the
     ONLY deliberate difference (the learner-copy audit scans the shared
     module; only *.test.* files are skipped);
  3. each test file still resolves `item` and its empty draft to the shared
     exports (call-site alias, zero call-site churn);
  4. no MineItem/MineDraft type import lingers unused in a test file.

exit 0 = proven.
"""

import hashlib
import re
import subprocess
import sys

REPO = "/home/hunter/game-dev/LTS"
TESTS = [
    "apps/desktop/src/mywords-undo.test.tsx",
    "apps/desktop/src/mywords-add-compact.test.tsx",
    "apps/desktop/src/mywords-add-hint.test.tsx",
    "apps/desktop/src/mywords-feel.test.tsx",
]
SHARED = "apps/desktop/src/mine-fixture.ts"
SIG = "function item(over: Partial<MineItem> & { id: string; due_at: string | null }): MineItem {"
FIELD_RE = re.compile(r'^\s{2,}([a-z_]+): ("[^"]*"|null),$', re.M)


def blob(path, sha):
    return subprocess.run(
        ["git", "show", f"{sha}:{path}"], cwd=REPO, capture_output=True, text=True, check=True
    ).stdout


def builder_of(text, path):
    i = text.index(SIG)
    j = text.index("\n}\n", i) + 3
    return text[i:j]


def defaults_of(body):
    return dict(FIELD_RE.findall(body.split("{", 1)[1].rsplit("...", 1)[0]))


def main():
    base = sys.argv[1]
    fails = []

    bodies = {}
    for t in TESTS:
        bodies[t] = builder_of(blob(t, base), t)
    shas = {t: hashlib.sha256(b.encode()).hexdigest()[:12] for t, b in bodies.items()}
    if len(set(shas.values())) != 1:
        fails.append(f"per-file builders NOT byte-identical at {base}: {shas}")
    print(f"[1] four per-file item() builders at {base}: sha256 {sorted(set(shas.values()))[0]} (x4)")

    shared_src = open(f"{REPO}/{SHARED}", encoding="utf-8").read()
    shared_body = shared_src[shared_src.index("export const mineItemFixture") :]
    shared = defaults_of(shared_body)
    old = defaults_of(list(bodies.values())[0])

    diffs = {k: (old.get(k), shared.get(k)) for k in set(old) | set(shared) if old.get(k) != shared.get(k)}
    missing = set(old) - set(shared)
    if missing:
        fails.append(f"shared builder lost fields: {missing}")
    if set(diffs) != {"source_citation"}:
        fails.append(f"unexpected field differences beyond source_citation: {diffs}")
    print(f"[2] shared defaults: {len(shared)} fields, identical to the per-file copy except")
    print(f"    source_citation: {diffs}")

    for t in TESTS:
        now = open(f"{REPO}/{t}", encoding="utf-8").read()
        if 'const item = mineItemFixture;' not in now or "emptyMineDraft;" not in now:
            fails.append(f"{t}: call-site alias to the shared exports missing")
        if re.search(r"(?<![A-Za-z])MineItem\b", re.sub(r"import[^\n]*\n", "", now)):
            fails.append(f"{t}: dangling MineItem reference outside imports")
        if SIG in now:
            fails.append(f"{t}: per-file builder still present")
    print(f"[3] all four test files alias the shared exports; no per-file builder remains")

    for t in TESTS:
        now = open(f"{REPO}/{t}", encoding="utf-8").read()
        for tok in ("MineItem", "MineDraft"):
            lines = [l for l in now.split("\n") if re.search(r"(?<![A-Za-z])" + tok + r"\b", l)]
            imp = [l for l in lines if l.strip().startswith("import") or l.strip().startswith("type ")]
            body = [l for l in lines if l not in imp and "./mine-fixture" not in l]
            if imp and not body:
                fails.append(f"{t}: {tok} imported but unused")
    print("[4] no unused MineItem/MineDraft type import in any test file")

    for f in fails:
        print("FAIL:", f)
    if fails:
        sys.exit(1)
    print("PROVEN: value-identical fixture move, one documented token change.")


main()
