#!/usr/bin/env python3
"""FIX-M3-CONTENT-RU-001 CI wrapper: the RU reading-vs-paradigm stress gate.

Runs scripts/check-ru-stress-paradigm.py --check against the vendored
scripts/data/ru-stress-paradigm.json.gz table and fails on any NEW hard
violation beyond scripts/data/ru-stress-allowlist.jsonl. Needs pymorphy3
(tools/requirements.txt). The Zalizniak-2010 checkout is only needed to
regenerate the table (--build-table), not here.
"""
import os
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    r = subprocess.run(
        [sys.executable, os.path.join(REPO, 'scripts', 'check-ru-stress-paradigm.py'), '--check'],
        cwd=REPO)
    if r.returncode != 0:
        print('FAIL: new RU stress-vs-paradigm violations (see output above); '
              'fix the rows — do not extend the allowlist to make this pass without '
              'a follow-up ledger row per allowlisted token')
        return 1
    print('PASS: ru stress-vs-paradigm gate')
    return 0


if __name__ == '__main__':
    sys.exit(main())
