#!/usr/bin/env python3
"""FIX-RU-LEX-PRTF-LEXEME-SCOPE-001 — content/policy fixed point.

Re-runs the repair in DRY-RUN mode and fails unless it now wants to remove zero
surfaces: proof that the committed shard content already matches the policy, so
the repair is idempotent and no row is left out of scope.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
VENV = sys.executable
REPAIR = os.path.join(HERE, "repair_prtf_rows.py")

res = subprocess.run([VENV, REPAIR], capture_output=True, text=True)
if res.returncode != 0:
    print(res.stdout)
    print(res.stderr, file=sys.stderr)
    print("FAIL: dry run did not exit 0")
    sys.exit(1)
head = res.stdout.split("}", 1)[0] + "}"
stats = json.loads(head)
print(json.dumps(stats, indent=2))
if stats.get("rows_repaired", -1) != 0 or stats.get("surfaces_removed", -1) != 0:
    print(
        f"FAIL: {stats.get('rows_repaired')} rows / "
        f"{stats.get('surfaces_removed')} surfaces still out of policy"
    )
    print(res.stdout)
    sys.exit(1)
print(f"OK: {stats['adjective_prtf_rows']} participle-adjective rows, 0 out of policy")
