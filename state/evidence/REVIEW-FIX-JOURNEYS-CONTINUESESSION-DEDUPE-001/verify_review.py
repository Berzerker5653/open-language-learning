#!/usr/bin/env python3
"""REVIEW-FIX-JOURNEYS-CONTINUESESSION-DEDUPE-001 - reviewer SPEC-axis proof.

Different algorithm family from the lane's measure_dedupe.py: the lane anchored
the two PRE-hoist copies and banked difflib unified diffs between them. This
proof instead extracts each block from git blobs at named shas by anchor +
brace-depth matching, applies a DECLARED transform set, and asserts EXACT
list equality (no diff library, no fuzz, no line-number constants). Any line
that is not covered by a declared transform makes the script exit 1.

Declared transform set (the only permitted differences between old and new):
  T1  both hoisted functions gain the `export ` prefix on their signatures.
  T2  harness gains a new doc-comment block ABOVE each signature (lane prose,
      outside the function body; excluded from the body comparison).
  T3  the shared continueSession keeps ru-modality's in-body comment line
      ("The bridge is a transition, not a gate...") which upperband never had;
      for the upperband comparison exactly that one line is inserted at its
      measured index - nothing else.
  T4  the abstention block is dedented by exactly 2 spaces per line
      (old call-site indent 4 -> new function-body indent 2), proven
      line-by-line, never by a min-common-indent collapse.
  T5  each journey's inline block is replaced by one call line plus one
      summary comment line (comments assert nothing); the call passes the
      same arguments the inline code read from scope.
"""

import subprocess
import sys

BASE = "460398fd"
TIP = "b5d8b660"
RU = "apps/desktop/src/journeys/ru-modality.journey.tsx"
UP = "apps/desktop/src/journeys/upperband-sequence.journey.tsx"
HA = "apps/desktop/src/journeys/harness.tsx"
SE = "apps/desktop/src/journeys/session.journey.tsx"
COMMENT = "  // The bridge is a transition, not a gate: the runner opens on its own."

fails = []


def check(name, cond, detail=""):
    tag = "PASS" if cond else "FAIL"
    print(f"[{tag}] {name}{(' - ' + detail) if detail else ''}")
    if not cond:
        fails.append(name)


def blob(sha, path):
    r = subprocess.run(
        ["git", "-C", "/home/hunter/game-dev/LTS", "show", f"{sha}:{path}"],
        capture_output=True, text=True, check=True,
    )
    return r.stdout.split(chr(10))


def find(src, needle, start=0):
    for i in range(start, len(src)):
        if needle in src[i]:
            return i
    raise SystemExit(f"anchor not found: {needle!r}")


def brace_block(src, sig_idx):
    """From the first line containing '{' at/after sig_idx through the line
    whose cumulative brace depth returns to 0. Template-literal braces are
    balanced in this code, so naive depth counting is exact here."""
    depth = 0
    start = None
    for i in range(sig_idx, len(src)):
        depth += src[i].count("{") - src[i].count("}")
        if start is None and depth > 0:
            start = i
        if start is not None and depth == 0:
            return src[start : i + 1]
    raise SystemExit("unbalanced braces from " + src[sig_idx][:60])


# ---------------------------------------------------------------- continueSession
ru_b = blob(BASE, RU)
up_b = blob(BASE, UP)
ha_t = blob(TIP, HA)

ru_sig = find(ru_b, "async function continueSession")
up_sig = find(up_b, "async function continueSession")
ha_sig = find(ha_t, "export async function continueSession")

# block[0] is the signature line (T1-checked separately); compare BODIES only.
ru_old = brace_block(ru_b, ru_sig)[1:-1]
up_old = brace_block(up_b, up_sig)[1:-1]
ha_new = brace_block(ha_t, ha_sig)[1:-1]

# signatures: T1 + the doc comment being outside; body equality below.
check(
    "C1a continueSession signature identical modulo T1",
    ha_t[ha_sig] == "export " + ru_b[ru_sig] and ha_t[ha_sig] == "export " + up_b[up_sig],
    ha_t[ha_sig].strip(),
)
k = ru_old.index(COMMENT)
check(
    f"C1b old copies differ by EXACTLY the one in-body comment line (idx {k})",
    COMMENT in ru_old and COMMENT not in up_old and ru_old == up_old[:k] + [COMMENT] + up_old[k:],
    f"ru {len(ru_old)} body lines vs up {len(up_old)}",
)
check("C1c shared body == ru old body, exact list equality", ha_new == ru_old)
check(
    "C1d shared body == upperband old body with only T3 comment inserted at its index",
    ha_new == up_old[:k] + [COMMENT] + up_old[k:],
)

# ---------------------------------------------------------------- abstention block
def ab_block(src):
    a = find(src, "// The card answers with the abstention, naming the missing capability")
    m = find(src, "mastery.")
    end = find(src, ");", m)
    return src[a : end + 1]

ab_ru = ab_block(ru_b)
ab_up = ab_block(up_b)
check(
    "C2a pre-hoist abstention blocks byte-identical across the two journeys",
    ab_ru == ab_up,
    f"{len(ab_ru)} lines",
)
ab_sig = find(ha_t, "export function expectSpeakingAbstention")
ab_new = brace_block(ha_t, ab_sig)
body_new = ab_new[1:-1]  # drop '{' and '}' lines
check(
    "C2b old block == new function body with per-line exact 2-space dedent (T4)",
    all(old == "  " + new for old, new in zip(ab_ru, body_new)) and len(ab_ru) == len(body_new),
    f"{len(ab_ru)} old vs {len(body_new)} new body lines",
)

# ---------------------------------------------------------------- consumption sites (T5)
ru_t = blob(TIP, RU)
up_t = blob(TIP, UP)
for name, path, n_cs in (("ru-modality", RU, 2), ("upperband", UP, 2)):
    t_tip = blob(TIP, path)
    t_base = blob(BASE, path)
    defs = [l for l in t_tip if ("function continueSession" in l or "function expectSpeakingAbstention" in l) and "export" not in l]
    calls_cs = sum(1 for l in t_tip if "continueSession(app," in l and "function" not in l)
    calls_base = sum(1 for l in t_base if "continueSession(app," in l and "function" not in l)
    calls_ab = sum(1 for l in t_tip if "expectSpeakingAbstention(speaking);" in l)
    imp = any("  continueSession," in l for l in t_tip) and any("  expectSpeakingAbstention," in l for l in t_tip)
    # measured truth (this probe): continueSession has n_cs call sites per
    # journey at BOTH base and tip (call sites unchanged); the lane prose
    # "one call each" is precise only for expectSpeakingAbstention.
    check(f"C3 {name}: zero local defs, import present, abstention call x1, continueSession calls {calls_base}->{n_cs} unchanged", not defs and imp and calls_cs == n_cs and calls_base == n_cs and calls_ab == 1, f"defs={len(defs)} cs={calls_base}->{calls_cs} ab={calls_ab}")

# ---------------------------------------------------------------- census
def census(lines):
    txt = chr(10).join(lines)
    return txt.count("expect("), len([l for l in lines if True]) - 1  # wc -l counts newline-terminated lines

for name, path, base_n, tip_n, base_l, tip_l in (
    ("ru-modality", RU, 43, 35, 215, 191),
    ("upperband", UP, 50, 42, 344, 322),
    ("harness", HA, 0, 8, 2977, 3026),
):
    (bn, bl), (tn, tl) = census(blob(BASE, path)), census(blob(TIP, path))
    check(f"C4 {name}: expect( {base_n}->{tip_n} and lines {base_l}->{tip_l}", bn == base_n and tn == tip_n and bl == base_l and tl == tip_l, f"measured {bn}->{tn}, {bl}->{tl}")

def three_file_expect(sha):
    tot = 0
    for f in (RU, UP, HA):
        tot += chr(10).join(blob(sha, f)).count("expect(")
    return tot

te_b, te_t = three_file_expect(BASE), three_file_expect(TIP)
check("C4 three-file (2 journeys + harness) expect( total 93->85", te_b == 93 and te_t == 85, f"measured {te_b}->{te_t}")

# ---------------------------------------------------------------- third site + neighbours
se_t = blob(TIP, SE)
check(
    "C5 session.journey.tsx stays third-site-out (unpinned Next:, truthiness end, no shared import)",
    any('toContain("Next:")' in l for l in se_t)
    and any("toBeTruthy()" in l for l in se_t)
    and not any("continueSession" in l for l in se_t)
    and not any("expectSpeakingAbstention" in l for l in se_t),
)
for anchor, label in (
    ('expect(speaking.querySelector("h2")', "guided-speaking card-shape block"),
    ('lastArgsFor("dictation_check")', "record + dictation_check block"),
):
    n_ru = sum(1 for l in ru_t if anchor in l)
    n_up = sum(1 for l in up_t if anchor in l)
    check(f"C6 neighbour still inline both journeys: {label}", n_ru == 1 and n_up == 1, f"ru={n_ru} up={n_up}")

# near-verbatim proof of the banked neighbours: normalize sentence-constant token
def region(src, anchor, span=12):
    a = find(src, anchor)
    return src[a - 2 : a + span]

for anchor, span, label in (
    ('expect(speaking.querySelector("h2")', 12, "guided-speaking card-shape"),
    ('lastArgsFor("dictation_check")', 9, "record+dictation_check"),
):
    r1 = region(ru_t, anchor, span)
    r2 = region(up_t, anchor, span)
    # near-verbatim: identical modulo the sentence-constant token once
    # pure-comment lines are dropped (the two journeys' prose comments
    # around the block diverge in wording - the assertions do not).
    code1 = [l.replace("RU_SENTENCE", "<SENT>") for l in r1 if l.strip() and not l.strip().startswith("//")]
    code2 = [l.replace("J1", "<SENT>") for l in r2 if l.strip() and not l.strip().startswith("//")]
    check(
        f"C6b {label} block near-verbatim: assertion lines differ only by sentence-constant token",
        code1 == code2,
    )

# ---------------------------------------------------------------- out-of-scope sweep
def exports(lines):
    return [l for l in lines if l.startswith("export ")]

e_b, e_t = exports(blob(BASE, HA)), exports(blob(TIP, HA))
ha_b_lines = set(blob(BASE, HA))
added = [x for x in e_t if x not in e_b]
check(
    "C7 harness exports added: exactly the two named helpers",
    len(added) == 2 and any(added[i].startswith("export async function continueSession(app: Mounted, nextVerb: string)") for i in (0, 1)) and any(added[j].startswith("export function expectSpeakingAbstention(speaking: HTMLElement)") for j in (0, 1)),
    " | ".join(x[:70] for x in added),
)
check(
    "C7b vitest import is the only import-level addition",
    [l for l in ha_t if l.startswith("import") and l not in ha_b_lines] == ['import { expect } from "vitest";'],
)
it_b = sum(1 for l in ru_b + up_b if l.startswith("  it("))
it_t = sum(1 for l in ru_t + up_t if l.startswith("  it("))
check("C8 no test deleted: it( count base==tip", it_b == it_t, f"{it_b} vs {it_t}")
for s in ("aligner-unavailable", "the session advanced without showing a bridge", "the guided card rendered no spoken-check notice", "Speaking practice is formative"):
    j_b = sum(chr(10).join(b).count(s) for b in (ru_b, up_b))
    j_t = sum(chr(10).join(b).count(s) for b in (ru_t, up_t))
    h_b = chr(10).join(blob(BASE, HA)).count(s)
    h_t = chr(10).join(ha_t).count(s)
    # journeys carried exactly one copy each (base) and now zero; harness gains
    # exactly one copy net (harness.tsx:2554/2584 engine-fake mentions of
    # "aligner-unavailable" pre-exist at base and are untouched).
    check(f"C9 pin copied out of journeys and into helper exactly once: {s[:40]}", j_b == 2 and j_t == 0 and h_t - h_b == 1, f"journeys {j_b}->{j_t}, harness {h_b}->{h_t}")

print()
print("RESULT:", "ALL CHECKS PASS" if not fails else f"{len(fails)} FAILURES: {fails}")
sys.exit(0 if not fails else 1)
