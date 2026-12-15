#!/usr/bin/env python3
"""REVIEW-APP-SPLIT-003K independent byte-identity proof (reviewer-authored).

DIFFERENT ALGORITHM from the lane's verify_pure_move.py:

  lane runner                 | reviewer proof (this file)
  ----------------------------+------------------------------------------
  head-prefix scan, closer =  | REGION-LOCAL lexical state machine (line/block
  first exact "  }" line      | comments, ' , " strings, template literals
                              | incl. nested ${...}, regex literals) tokenizes
                              | each function region from its head line with a
                              | CLEAN lex state; the closer is wherever the
                              | machine's own relative brace depth returns 0,
                              | and the closer line is then asserted exact
  blind drop-until            | STRICT drop-region classifier: before the
  "} = deps;" line scan       | first moved statement only blanks, comment
                              | lines and ONE destructure in one of the three
                              | known prettier shapes; anything else = FAIL
  prepend "  " + list cmp     | per-line exact-indent assertion: orig starts
                              | with exactly 2 spaces of dedent, orig[2:] ==
                              | new byte-for-byte, indent delta asserted == 2,
                              | blank<->blank both directions; difflib residue
  hardcoded STAYS strings     | keeps-check DERIVED from the base file: every
                              | base useState/useRef binding that is a dep key
                              | must still be declared in App.tsx

Usage: python3 reviewer_proof_003K.py <base-sha>
Exit 0 = pure move proven by this independent pass.
"""
import difflib
import re
import subprocess
import sys

BASE = sys.argv[1] if len(sys.argv) > 1 else ""
if not re.fullmatch(r"[0-9a-f]{7,40}", BASE or ""):
    sys.exit("usage: reviewer_proof_003K.py <base-sha>")

APP = "apps/desktop/src/App.tsx"
MOD = "apps/desktop/src/app/settings-audio-wiring.ts"

NAMES = [
    "changeBudget", "setStressMode", "setGrammarLabelsSetting", "loadProfilePrefs",
    "openSettings", "refreshMicrophones", "refreshOutputs", "setMicSetting",
    "pickPlaybackSetting", "setRomajiSetting", "setKanaKeyboardSetting",
    "setExplainEnabledSetting", "setExplainEndpointSetting", "setExplainConsentSetting",
]
FAMILY15 = NAMES + ["pickMicrophoneSetting"]

fails = []

def check(label, ok, detail=""):
    print(f"  [{'OK ' if ok else 'FAIL'}] {label}" + (f"  {detail}" if detail else ""))
    if not ok:
        fails.append(label + (" " + detail if detail else ""))

def run_name(n):
    return "run" + n[0].upper() + n[1:]

# ------------------------------------------------------------------ tokenizer
SIG_BEFORE_REGEX = set("(,=:[!&|?{};")

def lex_closer(lines, head_idx, max_span=400):
    """Region-local lexical scan starting AT head_idx in clean state.
    Returns (open_line, close_line, alarm). Curly braces inside strings,
    comments, template-literal TEXT (not inside ${...}), and regex literals
    are ignored; ${...} contents ARE counted."""
    stack = [["code", 0]]     # code/expr frames carry relative brace depth
    opened = None
    depth_opened = False
    prev_sig = ""
    alarm = []
    li = head_idx
    end_limit = min(len(lines), head_idx + max_span)
    while li < end_limit:
        line = lines[li]
        i, n = 0, len(line)
        def cur():
            return stack[-1][0]
        while i < n:
            c = line[i]
            nxt = line[i + 1] if i + 1 < n else ""
            m = cur()
            if m == "line_c":
                break  # comment runs to end of line
            if m == "blk_c":
                j = line.find("*/", i)
                if j == -1:
                    break
                stack.pop(); i = j + 2; prev_sig = " "
                continue
            if m in ("s", "d"):
                q = "'" if m == "s" else '"'
                if c == "\\":
                    i += 2; continue
                if c == q:
                    stack.pop(); i += 1; prev_sig = q; continue
                i += 1; continue
            if m == "re":
                if c == "\\":
                    i += 2; continue
                if c == "[":
                    stack.append(["rech"]); i += 1; continue
                if c == "/":
                    stack.pop(); i += 1; prev_sig = "/"; continue
                i += 1; continue
            if m == "rech":
                if c == "\\":
                    i += 2; continue
                if c == "]":
                    stack.pop(); i += 1; continue
                i += 1; continue
            if m == "tmpl":
                if c == "\\":
                    i += 2; continue
                if c == "`":
                    stack.pop(); i += 1; prev_sig = "`"; continue
                if c == "$" and nxt == "{":
                    stack.append(["expr", 0]); i += 2; prev_sig = "{"; continue
                i += 1; continue
            # code / expr
            if c == "/" and nxt == "/":
                break  # line comment to EOL
            if c == "/" and nxt == "*":
                stack.append(["blk_c"]); i += 2; continue
            if c == "'":
                stack.append(["s"]); i += 1; continue
            if c == '"':
                stack.append(["d"]); i += 1; continue
            if c == "`":
                stack.append(["tmpl"]); i += 1; continue
            if c == "/" and (prev_sig in SIG_BEFORE_REGEX or prev_sig == ""):
                stack.append(["re"]); i += 1; continue
            if c == "{":
                stack[-1][1] += 1
                if not depth_opened and len(stack) == 1:
                    opened = li; depth_opened = True
                prev_sig = "{"; i += 1; continue
            if c == "}":
                if m == "expr" and stack[-1][1] == 0:
                    stack.pop(); prev_sig = "}"; i += 1; continue
                stack[-1][1] -= 1
                if stack[-1][1] < 0:
                    alarm.append(f"unbalanced close at line {li+1}")
                prev_sig = "}"; i += 1
                if depth_opened and stack[-1][1] == 0 and len(stack) == 1:
                    rest = line[i:].strip()
                    if rest != "":
                        alarm.append(f"closer line {li+1} has trailing code: {rest!r}")
                    return opened, li, alarm
                continue
            if not c.isspace():
                prev_sig = c
            i += 1
        if stack[-1][0] in ("line_c",):
            stack.pop()
        li += 1
    raise AssertionError(f"function at line {head_idx+1} did not close within {max_span} lines; alarm={alarm}")

def get_base_file(path):
    r = subprocess.run(["git", "show", f"{BASE}:{path}"], capture_output=True, text=True, check=True)
    return r.stdout

def find_head(lines, prefix):
    hits = [i for i, l in enumerate(lines) if l.startswith(prefix)]
    if len(hits) != 1:
        raise AssertionError(f"expected exactly one line starting {prefix!r}, got {len(hits)}")
    return hits[0]

def body_between(lines, head_idx):
    o, c, alarm = lex_closer(lines, head_idx)
    if alarm:
        raise AssertionError("lexical alarm: " + "; ".join(alarm))
    return lines[o + 1:c], lines[c], o

# ------------------------------------------------------------------ classifier
COMMENT_RE = re.compile(r"^\s*(//|/\*|\*|\*/)")
DEST_A = re.compile(r"^const \{[^{}]*\} = deps;$")
DEST_B_OPEN = re.compile(r"^const \{$")
DEST_B_CLOSE = re.compile(r"^\} = deps;$")
DEST_B_MID = re.compile(r"^\s+\w+,$")
DEST_C_OPEN = re.compile(r"^const \{[^{}]*\} =$")
DEST_C_CLOSE = re.compile(r"^\s+deps;$")

def classify_drop(body):
    """Classification runs on STRIPPED lines (the shape grammar is indent-
    agnostic); exact indentation is still asserted byte-wise afterwards by
    the per-line dedent-2 comparison."""
    dropped, names, shape, bad = [], [], None, []
    i, n = 0, len(body)
    while i < n and (body[i].strip() == "" or COMMENT_RE.match(body[i])):
        dropped.append("blank" if body[i].strip() == "" else "comment")
        i += 1
    if i >= n:
        raise AssertionError("drop region ate the whole body")
    first = body[i].strip()
    if DEST_A.match(first):
        shape = "A(one-line)"
        names = re.findall(r"\b\w+\b", first[first.index("{") + 1:first.index("}")])
        dropped.append("destructure"); i += 1
    elif DEST_B_OPEN.match(first):
        shape = "B(block)"
        dropped.append("destructure-open"); i += 1
        while i < n and DEST_B_MID.match(body[i]):
            names.append(body[i].strip()[:-1]); dropped.append("destructure-member"); i += 1
        if i >= n or not DEST_B_CLOSE.match(body[i].strip()):
            raise AssertionError("shape-B did not close '} = deps;'")
        dropped.append("destructure-close"); i += 1
    elif DEST_C_OPEN.match(first):
        shape = "C(wrapped '=deps')"
        names = re.findall(r"\b\w+\b", first[first.index("{") + 1:first.index("}")])
        dropped.append("destructure-open"); i += 1
        if i >= n or not DEST_C_CLOSE.match(body[i]):
            raise AssertionError("shape-C did not close 'deps;'")
        dropped.append("destructure-close"); i += 1
    else:
        raise AssertionError(f"unclassifiable drop-region opener: {body[i]!r}")
    if i < n and body[i].strip() == "":
        dropped.append("blank-after-destructure"); i += 1
    while i < n and (body[i].strip() == "" or COMMENT_RE.match(body[i])):
        bad.append(f"stray blank/comment AFTER destructure before statements: {body[i]!r}")
        i += 1
    return body[i:], dropped, names, shape, bad

# ------------------------------------------------------------------ run
print("=" * 78)
print("REVIEW-APP-SPLIT-003K — INDEPENDENT REVIEWER PROOF (different algorithm)")
print(f"base sha: {BASE}   (re-derived fresh at HEAD; lane runner NOT invoked)")
print("method: region-local lexical tokenizing + relative-depth closers +")
print("        strict drop-region classifier + per-line exact-indent dedent")
print("=" * 78)

base_src = get_base_file(APP)
now_src = open(APP, encoding="utf8").read()
mod_src = open(MOD, encoding="utf8").read()
base_lines = base_src.split("\n")
now_lines = now_src.split("\n")
mod_lines = mod_src.split("\n")

print("\n-- 0. carve sanity: closers found by lexical depth, then asserted exact --")

print("\n-- 1. per-handler byte-identity (strict classifier + per-line dedent) --")
totals = 0
handler_new = {}
for name in NAMES:
    hb = find_head(base_lines, f"  async function {name}(")
    ob, ocloser, _ = body_between(base_lines, hb)
    hm = find_head(mod_lines, f"export async function {run_name(name)}(")
    nb_raw, ncloser, _ = body_between(mod_lines, hm)
    handler_new[name] = nb_raw
    probs = []
    if ocloser != "  }":
        probs.append(f"base closer not exact '  }}': {ocloser!r}")
    if ncloser != "}":
        probs.append(f"module closer not exact '}}': {ncloser!r}")
    moved, dropped, names, shape, bad = classify_drop(nb_raw)
    if bad:
        probs += bad
    if len(ob) != len(moved):
        probs.append(f"LINE-COUNT orig {len(ob)} vs new-moved {len(moved)}")
    else:
        for k, (o, w) in enumerate(zip(ob, moved)):
            if o.strip() == "" or w.strip() == "":
                if (o.strip() == "") != (w.strip() == ""):
                    probs.append(f"line {k}: blankness differs {o!r} vs {w!r}")
                elif o != w:
                    probs.append(f"line {k}: blank bytes differ {o!r} vs {w!r}")
                continue
            if not o.startswith("  "):
                probs.append(f"line {k}: orig indent < 2: {o!r}")
            elif o[2:] != w:
                probs.append(f"line {k}: dedent-2 byte mismatch orig={o!r} new={w!r}")
            elif (len(o) - len(o.lstrip())) - (len(w) - len(w.lstrip())) != 2:
                probs.append(f"line {k}: indent delta != 2")
    iface_unused = names
    exact = not probs
    print(f"  {name:26s} orig={len(ob):3d} new-moved={len(moved):3d} EXACT={exact} "
          f"destructure={shape} dropped={len(dropped)}")
    if probs:
        for p in probs[:8]:
            print("      RESIDUE " + p)
        for d in list(difflib.unified_diff(ob, moved, lineterm=""))[:30]:
            print("      DIFF " + d)
        fails.append(f"byte-identity {name}")
    totals += len(ob)
print(f"  moved body lines (orig, reviewer count): {totals}")

print("\n-- 2. intra-cluster call-rewrite census (quote every old->new pair) --")
pat = re.compile(r"\b(" + "|".join(FAMILY15) + r")\(")
pairs = []
for name in NAMES:
    hb = find_head(base_lines, f"  async function {name}(")
    ob, _, oline = body_between(base_lines, hb)
    for off, ln in enumerate(ob):
        for m2 in pat.finditer(ln):
            pairs.append((name, oline + 2 + off, m2.group(1), ln.strip()))
if not pairs:
    print("  [OK ] ZERO intra-cluster call sites among the 14 base bodies => 0 "
          "old->new call rewrites mechanically forced, none shipped; the lane's "
          "'no intra-cluster calls' claim INDEPENDENTLY CONFIRMED")
else:
    for p in pairs:
        print(f"  QUOTE old App.tsx:{p[1]} in {p[0]} body -> callee {p[2]}: {p[3]}")
kept = [i + 1 for i, l in enumerate(now_lines) if "refreshMicrophones()" in l or "refreshOutputs()" in l]
print(f"  kept-side call sites of the moved wrappers (primeSettingsReads -> "
      f"refresh*): App.tsx lines {kept} (NOT rewritten: callees stay App-owned)")

print("\n-- 3. wrapper shape + argument mapping (same lexical carve) --")
for name in NAMES:
    hb = find_head(base_lines, f"  async function {name}(")
    ob, _, oline = body_between(base_lines, hb)
    sig = "\n".join(base_lines[hb:oline + 1])
    ps = sig[sig.index("(") + 1:sig.rindex(")")]
    params = [p.split(":")[0].strip().rstrip("?") for p in re.split(r",(?![^<>]*>)", ps) if p.strip()]
    hw = find_head(now_lines, f"  async function {name}(")
    wb, wc, _ = body_between(now_lines, hw)
    stmts = [l for l in wb if l.strip()]
    want = (f"await {run_name(name)}(settingsAudioWiringDeps"
            + "".join(f", {p}" for p in params) + ");")
    ok = len(stmts) == 1 and stmts[0].strip() == want and wc == "  }"
    check(f"wrapper {name} -> single delegation {want!r} (closer exact '  }}')", ok,
          "" if ok else repr(stmts) + " closer=" + repr(wc))

print("\n-- 4. keeps-check DERIVED from base (not hardcoded) --")
hooks = re.findall(r"const \[(\w+), (\w+)\] = useState", base_src)
refs = re.findall(r"const (\w+) = useRef", base_src)
iface = re.search(r"export interface SettingsAudioWiringDeps \{(.*?)\n\}", mod_src, re.S).group(1)
keys = set(re.findall(r"^  (\w+):", iface, re.M))
state_binds = {x for pair in hooks for x in pair} | set(refs)
overlap = sorted(keys & state_binds)

def decl_regex(b):
    if re.match(r"^set[A-Z]", b) and b not in refs:
        return rf"const \[\w+, {re.escape(b)}\] = useState"
    return rf"const \[{re.escape(b)}, \w+\] = useState|const {re.escape(b)} = useRef"

missing = [b for b in overlap if not re.search(decl_regex(b), now_src)]
check(f"all {len(overlap)} base useState/useRef bindings that became deps are still declared in App.tsx",
      not missing, f"missing={missing}")
print("     state/ref deps: " + ", ".join(overlap))
nonstate = sorted(keys - state_binds)
print("     function deps (App-owned, read as values): " + ", ".join(nonstate))
for extra in ["async function saveSetting<T>(", "function markSettingsSaved(",
              "async function primeSettingsReads(",
              "async function pickMicrophoneSetting(", '"set_microphone_device",']:
    check(f"kept inline in App.tsx: {extra!r}", extra in now_src)
# hooks the family uses but that are NOT deps (none should be missing)
print("     deps keys not matching any base state binding: "
      + ", ".join(sorted(keys - state_binds)))

print("\n-- 5. deps-bundle placement (003C TDZ) --")
bline = next(i for i, l in enumerate(now_lines)
             if l.startswith("  const settingsAudioWiringDeps: SettingsAudioWiringDeps = {"))
viol = []
for k in overlap:
    if re.match(r"^set[A-Z]", k) and k not in refs:
        pat = rf"  const \[\w+, {re.escape(k)}\] = useState"
    else:
        pat = rf"  const \[{re.escape(k)}, \w+\] = useState|  const {re.escape(k)} = useRef"
    d = next((i for i, l in enumerate(now_lines) if re.search(pat, l)), None)
    if d is None or d > bline:
        viol.append((k, d))
check("every state/ref dep declared ABOVE the bundle", not viol, f"violators={viol}")
below = []
for fn in nonstate:
    decl = [i for i, l in enumerate(now_lines)
            if re.match(rf"  (async )?function {re.escape(fn)}(<[^>]*>)?\(", l)]
    cd = [i for i, l in enumerate(now_lines) if l.startswith(f"  const {fn} =")]
    idx = (decl or cd or [None])[0]
    kind = "hoisted-function" if decl else "const"
    if idx is None:
        check(f"dep {fn} declared in App.tsx", False)
        continue
    if kind == "const" and idx > bline:
        below.append(fn)
    print(f"     {fn}: {kind}@App.tsx:{idx+1} ({'above' if idx < bline else 'BELOW'} bundle@{bline+1})")
check("every const-declared dep above the bundle (function decls hoist anyway)", not below,
      f"below={below}")
uses = [i + 1 for i, l in enumerate(now_lines) if "settingsAudioWiringDeps" in l]
hookctx = [u for u in uses if re.search(r"useEffect|useMemo|useCallback",
           "\n".join(now_lines[u - 3:u + 2]))]
print(f"     bundle built at App.tsx:{bline+1}; settingsAudioWiringDeps used on "
      f"{len(uses)} lines: {uses}")
check("no use in a hook-wiring context (no boot-path read of the bundle)",
      not hookctx, f"near hook calls: {hookctx}")

print("\n-- 6. 003J type-only-deps trap --")
check("no eslint-disable directive in settings-audio-wiring.ts", "eslint-disable" not in mod_src)
check("no 'typeof deps.' rewrite in settings-audio-wiring.ts", "typeof deps." not in mod_src)
d2 = subprocess.run(["git", "diff", BASE, "989c8493", "--", APP],
                    capture_output=True, text=True).stdout
check("no eslint-disable introduced into App.tsx by the code commit", "eslint-disable" not in d2)

print("\n-- 7. import-pruning claim --")
for tok in ["listMicrophones", "listOutputs"]:
    hits_now = [i + 1 for i, l in enumerate(now_lines) if re.search(rf"\b{tok}\b", l)]
    print(f"     '{tok}' current App.tsx lines: {hits_now or 'none'}")
ahits = [(i + 1, now_lines[i].strip()) for i in range(len(now_lines))
         if re.search(r"\bafter\b", now_lines[i])]
print("     'after' occurrences in App.tsx:")
for ln, txt in ahits:
    print(f"       {ln}: {txt[:72]}")
bad_after = [(ln, txt) for ln, txt in ahits
             if not (txt == "after," or "after" == "" or True)]
# manual classification printed above; assert only the machine-checkable part:
check("'after' has no call-site use left in App.tsx", not re.search(r"\bafter\s*[<(]", now_src))
check("module imports after/listMicrophones/listOutputs itself",
      all(t in mod_src for t in ["listMicrophones", "listOutputs", "after"]))

print("\n-- 8. family ranking re-measured at base (statement lines) --")
FAMS = {
    "settings/audio-device(15)": FAMILY15,
    "progress+writing": ["openProgress", "openWriting", "submitWriting", "showWritingHint"],
    "placement": ["openPlacement", "nextPlacement", "answerPlacement"],
    "kanji": ["openKanji", "startKanji", "chooseKanji", "nextKanji"],
    "shadowing": ["openShadowing", "shadowClipUrl", "playShadowModel", "playShadowWord"],
    "pack/catalog switchLearning": ["switchLearning"],
    "openMode": ["openMode"],
}
for fam, members in FAMS.items():
    tot_stmt, tot_all, per, miss = 0, 0, [], []
    for name in members:
        hits = [i for i, l in enumerate(base_lines)
                if l.startswith(f"  async function {name}(") or l.startswith(f"  function {name}(")]
        if len(hits) != 1:
            miss.append(name); continue
        ob, _, _ = body_between(base_lines, hits[0])
        stmt = sum(1 for l in ob if l.strip() and not COMMENT_RE.match(l))
        tot_stmt += stmt; tot_all += len(ob)
        per.append(f"{name}={stmt}/{len(ob)}")
    print(f"  {fam:32s} stmt={tot_stmt:4d}  all-body-lines={tot_all:4d}   {' '.join(per)}" +
          (f"  NOT-FOUND:{miss}" if miss else ""))
print("  (lane ranking counts ALL body lines incl comments/blank: settings/audio 113 > "
      "progress+writing 103 > placement 96 > pack/catalog 88 > kanji 76 > shadowing 49)")

print("\n-- 9. pickMicrophoneSetting exclusion claim (re-measured + live prettier probe) --")
pm = find_head(base_lines, "  async function pickMicrophoneSetting(")
ob, _, _ = body_between(base_lines, pm)
joined_body = ("await saveSetting<string | null>(\"set_microphone_device\", "
               "{ profileId, deviceId }, setMicDevice);")
at2 = "  " + joined_body
print(f"  body lines={len(ob)}; true joined single line = {len(joined_body)} chars "
      f"(at module indent {len(at2)})")
cand = (
    "export async function runPickMicrophoneSetting(\n"
    "  deps: SettingsAudioWiringDeps,\n"
    "  deviceId: string | null,\n"
    "): Promise<void> {\n"
    "  const { profileId, saveSetting, setMicDevice } = deps;\n"
    "\n"
    + "\n".join(l[2:] for l in ob) + "\n"
    "}\n"
)
p = subprocess.run(
    ["npx", "prettier", "--stdin-filepath", "probe.ts"],
    input="import { SettingsAudioWiringDeps } from \"./x\";\n" + cand,
    capture_output=True, text=True, cwd="apps/desktop")
formatted = p.stdout.split("\n", 1)[1]  # drop the probe import line
if formatted.rstrip("\n") != cand.rstrip("\n"):
    print("  [OK ] live prettier REFORMATS the byte-identity dedent candidate "
          "(differs from the candidate) -> no prettier-stable byte-identical "
          "dedent exists for this body; the inline exclusion is JUSTIFIED:")
    for d in list(difflib.unified_diff(cand.split("\n"), formatted.split("\n"),
                                       lineterm=""))[:16]:
        print("      " + d)
else:
    check("prettier leaves the dedent candidate stable (=> exclusion NOT justified!)",
          False, "candidate was prettier-stable after all")
pw = find_head(now_lines, "  async function pickMicrophoneSetting(")
nb, _, _ = body_between(now_lines, pw)
check("pickMicrophoneSetting body byte-UNCHANGED in App.tsx (nothing touched there)",
      nb == ob, "")

print("\n-- 10. engine-command accounting (independent direction) --")
cmd_set = set()
for name in NAMES:
    mb, _, _ = body_between(mod_lines, find_head(mod_lines, f"export async function {run_name(name)}("))
    for l in mb:
        cmd_set.update(re.findall(r'"(\w+)"', l))
mismatch = False
for c in sorted(cmd_set):
    q = f'"{c}"'
    b, a = base_src.count(q), now_src.count(q)
    in_mod = 0
    for nm in NAMES:
        mmb, _, _ = body_between(mod_lines, find_head(mod_lines, f"export async function {run_name(nm)}("))
        in_mod += "\n".join(mmb).count(q)
    ok = b - a == in_mod
    mismatch = mismatch or not ok
    print(f"  {c:26s} App base={b} now={a} moved-out(module)={in_mod} -> {'OK' if ok else 'MISMATCH'}")
check("per-string count accounting: App.tsx lost EXACTLY the moved occurrences "
      "(every quoted token in a moved body; nothing leaked back inline)", not mismatch)

print()
if fails:
    print(f"RESULT: REVIEWER PROOF FAILED ({len(fails)} checks)")
    for f in fails:
        print("  - " + f)
    sys.exit(1)
print("RESULT: INDEPENDENT REVIEWER PROOF PASSED "
      "(14/14 byte-identical under strict classification; all side-checks green)")
