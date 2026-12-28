"""A2 credential-shape sweep for FIX-SEC-GITLEAKS-SHA256-EVIDENCE-001.

Scans three corpora for credential SHAPES (never compares against a known
secret, never prints a matched value):
  1. the three files gitleaks flagged,
  2. every file in the flagged evidence directory,
  3. the regression-window diff 12b72a27..HEAD (added lines only).

Exit code 0 == zero credential-shaped hits. Any hit prints ONLY
file:line + pattern id + length, never the value.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = Path("/home/hunter/game-dev/LTS")
EVID = REPO / "state/evidence/REVIEW-FIX-TEST-TREEWALK-DEDUPE-001"
BASE = "12b72a27"

PATTERNS = {
    "github-classic-pat": re.compile(r"\bghp_[A-Za-z0-9]{20,}"),
    "github-fine-grained-pat": re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}"),
    "github-oauth/refresh/install/app": re.compile(r"\b(gho_|ghu_|ghs_|ghr_|gh_[A-Za-z0-9]{20,})"),
    "github-serverless": re.compile(r"\bgh[suc]_[A-Za-z0-9]{30,}"),
    "openai-anthropic-key": re.compile(r"\bsk-[A-Za-z0-9_\-]{16,}"),
    "openai-admin/proj": re.compile(r"\bsk-(admin|proj)-[A-Za-z0-9]{16,}"),
    "stripe-live/test": re.compile(r"\b(sk|pk|rk|pk_live|sk_live|sk_test)_[A-Za-z0-9]{16,}"),
    "aws-access-key-id": re.compile(r"\b(AKIA|ASIA|ABIA|ACCA|AIDA|AIPA)[A-Z0-9]{16}\b"),
    "aws-secret-ish": re.compile(r"(?i)aws_secret_access_key[\"' ]*[:=][\"' ]*[A-Za-z0-9/+=]{30,}"),
    "slack": re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}"),
    "slack-config-token": re.compile(r"\bxapp-[A-Za-z0-9-]{10,}"),
    "slack-webhook": re.compile(r"https://hooks\.slack\.com/services/T[A-Za-z0-9]+/B[A-Za-z0-9]+/[A-Za-z0-9]+"),
    "pem-private-key-header": re.compile(r"-----BEGIN [A-Z ]*(RSA|EC|DSA|OPENSSH|PGP|ENCRYPTED)? ?PRIVATE KEY-----"),
    "openssh-private-key-header": re.compile(r"-----BEGIN OPENSSH PRIVATE KEY-----"),
    "pgp-private-block": re.compile(r"-----BEGIN PGP PRIVATE KEY BLOCK-----"),
    "long-bearer-value": re.compile(r"(?i)\bauthorization\b[\"' ]*[:=][\"' ]*Bearer[^\n\"']{20,}"),
    "bearer-in-url-or-code": re.compile(r"(?i)Bearer\s+[A-Za-z0-9._\-]{30,}"),
    "gitlab-pat": re.compile(r"\bglpat-[A-Za-z0-9_\-]{16,}"),
    "google-api-key": re.compile(r"\bAIza[0-9A-Za-z_\-]{30,}\b"),
    "google-oauth-refresh": re.compile(r"\bya29\.[A-Za-z0-9_\-]{20,}"),
    "google-service-account-json": re.compile(r'"private_key"\s*:\s*"-----BEGIN'),
    "npm-token": re.compile(r"\bnpm_[A-Za-z0-9]{30,}"),
    "jfrog-token": re.compile(r"\bAKCp[A-Za-z0-9]{20,}"),
    "twilio": re.compile(r"\bSK[a-f0-9]{32}\b|https://[A-Za-z0-9]+:[A-Za-z0-9]+@api\.twilio\.com"),
    "sendgrid": re.compile(r"\bSG\.[A-Za-z0-9_\-]{20,}"),
    "mailgun": re.compile(r"\bkey-[0-9a-zA-Z]{32}\b"),
    "heroku-uuid-key": re.compile(r"(?i)heroku[^\n]{0,10}[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"),
    "jwt": re.compile(r"\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{5,}"),
    "discord-bot": re.compile(r"[MN][A-Za-z0-9]{20,}\.[-_A-Za-z0-9]{5,}\.[A-Za-z0-9_\-]{20,}"),
    "telegram-bot-token": re.compile(r"\b\d{8,10}:AA[A-Za-z0-9_\-]{30,}"),
    "huggingface": re.compile(r"\bhf_[A-Za-z0-9]{30,}"),
    "grafana": re.compile(r"\bglc_[A-Za-z0-9_\-]{20,}|\bgrafana_sa_token[^\n]{0,10}[A-Za-z0-9]{20,}"),
    "stripe-webhook-secret": re.compile(r"\bwhsec_[A-Za-z0-9]{20,}"),
    "tailscale": re.compile(r"\b(tsk_[A-Za-z0-9]{20,}|tskey-[a-z]+-[A-Za-z0-9-]{20,})\b"),
    "openvpn-static-key": re.compile(r"^\[static\]$", re.M),
    "docker-hub-auth-b64": re.compile(r"\"auth\"\s*:\s*\"[A-Za-z0-9/+]{30,}={0,2}\""),
    "password-in-url": re.compile(r"^[a-z][a-z0-9+.-]*://[^/\s:]+:[^/\s@]{6,}@", re.M),
    "generic-secret-assignment": re.compile(
        r"(?i)\b(password|passwd|secret|api[_-]?key|access[_-]?token|auth[_-]?token|client[_-]?secret)\b"
        r"[\"' ]*[:=][\"' ]*(?!\$|\{\{|\$\{|env\.|process\.env)[A-Za-z0-9/+_\-\.]{20,}"
    ),
}


def sweep_text(label, path, text, hits):
    for pid, pat in PATTERNS.items():
        for m in pat.finditer(text):
            ln = text.count(chr(10), 0, m.start()) + 1
            hits.append((label, path, ln, pid, m.end() - m.start()))


def main():
    hits = []
    files_scanned = {
        "flagged_files": 0,
        "evidence_dir": 0,
        "window_diff_added_lines": 0,
    }

    # corpus 1 + 2: files on disk
    flagged = [
        EVID / "a1-independent-premise.txt",
        EVID / "a2-move-proof.log",
        EVID / "a2-negative-control.log",
    ]
    for f in flagged:
        files_scanned["flagged_files"] += 1
        sweep_text("flagged_file", str(f.relative_to(REPO)), f.read_text(errors="replace"), hits)

    for f in sorted(EVID.rglob("*")):
        if f.is_file():
            files_scanned["evidence_dir"] += 1
            sweep_text("evidence_dir", str(f.relative_to(REPO)), f.read_bytes().decode("utf-8", "replace"), hits)

    # corpus 3: regression window diff, added lines only
    diff = subprocess.run(
        ["git", "-C", str(REPO), "diff", "--unified=0", f"{BASE}..HEAD"],
        capture_output=True, text=True, check=True,
    ).stdout
    cur = ""
    added = []
    for line in diff.split(chr(10)):
        if line.startswith("+++ "):
            cur = line[4:].strip()
        elif line.startswith("+") and not line.startswith("+++"):
            added.append((cur, line[1:]))
    files_scanned["window_diff_added_lines"] = len(added)
    blob = chr(10).join(t for _, t in added)
    for pid, pat in PATTERNS.items():
        for m in pat.finditer(blob):
            hits.append(("window_diff", "<aggregate added lines>", blob.count(chr(10), 0, m.start()) + 1, pid,
                         m.end() - m.start()))

    report = {
        "base": BASE,
        "head": subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(),
        "patterns_checked": len(PATTERNS),
        "files_scanned": files_scanned,
        "credential_shaped_hits": len(hits),
        "hits": [
            {"corpus": h[0], "path": h[1], "line": h[2], "pattern": h[3], "match_length": h[4]} for h in hits
        ],
        "note": "values are never recorded by design; only corpus/path/line/pattern/length",
    }
    out = REPO / "state/evidence/FIX-SEC-GITLEAKS-SHA256-EVIDENCE-001/cred-shape-sweep.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + chr(10))
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
