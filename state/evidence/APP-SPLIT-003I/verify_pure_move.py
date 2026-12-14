"""APP-SPLIT-003I pure-move proof (reproducible).

Usage: python3 state/evidence/APP-SPLIT-003I/verify_pure_move.py <base-sha>

For each of the eight moved scenario handlers, compares the original body in
`git show <base-sha>:apps/desktop/src/App.tsx` against the body now in
apps/desktop/src/app/scenario-wiring.ts, ignoring only (a) the injected deps
destructure + its blank line and (b) the uniform 2-space dedent. Also checks
that every App.tsx wrapper left behind is a one-line delegation and that no
engine command string from the moved bodies survived in App.tsx.

Exit code 0 = pure move proven.
"""
import subprocess
import sys

NL = chr(10)
APP = "apps/desktop/src/App.tsx"
MOD = "apps/desktop/src/app/scenario-wiring.ts"

NAMES = [
    "openScenarios",
    "startScenario",
    "attemptScenario",
    "supportScenario",
    "recoveryScenario",
    "transferScenario",
    "transferAnswerScenario",
    "finishScenario",
]

CMDS = [
    "scenario_attempt",
    "scenario_start",
    "scenario_finish",
    "scenario_support",
    "scenario_recovery",
    "scenario_transfer",
    "scenario_transfer_answer",
    "scenario_list",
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


def carve_before(before, name):
    head = "  async function " + name + "("
    i = next(k for k, l in enumerate(before) if l.startswith(head))
    body = []
    j = i + 1
    while before[j] != "  }":
        body.append(before[j])
        j += 1
    return body


def carve_mod(mod_lines, name):
    start = "export async function " + run_name(name)
    i = next(k for k, l in enumerate(mod_lines) if l.startswith(start))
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
    for name in NAMES:
        ob = carve_before(before, name)
        nb = carve_mod(mod_lines, name)
        nb_dedent = [("  " + l) if l.strip() else l for l in nb]
        exact = ob == nb_dedent
        ws = norm(ob) == norm(nb)
        ok = ok and exact and ws
        print(
            "{:<24}{:>5}{:>5}  {:<20}{}".format(name, len(ob), len(nb), str(exact), str(ws))
        )
        if not exact:
            import difflib

            for d in list(difflib.unified_diff(ob, nb_dedent, lineterm=""))[:30]:
                print("    " + d)

    print("")
    wrappers = []
    for name in NAMES:
        pat = NL + "  async function " + name + "("
        i = app_now.find(pat)
        if i < 0:
            wrappers.append(name + ": WRAPPER MISSING")
            ok = False
            continue
        seg = app_now[i : app_now.find("}", i)].split(NL)
        body = [l.strip() for l in seg[2:] if l.strip()]
        if len(body) != 1 or not body[0].startswith("await " + run_name(name) + "(scenarioWiringDeps"):
            wrappers.append(name + ": NOT A PURE DELEGATION " + repr(body))
            ok = False
        else:
            wrappers.append(name + " -> " + body[0])
    for w in wrappers:
        print("wrapper " + w)

    leftovers = [c for c in CMDS if ('"' + c + '"') in app_now]
    print("engine cmds still inline in App.tsx: " + repr(leftovers))
    ok = ok and not leftovers
    print("")
    print("RESULT: " + ("PURE MOVE PROVEN" if ok else "MISMATCH"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
