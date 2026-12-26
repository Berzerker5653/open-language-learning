#!/usr/bin/env python3
"""Hermetic pins for tools/check-node-shims.py (FIX-PNPM-BIN-SHIM-POISON-GUARD-001).

The measured incident (state/evidence/REVIEW-FIX-UX-SPEECH-PICKER-OPTION-ID-001/verdicts.md
OBS-1): a scratch-worktree pnpm run regenerated the shared untracked
apps/desktop/node_modules/.bin cmd-shims with absolute targets under the
since-deleted scratch path, and every later lane's npx tsc / npx vitest in the
main tree died MODULE_NOT_FOUND. CI can never reproduce the incident itself
(it checks out clean); what CI CAN pin is the guard's decision logic over
synthetic trees.

Every fixture here is built under tempfile.TemporaryDirectory: this test never
creates, reads-as-authoritative, or mutates the real repository tree's
node_modules. Stdlib only; runs under any python3 (the repo venv and the host
interpreter both gate it).
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GUARD = os.path.join(REPO, "tools", "check-node-shims.py")

# The pnpm 10 cmd-shim shape that exists on the live tree: header noise, an
# exec line attaching the relative target to the basedir variable, and the
# authoritative trailing marker line. '@@REL@@' is replaced verbatim.
SHIM = (
    "#!/bin/sh\n"
    "# cmd-shim fixture\n"
    'case "$dir" in\n'
    "  */node_modules/*|*/node_modules) ;;\n"
    "esac\n"
    'if [ -x "/usr/bin/env" ]; then PATH=/usr/bin:$PATH; fi\n'
    'exec node "$basedir_abs"/\'@@REL@@\' "$@"\n'
    "# cmd-shim-target=@@REL@@\n"
)

# The concatenated variant observed on .pnpm store .bin entries: the relative
# target attached WITHOUT quotes; the concatenation slash must never be read
# as an absolute path (that false positive was caught pre-ship on the live
# tree, 12 store bins).
SHIM_CONCAT = (
    "#!/bin/sh\n"
    "# cmd-shim fixture (concatenated variant)\n"
    'exec node "$basedir_abs"/@@REL@@ "$@"\n'
    "# cmd-shim-target=@@REL@@\n"
)


def make_shim(path, rel, template=SHIM):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(template.replace("@@REL@@", rel))


def make_target(root, rel_parts):
    path = os.path.join(root, "node_modules", *rel_parts)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("#!/usr/bin/env node\n")
    return path


def run_guard(root):
    return subprocess.run(
        [sys.executable, GUARD, "--root", root],
        capture_output=True, text=True,
    )


class CheckNodeShimsTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="check-node-shims-")
        self.addCleanup(self._tmp.cleanup)
        self.root = self._tmp.name
        # A SECOND temp dir standing in for the deleted scratch worktree: the
        # poisoned target lives here (outside self.root) and is NOT created,
        # matching the incident's since-deleted path.
        self._outside = tempfile.TemporaryDirectory(prefix="check-node-shims-outside-")
        self.addCleanup(self._outside.cleanup)
        self.outside = os.path.join(self._outside.name, "wt")
        # Healthy baseline tree: one real target, one quoted-relative shim,
        # one concatenated shim, one healthy symlink entry.
        target = make_target(self.root, ["pkg", "bin", "tool.js"])
        make_shim(os.path.join(self.root, "node_modules", ".bin", "tool"), "../pkg/bin/tool.js")
        make_shim(os.path.join(self.root, "node_modules", ".bin", "tool-concat"),
                  "../pkg/bin/tool.js", SHIM_CONCAT)
        os.symlink(os.path.join("..", "pkg", "bin", "tool.js"),
                   os.path.join(self.root, "node_modules", ".bin", "tool-link"))
        self.target = target

    def test_healthy_tree_exits_zero_with_counts(self):
        result = run_guard(self.root)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("shim entries scanned: 3", result.stdout)
        self.assertIn("problems: 0", result.stdout)
        self.assertIn("OK", result.stdout)

    def test_poisoned_absolute_target_outside_root_is_named(self):
        poison = os.path.join(self.outside, "node_modules", "x", "bin", "vitest.mjs")
        make_shim(os.path.join(self.root, "node_modules", ".bin", "vitest"), poison)
        result = run_guard(self.root)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("POISONED", result.stdout)
        # The failure names the offender entry and the exact bad target.
        self.assertIn(os.path.join("node_modules", ".bin", "vitest"), result.stdout)
        self.assertIn(poison, result.stdout)
        self.assertIn("OUTSIDE root", result.stdout)

    def test_missing_target_inside_root_is_named(self):
        make_shim(os.path.join(self.root, "node_modules", ".bin", "gone"),
                  "../pkg/bin/missing.js")
        result = run_guard(self.root)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("MISSING", result.stdout)
        self.assertIn(os.path.join("node_modules", ".bin", "gone"), result.stdout)
        self.assertIn("does not exist", result.stdout)

    def test_broken_symlink_outside_root_is_named(self):
        os.symlink(os.path.join(self.outside, "node_modules", "y", "bin", "y"),
                   os.path.join(self.root, "node_modules", ".bin", "bad-link"))
        result = run_guard(self.root)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("POISONED", result.stdout)
        self.assertIn(os.path.join("node_modules", ".bin", "bad-link"), result.stdout)

    def test_targetless_entry_is_refused_not_skipped(self):
        path = os.path.join(self.root, "node_modules", ".bin", "no-target")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("#!/bin/sh\nexec something-else \"$@\"\n")
        result = run_guard(self.root)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("no invokable target", result.stdout)
        self.assertIn("no-target", result.stdout)

    def test_repair_restores_green(self):
        # The incident's repair shape: overwrite the poisoned shim with a
        # healthy one (what pnpm install --frozen-lockfile produces) and the
        # same tree goes back to exit 0.
        poison = os.path.join(self.outside, "node_modules", "x", "bin", "tsc")
        shim = os.path.join(self.root, "node_modules", ".bin", "tsc")
        make_shim(shim, poison)
        self.assertEqual(run_guard(self.root).returncode, 1)
        make_shim(shim, "../pkg/bin/tool.js")
        self.assertEqual(run_guard(self.root).returncode, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
