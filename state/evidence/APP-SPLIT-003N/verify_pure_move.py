"""APP-SPLIT-003N pure-move proof (reproducible).

Usage: python3 state/evidence/APP-SPLIT-003N/verify_pure_move.py <base-sha>

For each of the four moved kanji handlers (openKanji, startKanji,
chooseKanji, nextKanji), compares the original body in
`git show <base-sha>:apps/desktop/src/App.tsx` against the body now in
apps/desktop/src/app/kanji-wiring.ts, ignoring only (a) the injected deps
destructure and its optional blank line and (b) the uniform 2-space dedent.
This slice has no intra-cluster calls (openMode's and the JSX's call sites
hit the kept App-side wrappers), so NO call-rewrite tolerance exists in
this proof: every other byte of every body line must match. The one
003J-shape trap this slice hits: openKanji and nextKanji read kanjiCards
ONLY in the `as typeof kanjiCards` cast, so the specifier is destructured
in both with the cast kept plain and an eslint-disable-next-line riding
INSIDE the destructure block above the specifier - the directive sits
inside the proof's drop region, so bodies stay byte-identical and the
tolerance set never moves. Also checks that every App.tsx wrapper left
behind is a one-line delegation (all four handlers are async and await;
startKanji forwards `card`, chooseKanji forwards `index`), that each engine
command string's total count in App.tsx dropped by exactly the number of
occurrences inside the moved bodies, and that the kanji state, the deps
bundle and the JSX surfaces the slice must NOT have taken with it are
still in App.tsx.

The destructure-drop scan runs RELATIVE to the body list, not by absolute
offset (003I pitfall), and accepts all three prettier destructure shapes.

Exit code 0 = pure move proven.
"""
import subprocess
import sys

NL = chr(10)
APP = "apps/desktop/src/App.tsx"
MOD = "apps/desktop/src/app/kanji-wiring.ts"

NAMES = ["openKanji", "startKanji", "chooseKanji", "nextKanji"]

AWAIT = {"openKanji": True, "startKanji": True, "chooseKanji": True, "nextKanji": True}

CMDS = [
    "kanji_list",
    "practice_task",
    "practice_submit",
]

# state + bundle + surfaces the slice must NOT have taken with it
STAYS = [
    "const [kanjiCards, setKanjiCards] = useState<",
    "const [kanjiActive, setKanjiActive] = useState<(typeof kanjiCards)[number] | null>(null);",
    'const [kanjiStage, setKanjiStage] = useState<"meaning" | "reading" | null>(null);',
    "const [kanjiTask, setKanjiTask] = useState<PracticeTaskView | null>(null);",
    "const [kanjiGraded, setKanjiGraded] = useState(false);",
    "const [kanjiCorrect, setKanjiCorrect] = useState(false);",
    "const [kanjiCorrectChoice, setKanjiCorrectChoice] = useState(\"\");",
    "const [kanjiError, setKanjiError] = useState<string | null>(null);",
    "const [kanjiAvailable, setKanjiAvailable] = useState(true);",
    "const kanjiWiringDeps: KanjiWiringDeps = {",
    "void openKanji();",
    "onClick={() => void startKanji(c)}",
    "onChoose={(i) => void chooseKanji(i)}",
    "onNext={() => void nextKanji()}",
    "aria-label=\"Kanji\"",
    "const inv = useMemo(() => detectInvoke(), []);",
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
    """Body lines (strictly between the handler's '{' and its closing '}')."""
    head = None
    for k, l in enumerate(base_lines):
        if l.startswith("  async function " + name + "(") or l.startswith(
            "  function " + name + "("
        ):
            head = k
            break
    if head is None:
        raise AssertionError("handler not found in base: " + name)
    body = []
    j = head + 1
    while base_lines[j] != "  }":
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
    # and the '... =' + newline + 'deps;' wrap; the 003J in-block
    # eslint-disable directive sits inside the multi-line block and is
    # dropped with it) + an optional blank line after it
    n = 0
    while not (body[n].strip().endswith("} = deps;") or body[n].strip() == "deps;"):
        n += 1
        if n > len(body):
            raise AssertionError("no deps destructure in " + run_name(name))
    body = body[n + 1 :]
    if body and body[0].strip() == "":
        body = body[1:]
    return body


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
    print("handler                 orig  new  exact_modulo_dedent  ws_equal")
    moved_total = 0
    moved_bodies = []
    for name in NAMES:
        ob = carve_base_body(before, name)
        nb = carve_mod_body(mod_lines, name)
        moved_bodies.append(ob)
        nb_dedent = [("  " + l) if l.strip() else l for l in nb]
        exact = ob == nb_dedent
        ws = norm(ob) == norm(nb)
        moved_total += len(ob)
        ok = ok and exact and ws
        print(
            "{:<24}{:>5}{:>5}  {:<20}{}".format(name, len(ob), len(nb), str(exact), str(ws))
        )
        if not exact:
            import difflib

            for d in list(difflib.unified_diff(ob, nb_dedent, lineterm=""))[:40]:
                print("    " + d)
    print("moved body lines (orig): " + str(moved_total))

    print("")
    for name in NAMES:
        pat = NL + "  " + ("async function " if AWAIT[name] else "function ") + name + "("
        i = app_now.find(pat)
        if i < 0:
            print("wrapper " + name + ": WRAPPER MISSING")
            ok = False
            continue
        seg = app_now[i : app_now.find("}", i)].split(NL)
        body = [l.strip() for l in seg[2:] if l.strip()]
        want = run_name(name) + "(kanjiWiringDeps"
        prefix = ("await " if AWAIT[name] else "") + want
        good = len(body) == 1 and body[0].startswith(prefix)
        if not good:
            print("wrapper " + name + ": NOT A PURE DELEGATION " + repr(body))
            ok = False
        else:
            print("wrapper " + name + " -> " + body[0])

    # per-command count accounting: App.tsx loses exactly the occurrences that
    # lived inside the moved bodies (commands shared with kept code stay -
    # practice_task is used all over App.tsx and must still count the rest)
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
