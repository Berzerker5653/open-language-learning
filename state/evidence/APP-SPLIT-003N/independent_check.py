"""APP-SPLIT-003N INDEPENDENT byte-identity cross-check (different algorithm).

Usage: python3 state/evidence/APP-SPLIT-003N/independent_check.py <base-sha>

Deliberately NOT the proof runner's algorithm: no line-wise comparison, no
destructure machinery, no whitespace normalization, and NO typeof-cast
rule. For each moved handler, the base body is dedented strictly per line
(each non-blank line must start with exactly two spaces - asserted, never
computed via a min-common collapse) and the result must appear in the NEW
module text as ONE contiguous verbatim substring (count == 1). The same
untouched 4-space-indented body must NOT appear anywhere in the new
App.tsx. A PASS of this check with zero normalization proves the bodies
kept the plain `typeof kanjiCards` casts byte-for-byte and that the only
difference between old and new is the destructure that lives between the
signature and the first statement.

Exit code 0 = cross-check passed.
"""
import subprocess
import sys

NL = chr(10)
APP = "apps/desktop/src/App.tsx"
MOD = "apps/desktop/src/app/kanji-wiring.ts"
NAMES = ["openKanji", "startKanji", "chooseKanji", "nextKanji"]


def main():
    base = sys.argv[1]
    base_src = subprocess.run(
        ["git", "show", base + ":" + APP], capture_output=True, text=True, check=True
    ).stdout
    base_lines = base_src.split(NL)
    mod_text = open(MOD, encoding="utf8").read()
    app_text = open(APP, encoding="utf8").read()

    ok = True
    for name in NAMES:
        head = None
        for k, l in enumerate(base_lines):
            if l.startswith("  async function " + name + "(") or l.startswith(
                "  function " + name + "("
            ):
                head = k
                break
        if head is None:
            raise AssertionError("handler missing in base: " + name)
        j = head + 1
        raw = []
        while base_lines[j] != "  }":
            raw.append(base_lines[j])
            j += 1
        # strict per-line dedent: exactly two leading spaces removed, asserted
        ded = []
        for l in raw:
            if l.strip():
                assert l.startswith("  "), (name, repr(l))
                ded.append(l[2:])
            else:
                ded.append(l)
        blob = NL.join(ded)
        hits = mod_text.count(blob)
        # the untouched original body must be gone from App.tsx
        old_blob = NL.join(raw)
        old_hits = app_text.count(old_blob)
        status = "PASS" if hits == 1 and old_hits == 0 else "FAIL"
        if status == "FAIL":
            ok = False
        print(
            "{:<14} dedented body contiguous-substring count in module: {} "
            "(want 1); old-shape body count in new App.tsx: {} (want 0) -> {}".format(
                name, hits, old_hits, status
            )
        )
    print("")
    print("CROSS-CHECK: " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
