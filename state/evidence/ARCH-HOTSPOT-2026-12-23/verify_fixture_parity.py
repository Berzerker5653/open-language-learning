#!/usr/bin/env python3
"""ARCH-HOTSPOT-2026-12-23 — committed proof: the OnboardingProps fixture fold
is exact. For each of the three test files, reconstruct the PRE-fold fixture
literal from git and prove it equals the new factory defaults merged with that
call site's overrides, key by key.

Checks per file:
  1. old literal key set == factory default keys union override keys
  2. every key NOT overridden: whitespace-normalized value text equals the
     factory default value text
  3. every overridden key: whitespace-normalized value text equals the value
     the call site passes as the override
Run from repo root: python3 state/evidence/ARCH-HOTSPOT-2026-12-23/verify_fixture_parity.py <pre-fold-sha>
"""
import re
import subprocess
import sys

BASE = sys.argv[1] if len(sys.argv) > 1 else "b27bb579"

FILES = {
    "apps/desktop/src/onboarding.test.tsx": "const base: OnboardingProps = {",
    "apps/desktop/src/onboard-feel.test.tsx": "const base: OnboardingProps = {",
    "apps/desktop/src/a11y.test.tsx": "const onboarding: OnboardingProps = {",
}
NEWCALL = "onboardingPropsFixture({"


def show(path):
    return subprocess.run(
        ["git", "show", f"{BASE}:{path}"], capture_output=True, text=True
    ).stdout


def brace_block(text, start):
    """Return the substring from the '{' at start through its match."""
    depth = 0
    for i in range(start, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[start : i + 1]
    raise ValueError("unbalanced braces")


def split_top(obj_text):
    """Split an object literal body into top-level 'key: value' chunks."""
    body = obj_text[1:-1]
    chunks = []
    depth = 0
    cur = ""
    for ch in body:
        if ch in "{[(":
            depth += 1
        elif ch in "}])":
            depth -= 1
        if ch == "," and depth == 0:
            if cur.strip():
                chunks.append(cur)
            cur = ""
        else:
            cur += ch
    if cur.strip():
        chunks.append(cur)
    out = {}
    for c in chunks:
        if c.strip().startswith("..."):
            continue  # the spread itself is not a key entry
        m = re.match(r"\s*([A-Za-z_][A-Za-z0-9_]*)\s*:\s*(.*)", c, re.S)
        if not m:
            raise ValueError("unparsed chunk: " + c[:60])
        out[m.group(1)] = re.sub(r"\s+", " ", m.group(2)).strip()
    return out


fixture_src = open("apps/desktop/src/onboarding-fixture.ts").read()
fi = fixture_src.index("return {")
defaults = split_top(brace_block(fixture_src, fixture_src.index("{", fi)))
print(f"factory defaults: {len(defaults)} keys (from apps/desktop/src/onboarding-fixture.ts)")

fails = 0
for path, marker in FILES.items():
    old = show(path)
    oi = old.index(marker) + len(marker) - 1
    old_keys = split_top(brace_block(old, oi))

    new = open(path).read()
    ci = new.index(NEWCALL) + len(NEWCALL) - 1
    over_keys = split_top(brace_block(new, ci))

    union = set(defaults) | set(over_keys)
    problems = []
    if set(old_keys) != union:
        problems.append(
            "key set differs: old-only=%s new-only=%s"
            % (sorted(set(old_keys) - union), sorted(union - set(old_keys)))
        )
    for k, v in old_keys.items():
        nv = over_keys.get(k, defaults.get(k))
        if nv is None:
            problems.append(f"{k}: absent in new fixture")
        elif nv != v:
            problems.append(f"{k}: VALUE DIFFERS\n    old: {v[:90]}\n    new: {nv[:90]}")
    if problems:
        fails += 1
        print("FAIL", path)
        for p in problems:
            print("  ", p)
    else:
        print(
            "PASS %s  %d old keys == %d defaults + %d overrides, values byte-equal after whitespace normalization"
            % (path, len(old_keys), len(defaults), len(over_keys))
        )

sys.exit(1 if fails else 0)
