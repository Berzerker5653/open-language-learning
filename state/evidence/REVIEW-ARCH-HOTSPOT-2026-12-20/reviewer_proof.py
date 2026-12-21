#!/usr/bin/env python3
"""REVIEW-ARCH-HOTSPOT-2026-12-20 reviewer proof — independent algorithm family.

The lane runner compared the moved blocks LINE-FOR-LINE (after de-indent).
This proof is a string/comment/regex-aware JS TOKENIZER: it lexes the base
journey blocks (git show 7a197fcb) and the hoisted harness bodies (7fdfac10)
into normalized token streams and asserts stream equality. Two documented
normalizations, nothing else:
  N1  sentence identifier mapping: RU_SENTENCE / J1 / sentence -> <S>
  N2  trailing comma immediately before a closing bracket ) ] } is dropped
      (pure prettier formatting artifact; JS-legal either way)
The prettier reflow of the hoisted `labels` map (3 lines -> 1) is therefore
INVISIBLE to this proof if and only if it is token-preserving — if the reflow
had changed any token, the streams would differ.

Blocks are located by raw-line anchors, then tokenized (the tokenizer does the
identity work; anchors only select regions). Exit 0 = every claim proven.
"""
import re
import subprocess
import sys

BASE = "7a197fcb"
CODE = "7fdfac10"
RU = "apps/desktop/src/journeys/ru-modality.journey.tsx"
UP = "apps/desktop/src/journeys/upperband-sequence.journey.tsx"
HA = "apps/desktop/src/journeys/harness.tsx"

fails = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ((" :: " + detail) if detail else ""))
    if not ok:
        fails.append(name)


def show(rev, path):
    return subprocess.run(
        ["git", "show", f"{rev}:{path}"],
        capture_output=True,
        text=True,
        check=True,
        cwd=REPO,
    ).stdout


# ---------------------------------------------------------------- tokenizer
def tokenize(src):
    """Yield (kind, value) tokens: 'code' (one token per punct/ident/number/
    string literal), 'comment'. Regex literals handled via slash-after-
    operator heuristic."""
    toks = []
    i, n = 0, len(src)
    prev_code = None
    while i < n:
        c = src[i]
        if c in " \t\r\n":
            i += 1
            continue
        if src.startswith("//", i):
            j = src.find("\n", i)
            toks.append(("comment", src[i:j if j >= 0 else n].rstrip()))
            i = j if j >= 0 else n
            continue
        if src.startswith("/*", i):
            j = src.find("*/", i + 2)
            toks.append(("comment", src[i : j + 2]))
            i = j + 2
            continue
        if c in "\"'`":
            j = i + 1
            while j < n:
                if src[j] == "\\":
                    j += 2
                    continue
                if src[j] == c:
                    break
                j += 1
            toks.append(("str", src[i : j + 1]))
            prev_code = src[i : j + 1]
            i = j + 1
            continue
        if c == "/":
            # regex literal iff previous meaningful token is not a value
            if prev_code is None or re.match(
                r"^(=|,|\(|\[|!|&|\||\?|:|;|\{|\}|return|typeof|in|of|new|case|&&|\|\||\+|\*|%)$",
                prev_code,
            ):
                j = i + 1
                in_class = False
                while j < n:
                    if src[j] == "\\":
                        j += 2
                        continue
                    if src[j] == "[":
                        in_class = True
                    elif src[j] == "]":
                        in_class = False
                    elif src[j] == "/" and not in_class:
                        break
                    j += 1
                k = j + 1
                while k < n and src[k].isalpha():
                    k += 1
                toks.append(("regex", src[i:k]))
                prev_code = src[i:k]
                i = k
                continue
        m = re.match(r"[A-Za-z_$][A-Za-z0-9_$]*", src[i:])
        if m:
            toks.append(("code", m.group(0)))
            prev_code = m.group(0)
            i += m.end()
            continue
        m = re.match(r"\d+(?:\.\d+)?", src[i:])
        if m:
            toks.append(("num", m.group(0)))
            prev_code = m.group(0)
            i += m.end()
            continue
        m = re.match(r"(\?\?|\?\.|\.\.\.|=>|===|!==|==|!=|&&|\|\||\?\?|\s)", src[i:])
        # multi-char punctuation table (order matters)
        for p3, p2 in ((None, None),):
            pass
        two = src[i : i + 2]
        three = src[i : i + 3]
        if three in ("...", "===", "!==", "**=", "&&=", "||="):
            toks.append(("code", three))
            prev_code = three
            i += 3
            continue
        if two in ("=>", "==", "!=", "&&", "||", "?.", "??", "+=", "-=", "**", "<=", ">="):
            toks.append(("code", two))
            prev_code = two
            i += 2
            continue
        toks.append(("code", c))
        prev_code = c
        i += 1
    return toks


CLOSE = {")", "]", "}"}


def norm(stream, ident_map):
    """code-only token values with N1 identifier mapping and N2 trailing-comma
    removal."""
    out = []
    for kind, val in stream:
        if kind == "comment":
            continue
        out.append(ident_map.get(val, val))
    # N2: drop ',' immediately before a closing bracket
    res = []
    for t in out:
        if t == "," and res and False:
            continue
        res.append(t)
    final = []
    for t in out:
        if t in CLOSE:
            # pop trailing commas before this close
            while final and final[-1] == ",":
                final.pop()
        final.append(t)
    return final


def comments(stream):
    return [v for k, v in stream if k == "comment"]


def lines_between(src, start_sub, end_sub):
    lines = src.splitlines()
    si = next(i for i, l in enumerate(lines) if start_sub in l)
    ei = next(i for i, l in enumerate(lines) if end_sub in l and i >= si)
    return "\n".join(lines[si : ei + 1]), si + 1, ei + 1


REPO = sys.argv[1]

ru_base = show(BASE, RU)
up_base = show(BASE, UP)
ha_code = show(CODE, HA)

IDENT = {"RU_SENTENCE": "<S>", "J1": "<S>", "sentence": "<S>"}

# ---------------------------------------------------------------- extraction
# block1 = card-shape: comment line 'The declared sentence, with' ... the
# no-score regex pin. block2 = dictation: 'Speak along for real' ... the
# wavFacts pin. Anchors are unique per file at the base.
B1S, B1E = "The declared sentence, with the pack", "not.toMatch"
B2S, B2E = "Speak along for real", "expect(wavFacts(attempt.wav_b64)"

ru_b1, s1, e1 = lines_between(ru_base, B1S, B1E)
ru_b2, s2, e2 = lines_between(ru_base, B2S, B2E)
up_b1, _, _ = lines_between(up_base, B1S, B1E)
up_b2, _, _ = lines_between(up_base, B2S, B2E)

# hoisted bodies: carve from the export line to the line after the body's
# closing brace at column 0 (functions are top-level; their closing '}' at 0).
def carve_fn(src, header):
    lines = src.splitlines()
    hi = next(i for i, l in enumerate(lines) if header in l)
    ci = next(i for i, l in enumerate(lines) if i > hi and l == "}")
    return "\n".join(lines[hi : ci + 1]), hi + 1, ci + 1


ha_h1, h1s, h1e = carve_fn(ha_code, "export function expectGuidedSpeakingCard(")
ha_h2, h2s, h2e = carve_fn(ha_code, "export async function expectRecordedDictationCheck(")

# body interior: drop signature (through the line ending '): void {' /
# '): Promise<void] {') and the final '}'
def interior(fn):
    lines = fn.splitlines()
    si = next(i for i, l in enumerate(lines) if l.rstrip().endswith("{"))
    return "\n".join(lines[si + 1 : len(lines) - 1])

ha_h1_body = interior(ha_h1)
ha_h2_body = interior(ha_h2)

# ---------------------------------------------------------------- claims
t_ru1 = tokenize(ru_b1)
t_up1 = tokenize(up_b1)
t_ru2 = tokenize(ru_b2)
t_up2 = tokenize(up_b2)
t_h1 = tokenize(ha_h1_body)
t_h2 = tokenize(ha_h2_body)

# A) cross-journey identity at base (the card's premise), token-level, comments included
n_ru1, n_up1 = norm(t_ru1, IDENT), norm(t_up1, IDENT)
check("block1 code token streams identical between journeys at base", n_ru1 == n_up1,
      f"{len(n_ru1)} tokens")
c_ru1, c_up1 = comments(t_ru1), comments(t_up1)
check("block1 comments identical between journeys at base", c_ru1 == c_up1,
      f"{len(c_ru1)} comment tokens")

c_ru2, c_up2 = comments(t_ru2), comments(t_up2)
check("block2 comment delta is the ONE recorded prose delta (not identical)",
      c_ru2 != c_up2 and c_ru2[0] == c_up2[0] and len(c_ru2) != len(c_up2),
      f"ru {len(c_ru2)} vs up {len(c_up2)} comment tokens")

# B) the move: harness bodies token-identical to the base blocks (modulo N1/N2)
check("expectGuidedSpeakingCard body == ru block1 (token-identity, N1+N2)",
      norm(t_h1, IDENT) == n_ru1, f"{len(norm(t_h1, IDENT))} vs {len(n_ru1)} tokens")
check("expectGuidedSpeakingCard body == upper block1 (token-identity, N1+N2)",
      norm(t_h1, IDENT) == n_up1)
check("expectRecordedDictationCheck body == ru block2 (token-identity, N1+N2)",
      norm(t_h2, IDENT) == norm(t_ru2, IDENT), f"{len(norm(t_h2, IDENT))} tokens")
check("expectRecordedDictationCheck body == upper block2 (token-identity, N1+N2)",
      norm(t_h2, IDENT) == norm(t_up2, IDENT))

# C) assertion strength: expect-token counts per helper (9 card-shape, 3 dictation)
ec = [v for k, v in t_h1 if k == "code" and v == "expect"]
check("card-shape helper carries exactly 9 expect tokens", len(ec) == 9, str(len(ec)))
ec2 = [v for k, v in t_h2 if k == "code" and v == "expect"]
check("dictation helper carries exactly 3 expect tokens", len(ec2) == 3, str(len(ec2)))

# D) parametrization honesty: the ONLY identifier mapped in the move is the
# sentence constant -> verify no other identifier differs between streams.
def raw_norm(stream):
    out = []
    for kind, val in stream:
        if kind != "comment":
            out.append(val)
    final = []
    for t in out:
        if t in CLOSE:
            while final and final[-1] == ",":
                final.pop()
        final.append(t)
    return final

def diff_ident(a, b):
    diffs = []
    for x, y in zip(a, b):
        if x != y:
            diffs.append((x, y))
    return diffs

d1 = diff_ident(raw_norm(t_ru1), raw_norm(t_h1))
d2 = diff_ident(raw_norm(t_up1), raw_norm(t_h1))
d3 = diff_ident(raw_norm(t_ru2), raw_norm(t_h2))
d4 = diff_ident(raw_norm(t_up2), raw_norm(t_h2))
allowed = {("RU_SENTENCE", "sentence"), ("J1", "sentence")}
check("raw identifier deltas limited to the recorded sentence->param mapping (block1)",
      set(d1) <= allowed and set(d2) <= allowed, f"ru:{d1} up:{d2}")
check("raw identifier deltas limited to the recorded sentence->param mapping (block2)",
      set(d3) <= allowed and set(d4) <= allowed, f"ru:{d3} up:{d4}")

# E) the pack pin is literally RU in the shared helper (measured, not assumed)
check("helper pins pack_id to RU identifier", "RU" in [v for k, v in t_h2 if k == "code"])

# F) comment fidelity of the shared sweep-finding-23 wording: equals ru base
# comment set exactly (dedent-invariant), i.e. the fuller wording was kept.
check("dictation helper keeps ru's sweep-finding-23 comment set",
      comments(t_h2) == c_ru2, f"{len(comments(t_h2))} comment tokens")

# G) no leftover local copies in the journeys: base anchors must be ABSENT at CODE
code_ru = show(CODE, RU)
code_up = show(CODE, UP)
check("no card-shape local copy left in ru-modality at CODE", "Say the sentence aloud" not in code_ru)
check("no card-shape local copy left in upperband at CODE", "Say the sentence aloud" not in code_up)
check("no local wavFacts pin left in ru-modality at CODE", "wavFacts" not in code_ru)
check("no local wavFacts pin left in upperband at CODE", "wavFacts" not in code_up)

print()
if fails:
    print(f"RESULT: {len(fails)} FAIL")
    sys.exit(1)
print("RESULT: ALL CLAIMS PROVEN (0 FAIL)")
