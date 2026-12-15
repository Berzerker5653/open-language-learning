#!/usr/bin/env python3
"""Pins for scripts/check_ci_step_inventory.py (FIX-CI-DRIFT-GUARD-001).

Fixture-tree tests prove every rule class fires; the live-tree test proves
the shipped inventories agree today (and will scream when a later lane
re-introduces drift or an orphan). Run:
    python scripts/test_check_ci_step_inventory.py
"""
from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "check_ci_step_inventory", ROOT / "scripts" / "check_ci_step_inventory.py"
)
assert _spec is not None and _spec.loader is not None
checker = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(checker)

CLEAN_YML = """
jobs:
  rust-static:
    steps:
      - name: staging gates
        run: |
          ./scripts/test-stage-aligner-sidecar.sh
          ./scripts/test-stage-pack-bundle.sh
      - run: ./scripts/smoke-desktop.sh
      - run: python tools/sbom.py --output target/sbom/out.json
  schemas:
    steps:
      - uses: actions/setup-python@v6
        with:
          python-version: "3.99"
      - run: python scripts/validate.py
      - run: python scripts/test_alpha.py
      - run: python -m unittest discover -s tools -p 'test_beta.py'
"""

CLEAN_SH = """#!/usr/bin/env bash
source scripts/tauri-env.sh
# a prose comment may mention scripts/test_gamma.py without invoking it
PIN=$(grep -E 'python-version:' .github/workflows/ci.yml | head -1 | tr -d '"' | awk '{print $2}')
uv venv --seed --python "$PIN" ".venv-py$PIN"
"$VENV/bin/python" scripts/validate.py
./scripts/test-stage-aligner-sidecar.sh
./scripts/test-stage-pack-bundle.sh
"$VENV/bin/python" scripts/test_alpha.py
"$VENV/bin/python" -m unittest discover -s tools -p 'test_beta.py'
"""


def make_tree(root: Path, yml: str = CLEAN_YML, sh: str = CLEAN_SH):
    (root / ".github" / "workflows").mkdir(parents=True)
    (root / "scripts").mkdir(parents=True)
    (root / "tools").mkdir(parents=True)
    (root / ".github" / "workflows" / "ci.yml").write_text(yml, encoding="utf-8")
    (root / "scripts" / "ci.sh").write_text(sh, encoding="utf-8")
    for rel in (
        "scripts/validate.py",
        "scripts/test-stage-aligner-sidecar.sh",
        "scripts/test-stage-pack-bundle.sh",
        "scripts/test_alpha.py",
        "tools/test_beta.py",
    ):
        (root / rel).write_text("# fixture\n", encoding="utf-8")


def findings_under(tmp: Path, **kwargs):
    make_tree(tmp, **kwargs)
    return checker.check(tmp)


class Rules(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)

    def test_clean_tree_has_no_findings(self):
        self.assertEqual(findings_under(self.tmp), [])

    def test_comments_and_source_never_count_as_invocations(self):
        # scripts/test_gamma.py is mentioned in a ci.sh comment only -> R1.
        findings = findings_under(self.tmp)
        joined = "\\n".join(findings)
        self.assertNotIn("test_gamma.py", joined)
        # tauri-env is sourced, not run -> not R3 local-only drift.
        self.assertNotIn("tauri-env.sh", joined)

    def test_R1_orphan_test_file_is_flagged_in_both_enumerations(self):
        make_tree(self.tmp)
        (self.tmp / "scripts" / "test_orphan.py").write_text("# fixture\n", encoding="utf-8")
        findings = checker.check(self.tmp)
        self.assertTrue(any(f.startswith("R1 orphan:") and "test_orphan.py" in f for f in findings))
        self.assertEqual(sum("test_orphan.py" in f for f in findings), 2)  # CI and ci.sh

    def test_R2_workflow_only_step_needs_the_allow_list(self):
        make_tree(self.tmp, sh=CLEAN_SH.replace("./scripts/test-stage-pack-bundle.sh", ""))
        findings = checker.check(self.tmp)
        self.assertTrue(
            any(f.startswith("R2 drift:") and "test-stage-pack-bundle.sh" in f for f in findings)
        )

    def test_R3_local_only_step_is_flagged(self):
        make_tree(self.tmp, sh=CLEAN_SH + "\n\"$VENV/bin/python\" scripts/local_extra.py\n")
        findings = checker.check(self.tmp)
        self.assertTrue(any(f.startswith("R3 drift:") and "local_extra.py" in f for f in findings))

    def test_R4_host_interpreter_venv_and_missing_pin_read_are_flagged(self):
        bad = CLEAN_SH.replace(
            'uv venv --seed --python "$PIN" ".venv-py$PIN"',
            "python3 -m venv .venv\n",
        ).replace("python-version:", "py-version:")
        findings = findings_under(self.tmp, sh=bad)
        self.assertTrue(any(f.startswith("R4 pin:") and "host interpreter" in f for f in findings))
        self.assertTrue(any(f.startswith("R4 pin:") and "derives" in f for f in findings))

    def test_R5_allow_list_used_locally_becomes_stale(self):
        make_tree(self.tmp, sh=CLEAN_SH + "\n./scripts/smoke-desktop.sh\n")
        findings = checker.check(self.tmp)
        self.assertTrue(
            any(f.startswith("R5 allow-list stale:") and "smoke-desktop.sh" in f for f in findings)
        )

    def test_normalizes_direct_run_and_discover_shapes(self):
        # tools/test_beta.py is discovered in both files, alpha direct in both:
        # a clean pass already proves the two shapes normalize to one id each.
        self.assertEqual(findings_under(self.tmp), [])


class LiveTree(unittest.TestCase):
    def test_repo_inventories_agree_today(self):
        findings = checker.check(ROOT)
        self.assertEqual(
            findings, [], "live CI step inventory drift:\n" + "\n".join(findings)
        )


if __name__ == "__main__":
    unittest.main()
