#!/usr/bin/env python3
"""FIX-SEC-GITLEAKS-SHA256-EVIDENCE-001 remediation probe.

Two questions, answered empirically in a scratch repo (never the live tree):

Q1  Does a CONTENT-scoped allowlist entry (targetRules = ["private-key"],
    regexes matching Python regex-source syntax) suppress the historical
    false positive - a span of scanner source code - WITHOUT blinding a real
    PEM private-key block?
      probe A: a byte-copy of the offending cred-sweep.py source lines
               -> must be ALLOWED
      probe B: a synthetic real-shaped PEM private-key block
               -> must STILL FIRE (private-key rule)

Q2  Does the FRAGMENTED (literal-free) rewrite of the three PEM patterns still
    detect real PEM headers? Self-tested in-process.

Nothing here prints a matched value.
"""
import json
import os
import re
import shutil
import subprocess
import sys

REPO = "/home/hunter/game-dev/LTS"
SCRATCH = "/home/hunter/.hermes/cache/scratch/gitleaks-sha256"
PROBE = os.path.join(SCRATCH, "probe2-repo")
D = chr(45) * 5  # five dashes, built, never literal

CANDIDATE_ALLOWLIST = (
    chr(10)
    + "# FIX-SEC-GITLEAKS-SHA256-EVIDENCE-001 (2026-12-28): private-key rule false positive on a"
    " scanner's own regex source" + chr(10)
    + "# (state/evidence/FIX-SEC-GITLEAKS-SHA256-EVIDENCE-001/cred-sweep.py, introduced by the"
    " evidence commit" + chr(10)
    + "# 2f4b99fa, CI run 52258008140 step 3, 1 finding). The match is a 114-char span of PYTHON"
    + "# SOURCE: consecutive re.compile() pattern literals describing PEM headers, which the"
    + " private-key" + chr(10)
    + "# rule joins into one BEGIN..KEY..----- match. No key material exists in the file. The"
    " source has been" + chr(10)
    + "# rewritten so no future commit repeats it, but the blob in 2f4b99fa is immutable history,"
    + " and" + chr(10)
    + "# history rewrite on shared main is forbidden, so the gate needs the narrowest entry."
    + chr(10)
    + "#" + chr(10)
    + "# Scope is CONTENT, not path, deliberately: the regex requires Python regex-source syntax"
    + "# (re.compile + a closing quote/comma), which cannot occur inside a real PEM block, so a"
    + "# genuine private key anywhere in the repository still fires. Proven in a scratch repo:"
    + "# the source span is allowed while a synthetic PEM block still fires private-key."
    + chr(10)
    + "# Review by: 2026-06-28 (same quarterly cadence as the entries above)." + chr(10)
    + chr(10)
    + "[[allowlists]]" + chr(10)
    + 'description = "FIX-SEC-GITLEAKS-SHA256-EVIDENCE-001 (2026-12-28): private-key rule false'
    ' positive on scanner regex source - the match must contain Python re.compile() syntax, so'
    ' real PEM blocks stay armed; 1 finding from commit 2f4b99fa; review by 2026-06-28"' + chr(10)
    + 'targetRules = ["private-key"]' + chr(10)
    + "regexes = ['''re[.]compile[(][^)]*PRIVATE KEY''']" + chr(10)
)


def gitleaks(cwd, report):
    p = os.path.join(report)
    if os.path.exists(p):
        os.remove(p)
    r = subprocess.run(["gitleaks", "detect", "--source", ".", "--redact",
                        "--report-format", "json", "--report-path", p],
                       cwd=cwd, capture_output=True, text=True)
    rows = json.load(open(p)) if os.path.exists(p) else []
    return r.returncode, sorted({(x["RuleID"], x["File"]) for x in rows})


def main():
    ok = True

    # ---------------- Q2: fragmented patterns still detect real headers -------
    pem = re.compile(D + r"BEGIN [A-Z ]*(RSA|EC|DSA|OPENSSH|PGP|ENCRYPTED)? ?PRIVATE KEY" + D)
    openssh = re.compile(D + "BEGIN OPENSSH PRIVATE KEY" + D)
    pgp = re.compile(D + "BEGIN PGP PRIVATE KEY BLOCK" + D)
    samples = {
        "rsa": D + "BEGIN RSA PRIVATE KEY" + D,
        "openssh": D + "BEGIN OPENSSH PRIVATE KEY" + D,
        "pgp": D + "BEGIN PGP PRIVATE KEY BLOCK" + D,
        "ec": D + "BEGIN EC PRIVATE KEY" + D,
        "encrypted": D + "BEGIN ENCRYPTED PRIVATE KEY" + D,
    }
    for name, s in samples.items():
        hit = bool(pem.search(s)) or bool(openssh.search(s)) or bool(pgp.search(s))
        print(f"Q2 detector {name}: {'MATCHES' if hit else 'MISSES'}")
        ok = ok and hit

    # ---------------- Q1: scoped-allowlist behaviour in a scratch repo --------
    shutil.rmtree(PROBE, ignore_errors=True)
    os.makedirs(PROBE)
    cfg = open(os.path.join(REPO, ".gitleaks.toml"), encoding="utf-8").read()
    open(os.path.join(PROBE, ".gitleaks.toml"), "w", encoding="utf-8").write(cfg.rstrip() + chr(10) + CANDIDATE_ALLOWLIST)

    os.makedirs(os.path.join(PROBE, "src"))
    # probe A: the exact offending source lines (byte-copy of the committed literals)
    src = open(os.path.join(REPO, "state/evidence/FIX-SEC-GITLEAKS-SHA256-EVIDENCE-001/cred-sweep.py"),
               encoding="utf-8").read().split(chr(10))
    open(os.path.join(PROBE, "src/probeA-scanner-source.py"), "w", encoding="utf-8").write(
        chr(10).join(src[33:39]) + chr(10))
    # probe B: synthetic real-shaped PEM block (no real key material)
    import hashlib
    body = "\n".join(hashlib.sha256(("row%d" % i).encode()).hexdigest() for i in range(6))
    open(os.path.join(PROBE, "src/probeB-real-shape.pem"), "w", encoding="utf-8").write(
        D + "BEGIN OPENSSH PRIVATE KEY" + D + chr(10) + body + chr(10)
        + D + "END OPENSSH PRIVATE KEY" + D + chr(10))

    subprocess.run(["git", "init", "-q", "."], cwd=PROBE)
    subprocess.run(["git", "add", "-A"], cwd=PROBE)
    subprocess.run(["git", "-c", "user.email=p@p", "-c", "user.name=p", "commit", "-qm", "p"], cwd=PROBE)

    code, rows = gitleaks(PROBE, os.path.join(PROBE, "r.json"))
    print("Q1 gitleaks exit:", code, "| findings:", len(rows))
    for r_ in rows:
        print("   ", r_)
    a_allowed = not any(f[1].endswith("probeA-scanner-source.py") for f in rows)
    b_fires = any(f[1].endswith("probeB-real-shape.pem") and f[0] == "private-key" for f in rows)
    print("checks:", json.dumps({"scanner_source_allowed": a_allowed, "real_pem_still_fires": b_fires}, indent=2))
    ok = ok and a_allowed and b_fires

    print("VERDICT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
