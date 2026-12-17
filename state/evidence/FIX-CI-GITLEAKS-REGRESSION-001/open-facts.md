# FIX-CI-GITLEAKS-REGRESSION-001 — open facts (reproduction + classification)

Recorded 2026-12-17 (MST) by the worker at card open. All numbers below come
from the fetched CI logs / local scan outputs of this session — nothing
recalled.

## 1. CI red timeline (per-job + per-step, fetched from the run source)

| run | head sha | created (UTC) | security job | failing step |
|---|---|---|---|---|
| 49983636399 | b5a7379c | 2026-12-17 05:26 | success | — (all 13 jobs green; platform-bundles skipped) |
| 49987067692 | ae8c2a8b | 2026-12-17 05:51 | failure | step 3 Secret scan (gitleaks); steps 4-10 skipped |
| 49992656813 | 5d23af58 | 2026-12-17 06:31 | failure | step 3 Secret scan (gitleaks); steps 4-10 skipped |
| 49998664221 | b7b177a4 | 2026-12-17 07:12 | failure | gitleaks — "leaks found: 1060", 1797 commits, 4.52 GB, 1m54s |
| 50008453495 | 5c3d28ef | 2026-12-17 08:16 | failure | (same shape) |
| 50019722375 | 1e464d37 | 2026-12-17 09:22 | failure | (same shape) |
| 50025032680 | 6c116dd4 | 2026-12-17 09:51 | failure (confirmed at check; run in progress on other jobs) | (same shape) |

Card-premise correction: the card names b7b177a4 / run 49998664221 as first
appearance. Measured first red = run 49987067692 @ ae8c2a8b; introducing
commit = 9700f970 (first commit of window b5a7379c..b7b177a4, RU-VOICE-SWEEP
P2 interim evidence). The 1060 count matches the findings attributed to
9700f970 exactly.

Because the security job is fail-fast, the JS-audit / Rust-audit / SBOM steps
have not executed on any red run in this window (per-step tables fetched for
49987067692 and 49992656813 — steps 4-10 skipped).

## 2. Window scope check

`git diff b5a7379c..b7b177a4 -- .github/ scripts/ci.sh` and `-- .gitignore`:
EMPTY. The workflow definition and ignore rules are unchanged across the
window — the red comes from content added by the window's commits, not from a
scan-scope change.

## 3. Local reproduction (CI-equivalent)

- Tool: gitleaks 8.30.1 (exact CI-pinned version), local binary
  ~/.local/bin/gitleaks.
- Tree: clean hardlink clone of 6c116dd4 (no sibling WIP, full history) —
  CI's checkout equivalent.
- Command: `gitleaks detect --source . --redact --report-format json
  --report-path findings-head.json --no-banner` (CI shape + JSON report).
- Result: 1814 commits scanned, ~5,747,120,961 bytes (5.75 GB) in 2m31s,
  **leaks found: 2294**, exit 1.

## 4. Finding distribution (from the JSON report)

By rule: generic-api-key = 2294 (the ONLY rule firing).

By commit x file:

| commit | file | findings |
|---|---|---|
| 9700f970 | state/evidence/RU-VOICE-SWEEP-001/population-input-bosgame.jsonl | 1060 |
| 6c116dd4 | state/evidence/RU-VOICE-SWEEP-001/s1s2-population-tiered.jsonl | 1060 |
| 6c116dd4 | state/evidence/RU-VOICE-SWEEP-001/ear-sampling-queue.jsonl | 101 |
| 6c116dd4 | state/evidence/RU-VOICE-SWEEP-001/s1s2-piper-confirm.jsonl | 24 |
| 6c116dd4 | state/evidence/RU-VOICE-SWEEP-001/piper-confirm-input.jsonl | 24 |
| 6c116dd4 | state/evidence/RU-VOICE-SWEEP-001/piper-confirm-summary.json | 24 |
| 6c116dd4 | state/evidence/RU-VOICE-SWEEP-001/tier-summary.json | 1 |

Match shapes: 2293 findings match the JSON-field shape (a field named `key`
whose value is a dot-separated pack content id); 1 finding (tier-summary.json
line 276) is a lexicon id inside a JSON array, match spanning a line break.
Finding entropy range: 3.50-4.22 (rule threshold 3.5).

## 5. Real-vs-false-positive classification (card step 2)

Verdict: ALL 2294 findings are FALSE POSITIVES in machine-generated evidence
text. ZERO real secrets. The card's stop-and-escalate branch (real secret ->
owner rotation, block) is NOT triggered; no history rewrite is implied.

Measurements behind the verdict:

1. Every one of the 12,456 values of the `key` field across the 7 files
   matches the pack content-id shape `^[a-z]{2}(\.[a-z0-9._-]+)+$`
   (two-letter language namespace + dot-separated segments) — 0 exceptions.
   These are clip/lexicon identifiers (ru.contrast.*, ru.lex.*, ru.sent.*
   families), the same id namespace the pack content tools use.
2. Credential-format sweep over all 7 files — patterns: ghp_ (GitHub PAT),
   sk- (OpenAI-style), AKIA (AWS), xox* (Slack), AIza (Google), glpat-
   (GitLab), npm_ , github_pat_, PEM "BEGIN ... PRIVATE" headers — ZERO hits.
3. The same sweep over the whole window diff b5a7379c..b7b177a4: zero real
   hits (two explained substring artifacts: "task-state" contains sk- +
   state; "PNPM_HOME" matches an npm_ pattern case-insensitively).
4. Rule mechanics (gitleaks v8.30.1 default config, rule at lines 637-663):
   keyword (key/access/api/token/...) + separator + 10-150-char value +
   entropy >= 3.5. The rule's own built-in allowlist exempts only digit-free
   values (`^[a-zA-Z_.-]+$`); the numeric-suffix content ids (brat-0,
   zapisat2, stories202611) clear the rule and slip past that allowlist.

## 6. Exclusion mechanism — design + empirical validation

Chosen: repo-root `.gitleaks.toml`, `[extend] useDefault = true`, ONE
`[[allowlists]]` entry with `targetRules = ["generic-api-key"]` +
`paths = ['state/evidence/RU-VOICE-SWEEP-001/.*']` + dated justification
description (review-by 2026-03-17). Rejected alternatives and why: see
state/notes/FIX-CI-GITLEAKS-REGRESSION-001.md "Triage decision".

Scratch-repo validation (gitleaks 8.30.1, throwaway repo, deleted after):

| probe | expected | observed |
|---|---|---|
| baseline, no config: finding shape in/out of scope | fires everywhere | 3/3 fired |
| with config: shape inside allowed path | suppressed | suppressed |
| with config: shape outside allowed path | fires | fired |
| with config: DIFFERENT rule's finding inside allowed path | fires | fired (openai-shaped probe) |
| config discovery | auto, no --config | auto-discovered at repo root |

config.go (v8.30.1) semantics confirmed by source read: `extend()` merges
rules by id and APPENDS allowlists (default global allowlists — images,
fonts, the config file itself — survive); `[[allowlists]]` entries carrying
`targetRules` attach to the named rule after extend and are validated to
exist.

## 7. Next steps (this card)

1. Ledger open commit (ROADMAP + task-state + KANBAN + notes + this file).
2. Fix commit: `.gitleaks.toml`. Local full-history scan of the fix tree
   must report 0 findings BEFORE push.
3. Push -> CI run at the fix commit -> security job green -> attribution
   banked (ci-attribution file + gates.log + findings-classification.csv).
4. Ledger close commit -> push -> its CI run green (zero new reds vs the
   recorded 49983636399 state).

## Closeout attribution (orchestrator, 2026-12-17 ~03:45 MST)

- Green run: 50027360454 @ 76ab0a8f (fix commit) — completed, conclusion success; security job success; ZERO non-green jobs across the run. The fail-fast-skipped steps (JS audit, Rust audit, SBOM) are restored to executing.
- Independent re-verification (orchestrator, from disk, not from the worker's report): classification CSV = 2294 rows, every verdict false-positive-evidence-text, every ruleID generic-api-key, 0 duplicate (commit,file,startLine) keys, file scope = exactly the 7 RU-VOICE-SWEEP-001 evidence files across commits 9700f970 + 6c116dd4; independent credential-format re-sweep (ghp_ / sk- / AKIA / xox / AIza / glpat / npm_ / PEM-header) over all sweep evidence files = 0 hits. Zero real secrets CONFIRMED at a second seat; the card's stop-branch stays untriggered.
- Reconciliation note: the worker's "12,456 key values" is scoped to the 7 flagged files; a whole-directory count finds 12,624 — the 168 extras live in 2 NON-flagged files (build-calib-input.py, calib-analysis.json) and are calibration pair labels (e.g. "R1-old-voice::ru.lex.sup4.wb05.corn"), zero credential shapes. The allowlist path scope (state/evidence/RU-VOICE-SWEEP-001/.*) covers the whole directory, so those are excluded from generic-api-key too — consistent with the documented review-by 2026-03-17.
- Acceptance check: (1) security green at the fix commit — PASS (run 50027360454, per-job above); (2) every finding classified, per-finding table in evidence — PASS (2294-row CSV committed); stop-branch not triggered — PASS (zero real secrets, independently re-swept); (3) narrowest documented exclusion with dated justification — PASS (.gitleaks.toml: ONE rule x ONE evidence dir, review-by 2026-03-17, defaults extended not replaced, scratch-repo validated); (4) zero new reds — PASS (whole-run success vs the recorded green state, run 49983636399 attribution file).
- Close path: run 671 exhausted the iteration cap (80/80) AFTER banking classification + fix + CI verification; orchestrator closed inline per the publish/JS-audit precedent. Card: t_a31306dd (board lts).


## Run 672 addendum (worker retry, 2026-12-17 ~03:33 MST)

Run 671 (iteration cap 80/80) shipped the classification + fix + CI verification
but died before banking the fix-tree re-scan and the per-job attribution file;
the orchestrator then committed the evidence (5a444ee1) and ledger close
(442ec310) inline. Run 672 (this worker) completed the two missing artifacts
and the close-commit verification:

1. **Local full-history re-scan at the fix tree** (the verification the fix
   commit 76ab0a8f promised "before push" but never banked): clean hardlink
   clone at 76ab0a8f, gitleaks 8.30.1, CI-shape command `detect --source .
   --redact` — 1816 commits, 5.75 GB, 2m31s, **no leaks found, exit 0**
   (rescan-fixtree-76ab0a8f.log). The allowlist clears the red on the real
   tree, not only in the scratch-repo probe.
2. **Per-job CI attribution file** banked: ci-attribution-50027360454.txt —
   run 50027360454 @ 76ab0a8f per-job table (fetched from the run source),
   per-job diff vs the recorded green baseline run 49983636399 = EMPTY
   (identical 13-job set, 12 success + platform-bundles skipped) -> zero new
   reds confirmed at the job level, not just the whole-run conclusion.
3. **Close-commit run**: 50031871337 @ 442ec310 (ledger close) was queued at
   attribution time; result appended below once completed.
4. Ledger re-validated at HEAD before this commit: `validate_handoff.py
   --require-explicit-ledger-records` PASSED (14666 data files; the three
   optional-task WARNs are pre-existing and unrelated).

Close-commit / final-head run record (run 672, completed 2026-12-17 ~03:56 MST):

- Run 50031871337 @ 442ec310 (orchestrator ledger close): CANCELLED by the
  run-672 evidence push (cancel-in-progress) before completing -- superseded.
- Run 50032563557 @ e4126a0c (run-672 evidence head): attempt 1 completed
  FAILURE -- security job, gitleaks DOWNLOAD step only: "gzip: stdin: not in
  gzip format" / "tar: Error is not recoverable" (the curl of the pinned
  gitleaks 8.30.1 tarball returned a non-gzip body; transient GitHub
  release-download infra blip; the scan never executed). NOT caused by the
  evidence-only commit; the identical workflow was green at the fix commit
  (50027360454) and every other job of this run passed (12 success,
  platform-bundles skipped). Attempt 2 (gh run rerun --failed, security job
  only): completed SUCCESS -- whole-run conclusion success, security job
  success. Final head e4126a0c is CI-green.
- Zero-new-reds verdict: the 13-job set is identical across the fix-commit
  run (50027360454), the cancelled close run, and the final-head run; the
  only red anywhere in this window was the transient gitleaks-download
  infra failure, resolved by re-run. Acceptance stands as recorded above
  (the fix-commit run 50027360454 green is the authoritative security-green
  evidence; the final head is confirmed green on re-run).
