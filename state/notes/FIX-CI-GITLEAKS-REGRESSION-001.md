# FIX-CI-GITLEAKS-REGRESSION-001 — notes contract

Board: lts `t_a31306dd`. Lane scope: CI secret-scan hygiene ONLY — no pack
audio/manifest, no engine, no publish surfaces. Date opened: 2026-12-17 (MST).
Card-first: this ledger (ROADMAP + task-state + KANBAN + this contract +
open-facts evidence) lands BEFORE the fix commit.

## Problem (measured, not recalled)

The CI `security` job's gitleaks step (gitleaks 8.30.1, `detect --source .
--redact` over the FULL history via `fetch-depth: 0`) is red on every main run
whose history includes commit `9700f970` (RU-VOICE-SWEEP-001 P2 interim
evidence — the first commit of the regression window `b5a7379c..b7b177a4`):

- Last green security run: 49983636399 @ `b5a7379c` — all 13 jobs success
  (platform-bundles skipped); attribution banked at
  state/evidence/FIX-CI-JS-DEPENDENCY-AUDIT-001/ci-attribution-499836399.txt.
- First red run — CORRECTS THE CARD PREMISE (the card said first appearance
  `b7b177a4` / run 49998664221): 49987067692 @ `ae8c2a8b` (2026-12-17
  05:51 UTC) already had step 3 "Secret scan (gitleaks)" = failure, with
  steps 4-10 (JS audit, Rust audit, SBOM) skipped by fail-fast. Re-measured
  per-step for 49992656813 @ `5d23af58` too: same shape.
- The card's run 49998664221 @ `b7b177a4` reported "leaks found: 1060"
  (1797 commits, 4.52 GB, 1m54s). Red persists: 50008453495 @ `5c3d28ef`,
  50019722375 @ `1e464d37`, 50025032680 @ `6c116dd4` (security=failure
  confirmed at check time).
- The window touched NO `.github/` and NO `.gitignore` content (diff measured
  empty) — scan scope and workflow are unchanged; the findings come from
  content the window's commits added.

## Reproduction (local, CI-equivalent)

gitleaks 8.30.1 (the exact CI-pinned version) at a clean hardlink clone of
`6c116dd4` (current head), CI's command shape plus a JSON report:
`gitleaks detect --source . --redact --report-format json --report-path <f>
--no-banner`. Result: 1814 commits scanned, ~5.75 GB, 2m31s, **2294
findings**. The card-filing figure is fully reproduced and explained: 1060 of
the 2294 are attributed to `9700f970` (the file it added); the other 1234
arrive with RU-VOICE-SWEEP-001 P3 `6c116dd4` (six more files, same directory,
same rule) — the 17 commits between `b7b177a4` and head add them, which is
why head carries more findings than the card's run saw.

## Classification — all 2294 findings are false positives; zero real secrets

One rule: `generic-api-key`. One directory: `state/evidence/
RU-VOICE-SWEEP-001/` (7 files). Two commits: `9700f970` (1060 findings,
population-input-bosgame.jsonl) and `6c116dd4` (1234 findings across six more
files of the same directory).

Mechanism: every JSONL row is a machine-generated voice-sweep record whose
field named `key` carries a dot-separated pack content id (clip/lexicon
identifiers in the ru.contrast.* / ru.lex.* namespaces). The default rule
(gitleaks v8.30.1 config/gitleaks.toml, rule at lines 637-663) matches
keyword + separator + a 10-150-char value with entropy >= 3.5; numeric-suffix
content ids (brat-0, zapisat2, stories202611) clear both bars. The rule's OWN
built-in allowlist exempts only digit-free values (`^[a-zA-Z_.-]+$`), so the
numeric ids slip through it. The single non-JSONL finding
(tier-summary.json line 276) is a lexicon id inside a JSON array whose match
spans a line break into the next key.

Verification (measured, not eyeballed):

- All 12,456 values of the `key` field across the 7 files match the pack
  content-id shape `^[a-z]{2}(\.[a-z0-9._-]+)+$` — ZERO exceptions.
- Credential-format sweep over all 7 files (ghp_, sk-, AKIA, xox*, AIza,
  glpat-, npm_, github_pat_, PEM BEGIN headers): ZERO hits.
- The window diff `b5a7379c..b7b177a4` swept for the same formats: zero real
  hits. Two substring artifacts explained: "task-state" contains the
  "sk-" + "state" substring, and "PNPM_HOME" matches an npm_ pattern
  case-insensitively — neither is a credential shape.
- Finding entropy range 3.50-4.22 against the rule threshold 3.5.
- Per-finding table: 2294 rows keyed by (commit, file, startLine) — verified
  unique (0 duplicate triples) — in
  state/evidence/FIX-CI-GITLEAKS-REGRESSION-001/findings-classification.csv.

The card's step-2a stop condition (REAL secret -> owner rotation, block) is
NOT triggered: nothing to rotate, no history rewrite implied.

## Triage decision — path-scoped, rule-targeted exclusion

Fix: a new repo-root `.gitleaks.toml` extending the shipped default rules
(`[extend] useDefault = true`) with ONE `[[allowlists]]` entry:
`targetRules = ["generic-api-key"]` + `paths = ['state/evidence/
RU-VOICE-SWEEP-001/.*']` + a description carrying the dated justification and
review-by date. The file is auto-discovered by the plain CI command (verified
empirically — NO workflow change needed).

Why this is the narrowest documented mechanism:

- Rule-scoped: every other rule still scans those paths, and
  generic-api-key still scans everything else. Exactly one rule's behavior
  changes, and only inside one closed card's evidence directory.
- Directory-scoped rather than the exact 7 files: RU-VOICE-SWEEP-family
  follow-up evidence (re-bake campaigns and the like) is the same content
  class; file-exact scoping would re-red CI on the first new file and need a
  ledger edit per file. Still narrow — one card-specific directory regex.
- REJECTED alternatives: per-finding `.gitleaksignore` entries (2294 lines,
  fingerprints hash the match content so any regeneration of the evidence
  silently invalidates them, and no per-entry justification is possible);
  commit-sha ignores (would also hide real secrets inside those two commits);
  a repo-wide pattern exclusion of the content-id shape (broader behavior
  change than a hypothetical future false positive justifies); editing the
  evidence files (immutable records); disabling the rule (the card forbids
  wholesale audit-off / silent suppression).

Mechanism verified in a scratch repo BEFORE touching the real one: with the
config in place (1) the finding shape inside an allowed path is suppressed,
(2) the same shape OUTSIDE the path still fires, (3) a DIFFERENT rule's
finding inside the allowed path still fires (openai-shaped probe), (4) a
repo-root `.gitleaks.toml` is auto-discovered with no `--config` flag. The
default global allowlists are untouched — config.go `extend()` appends
allowlists rather than replacing them.

## Verification plan

1. Local: full-history gitleaks scan of the fix tree (clean clone of local
   HEAD carrying the config) must report 0 findings.
2. CI: security job green on the run at the fix commit; run id + per-job
   attribution banked in state/evidence/FIX-CI-GITLEAKS-REGRESSION-001/.
3. Zero new reds: per-job comparison against the recorded green state of run
   49983636399 (13 jobs success, platform-bundles skipped).
4. `python3 tools/validate_handoff.py --require-explicit-ledger-records`
   green at the close commit.

## Close record

(filled at close — see state/evidence/FIX-CI-GITLEAKS-REGRESSION-001/
gates.log + ci-attribution-*.txt)