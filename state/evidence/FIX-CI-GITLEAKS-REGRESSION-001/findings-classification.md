# FIX-CI-GITLEAKS-REGRESSION-001 — findings classification

Every gitleaks finding on main at head `6c116dd4` (2294 total; the
card-filing figure of 1060 is the `9700f970` subset) classified
real-vs-false-positive. Verdict for ALL 2294: **FALSE POSITIVE — machine-
generated evidence text. Zero real secrets.** The card's step-2a stop branch
(real secret -> owner rotation, block) is NOT triggered; no history rewrite
is implied anywhere.

## Per-finding table

`findings-classification.csv` (same directory) — 2294 rows, one per finding,
keyed by (commit, file, startLine); verified 0 duplicate keys, so the triple
is a complete per-finding identity. Columns: verdict, commit (8-char), file,
startLine, endLine, entropy, ruleID. Every row's verdict is
`false-positive-evidence-text`; every row's ruleID is `generic-api-key`.

## Population structure

| commit | file | findings | what the file is |
|---|---|---|---|
| 9700f970 | state/evidence/RU-VOICE-SWEEP-001/population-input-bosgame.jsonl | 1060 | P2 interim: the 5,897-clip sweep population staged for BOSGAME tiering (one JSON row per clip: key, wav path, text) |
| 6c116dd4 | state/evidence/RU-VOICE-SWEEP-001/s1s2-population-tiered.jsonl | 1060 | P3: the same population with tiering results (screen/voice/tier/counters/heard) |
| 6c116dd4 | state/evidence/RU-VOICE-SWEEP-001/ear-sampling-queue.jsonl | 101 | P3: ear-sampling queue rows |
| 6c116dd4 | state/evidence/RU-VOICE-SWEEP-001/s1s2-piper-confirm.jsonl | 24 | P3: piper confirmation-chain rows |
| 6c116dd4 | state/evidence/RU-VOICE-SWEEP-001/piper-confirm-input.jsonl | 24 | P3: confirmation-chain inputs |
| 6c116dd4 | state/evidence/RU-VOICE-SWEEP-001/piper-confirm-summary.json | 24 | P3: confirmation-chain summary |
| 6c116dd4 | state/evidence/RU-VOICE-SWEEP-001/tier-summary.json | 1 | P3: tier summary (lexicon-id list inside a JSON array; the match spans a line break into the next key) |

All 7 files are RU-VOICE-SWEEP-001 voice-sweep evidence — the same card
family the regression window caught mid-flight (P2 landed at `9700f970`,
inside window b5a7379c..b7b177a4; P3 landed later at `6c116dd4`, which is why
head carries 2294 rather than the card-filing 1060).

## Why each finding is a false positive (measured)

1. **Content of the matched values.** 2293 of 2294 findings match the JSON
   field shape: a field named `key` whose value is a dot-separated pack
   content id (clip/lexicon identifiers in the ru.contrast.* / ru.lex.* /
   ru.sent.* namespaces — e.g. the palatalization/stress/voicing contrast
   clips and lexeme rows the sweep tiered). The 2294th is a lexicon id
   inside a JSON array (tier-summary.json line 276).
2. **Exhaustive value check.** Every one of the 12,456 values of the `key`
   field across the 7 files matches the content-id shape
   `^[a-z]{2}(\.[a-z0-9._-]+)+$` — 0 exceptions. These are the same ids the
   pack content tools (manifest, lexicon, qa gates) reference.
3. **Credential-format sweep — files.** Patterns for GitHub PAT (ghp_),
   OpenAI-style (sk- with marker), AWS (AKIA), Slack (xox*), Google (AIza),
   GitLab (glpat-), npm (npm_), github_pat_, and PEM private-key headers:
   ZERO hits across all 7 files.
4. **Credential-format sweep — window diff.** The same patterns swept over
   the whole regression window diff b5a7379c..b7b177a4: zero real hits. Two
   substring artifacts explained and dismissed: "task-state" contains the
   sk- + state substring; "PNPM_HOME" matches an npm_ pattern
   case-insensitively. Neither is a credential shape.
5. **Rule mechanics.** The default generic-api-key rule (gitleaks v8.30.1
   config/gitleaks.toml lines 637-663) matches keyword + separator + a
   10-150-char value with entropy >= 3.5. Finding entropies measured
   3.50-4.22. The rule's OWN built-in allowlist exempts only digit-free
   values (`^[a-zA-Z_.-]+$`) — the numeric-suffix content ids (brat-0,
   zapisat2, stories202611) clear both the length/entropy bars and that
   allowlist, which is exactly why 1060 of 5897 rows fire and the rest do
   not.

## Disposition

No finding is a credential; nothing to rotate; no evidence file edited
(immutable records); no rule disabled. The exclusion is the narrowest
documented mechanism — ONE rule-targeted, path-scoped `[[allowlists]]` entry
in the new repo-root `.gitleaks.toml`, with the dated justification and
review-by date carried in the file itself and in
state/notes/FIX-CI-GITLEAKS-REGRESSION-001.md ("Triage decision"). Every
other rule still scans the excluded directory; the rule still scans
everything else; the default global allowlists are untouched.