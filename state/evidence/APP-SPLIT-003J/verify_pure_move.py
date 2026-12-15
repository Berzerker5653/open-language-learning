"""APP-SPLIT-003J pure-move proof (reproducible).

Usage: python3 state/evidence/APP-SPLIT-003J/verify_pure_move.py <base-sha>

For each of the seven moved story/reader handlers, compares the original body
in `git show <base-sha>:apps/desktop/src/App.tsx` against the body now in
apps/desktop/src/app/story-wiring.ts, ignoring only (a) the injected deps
destructure + its blank line, (b) the uniform 2-space dedent, (c) the
machine-rewritten call sites of calls that stay INSIDE the moved cluster
(`closeStoryWordCard(false)` -> `runCloseStoryWordCard(deps, false)`) and (d)
the `typeof X` -> `typeof deps.X` cast prefix on the two bundle members that
the bodies never read as values; no call argument and no value read is
touched. Also checks that every App.tsx wrapper left behind is a
one-line delegation, that no engine command string from the moved bodies
survived in App.tsx, and that the reader state/hooks all stayed in App.tsx.

Exit code 0 = pure move proven.
"""
import subprocess
import sys

NL = chr(10)
APP = "apps/desktop/src/App.tsx"
MOD = "apps/desktop/src/app/story-wiring.ts"

NAMES = [
    "openReading",
    "openStory",
    "playSentenceClip",
    "playStoryAudio",
    "openStoryWordCard",
    "playStoryWordAudio",
    "closeStoryWordCard",
]

CMDS = ["story_list", "story_view", "story_audio", "word_card", "story_word_audio"]

# Deps the moved bodies read ONLY inside `as typeof X` casts. They ARE
# destructured (@typescript-eslint/no-unused-vars counts a type-position
# reference as a use, checked against the repo's eslint.config.js), so the
# casts keep the original bytes and this normalization is a defensive no-op:
# if a future regeneration ever emitted `typeof deps.X` again, undoing the
# prefix keeps the comparison type-reference-only, never a value read.
TYPE_ONLY_CAST_KEYS = ["storyList", "storyActive"]

# state + hooks the slice must NOT have taken with it
STAYS = [
    "const [storyList, setStoryList] = useState",
    "const [storyActive, setStoryActive] = useState",
    "const [storyWord, setStoryWord] = useState",
    "const [storyError, setStoryError] = useState",
    "const storyWordGenRef = useRef",
    "const storyWordAudioRef = useRef",
    "const storyWordAnchorRef = useRef",
    "WORDCARD-OFFSCREEN-001: focus management",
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
        if l.startswith("  async function " + name + "(") or l.startswith("  function " + name + "("):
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
    start = "export "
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
    # drop the injected deps destructure (may span lines after prettier) + blank
    n = 0
    while not (body[n].strip().endswith("} = deps;") or body[n].strip() == "deps;"):
        n += 1
        if n > len(body):
            raise AssertionError("no deps destructure in " + run_name(name))
    body = body[n + 1 :]
    if body and body[0].strip() == "":
        body = body[1:]
    return body


def normalize_calls(lines):
    """Undo the mechanical intra-cluster call rewrite (name only, args kept)."""
    out = []
    for l in lines:
        for name in NAMES:
            l = l.replace(run_name(name) + "(deps, ", name + "(")
            l = l.replace(run_name(name) + "(deps)", name + "()")
        for k in TYPE_ONLY_CAST_KEYS:
            l = l.replace("typeof deps." + k, "typeof " + k)
        out.append(l)
    return out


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
    for name in NAMES:
        ob = carve_base_body(before, name)
        nb = normalize_calls(carve_mod_body(mod_lines, name))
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
        pat = NL + "  async function " + name + "(" 
        i = app_now.find(pat)
        if i < 0:
            i = app_now.find(NL + "  function " + name + "(")
            sync = True
        else:
            sync = False
        if i < 0:
            print("wrapper " + name + ": WRAPPER MISSING")
            ok = False
            continue
        seg = app_now[i : app_now.find("}", i)].split(NL)
        body = [l.strip() for l in seg[2:] if l.strip()]
        want = run_name(name) + "(storyWiringDeps"
        good = len(body) == 1 and body[0].startswith(("await " if not sync else "") + want)
        if not good:
            print("wrapper " + name + ": NOT A PURE DELEGATION " + repr(body))
            ok = False
        else:
            print("wrapper " + name + " -> " + body[0])

    leftovers = [c for c in CMDS if ('"' + c + '"') in app_now]
    print("engine cmds still inline in App.tsx: " + repr(leftovers))
    ok = ok and not leftovers

    missing = [s for s in STAYS if s not in app_now]
    print("reader state/hooks missing from App.tsx: " + repr(missing))
    ok = ok and not missing

    print("")
    print("RESULT: " + ("PURE MOVE PROVEN" if ok else "MISMATCH"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
