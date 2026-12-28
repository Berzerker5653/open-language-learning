# FIX-SEC-GITLEAKS-SHA256-EVIDENCE-001 — notes contract

Board: lts `t_d66471a7`. Lane scope: CI secret-scan configuration hygiene ONLY —
no product code, no engine, no pack/audio/manifest, no publish surfaces, no CI
workflow edit, no history rewrite. Date opened: 2026-12-28 (MST).

Card-first: this ledger (ROADMAP entry + `execution_scope.optional_tasks`
pairing + task-state record + this contract) lands BEFORE the fix commit.

**Ceremony deviation (disclosed):** the planner pass of 2026-12-28 01:15
stocked this card and authored its `tasks/KANBAN.md` row itself, committing it
as `2934897f` (`chore(ledger): planner pass 2026-12-28 01:15 - stock 3 cards`)
before this lane woke. That row already names board `t_d66471a7`, so the lane
verifies the row rather than authoring it. Every other artifact of the ceremony
is lane-authored in `chore(ledger)` form, per precedent `a4da8ba7`. Precedent
`76ab0a8f` (FIX-CI-GITLEAKS-REGRESSION-001) supplies the fix mechanism.

## Problem (measured at this lane's base, not recalled)

The CI `security` job is red at main, and because the job is fail-fast the
whole security tail behind the secret scan is unenforced.

- CI run `52210842553` (head `778c4f92`, created 2026-12-28T02:37:25Z) =
  failure. Its ONLY failing job is `security`; the ONLY failing step in it is
  `Secret scan (gitleaks)`; the steps behind it (JS dependency audit, Rust
  toolchain setup, Rust advisory audit, SBOM, artifact upload) are SKIPPED.
  Source: the planner-stocked card body; re-derived per-step by this lane at
  acceptance time (A5) rather than repeated as prose.
- Newest fully green run recorded by the planner: `52031794510` @ `12b72a27`
  (2026-12-27T00:30:36Z) — the findings entered history between that tree and
  HEAD.

## A1 — independent reproduction at this base

Command (the CI-pinned version, CI's shape plus a machine-readable report):

```
gitleaks version          -> 8.30.1
gitleaks detect --source . --redact --report-format json --report-path <f>
exit code 1
```

Measured from the unpiped banner log
(`state/evidence/FIX-SEC-GITLEAKS-SHA256-EVIDENCE-001/gitleaks-before.log`):
**2152 commits scanned, ~5,761,217,684 bytes (5.76 GB) in 2m37s, 5 findings.**

Per-finding table (rule / file / introducing commit / line — no matched value
is ever recorded, per A1):

| # | rule | file | line | introduced by |
| --- | --- | --- | --- | --- |
| 1 | `generic-api-key` | `state/evidence/REVIEW-FIX-TEST-TREEWALK-DEDUPE-001/a2-negative-control.log` | 1 | `3b47e505` |
| 2 | `generic-api-key` | `.../a2-move-proof.log` | 1 | `3b47e505` |
| 3 | `generic-api-key` | `.../a2-move-proof.log` | 2 | `3b47e505` |
| 4 | `generic-api-key` | `.../a1-independent-premise.txt` | 1 | `3b47e505` |
| 5 | `generic-api-key` | `.../a1-independent-premise.txt` | 2 | `3b47e505` |

`3b47e505` = `evidence(REVIEW-FIX-TEST-TREEWALK-DEDUPE-001): verdicts APPROVED
both axes - 0 defects 0 FIX cards 2 OBS + full reviewer battery` (2026-12-27,
the Dec-27 tree-walk review lane banking its own proof logs). All five findings
share one rule, one directory, one commit.

Shape proof of the matched values (computed in-process; the values themselves
are never printed or banked): every matched span is
`length 64, charset lower-hex-only, regex [0-9a-f]{64}` and sits behind the
JSON key `"tokenSha256"` inside a machine-generated reviewer proof record
(`{"...": [...], "rawLengths": [...], "tipSpan": [...], "tokenSha256": "<64
hex>", "transforms": [...]}`). Only **2 distinct values** exist across the 5
findings (they repeat across the three files). `tokenSha256` is the reviewer's
own sha256 digest of a *source-code token string*, used to prove a byte-identical
test-tree move — a digest of source text, not a credential. The `generic-api-key`
rule matched on length + entropy alone (reported entropy 3.794–3.802, clearing
its 3.5 bar).

## A2 — credential-shape sweep (the false-positive verdict is evidence)

Own scanner `state/evidence/FIX-SEC-GITLEAKS-SHA256-EVIDENCE-001/cred-sweep.py`
(38 independent credential-shape patterns: GitHub classic/fine-grained/oauth/
serverless PAT families, OpenAI/Anthropic, Stripe, AWS access-key + secret
assignment, Slack token/config/webhook, PEM/OpenSSH/PGP private-key headers,
long Bearer values in headers and code, GitLab, Google API key + OAuth refresh
+ service-account JSON, npm, JFrog, Twilio, SendGrid, Mailgun, Heroku, JWT,
Discord, Telegram, Hugging Face, Grafana, webhook secrets, Tailscale, docker
`auth` base64, password-in-URL, generic secret assignment) run over three
corpora, reporting only corpus/path/line/pattern/length — never a value:

| corpus | size | credential-shaped hits |
| --- | --- | --- |
| the 3 flagged files | 3 files | **0** |
| the whole flagged evidence directory | 27 files | **0** |
| regression-window diff `12b72a27..HEAD`, added lines only | 12,441 lines | **0** |

Verdict: **false positives, zero real secrets, no rotation, no history
rewrite.** The stop-branch of the contract (any credential-shaped value →
STOP + block `needs_input` + owner decides rotation) was NOT triggered.
Raw output: `state/evidence/FIX-SEC-GITLEAKS-SHA256-EVIDENCE-001/cred-shape-sweep.json`.

## A3 — the fix: narrowest documented mechanism, per precedent `76ab0a8f`

One additional `[[allowlists]]` entry in the repo-root `.gitleaks.toml`:

- `targetRules = ["generic-api-key"]` — exactly the one rule that fired;
- `paths = ['''state/evidence/REVIEW-FIX-TEST-TREEWALK-DEDUPE-001/.*''']` —
  exactly the one directory holding all five findings;
- `[extend] useDefault = true` stays as-is (defaults extended, not replaced);
- a dated rationale comment with the measured counts, the sweep result and a
  review-by date (2026-06-28, quarterly on the precedent's cadence).

Explicitly NOT done: no rule disabled; the existing `FIX-CI-GITLEAKS-REGRESSION-001`
entry (RU-VOICE-SWEEP-001 scope) is not widened, reordered or edited; no
`.gitleaks.toml` section reordered; the banked evidence logs are immutable, so
nothing in `state/evidence/REVIEW-FIX-TEST-TREEWALK-DEDUPE-001/` is redacted,
rewritten, renamed or deleted; no CI workflow change (the entry is
auto-discovered by the plain CI command).

Why path-scoping and not content-scoping: a `regexes` allowlist keyed on the
`"tokenSha256": "<hex>"` shape would apply repo-wide, so a future real secret
elsewhere that happens to sit next to that key would be blinded. Path+rule
scoping keeps the rest of the repository under the rule and keeps the one
directory under every other rule.

## A4 — the gate stays ARMED after the change

Three measurements, all with the CI-pinned gitleaks 8.30.1, banked unpiped:

1. **armed** — the fix tree scanned with a scratch copy of the config that is
   the live file MINUS this card's entry (the live file is never mutated for
   the probe): the same 5 findings still fire, exit 1.
   `state/evidence/FIX-SEC-GITLEAKS-SHA256-EVIDENCE-001/armed-without-new-entry.log`
2. **green** — the fix tree scanned with the live config: 0 findings, exit 0.
   `state/evidence/FIX-SEC-GITLEAKS-SHA256-EVIDENCE-001/gitleaks-after.log`
3. **not blinded** — negative-control probe in a scratch git repo carrying the
   fixed config: inside the scoped directory a planted GitHub-PAT-shaped value
   STILL fires (the `github-pat` rule is untouched by the `targetRules` scope)
   while the `tokenSha256`-shaped 64-hex value is allowed, and outside the
   scoped directory a 64-hex generic-api-key-shaped value STILL fires.
   `state/evidence/FIX-SEC-GITLEAKS-SHA256-EVIDENCE-001/negative-control.log`

## A5 — acceptance is proven in CI, not locally

After push: resolve the newest run for the close sha
(`gh run list --workflow=ci.yml --limit 1 --json databaseId,headSha,status`),
wait for completion, then read the `security` job STEP table
(`gh api repos/.../actions/runs/<id>/jobs`) and show `Secret scan (gitleaks)` =
success AND the steps behind it (JS dependency audit, Rust advisory audit,
SBOM) executed with a real conclusion instead of `skipped`. A job-level green
is not the evidence. Banked to
`state/evidence/FIX-SEC-GITLEAKS-SHA256-EVIDENCE-001/ci-security-steps.txt`.

## Gates (lane tier only)

This card touches `.gitleaks.toml` plus ledger/evidence markdown and JSON — no
Rust, no frontend, no pack data. No `cargo` and no release-tier sweep. Gate
battery = the gitleaks measurements above (A1/A4) + `validate_handoff.py
--require-explicit-ledger-records` exit 0 + the deleted-line census on the
shared ledger files. The 7 pre-existing validator WARNs stay unchased (out of
scope; `LEDGER-OPTIONAL-RECORDS-001` owns five of them).

## SIM

Harness/config change (not product code) → one append-only entry in
`~/.hermes/sim/lts.md` per the sim-changelog skill.

---

## Run 2 addendum (2026-12-28) - A5 CI resolution + dependency block

A5 ran to its honest limit: CI run 52261415127 (head 68d678f1) shows Secret scan
(gitleaks) SUCCESS and JS dependency audit executed GREEN - the card's own defect
(secret-scan red shadowing the tail) is cleared and verified in CI. The step behind
the former shadow, Rust advisory audit, now fails on its own pre-existing red
(zbus RUSTSEC-2026-0724 + field-offset 0.3.6 yanked; Cargo.lock byte-identical to
the last-green run's for both crates) and keeps SBOM skipped. That red is outside
this lane's scope (config hygiene only; no dependency changes), so it is filed as
FIX-SEC-CARGO-AUDIT-RUSTSEC-2026-0724-001 and this card dependency-blocks on it;
the step-table re-check and ledger close follow the RESUME POINT in
state/evidence/FIX-SEC-GITLEAKS-SHA256-EVIDENCE-001/gates.log. No evidence log was
rewritten; gates.log stays append-only.
