#!/usr/bin/env python3
"""FIX-ERROR-TEXT-HOME-002 successor keep-list checker: the raw-engine-text gate.

Successor to `state/evidence/FIX-ERROR-TEXT-HOME-001/keep_list_check.py`, which is
immutable lane evidence and stays untouched. Two changes, both from
REVIEW-FIX-ERROR-TEXT-HOME-001:

  1. F-2: the gate now greps a SECOND family - `instanceof Error ? <x>.message :` -
     because three LAN-panel sites in `settings.tsx` rendered raw `e.message` to the
     learner while a `String(e)`-only instrument stayed green (the same shape the
     parent lane had converted one file over). Any new site in either family FAILs.
  2. F-4: the per-line label for the pack-absence note is corrected. That prose is
     the `PACK_ABSENCE_TOKENS` comment (the parent checker called it "the canonical
     home's own doc comment"); FIX-ERROR-TEXT-HOME-002 refreshed it to name
     `errorMessage`, not the IPC boundary, as the render path.

Every remaining raw site must match a pinned keep line below (path + trimmed
source line), and every pinned line must still exist - a new raw site FAILs, and a
keep that got converted FAILs so the list shrinks with the work, never silently.

The message-family scan flattens whitespace before matching, so a ternary prettier
wrapped across lines is still caught (the line-based `String(e)` grep cannot see a
wrapped line; it is kept line-based for parity with the parent instrument). The
self-check below proves the detector still detects - a checker whose pattern broke
must FAIL, never report a false clean.

Exit 0 = clean. Run from anywhere: python3
state/evidence/FIX-ERROR-TEXT-HOME-002/keep_list_check.py
"""

import subprocess
import sys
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


# (path, trimmed line) -> why raw text is correct there. Family A: the literal
# `String(e)` instrument inherited from FIX-ERROR-TEXT-HOME-001.
KEEPS_STRING_E = {
    (
        "apps/desktop/src/app/walkthrough.tsx",
        'await inv("smoke_ack", { note: `perf:asr-skipped:${String(e)}` });',
    ): "engine telemetry note, never rendered to a learner",
    (
        "apps/desktop/src/app/walkthrough.tsx",
        "note: `scenario-step:${scen.scenario_id}:error:${String(e)}`,",
    ): "engine telemetry note, never rendered to a learner",
    (
        "apps/desktop/src/app/walkthrough.tsx",
        'await inv("smoke_ack", { note: `walkthrough-error:${String(e)}` });',
    ): "engine telemetry note, never rendered to a learner",
    (
        "apps/desktop/src/app/serve-probe.ts",
        'if (alive && /pairing required/i.test(String(e))) setServeUnpaired(true);',
    ): "control flow on the error text, not a message",
    (
        "apps/desktop/src/history-screens.tsx",
        'record("boot", String(e));',
    ): "dev-only capture-harness driver: record() feeds the capture script, not the app UI",
    (
        "apps/desktop/src/mobile-screens.tsx",
        "error = String(e);",
    ): "dev-only capture-harness driver: report() feeds the capture audit, not the app UI",
    (
        "apps/desktop/src/app/primitives.ts",
        "* of the raw `String(e)` a dead end used to print - a dead end with a way out",
    ): "prose in the PACK_ABSENCE_TOKENS note (FIX-ERROR-TEXT-HOME-002 F-4 refresh: names "
    "`errorMessage` as the render path, keeps the D7 rationale)",
    (
        "apps/desktop/src/app/primitives.ts",
        "return e instanceof Error ? e.message : String(e);",
    ): "inside caughtMessage, the normalizer the canonical home composes",
    (
        "apps/desktop/src/app/primitives.ts",
        "* `String(e)` catch bodies each rendered a failure their own way, and several",
    ): "prose in errorMessage's doc comment (records what the home replaced)",
    (
        "apps/desktop/src/app/primitives.ts",
        "* Rules, in order: `Error` -> its message, anything else -> `String(e)` (what",
    ): "prose in errorMessage's doc comment",
    (
        "apps/desktop/src/speech-readiness.tsx",
        "* means its `String(e)` payloads are already learner-readable. */",
    ): "prose in a doc comment, not code",
}

# Family B: `instanceof Error ? <x>.message :` - the shape F-2 found in the
# LAN-access panel. Only the normalizer itself may read a caught Error's message.
KEEPS_MESSAGE_FAMILY = {
    (
        "apps/desktop/src/app/primitives.ts",
        "return e instanceof Error ? e.message : String(e);",
    ): "inside caughtMessage, the one normalizer errorMessage composes",
}

NEEDLES = (".test.", ".journey", "__tests__", "/journeys/")

# ------------------------------------------------------- message-family scan

KEY = "instanceof Error ? "


def _flatten(text: str):
    """Flatten whitespace across the whole file, keeping a map from each flat
    offset back to its 1-based source line, so a wrapped ternary matches and is
    still reported at the real line."""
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


def family_lines(path: str, text: str):
    """Yield the trimmed source line of every `instanceof Error ? <x>.message :`
    site. Matching runs on the whitespace-flattened file so a prettier-wrapped
    ternary counts; the reported line is the real source line for the keep list.
    Any true-branch that reads a `.message` counts, so a chained variant
    (`e.message.slice(0, 40)`) cannot dodge the gate."""
    flat, line_of = _flatten(text)
    source_lines = text.splitlines()
    hits = []
    start = 0
    while True:
        j = flat.find(KEY, start)
        if j < 0:
            return hits
        after = j + len(KEY)
        cut = [x for x in (flat.find(":", after), flat.find(";", after), after + 200) if x >= 0]
        branch = flat[after : min(cut)]
        if ".message" in branch:
            lineno = line_of[min(after + branch.index(".message"), len(line_of) - 1)]
            hits.append(source_lines[lineno - 1].strip())
        start = after


def scan_message_family():
    out = subprocess.run(
        [
            "grep",
            "-rl",
            "instanceof Error",
            "apps/desktop/src",
            "packages",
            "--include=*.ts",
            "--include=*.tsx",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    ).stdout
    found = set()
    for path in out.splitlines():
        if any(n in path for n in NEEDLES):
            continue
        text = (ROOT / path).read_text(encoding="utf-8")
        for line in family_lines(path, text):
            found.add((path, norm(line)))
    return found


# ------------------------------------------------------------- String(e) scan

def scan_string_e():
    out = subprocess.run(
        [
            "grep",
            "-rn",
            "String(e)",
            "apps/desktop/src",
            "packages",
            "--include=*.ts",
            "--include=*.tsx",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    ).stdout
    found = set()
    for line in out.splitlines():
        path, _, rest = line.partition(":")
        _, _, text = rest.partition(":")
        if any(n in path for n in NEEDLES):
            continue
        found.add((path, norm(text.strip())))
    return found


# --------------------------------------------------------------- self-check

def self_check() -> str:
    """Prove the family detector still detects. A broken pattern must FAIL."""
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
    routed = (
        "    } catch (e) {\n"
        '      setLanError(e instanceof Error ? errorMessage(e) : "Could not refresh the PIN.");\n'
    )
    chained = (
        "    } catch (e) {\n"
        "      setLanError(\n"
        "        e instanceof Error ? e.message.slice(0, 60) : \"Could not refresh the PIN.\",\n"
        "      );\n"
    )
    assert len(family_lines("x.tsx", raw)) == 1, "self-check: flat raw site NOT detected"
    assert len(family_lines("x.tsx", wrapped)) == 1, "self-check: wrapped raw site NOT detected"
    assert len(family_lines("x.tsx", chained)) == 1, "self-check: chained .message NOT detected"
    assert family_lines("x.tsx", routed) == [], "self-check: routed site falsely detected"
    return "self-check PASS (flat + wrapped + chained raw detected, routed shape not)"


# ----------------------------------------------------------------------- main

def report(title, found, keeps):
    print(f"{title}: {len(found)}")
    for path, text in sorted(found):
        why = keeps.get((path, text), "!! NOT DOCUMENTED")
        print(f"  {path}: {why}\n      {text}")
    extra = sorted(found - set(keeps))
    stale = sorted(set(keeps) - found)
    for path, text in extra:
        print(f"FAIL undocumented raw site: {path}: {text}")
    for path, text in stale:
        print(f"FAIL stale keep (already converted, prune it): {path}: {text}")
    return extra, stale


def main() -> int:
    print(self_check())
    code_keeps = {(p, norm(t)): w for (p, t), w in KEEPS_STRING_E.items()}
    fam_keeps = {(p, norm(t)): w for (p, t), w in KEEPS_MESSAGE_FAMILY.items()}
    a_extra, a_stale = report(
        "family A - literal String(e) sites (non-test frontend code)", scan_string_e(), code_keeps
    )
    b_extra, b_stale = report(
        "family B - `instanceof Error ? x.message :` sites (non-test frontend code)",
        scan_message_family(),
        fam_keeps,
    )
    if a_extra or a_stale or b_extra or b_stale:
        return 1
    print(f"PASS: {len(scan_string_e())} + {len(scan_message_family())} sites, all documented keeps")
    return 0


if __name__ == "__main__":
    sys.exit(main())
