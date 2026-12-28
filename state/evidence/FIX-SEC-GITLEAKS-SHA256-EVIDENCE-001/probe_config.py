#!/usr/bin/env python3
"""A3/A4 pre-landing validation of the candidate .gitleaks.toml allowlist entry.

Builds the CANDIDATE config in scratch (never touching the live repo file yet),
then proves in a scratch git repo that the entry is scoped:
  in-scope tokenSha256-shaped 64-hex  -> allowed (no generic-api-key finding)
  in-scope planted GitHub-PAT shape    -> STILL FIRES (github-pat rule)
  out-of-scope generic 64-hex key      -> STILL FIRES (generic-api-key rule)

Planted probe values are synthetic and stay in scratch; this script prints only
rule ids, file paths and finding counts - never any value.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

REPO = "/home/hunter/game-dev/LTS"
SCRATCH = "/home/hunter/.hermes/cache/scratch/gitleaks-sha256"
PROBE = os.path.join(SCRATCH, "probe-repo")
CAND = os.path.join(SCRATCH, "gitleaks-candidate.toml")

NEW_BLOCK = """
# FIX-SEC-GITLEAKS-SHA256-EVIDENCE-001 (2026-12-28): a second generic-api-key
# false-positive family landed in the Dec-27 tree-walk review lane's own proof
# logs. The CI security job went red on 5 findings (run 52210842553 @ 778c4f92;
# local CI-equivalent repro with the CI-pinned 8.30.1: 2152 commits, 5.76 GB,
# 2m37s, 5 findings, exit 1), all one rule (generic-api-key), all in ONE
# directory (state/evidence/REVIEW-FIX-TEST-TREEWALK-DEDUPE-001/), all
# introduced by one commit (3b47e505). The matched values are the reviewer's
# own sha256 digests of source-token strings inside machine-generated proof
# records: every matched span measured 64 chars, charset lower-hex-only, behind
# the JSON key `tokenSha256`, and only 2 distinct values repeat across the 5
# findings. A credential-shape sweep (38 patterns: GitHub PAT families, OpenAI,
# Stripe, AWS, Slack, PEM/OpenSSH/PGP headers, long Bearer, GitLab, Google, npm,
# JWT, Telegram, Tailscale, generic secret assignment, and more) over the 3
# flagged files, all 27 files of that directory, and the 12,441 added lines of
# the 12b72a27..HEAD regression-window diff found ZERO credential-shaped hits -
# zero real secrets. The banked logs are immutable evidence, so the gate, not
# the evidence, is what changes.
#
# Same mechanism as the entry above and for the same reasons: ONE rule, ONE
# card-specific evidence directory. Every other rule still scans that directory;
# this rule still scans everything else. Path-scoping is deliberately chosen
# over a content regex, which would apply repo-wide and could blind a future
# real secret sitting next to the same key. No rule disabled, no history
# rewrite, the entry above untouched, no CI workflow change.
#
# Review by: 2026-06-28 (quarterly, same cadence as the entry above). If this
# directory ever carries a genuine credential shape, re-scope this entry - do
# not widen it.

[[allowlists]]
description = "FIX-SEC-GITLEAKS-SHA256-EVIDENCE-001 (2026-12-28): generic-api-key false positives on tree-walk review-lane proof logs - machine-generated reviewer records whose tokenSha256 field carries sha256 digests of source-token strings; 5/5 findings verified 64-char lower-hex digests, zero credential-format hits across 27 files and a 12441-line window diff; review by 2026-06-28"
targetRules = ["generic-api-key"]
paths = ['''state/evidence/REVIEW-FIX-TEST-TREEWALK-DEDUPE-001/.*''']
"""


def run(cmd, **kw):
    return subprocess.run(cmd, shell=isinstance(cmd, str), capture_output=True, text=True, **kw)


def main():
    # 1. candidate config = live file + the new block
    live = open(os.path.join(REPO, ".gitleaks.toml"), encoding="utf-8").read()
    open(CAND, "w", encoding="utf-8").write(live.rstrip() + "\n" + NEW_BLOCK)
    print("candidate config:", CAND, os.path.getsize(CAND), "bytes (live:", len(live), "chars)")

    # 2. scratch repo
    shutil.rmtree(PROBE, ignore_errors=True)
    os.makedirs(PROBE)
    shutil.copy(CAND, os.path.join(PROBE, ".gitleaks.toml"))
    scoped = os.path.join(PROBE, "state/evidence/REVIEW-FIX-TEST-TREEWALK-DEDUPE-001")
    os.makedirs(scoped)
    os.makedirs(os.path.join(PROBE, "src"))

    h_ext = hashlib.sha256(b"probe-out-of-scope-generic-key").hexdigest()
    h_in = hashlib.sha256(b"probe-in-scope-tokensha").hexdigest()
    pat_body = "".join(c.upper() if i % 3 == 0 else c
                       for i, c in enumerate(hashlib.sha256(b"probe-planted-github-pat").hexdigest()[:36]))
    # in-scope reviewer-record shape (synthetic digest)
    open(os.path.join(scoped, "probe-tokensha.txt"), "w", encoding="utf-8").write(
        '{"rawLengths": [293, 309], "tipSpan": [18, 25], "tokenSha256": "' + h_in + '", '
        '"transforms": ["home: remove leading spaces"]}' + chr(10)
    )
    # in-scope planted credential shape (MUST still fire, via github-pat)
    open(os.path.join(scoped, "probe-planted-pat.txt"), "w", encoding="utf-8").write(
        "GITHUB_TOKEN=" + chr(34) + "ghp_" + pat_body + chr(34) + chr(10)
    )
    # out-of-scope generic key (MUST still fire, generic-api-key)
    open(os.path.join(PROBE, "src/out-of-scope.txt"), "w", encoding="utf-8").write(
        'api_key = "' + h_ext + '"' + chr(10)
    )

    run("git init -q . && git add -A && git -c user.email=p@p -c user.name=p commit -qm probe", cwd=PROBE)
    time.sleep(1)

    r = run(["gitleaks", "detect", "--source", ".", "--redact", "--report-format", "json",
             "--report-path", "probe-report.json"], cwd=PROBE)
    report = json.load(open(os.path.join(PROBE, "probe-report.json"))) if os.path.exists(
        os.path.join(PROBE, "probe-report.json")) else []
    rows = [(x["RuleID"], x["File"], x["Commit"][:8]) for x in report]
    print("gitleaks exit:", r.returncode)
    print("banner tail:", r.stderr.strip().splitlines()[-1] if r.stderr.strip() else "(none)")
    print("findings (rule, file, commit) - values never printed:")
    for row in sorted(rows):
        print("  ", row)

    fired_rules = {(x["RuleID"], x["File"]) for x in report}
    checks = {
        "in_scope_tokensha_allowed": not any(f[1].endswith("probe-tokensha.txt") and f[0] == "generic-api-key"
                                             for f in fired_rules),
        "in_scope_planted_pat_still_fires": any(f[0] == "github-pat" and f[1].endswith("probe-planted-pat.txt")
                                                for f in fired_rules),
        "out_of_scope_generic_still_fires": any(f[0] == "generic-api-key" and f[1].endswith("out-of-scope.txt")
                                                for f in fired_rules),
    }
    print("checks:", json.dumps(checks, indent=2))
    ok = all(checks.values())
    print("VERDICT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
