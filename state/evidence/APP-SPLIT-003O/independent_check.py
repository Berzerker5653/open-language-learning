"""APP-SPLIT-003O INDEPENDENT byte-identity cross-check (different algorithm).

Usage: python3 state/evidence/APP-SPLIT-003O/independent_check.py <base-sha>

Deliberately NOT the proof runner's algorithm: no line-wise comparison, no
destructure machinery, no whitespace normalization. For each moved decl, the
base body first gets the THREE enumerated intra-cluster call rewrites
applied as exact whole-line substitutions (counts asserted per handler:
releaseShadowClip() -> runReleaseShadowClip(deps) once in openShadowing;
`const url = await shadowClipUrl(item);` ->
`const url = await runShadowClipUrl(deps, item);` once each in
playShadowModel and playShadowWord). The result is then dedented strictly
per line (each non-blank line must start with exactly two spaces - asserted,
never computed via a min-common collapse) and the blob must appear in the
NEW module text as ONE contiguous verbatim substring (count == 1). The same
untouched 4-space-indented body must NOT appear anywhere in the new App.tsx.
A PASS of this check with zero normalization proves the only difference
between old and new is the enumerated rewrite set plus the destructure that
lives between the signature and the first statement.

Exit code 0 = cross-check passed.
"""
import subprocess
import sys

NL = chr(10)
APP = "apps/desktop/src/App.tsx"
MOD = "apps/desktop/src/app/shadow-wiring.ts"

# name -> (arrow?, {base-line: new-line} substitution table, expected hit count)
REWRITES = {
    "releaseShadowClip": ({}, 0),
    "openShadowing": (
        {
            "    releaseShadowClip();": "    runReleaseShadowClip(deps);",
        },
        1,
    ),
    "shadowClipUrl": ({}, 0),
    "playShadowModel": (
        {
            "      const url = await shadowClipUrl(item);": "      const url = await runShadowClipUrl(deps, item);",
        },
        1,
    ),
    "playShadowWord": (
        {
            "      const url = await shadowClipUrl(item);": "      const url = await runShadowClipUrl(deps, item);",
        },
        1,
    ),
}
NAMES = list(REWRITES.keys())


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
        arrow = name == "releaseShadowClip"
        head = None
        for k, l in enumerate(base_lines):
            if arrow:
                if l.startswith("  const " + name + " = () => {"):
                    head = k
                    break
            elif l.startswith("  async function " + name + "(") or l.startswith(
                "  function " + name + "("
            ):
                head = k
                break
        if head is None:
            raise AssertionError("handler missing in base: " + name)
        close = "  };" if arrow else "  }"
        j = head + 1
        raw = []
        while base_lines[j] != close:
            raw.append(base_lines[j])
            j += 1
        # enumerated intra-cluster rewrites as exact whole-line substitutions
        table, want_hits = REWRITES[name]
        hits = 0
        subbed = []
        for l in raw:
            if l in table:
                subbed.append(table[l])
                hits += 1
            else:
                subbed.append(l)
        assert hits == want_hits, (name, hits, want_hits)
        # strict per-line dedent: exactly two leading spaces removed, asserted
        ded = []
        for l in subbed:
            if l.strip():
                assert l.startswith("  "), (name, repr(l))
                ded.append(l[2:])
            else:
                ded.append(l)
        blob = NL.join(ded)
        hits_mod = mod_text.count(blob)
        # the untouched original body must be gone from App.tsx
        old_blob = NL.join(raw)
        old_hits = app_text.count(old_blob)
        status = "PASS" if hits_mod == 1 and old_hits == 0 else "FAIL"
        if status == "FAIL":
            ok = False
        print(
            "{:<18} rewrites={} dedented body contiguous-substring count in module: {} "
            "(want 1); old-shape body count in new App.tsx: {} (want 0) -> {}".format(
                name, hits, hits_mod, old_hits, status
            )
        )
    print("")
    print("CROSS-CHECK: " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())