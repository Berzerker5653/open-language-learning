#!/usr/bin/env python3
"""node_modules/.bin shim integrity guard (FIX-PNPM-BIN-SHIM-POISON-GUARD-001).

A lane that ran pnpm from a scratch worktree regenerated the shared untracked
node_modules/.bin cmd-shims with hardcoded ABSOLUTE targets under the scratch
path (measured incident: state/evidence/REVIEW-FIX-UX-SPEECH-PICKER-OPTION-ID-001/verdicts.md
OBS-1; the scratch dir was later deleted, so every later lane's `npx tsc` /
`npx vitest` died MODULE_NOT_FOUND with an error naming neither the cause nor
the guilty lane). CI can never see this class - CI checks out a clean tree, so
only the shared local tree can carry it. This guard makes the class loud and
cheap to diagnose:

    python3 tools/check-node-shims.py --root PATH

It walks every node_modules/.bin entry under ROOT, resolves the path each
shim actually invokes (the cmd-shim-target marker line, the quoted relative
target segments of the exec lines, bare absolute targets inside the script,
and symlink link targets), and exits 1 naming EVERY entry whose resolved
target lies outside ROOT or does not exist on disk. It exits 0 with the
scanned-shim count when clean. It never mutates anything and never silently
skips an entry: the summary reports how many .bin dirs and entries were
scanned and how many targets were checked, and an entry with no discoverable
target is itself a failure - an unparseable entry must never be waved
through. Repairing a reported shim is `pnpm install --frozen-lockfile` from
the repo root (the lockfile stays unchanged).

Stdlib only, deliberately regex/backslash free (same posture as
scripts/check_ci_step_inventory.py): it must run under any host python3,
before any dependency exists.
"""
from __future__ import annotations

import argparse
import os
import sys

# Characters that terminate an embedded-path token inside shim text. Built
# from chr() so this file carries no backslash escapes at all: write_file and
# JSON transports have damaged backslash sequences in committed scripts.
_STOP = set(
    " " + chr(9) + chr(10) + chr(13) + "'" + chr(34) + chr(96) + "|" + "&" +
    "(" + ")" + "<" + ">" + "=" + ";" + "," + "$" + "*" + "?" +
    "[" + "]" + "{" + "}" + chr(92) + ":"
)
JS_SUFFIXES = (".js", ".mjs", ".cjs")
NODE_MODULES_MARK = "/node_modules/"
MARKER = "# cmd-shim-target="


def _path_tokens(text):
    """Every embedded path-like token in shim text (regex-free scan).

    A token is a maximal run of non-stop characters starting at '/' or at a
    leading '../' / './' / '.'-dot segment run. Shell glob patterns (the
    shim header matches '*/node_modules/*' in a case statement) never reach
    the candidate filter because _is_candidate rejects tokens with a trailing
    separator or an empty segment.
    """
    tokens = []
    n = len(text)
    i = 0
    while i < n:
        ch = text[i]
        if ch == "/" or ch == ".":
            j = i
            while j < n and text[j] not in _STOP:
                j += 1
            tokens.append(text[i:j])
            i = j
        else:
            i += 1
    return tokens


def _is_candidate(tok):
    """True if this token declares an invokable target (vs prose/glob/env).

    Candidates are relative or absolute runs that reference node_modules or
    end in a JS suffix - the poison class always references a package payload
    inside node_modules. Globs and truncated header fragments are rejected:
    a trailing separator or a double separator is never a real shim target,
    and shebang/interpreter paths (/bin/sh, /usr/bin/env) reference neither
    node_modules nor a JS file.
    """
    if not tok or "*" in tok or "?" in tok:
        return False
    if tok.endswith("/") or tok.endswith(os.sep):
        return False
    if "//" in tok:
        return False
    return NODE_MODULES_MARK in tok or tok.endswith(JS_SUFFIXES)


def _candidate_tokens(text):
    """Ordered unique target tokens declared by shim script text."""
    found = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith(MARKER):
            found.append(stripped[len(MARKER):].strip())
    for tok in _path_tokens(text):
        if _is_candidate(tok):
            found.append(tok)
    seen = set()
    out = []
    for tok in found:
        if tok and tok not in seen:
            seen.add(tok)
            out.append(tok)
    return out


def _classify(root_real, bin_dir_real, tok):
    """Return (resolved_display, inside_root, exists) for one target token."""
    # A cmd-shim may attach the relative target straight onto the basedir
    # variable: "$basedir_abs"/../../../../eslint/bin/eslint.js. The token
    # scan then reads the concatenation slash in, giving "/../..". Nobody
    # writes a real absolute path beginning "/../" (normpath folds it to
    # "/"), so this shape is always basedir-relative; drop the leading slash.
    if tok == "/.." or tok.startswith("/.." + os.sep):
        tok = tok[1:]
    if tok.startswith("/"):
        joined = os.path.normpath(tok)
    else:
        joined = os.path.normpath(os.path.join(bin_dir_real, tok))
    if os.path.islink(joined) or os.path.exists(joined):
        resolved = os.path.realpath(joined)
    else:
        resolved = joined
    inside = resolved == root_real or resolved.startswith(root_real + os.sep)
    exists = os.path.exists(resolved)
    return resolved, inside, exists


def _check_entry(root_real, bin_dir_real, name):
    """Check one .bin entry. Returns (problem_lines, targets_checked)."""
    path = os.path.join(bin_dir_real, name)
    rel = os.path.relpath(path, root_real)
    problems = []
    checked = 0
    if os.path.islink(path):
        raw = os.readlink(path)
        tok = raw if raw.startswith("/") else os.path.normpath(os.path.join(bin_dir_real, raw))
        targets = [tok]
    else:
        try:
            with open(path, "r", encoding="utf-8", errors="strict") as handle:
                text = handle.read()
        except (OSError, UnicodeDecodeError) as err:
            return ["PROBLEM " + rel + ": unreadable entry (" + str(err) + "), refusing to skip it"], 0
        targets = _candidate_tokens(text)
    if not targets:
        return ["PROBLEM " + rel + ": no invokable target found in the entry, refusing to skip it"], 0
    for tok in targets:
        checked += 1
        resolved, inside, exists = _classify(root_real, bin_dir_real, tok)
        if not inside and not exists:
            problems.append("POISONED " + rel + ": target " + tok + " resolves to " + resolved +
                            " - OUTSIDE root and MISSING")
        elif not inside:
            problems.append("POISONED " + rel + ": target " + tok + " resolves to " + resolved +
                            " - OUTSIDE root " + root_real)
        elif not exists:
            problems.append("MISSING  " + rel + ": target " + tok + " resolves to " + resolved +
                            " - does not exist on disk")
    return problems, checked


def scan(root):
    """Scan every node_modules/.bin entry under root. Returns (problems, stats)."""
    root_real = os.path.realpath(root)
    if not os.path.isdir(root_real):
        raise SystemExit("root is not a directory: " + root_real)
    bin_dirs = 0
    entries = 0
    targets_checked = 0
    problems = []
    for dirpath, dirnames, filenames in os.walk(root_real, followlinks=False):
        # A symlinked .bin directory would hide its entries from this walk -
        # exactly the silent-skip shape this guard exists to refuse.
        for d in dirnames:
            if d == ".bin" and os.path.islink(os.path.join(dirpath, d)):
                problems.append("PROBLEM " + os.path.relpath(os.path.join(dirpath, d), root_real) +
                                ": .bin is a symlink; its entries cannot be verified by walking")
        if os.path.basename(dirpath) == ".bin" and os.path.basename(os.path.dirname(dirpath)) == "node_modules":
            bin_dirs += 1
            for d in sorted(dirnames):
                problems.append("PROBLEM " + os.path.relpath(os.path.join(dirpath, d), root_real) +
                                ": subdirectory under a .bin directory, refusing to skip it")
            entries += len(filenames)
            for name in sorted(filenames):
                entry_problems, checked = _check_entry(root_real, dirpath, name)
                targets_checked += checked
                problems.extend(entry_problems)
            dirnames[:] = []  # a .bin directory contains no nested tree to walk
    stats = {"bin_dirs": bin_dirs, "entries": entries, "targets_checked": targets_checked}
    return problems, stats


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=".", help="tree root to guard (default: cwd)")
    parser.add_argument("--verbose", action="store_true", help="list every checked .bin dir")
    args = parser.parse_args(argv)

    try:
        problems, stats = scan(args.root)
    except SystemExit as err:
        print("check-node-shims: " + str(err), file=sys.stderr)
        return 2

    root_real = os.path.realpath(args.root)
    for line in problems:
        print("check-node-shims " + line)
    print("check-node-shims: root=" + root_real)
    print("check-node-shims: .bin dirs scanned: " + str(stats["bin_dirs"]))
    print("check-node-shims: shim entries scanned: " + str(stats["entries"]))
    print("check-node-shims: targets checked: " + str(stats["targets_checked"]))
    print("check-node-shims: problems: " + str(len(problems)))
    if args.verbose:
        for dirpath, dirnames, filenames in os.walk(root_real, followlinks=False):
            if os.path.basename(dirpath) == ".bin" and os.path.basename(os.path.dirname(dirpath)) == "node_modules":
                print("check-node-shims: checked .bin dir " + os.path.relpath(dirpath, root_real) +
                      " (" + str(len(filenames)) + " entries)")
            elif os.path.basename(dirpath) == ".bin":
                dirnames[:] = []
    if problems:
        print("check-node-shims: FAIL - repair with 'pnpm install --frozen-lockfile' (lockfile stays unchanged)")
        return 1
    print("check-node-shims: OK - " + str(stats["entries"]) + " shim entries in " +
          str(stats["bin_dirs"]) + " .bin dirs under " + root_real + " all resolve inside the root and exist")
    return 0


if __name__ == "__main__":
    sys.exit(main())
