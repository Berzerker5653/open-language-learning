#!/usr/bin/env python3
"""A4-3 negative-control re-run against the LIVE repo config (not the pre-edit
candidate). Reuses the scratch probe repo built by probe_config.py and points it
at a byte-copy of the repo's current .gitleaks.toml, so the three scope checks
are proven against the bytes that actually ship.

Prints only rule ids, file paths and counts - never any value.
"""
import json
import os
import shutil
import subprocess
import sys

REPO = "/home/hunter/game-dev/LTS"
SCRATCH = "/home/hunter/.hermes/cache/scratch/gitleaks-sha256"
PROBE = os.path.join(SCRATCH, "probe-repo")


def main():
    dst = os.path.join(PROBE, ".gitleaks.toml")
    shutil.copy(os.path.join(REPO, ".gitleaks.toml"), dst)
    print("probe config := byte-copy of the live repo .gitleaks.toml")
    os.remove(os.path.join(PROBE, "probe-report.json"))
    r = subprocess.run(["git", "add", "-A"], cwd=PROBE, capture_output=True, text=True)
    subprocess.run(["git", "-c", "user.email=p@p", "-c", "user.name=p", "commit", "-qm", "probe2"],
                   cwd=PROBE, capture_output=True, text=True)
    scan = subprocess.run(["gitleaks", "detect", "--source", ".", "--redact",
                           "--report-format", "json", "--report-path", "probe-report.json"],
                          cwd=PROBE, capture_output=True, text=True)
    report = json.load(open(os.path.join(PROBE, "probe-report.json")))
    fired = sorted({(x["RuleID"], x["File"]) for x in report})
    print("gitleaks exit:", scan.returncode, "| findings:", len(report))
    for row in fired:
        print("  ", row)
    checks = {
        "in_scope_tokensha_allowed": not any(f[1].endswith("probe-tokensha.txt") and f[0] == "generic-api-key"
                                             for f in fired),
        "in_scope_planted_pat_still_fires": any(f[0] == "github-pat" and f[1].endswith("probe-planted-pat.txt")
                                                for f in fired),
        "out_of_scope_generic_still_fires": any(f[0] == "generic-api-key" and f[1].endswith("out-of-scope.txt")
                                                for f in fired),
    }
    print("checks:", json.dumps(checks, indent=2))
    ok = all(checks.values())
    print("VERDICT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
