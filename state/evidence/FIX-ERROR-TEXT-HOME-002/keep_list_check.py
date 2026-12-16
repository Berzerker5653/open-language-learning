#!/usr/bin/env python3
"""FIX-ERROR-TEXT-HOME-002 successor keep-list checker: the raw-engine-text gate.

Successor to `state/evidence/FIX-ERROR-TEXT-HOME-001/keep_list_check.py`, which is
immutable lane evidence and stays untouched. Two changes, both from
REVIEW-FIX-ERROR-TEXT-HOME-001:

  1. F-2: the gate greps a SECOND family - the `instanceof <Error>` shape that
     renders a caught `.message` raw - because three LAN-panel sites in
     `settings.tsx` rendered raw `e.message` to the learner while a
     `String(e)`-only instrument stayed green. Any new site in either family FAILs.
  2. F-4: the per-line label for the pack-absence note is corrected. That prose is
     the `PACK_ABSENCE_TOKENS` comment (the parent checker called it "the canonical
     home's own doc comment"); FIX-ERROR-TEXT-HOME-002 refreshed it to name
     `errorMessage`, not the IPC boundary, as the render path.

HARDEN-ERROR-TEXT-GATE-001 (REVIEW-FIX-ERROR-TEXT-HOME-002 finding F-1) closed the
three blind spots a reviewer measured in that version, each planted green in a
throwaway worktree:

  P5  the ternary-only family-B key (`instanceof Error ? `) missed the guard-clause
      shape `if (e instanceof Error) { setX(e.message); }`.
  P6  the literal `String(e)` grep was blind to any other catch variable name.
  P7  both scans were SETS of (path, trimmed line), so a duplicate of a pinned keep
      line deduped into the documented entry and the extra site vanished.

The hardened rules:

  Family A flags every flattened-text call site `String(<ident>)` where <ident> is
  the literal `e` (the shape this and the parent instrument have always pinned,
  prose keeps included) OR any catch variable of an ENCLOSING `catch (<ident>)`
  scope. Catch scopes are found by brace-matching from the catch header over the
  whitespace-flattened file - a conservative heuristic, not a parser: braces inside
  string/JSX literals can widen a scope, which can only ever add hits (fail-safe:
  a new hit must be documented or routed), never hide one. A property expression
  like `String((payload as { error: unknown }).error)` (the ipc.ts throw-time
  stringifies, OBS-1) is NOT a bare-ident call and stays invisible by design: those
  values are constructed app-side and rendered through `errorMessage`, so the home
  is downstream of them.

  Family B flags every `.message` read (word-bounded) that sits in the "statement
  region" of an `<expr> instanceof <Type>` occurrence: scanning forward from the
  occurrence over the flattened file until the first `;` at non-positive brace
  depth. That covers the ternary (`.message` before the `;`), the chained
  `e.message.slice(...)` and the guard clause (the `;` inside the `if` block sits at
  positive brace depth, so the region spans the whole block). A `.message` position
  is counted once no matter how many occurrences reach it; reported at the line of
  the read, like the version this replaced.

  Both families COUNT occurrences per (path, trimmed line) and every keep pins its
  expected count: found > pinned fails (new site, or a duplicate of a documented
  line), found < pinned fails (converted keep to prune or re-pin). The caughtMessage
  line pins 1, so a copy of it elsewhere in the same file goes red.

Every remaining raw site must match a pinned keep line below (path + trimmed
source line), and every pinned line must still exist at its pinned count - a new
raw site FAILs, and a keep that got converted FAILs so the list shrinks with the
work, never silently.

The self-check below runs on every invocation and pins each hardened shape:
P1/P2/P5-style samples plus wrapped and duplicate lines must be detected; the
routed `errorMessage(...)` shapes, the non-catch `String(<other>)` coercions and
the OBS-1 property-expression shape must not false-positive. A checker whose
pattern broke must FAIL, never report a false clean.

Exit 0 = clean. Run from anywhere: python3
state/evidence/FIX-ERROR-TEXT-HOME-002/keep_list_check.py
"""

import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

# ---------------------------------------------------------------- keep lists


def norm(text: str) -> str:
    """Prose punctuation drifts (the home's doc comment writes a real arrow and
    an em dash); comparisons care about the code, not the punctuation glyph.
    Built from code points so no non-ASCII literal rides through any transport."""
    for glyph in (chr(0x2192), chr(0x2190), chr(0x2794)):  # right/left/curly arrows
        text = text.replace(glyph, "->")
    for glyph in (chr(0x2014), chr(0x2013)):  # em/en dash
        text = text.replace(glyph, "-")
    return text


# (path, trimmed line) -> (pinned occurrences, why raw text is correct there).
# Family A: `String(e)` anywhere plus `String(<catch var>)` inside that catch
# scope (HARDEN-ERROR-TEXT-GATE-001: no longer only the literal `e`).
KEEPS_STRING_E = {
    (
        "apps/desktop/src/app/walkthrough.tsx",
        'await inv("smoke_ack", { note: `perf:asr-skipped:${String(e)}` });',
    ): (1, "engine telemetry note, never rendered to a learner"),
    (
        "apps/desktop/src/app/walkthrough.tsx",
        "note: `scenario-step:${scen.scenario_id}:error:${String(e)}`,",
    ): (1, "engine telemetry note, never rendered to a learner"),
    (
        "apps/desktop/src/app/walkthrough.tsx",
        'await inv("smoke_ack", { note: `walkthrough-error:${String(e)}` });',
    ): (1, "engine telemetry note, never rendered to a learner"),
    (
        "apps/desktop/src/app/serve-probe.ts",
        'if (alive && /pairing required/i.test(String(e))) setServeUnpaired(true);',
    ): (1, "control flow on the error text, not a message"),
    (
        "apps/desktop/src/history-screens.tsx",
        'record("boot", String(e));',
    ): (1, "dev-only capture-harness driver: record() feeds the capture script, not the app UI"),
    (
        "apps/desktop/src/mobile-screens.tsx",
        "error = String(e);",
    ): (
        1,
        "dev-only capture-harness driver: report() feeds the capture audit, not the app UI",
    ),
    (
        "apps/desktop/src/app/primitives.ts",
        "* of the raw `String(e)` a dead end used to print - a dead end with a way out",
    ): (
        1,
        "prose in the PACK_ABSENCE_TOKENS note (FIX-ERROR-TEXT-HOME-002 F-4 refresh: names "
        "`errorMessage` as the render path, keeps the D7 rationale)",
    ),
    (
        "apps/desktop/src/app/primitives.ts",
        "return e instanceof Error ? e.message : String(e);",
    ): (1, "inside caughtMessage, the normalizer the canonical home composes"),
    (
        "apps/desktop/src/app/primitives.ts",
        "* `String(e)` catch bodies each rendered a failure their own way, and several",
    ): (1, "prose in errorMessage's doc comment (records what the home replaced)"),
    (
        "apps/desktop/src/app/primitives.ts",
        "* Rules, in order: `Error` -> its message, anything else -> `String(e)` (what",
    ): (1, "prose in errorMessage's doc comment"),
    (
        "apps/desktop/src/speech-readiness.tsx",
        "* means its `String(e)` payloads are already learner-readable. */",
    ): (1, "prose in a doc comment, not code"),
}

# Family B: `.message` reads inside an `instanceof` statement region. Only the
# normalizer itself may read a caught Error's message (the LAN-panel ternaries
# and the settings/onboarding guard clauses were routed through errorMessage by
# FIX-ERROR-TEXT-HOME-002, so no keep is right for them).
KEEPS_MESSAGE_FAMILY = {
    (
        "apps/desktop/src/app/primitives.ts",
        "return e instanceof Error ? e.message : String(e);",
    ): (1, "inside caughtMessage, the one normalizer errorMessage composes"),
}

NEEDLES = (".test.", ".journey", "__tests__", "/journeys/")

# ----------------------------------------------------------- shared flatten


def _flatten(text: str):
    """Flatten whitespace across the whole file, keeping a map from each flat
    offset back to its 1-based source line, so a wrapped ternary or a split call
    matches and is still reported at the real line. Both families scan this
    representation (HARDEN-ERROR-TEXT-GATE-001 acceptance: share `_flatten`)."""
    flat_chars = []
    line_of = []
    for lineno, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if stripped:
            flat_chars.append(stripped)
            line_of.extend([lineno] * len(stripped))
        flat_chars.append(" ")
        line_of.append(lineno)
    return "".join(flat_chars), line_of


# ------------------------------------------------------------- family A
#
# `String(e)` (literal `e`, the shape both this and the parent instrument pin,
# prose keeps included) or `String(<catch var>)` inside that catch's scope.

_STRING_CALL = re.compile(r"String\(\s*([A-Za-z_$][\w$]*)\s*,?\s*\)")  # `,?`: a call split by prettier keeps its trailing comma once flattened
_CATCH_HEAD = re.compile(r"catch\s*\(\s*([A-Za-z_$][\w$]*)\s*\)")


def _catch_scopes(flat):
    """(var, open, close) for every `catch (var) { ... }`, brace-matched over the
    flattened text from the header's opening brace. Deliberately naive about
    braces inside string/JSX literals: desync can only widen a scope (a wider
    scope flags MORE sites, which the keep list must then document - fail-safe
    for a sentinel), and a catch header with no following brace yields no scope."""
    scopes = []
    for m in _CATCH_HEAD.finditer(flat):
        brace = flat.find("{", m.end())
        if brace < 0:
            continue
        depth = 0
        k = brace
        while k < len(flat):
            c = flat[k]
            if c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
                if depth == 0:
                    break
            k += 1
        scopes.append((m.group(1), brace, k))
    return scopes


def _string_e_lines(text: str):
    """One trimmed source line (the `String(` line) per family-A occurrence. Each
    call position is counted once even when both rules fire, so the existing
    `String(e)` keeps keep their pinned count of 1."""
    flat, line_of = _flatten(text)
    scopes = _catch_scopes(flat)
    source_lines = text.splitlines()
    hits = []
    for m in _STRING_CALL.finditer(flat):
        var, at = m.group(1), m.start()
        if var == "e" or any(v == var and s < at < e for v, s, e in scopes):
            hits.append(source_lines[line_of[at] - 1].strip())
    return hits


# ------------------------------------------------------------- family B
#
# Any word-bounded `.message` read inside the statement region of an
# `<expr> instanceof <Type>` occurrence - which covers the ternary, the chained
# `.message.slice(...)` and the non-ternary guard clause (P5) in one rule.

_INSTANCEOF = re.compile(
    r"[A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)*\s+instanceof\s+[A-Za-z_$][\w$]*"
    r"(?:\.[A-Za-z_$][\w$]*)*"
)


def _message_lines(text: str):
    """One trimmed source line (the `.message` line) per raw read claimed by an
    instanceof region; a position is claimed once, so nested instanceof regions
    cannot double-count it."""
    flat, line_of = _flatten(text)
    source_lines = text.splitlines()
    hits = []
    claimed = set()
    n = len(flat)
    for m in _INSTANCEOF.finditer(flat):
        depth = 0
        k = m.end()
        while k < n:
            if flat.startswith(".message", k) and k not in claimed:
                tail = flat[k + 8 : k + 9]
                if tail == "" or not (tail.isalnum() or tail in "_$"):  # word-bounded
                    claimed.add(k)
                    hits.append(source_lines[line_of[k] - 1].strip())
                    k += 8
                    continue
            c = flat[k]
            if c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
            elif c == ";" and depth <= 0:
                break
            k += 1
    return hits


# --------------------------------------------------------------- scanning


def _scan(pattern, lines_fn):
    """Enumerate non-test frontend files with the cheap grep, run one lines_fn
    over each, and COUNT occurrences per (path, trimmed line)."""
    out = subprocess.run(
        ["grep", "-rl", pattern, "apps/desktop/src", "packages",
         "--include=*.ts", "--include=*.tsx"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    ).stdout
    found = Counter()
    for path in out.splitlines():
        if any(nd in path for nd in NEEDLES):
            continue
        text = (ROOT / path).read_text(encoding="utf-8")
        found.update((path, norm(line)) for line in lines_fn(text))
    return found


def scan_string_e():
    return _scan("String(", _string_e_lines)


def scan_message_family():
    return _scan("instanceof", _message_lines)


# --------------------------------------------------------------- self-check


def _compare(found: Counter, keeps: dict):
    """(extra, stale) as (path, line, found_n, pinned_n). A keep pins a COUNT:
    found > pinned is an undocumented site or a duplicate of a documented line
    (P7); found < pinned is a stale or under-pinned keep."""
    extra, stale = [], []
    for key in sorted(set(found) | set(keeps)):
        n = found.get(key, 0)
        pin = keeps.get(key, (0, ""))[0]
        if n > pin:
            extra.append((key[0], key[1], n, pin))
        elif n < pin:
            stale.append((key[0], key[1], n, pin))
    return extra, stale


def self_check() -> str:
    """Prove both detectors still detect, including every shape the reviewer
    measured past the old gate. A broken pattern must FAIL, never report a false
    clean. Shapes are named for the gate_probes.py rows they mirror."""
    # --- family B must detect (P1, P2, P5, P7) ---
    raw = (
        "    } catch (e) {\n"
        '      setLanError(e instanceof Error ? e.message : "Could not refresh the PIN.");\n'
    )
    wrapped = (
        "    } catch (e) {\n"
        "      setLanError(\n"
        "        e instanceof Error\n"
        "          ? e.message\n"
        '          : "Could not refresh the PIN.",\n'
        "      );\n"
    )
    chained = (
        "    } catch (e) {\n"
        "      setLanError(\n"
        "        e instanceof Error ? e.message.slice(0, 60) : \"Could not refresh the PIN.\",\n"
        "      );\n"
    )
    guard = (
        "    } catch (e) {\n"
        "      if (e instanceof Error) {\n"
        "        setX(e.message);\n"
        "      }\n"
        "    }\n"
    )
    dup = (
        "function a(e) {\n"
        "  return e instanceof Error ? e.message : String(e);\n"
        "}\n"
        "function b(e) {\n"  # P7: a second copy of a pinned keep line
        "  return e instanceof Error ? e.message : String(e);\n"
        "}\n"
    )
    assert len(_message_lines(raw)) == 1, "self-check: flat raw site NOT detected"
    assert len(_message_lines(wrapped)) == 1, "self-check: wrapped raw site NOT detected"
    assert len(_message_lines(chained)) == 1, "self-check: chained .message NOT detected"
    assert len(_message_lines(guard)) == 1, "self-check: guard-clause .message NOT detected (P5)"
    assert len(_message_lines(dup)) == 2, "self-check: duplicate keep line NOT counted 2 (P7)"
    # --- family B must not false-positive ---
    routed = (
        "    } catch (e) {\n"
        '      setLanError(e instanceof Error ? errorMessage(e) : "Could not refresh the PIN.");\n'
    )
    routed_guard = (
        "    } catch (e) {\n"
        "      if (e instanceof Error) {\n"
        "        setX(errorMessage(e));\n"
        "      }\n"
        "    }\n"
    )
    throw_only = "    if (e instanceof Error) { throw e; }\n"
    assert _message_lines(routed) == [], "self-check: routed site falsely detected"
    assert _message_lines(routed_guard) == [], "self-check: routed guard falsely detected"
    assert _message_lines(throw_only) == [], "self-check: instanceof without .message falsely detected"
    # --- family A must detect (P6, P3-style split call, P7) ---
    lit_e = '    } catch (e) {\n      setX(String(e));\n    }\n'
    lit_err = '    } catch (err) {\n      setX(String(err));\n    }\n'
    split = "    } catch (e) {\n      setX(String(\n        e,\n      ));\n    }\n"
    dup_a = "function a(e) {\n  return String(e);\n}\nfunction b(e) {\n  return String(e);\n}\n"
    assert len(_string_e_lines(lit_e)) == 1, "self-check: literal String(e) NOT detected"
    assert len(_string_e_lines(lit_err)) == 1, "self-check: catch-var String(err) NOT detected (P6)"
    assert len(_string_e_lines(split)) == 1, "self-check: line-split String(e) NOT detected"
    assert len(_string_e_lines(dup_a)) == 2, "self-check: duplicate String(e) line NOT counted 2 (P7)"
    # --- family A must not false-positive ---
    other_ident = "  const x = { fill: 2 };\n  setStyle(String(x.fill));\n"
    uncaught_var = "  setX(String(err));\n"
    foreign_catch = '    } catch (outer) {\n      setX(String(err));\n    }\n'
    obs1_shape = "  throw new Error(String((payload as { error: unknown }).error));\n"
    routed_a = '    } catch (err) {\n      setX(errorMessage(err));\n    }\n'
    assert _string_e_lines(other_ident) == [], "self-check: non-catch String(<other>) falsely detected"
    assert _string_e_lines(uncaught_var) == [], "self-check: String(<ident>) outside any catch falsely detected"
    assert _string_e_lines(foreign_catch) == [], "self-check: String(<ident>) of a different catch var falsely detected"
    assert _string_e_lines(obs1_shape) == [], "self-check: OBS-1 property-expression shape falsely detected"
    assert _string_e_lines(routed_a) == [], "self-check: routed errorMessage(err) falsely detected"
    # --- the counting rule itself (P7) ---
    over = _compare(Counter({("p.ts", "x"): 2}), {("p.ts", "x"): (1, "why")})
    assert over[0] == [("p.ts", "x", 2, 1)] and not over[1], "self-check: duplicate beyond pinned count NOT flagged (P7)"
    under = _compare(Counter(), {("p.ts", "x"): (1, "why")})
    assert under[1] == [("p.ts", "x", 0, 1)], "self-check: stale keep NOT flagged"
    return (
        "self-check PASS (A: literal + catch-var + split + dup detected, routed/"
        "uncaught/OBS-1 not; B: flat + wrapped + chained + guard + dup detected, "
        "routed not; count rule enforced)"
    )


# ----------------------------------------------------------------------- main


def report(title, found: Counter, keeps: dict):
    print(
        f"{title}: {sum(found.values())} occurrence(s) in {len(found)} "
        f"distinct line(s), {sum(p for p, _ in keeps.values())} pinned"
    )
    for path, text in sorted(set(found) | set(keeps)):
        n = found.get((path, text), 0)
        pin, why = keeps.get((path, text), (0, "!! NOT DOCUMENTED"))
        if n:
            print(f"  {path}: keep {n}/{pin}: {why}\n      {text}")
    extra, stale = _compare(found, keeps)
    for path, text, n, pin in extra:
        kind = "undocumented raw site" if pin == 0 else f"duplicate of a pinned keep beyond its count (found {n}, pinned {pin})"
        print(f"FAIL {kind}: {path}: {text}")
    for path, text, n, pin in stale:
        print(f"FAIL stale keep (found {n}, pinned {pin} - converted or moved, prune or re-pin it): {path}: {text}")
    return extra, stale


def main() -> int:
    print(self_check())
    code_keeps = {(p, norm(t)): (c, w) for (p, t), (c, w) in KEEPS_STRING_E.items()}
    fam_keeps = {(p, norm(t)): (c, w) for (p, t), (c, w) in KEEPS_MESSAGE_FAMILY.items()}
    a_found = scan_string_e()
    b_found = scan_message_family()
    a_extra, a_stale = report(
        "family A - String(e) or String(<catch var>) in catch scope (non-test frontend code)",
        a_found,
        code_keeps,
    )
    b_extra, b_stale = report(
        "family B - `.message` reads in an `instanceof` statement region (non-test frontend code)",
        b_found,
        fam_keeps,
    )
    if a_extra or a_stale or b_extra or b_stale:
        return 1
    print(
        f"PASS: {sum(a_found.values())} + {sum(b_found.values())} occurrences, "
        "all within pinned keeps"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
