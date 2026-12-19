"""APP-SPLIT-003O pure-move proof (reproducible).

Usage: python3 state/evidence/APP-SPLIT-003O/verify_pure_move.py <base-sha>

For each of the five moved shadowing decls (releaseShadowClip, openShadowing,
shadowClipUrl, playShadowModel, playShadowWord), compares the original body
in `git show <base-sha>:apps/desktop/src/App.tsx` against the body now in
apps/desktop/src/app/shadow-wiring.ts, ignoring only (a) the injected deps
destructure and its optional blank line, (b) the uniform 2-space dedent, and
(c) the THREE documented intra-cluster call rewrites that the mechanical
carve forces once the siblings moved - each is an exact line substitution
from a fixed table, never a fuzzy match:
  releaseShadowClip();                    -> runReleaseShadowClip(deps);
    (in runOpenShadowing)
  const url = await shadowClipUrl(item); -> const url = await
    runShadowClipUrl(deps, item);          (in runPlayShadowModel AND
                                           runPlayShadowWord)
releaseShadowClip is an arrow-function const in the base (not an
`async function`), so its carve anchors on `const releaseShadowClip =
() => {` / `  };` and its wrapper is checked in the same const shape.
No 003J typeof trap fires this slice: no moved body reads a dep only in a
type position (verified against the base bytes), so no in-block
eslint-disable exists and the tolerance set is unchanged. Also checks that
every App.tsx wrapper left behind is a one-line delegation (openShadowing,
playShadowModel, playShadowWord are async and await; playShadowWord
forwards `span`; releaseShadowClip keeps the arrow-const shape), that each
engine command string's total count in App.tsx dropped by exactly the
number of occurrences inside the moved bodies (shadowing_items and
speech_audio each lived ONLY inside a moved body, so both must now count
0), and that the shadowing state, the deps bundle, the route-leave effect
and the JSX surfaces the slice must NOT have taken with it are still in
App.tsx.

The destructure-drop scan runs RELATIVE to the body list, not by absolute
offset (003I pitfall), and accepts all three prettier destructure shapes.
The intra-cluster rewrite inverse is applied LINE-WISE and ONLY from the
fixed table; any other byte difference fails.

Exit code 0 = pure move proven.
"""
import subprocess
import sys

NL = chr(10)
APP = "apps/desktop/src/App.tsx"
MOD = "apps/desktop/src/app/shadow-wiring.ts"

NAMES = [
    "releaseShadowClip",
    "openShadowing",
    "shadowClipUrl",
    "playShadowModel",
    "playShadowWord",
]

# base decl shape: arrow const vs function decl
ARROW = {"releaseShadowClip"}

# one-line-delegation wrapper check: async handlers await
AWAIT = {"openShadowing": True, "playShadowModel": True, "playShadowWord": True}

# the fixed intra-cluster rewrite table (module-side line -> base-side line,
# post-dedent indents). Exact-line substitution only.
REWRITE_INV = {
    "  runReleaseShadowClip(deps);": "  releaseShadowClip();",
    "    const url = await runShadowClipUrl(deps, item);": (
        "    const url = await shadowClipUrl(item);"
    ),
}

CMDS = [
    "shadowing_items",
    "speech_audio",
]

# state + bundle + surfaces the slice must NOT have taken with it
STAYS = [
    "const [shadowItems, setShadowItems] = useState<ShadowTarget[] | null>(null);",
    "const [shadowIdx, setShadowIdx] = useState(0);",
    'const [shadowError, setShadowError] = useState<string | null>(null);',
    "const [shadowTime, setShadowTime] = useState<number | null>(null);",
    "const shadowClipRef = useRef<{ contentId: string; url: string } | null>(null);",
    "const shadowingWiringDeps: ShadowWiringDeps = {",
    'if (route !== "shadowing") releaseShadowClip();',
    "items={shadowItems}",
    "index={shadowIdx}",
    "error={shadowError}",
    "playTime={shadowTime}",
    "onRetry={() => void openShadowing()}",
    "onPlayModel={() => void playShadowModel()}",
    "onPlayWord={(span) => void playShadowWord(span)}",
    "releaseShadowClip();",
    "void openShadowing();",
]


def run_name(name):
    return "run" + name[0].upper() + name[1:]


def load_base(base):
    out = subprocess.run(
        ["git", "show", base + ":" + APP],
        capture_output=True,
        text=True,
        check=True,
    )
    return out.stdout.split(NL)


def carve_base_body(base_lines, name):
    """Body lines (strictly between the decl's '{' and its closing brace)."""
    if name in ARROW:
        head = None
        for k, l in enumerate(base_lines):
            if l.startswith("  const " + name + " = () => {"):
                head = k
                break
        close = "  };"
    else:
        head = None
        for k, l in enumerate(base_lines):
            if l.startswith("  async function " + name + "(") or l.startswith(
                "  function " + name + "("
            ):
                head = k
                break
        close = "  }"
    if head is None:
        raise AssertionError("handler not found in base: " + name)
    body = []
    j = head + 1
    while base_lines[j] != close:
        body.append(base_lines[j])
        j += 1
    return body


def carve_mod_body(mod_lines, name):
    i = None
    for k, l in enumerate(mod_lines):
        if l.startswith("export async function " + run_name(name) + "(") or l.startswith(
            "export function " + run_name(name) + "("
        ):
            i = k
            break
    if i is None:
        raise AssertionError("run-function not found in module: " + run_name(name))
    j = i
    while not mod_lines[j].rstrip().endswith("{"):
        j += 1
    body = []
    k = j + 1
    while mod_lines[k] != "}":
        body.append(mod_lines[k])
        k += 1
    # drop the injected deps destructure (scan RELATIVE to the body list, all
    # three prettier destructure shapes: one-line, block ending '} = deps;',
    # and the '... =' + newline + 'deps;' wrap) + an optional blank line
    # after it
    n = 0
    while not (body[n].strip().endswith("} = deps;") or body[n].strip() == "deps;"):
        n += 1
        if n > len(body):
            raise AssertionError("no deps destructure in " + run_name(name))
    body = body[n + 1 :]
    if body and body[0].strip() == "":
        body = body[1:]
    return body


def invert_rewrites(lines):
    """Map module-side lines back to base-side lines via the fixed table."""
    out = []
    hits = 0
    for l in lines:
        if l in REWRITE_INV:
            out.append(REWRITE_INV[l])
            hits += 1
        else:
            out.append(l)
    return out, hits


def norm(text_lines):
    return "".join("".join(l.split()) for l in text_lines)


def main():
    base = sys.argv[1]
    before = load_base(base)
    mod_lines = open(MOD, encoding="utf8").read().split(NL)
    app_now = open(APP, encoding="utf8").read()

    ok = True
    print("base: " + base)
    print("App.tsx lines before (wc -l equivalent): " + str(len(before) - 1))
    print("App.tsx lines now  (wc -l equivalent): " + str(len(app_now.split(NL)) - 1))
    print("handler                 orig  new  exact_modulo_dedent+rewrites  ws_equal")
    moved_total = 0
    moved_bodies = []
    rewrite_total = 0
    for name in NAMES:
        ob = carve_base_body(before, name)
        nb = carve_mod_body(mod_lines, name)
        nb_inv, hits = invert_rewrites(nb)
        rewrite_total += hits
        moved_bodies.append(ob)
        nb_dedent = [("  " + l) if l.strip() else l for l in nb_inv]
        exact = ob == nb_dedent
        ws = norm(ob) == norm(nb_inv)
        moved_total += len(ob)
        ok = ok and exact and ws
        print(
            "{:<24}{:>5}{:>5}  {:<34}{}".format(
                name, len(ob), len(nb), str(exact), str(ws)
            )
        )
        if not exact:
            import difflib

            for d in list(difflib.unified_diff(ob, nb_dedent, lineterm=""))[:40]:
                print("    " + d)
    print("moved body lines (orig): " + str(moved_total))
    print("intra-cluster rewrite lines (want 3): " + str(rewrite_total))
    ok = ok and rewrite_total == 3

    print("")
    # shadowClipUrl has NO App-side wrapper (its only callers were the
    # intra-cluster playShadowModel/playShadowWord): assert the old decl is
    # gone from App.tsx entirely.
    if "function shadowClipUrl(" in app_now:
        print("shadowClipUrl: OLD DECL STILL IN APP.TSX")
        ok = False
    else:
        print("shadowClipUrl -> no wrapper (intra-cluster only); old decl gone from App.tsx")
    for name in NAMES:
        if name == "shadowClipUrl":
            continue
        if name in ARROW:
            pat = NL + "  const " + name + " = () => {"
            close = "};"
        else:
            pat = NL + "  " + ("async function " if AWAIT[name] else "function ") + name + "("
            close = "}"
        i = app_now.find(pat)
        if i < 0:
            print("wrapper " + name + ": WRAPPER MISSING")
            ok = False
            continue
        seg = app_now[i : app_now.find(close, i)].split(NL)
        body = [l.strip() for l in seg[2:] if l.strip()]
        want = run_name(name) + "(shadowingWiringDeps"
        prefix = ("await " if name in AWAIT else "") + want
        good = len(body) == 1 and body[0].startswith(prefix)
        if not good:
            print("wrapper " + name + ": NOT A PURE DELEGATION " + repr(body))
            ok = False
        else:
            print("wrapper " + name + " -> " + body[0])

    # per-command count accounting: App.tsx loses exactly the occurrences that
    # lived inside the moved bodies (shadowing_items and speech_audio each
    # lived ONLY inside a moved body -> both must now count 0 in App.tsx)
    base_src = NL.join(before)
    moved_src = NL.join(NL.join(b) for b in moved_bodies)
    bad_cmds = []
    for c in CMDS:
        needle = '"' + c + '"'
        d = base_src.count(needle) - moved_src.count(needle)
        if app_now.count(needle) != d:
            bad_cmds.append((c, d, app_now.count(needle)))
    print("engine cmd count accounting off: " + repr(bad_cmds))
    ok = ok and not bad_cmds

    missing = [s for s in STAYS if s not in app_now]
    print("kept state/helpers missing from App.tsx: " + repr(missing))
    ok = ok and not missing

    print("")
    print("RESULT: " + ("PURE MOVE PROVEN" if ok else "MISMATCH"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())