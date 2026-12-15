#!/usr/bin/env python3
"""CI step-inventory drift checker (FIX-CI-DRIFT-GUARD-001).

Both directions of CI drift plus a third shape (test files no enumeration
invokes) have been caught by hand three times over; review 2026-12-15 §3
measured the live recurrence. This checker makes every one of those shapes
a loud CI/local failure instead of a discovery months later:

  R1  every test file (scripts/test_*.py, scripts/test-*.sh, tools/test_*.py)
      must be invoked by the CI workflows AND by the local mirror ci.sh.
  R2  every repo-script invocation in .github/workflows must also run in
      scripts/ci.sh, unless it is allowlisted below as CI-only (reason required).
  R3  every repo-script invocation in scripts/ci.sh must run in CI.
  R4  ci.sh must build its venv from the python version pinned in the
      workflows (derived, never a second literal, never the host interpreter).
  R5  an allowlisted CI-only step that ends up running in both, or in neither,
      is a stale allow-list entry and must be removed.

Invocation identity normalizes the two equivalent wiring shapes
    python <dir>/<file>.py
    python -m unittest discover -s <dir> -p '<file>.py'
to the same id, so a mirror that picks the other shape is not drift.

Stdlib only, and deliberately regex/backslash free: the checker runs at the
very top of scripts/ci.sh and at the head of the CI python job, before any
dependencies exist, under any python3.
"""
from __future__ import annotations

import sys
from pathlib import Path

# Repo-file steps CI runs that scripts/ci.sh cannot mirror; every entry needs
# a reason, and R5 keeps the list honest (CI_ONLY_STEPS rot = checker red).
CI_ONLY_STEPS = {
    "scripts/smoke-desktop.sh": (
        "desktop-smoke needs xvfb plus a built tauri bundle; the local counterpart "
        "is scripts/launch-preview.sh with owner eyes, wired through desktop cards"
    ),
    "tools/sbom.py": (
        "SBOM artifact generation for the release bundle, not a test; no local consumer"
    ),
}

TEST_FILE_GLOBS = ("scripts/test_*.py", "scripts/test-*.sh", "tools/test_*.py")
DIRS = ("scripts", "tools")
SUFFIXES = (".py", ".sh")
# Characters that terminate a script path inside a command line.
_STOP = set(" \t\"'`;|&()<>=,")
_NAME_OK = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-")
# Words that, immediately before "-m venv", mean "built from the host interpreter".
_HOST_PY = ("python", "python3", "python3.10", "python3.11", "python3.12", "python3.13")


def _invocations_in_text(text: str) -> set:
    """Every scripts/<name> or tools/<name> path a command line invokes.

    Occurrence scan, not regex: find each '<dir>/' and read the filename that
    follows, keeping only plain .py/.sh names. Comment stripping happens in
    the callers so a prose mention of a path never counts as an invocation.
    """
    found = set()
    for line in text.splitlines():
        for directory in DIRS:
            marker = directory + "/"
            start = 0
            while True:
                i = line.find(marker, start)
                if i < 0:
                    break
                j = i + len(marker)
                while j < len(line) and line[j] in _NAME_OK:
                    j += 1
                name = line[i:j]  # includes the dir prefix
                tail = name.split("/", 1)[1]
                if tail and all(ch in _NAME_OK for ch in tail) and tail.endswith(SUFFIXES):
                    found.add(name)
                start = i + 1
    return found


def _discover_ids(text: str) -> set:
    """Ids contributed by `-m unittest discover -s <dir> -p '<pattern>'`."""
    ids = set()
    for line in text.splitlines():
        if "-m unittest discover" not in line:
            continue
        tokens = line.split()
        directory = pattern = None
        for k, token in enumerate(tokens):
            if token == "-s" and k + 1 < len(tokens):
                directory = tokens[k + 1]
            elif token == "-p" and k + 1 < len(tokens):
                pattern = tokens[k + 1].strip("'\"")
        if directory and pattern and pattern.endswith(SUFFIXES):
            ids.add(directory.rstrip("/") + "/" + pattern)
    return ids


def _ci_sh_text(path: Path) -> str:
    """The runnable text of ci.sh: full-line comments and `source` lines drop."""
    kept = []
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.split(maxsplit=1)[0] in ("source", "."):
            continue
        kept.append(line)
    return "\n".join(kept)


def _run_bodies(yml_text: str):
    """Command text of every `run:` step (inline or block scalar) in a workflow."""
    lines = yml_text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        body = None
        block = False
        if stripped.startswith("- run:"):
            body = stripped[len("- run:"):].strip()
        elif stripped.startswith("run:"):
            body = stripped[len("run:"):].strip()
        if body is not None:
            if body in ("|", "|-", "|+", ">", ">-", ">+"):
                block = True
            elif body:
                yield body
        if block:
            indent = len(line) - len(line.lstrip())
            i += 1
            collected = []
            while i < len(lines):
                nxt = lines[i]
                if nxt.strip() == "":
                    collected.append("")
                    i += 1
                    continue
                if len(nxt) - len(nxt.lstrip()) <= indent:
                    break
                if nxt.strip().startswith("#"):
                    i += 1
                    continue
                collected.append(nxt)
                i += 1
            yield "\n".join(collected)
            continue
        i += 1


def workflow_texts(workflows_dir: Path):
    return {p.name: p.read_text(encoding="utf-8") for p in sorted(workflows_dir.glob("*.yml"))}


def collect(workflows_dir: Path, ci_sh: Path):
    """The two invocation sets the rules compare."""
    yml_invocations = set()
    sh_invocations = set()
    for name, text in workflow_texts(workflows_dir).items():
        for body in _run_bodies(text):
            yml_invocations |= _invocations_in_text(body) | _discover_ids(body)
    sh_text = _ci_sh_text(ci_sh)
    sh_invocations |= _invocations_in_text(sh_text) | _discover_ids(sh_text)
    return yml_invocations, sh_invocations, sh_text


def find_test_files(root: Path):
    found = set()
    for pattern in TEST_FILE_GLOBS:
        for path in root.glob(pattern):
            if path.is_file():
                found.add(path.relative_to(root).as_posix())
    return found


def check(root: Path):
    """All findings; empty list means the inventories agree."""
    workflows_dir = root / ".github" / "workflows"
    ci_sh = root / "scripts" / "ci.sh"
    if not workflows_dir.is_dir() or not ci_sh.is_file():
        return ["layout: expected .github/workflows/ and scripts/ci.sh under the repo root"]

    yml_inv, sh_inv, sh_text = collect(workflows_dir, ci_sh)
    findings = []

    for rel in sorted(find_test_files(root)):
        if rel not in yml_inv:
            findings.append("R1 orphan: " + rel + " runs in no CI workflow")
        if rel not in sh_inv:
            findings.append("R1 orphan: " + rel + " runs in no local mirror scripts/ci.sh")

    for rel in sorted(yml_inv - sh_inv):
        if rel not in CI_ONLY_STEPS:
            findings.append("R2 drift: " + rel + " runs in CI but never in scripts/ci.sh")

    for rel in sorted(sh_inv - yml_inv):
        findings.append("R3 drift: " + rel + " runs in scripts/ci.sh but in no CI workflow")

    for rel, reason in sorted(CI_ONLY_STEPS.items()):
        if not reason.strip():
            findings.append("R5 allow-list: " + rel + " has no reason recorded")
        if rel in yml_inv and rel in sh_inv:
            findings.append("R5 allow-list stale: " + rel + " now runs in BOTH; drop the entry")
        if rel not in yml_inv:
            findings.append("R5 allow-list stale: " + rel + " runs in no CI workflow anymore")

    pins = []
    for text in workflow_texts(workflows_dir).values():
        for line in text.splitlines():
            stripped = line.strip()
            if stripped.startswith("python-version:"):
                value = stripped.split(":", 1)[1].strip().strip("'\"")
                if value:
                    pins.append(value)
    if not pins:
        findings.append("R4 pin: no python-version pin found in .github/workflows")
    marker = any("python-version:" in line and "ci.yml" in line for line in sh_text.splitlines())
    if not marker:
        findings.append(
            "R4 pin: scripts/ci.sh never derives its venv python from the workflows' "
            "python-version pin (needs one line reading both 'python-version:' and 'ci.yml')"
        )
    for line in sh_text.splitlines():
        tokens = line.split()
        for k, token in enumerate(tokens):
            if token == "venv" and k >= 2 and tokens[k - 1] == "-m" and tokens[k - 2] in _HOST_PY:
                findings.append(
                    "R4 pin: scripts/ci.sh builds a venv from the host interpreter "
                    "(python -m venv); use the workflows' pinned python instead"
                )
                break

    return findings


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    root = Path(argv[0]).resolve() if argv else Path(__file__).resolve().parents[1]
    findings = check(root)
    if findings:
        for finding in findings:
            print(finding)
        print("CI step inventory: " + str(len(findings)) + " drift finding(s)")
        return 1
    yml_inv, sh_inv, _ = collect(root / ".github" / "workflows", root / "scripts" / "ci.sh")
    tests = find_test_files(root)
    print(
        "CI step inventory: " + str(len(tests)) + " test files, "
        + str(len(yml_inv)) + " CI steps, " + str(len(sh_inv)) + " local steps; drift: 0"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
