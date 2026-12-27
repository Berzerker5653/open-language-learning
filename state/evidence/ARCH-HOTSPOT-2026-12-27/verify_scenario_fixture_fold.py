#!/usr/bin/env python3
"""Prove the ARCH-HOTSPOT-2026-12-27 ScenarioPanelProps fixture fold.

Usage: python3 verify_scenario_fixture_fold.py <base-sha>
Reads the two base test objects from git and the tip files from the working tree.
Exit 0 means the 11-line inert core moved verbatim, both call-site-specific
scenarios/active sections survived, and every expect(...) line is unchanged.
"""
import subprocess
import sys
from pathlib import Path

REPO = Path("/home/hunter/game-dev/LTS")
BASE = sys.argv[1]
SCENARIO = "apps/desktop/src/scenario.test.tsx"
A11Y = "apps/desktop/src/a11y.test.tsx"
FIXTURE = "apps/desktop/src/scenario-test-fixture.ts"


def blob(path):
    return subprocess.run(
        ["git", "show", BASE + ":" + path],
        cwd=REPO,
        check=True,
        capture_output=True,
        text=True,
    ).stdout


def tip(path):
    return (REPO / path).read_text(encoding="utf-8")


def object_block(text, declaration, closing):
    lines = text.splitlines()
    start = next(i for i, line in enumerate(lines) if declaration in line)
    end = next(i for i in range(start + 1, len(lines)) if lines[i] == closing)
    return lines[start : end + 1]


def normalized(lines):
    return [line.strip() for line in lines if line.strip()]


def core_from_object(text, declaration):
    block = object_block(text, declaration, "};")
    start = next(i for i, line in enumerate(block) if line.strip() == "lastStep: null,")
    return normalized(block[start : start + 11])


def call_site_residue(text, declaration, closing):
    block = object_block(text, declaration, closing)
    residue = []
    for line in block:
        stripped = line.strip()
        if not stripped or stripped.startswith("const ") or stripped in ("};", "});"):
            continue
        residue.append(stripped)
    return residue


def expects(text):
    return [line.strip() for line in text.splitlines() if "expect(" in line]


scenario_base = blob(SCENARIO)
a11y_base = blob(A11Y)
scenario_tip = tip(SCENARIO)
a11y_tip = tip(A11Y)
fixture_tip = tip(FIXTURE)

scenario_core = core_from_object(scenario_base, "const base: ScenarioPanelProps = {")
a11y_core = core_from_object(a11y_base, "const scenario: ScenarioPanelProps = {")
assert scenario_core == a11y_core, "base inert cores differ"
assert len(scenario_core) == 11, "unexpected core length"

fixture_lines = fixture_tip.splitlines()
fixture_start = next(i for i, line in enumerate(fixture_lines) if line.strip() == "lastStep: null,")
fixture_core = normalized(fixture_lines[fixture_start : fixture_start + 11])
assert fixture_core == scenario_core, "tip fixture core is not a verbatim move"
print("PASS base cores identical; tip fixture contains the same 11 normalized lines")

scenario_residue = call_site_residue(
    scenario_tip, "const base = scenarioPanelStubProps({", "});"
)
a11y_residue = call_site_residue(
    a11y_tip, "const scenario = scenarioPanelStubProps({", "});"
)
scenario_base_residue = call_site_residue(
    scenario_base, "const base: ScenarioPanelProps = {", "};"
)
a11y_base_residue = call_site_residue(
    a11y_base, "const scenario: ScenarioPanelProps = {", "};"
)
# Remove the moved core from the base residues; all other lines must survive.
scenario_base_residue = [line for line in scenario_base_residue if line not in scenario_core]
a11y_base_residue = [line for line in a11y_base_residue if line not in a11y_core]
assert scenario_residue == scenario_base_residue, "scenario call-site content changed"
assert a11y_residue == a11y_base_residue, "a11y call-site content changed"
print("PASS both call-site scenarios/active sections are unchanged")

assert scenario_tip.count("scenarioPanelStubProps({") == 1
assert a11y_tip.count("scenarioPanelStubProps({") == 1
assert "lastStep: null," not in scenario_tip
assert "lastStep: null," not in a11y_tip
assert "onTransferAnswer: () => {}," not in scenario_tip
assert "onTransferAnswer: () => {}," not in a11y_tip
print("PASS exactly one shared-builder call site per test; no inert-core copies remain")

assert expects(scenario_base) == expects(scenario_tip)
assert expects(a11y_base) == expects(a11y_tip)
print("PASS every expect(...) line is byte-identical in both test files")
print("PROVEN: value-preserving two-file ScenarioPanelProps fixture fold")
