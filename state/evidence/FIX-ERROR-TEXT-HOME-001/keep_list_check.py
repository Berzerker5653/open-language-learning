#!/usr/bin/env python3
"""FIX-ERROR-TEXT-HOME-001 kept checker: the raw-engine-text gate.

The card's acceptance is "grep shows zero set*Error(String(e))-style sites,
document any legitimate keep". This checker makes that greppable and durable:
every remaining `String(e)` in non-test frontend code must match one of the
pinned keep lines below (path + trimmed source line), and every pinned line
must still exist. A new raw site FAILs; a keep that got converted FAILs (the
list shrinks with the work, never silently).

Exit 0 = clean. Run from the repo root: python3
state/evidence/FIX-ERROR-TEXT-HOME-001/keep_list_check.py
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

# (path, trimmed line) -> why raw text is correct there
def norm(text: str) -> str:
    """Prose punctuation drifts (the home's doc comment writes a real arrow);
    comparisons care about the code, not the arrow glyph."""
    for arrow in ("\u2192", "\u2190", "\u2794"):
        text = text.replace(arrow, "->")
    return text


KEEPS = {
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
        "* Every route renders its failure through `String(e)`, so translating once at",
    ): "prose in the canonical home's own doc comment",
    (
        "apps/desktop/src/app/primitives.ts",
        "const message = e instanceof Error ? e.message : String(e);",
    ): "inside explainPackAbsence, the normalizer the canonical home composes",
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


def main() -> int:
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
    needles = (".test.", ".journey", "__tests__", "/journeys/")
    keeps = {(path, norm(text)): why for (path, text), why in KEEPS.items()}
    found = set()
    for line in out.splitlines():
        path, _, rest = line.partition(":")
        _, _, text = rest.partition(":")
        if any(n in path for n in needles):
            continue
        found.add((path, norm(text.strip())))

    print(f"remaining String(e) sites (non-test frontend code): {len(found)}")
    for path, text in sorted(found):
        why = keeps.get((path, text), "!! NOT DOCUMENTED")
        print(f"  {path}: {why}\n      {text}")

    extra = sorted(found - set(keeps))
    stale = sorted(set(keeps) - found)
    for path, text in extra:
        print(f"FAIL undocumented raw site: {path}: {text}")
    for path, text in stale:
        print(f"FAIL stale keep (already converted, prune it): {path}: {text}")
    if extra or stale:
        return 1
    print(f"PASS: {len(found)} sites, all documented keeps")
    return 0


if __name__ == "__main__":
    sys.exit(main())
