# FIX-JA-LEXICON-V1-CI-RED-001 — the ja lexicon verb gate has been red in CI for every run in the scan window; make the python gate leg run again

## Why this card exists

Discovered by FIX-QA-STORIES-CI-WIRING-001 (board `t_2131a3e9`, finding recorded in
`state/evidence/FIX-QA-STORIES-CI-WIRING-001/gates.log`). That card added one discover line
each for `scripts/test_qa_stories.py` to `scripts/ci.sh` and the `.github/workflows/ci.yml`
schemas job. When CI ran (run `49298169193`, schemas job `151683051586`), the new step was
enumerated as **step 16 but SKIPPED**, because step 14 `python scripts/check_ja_lexicon.py`
fails the fail-fast job.

Consequence, and the real reason for this card: **everything behind step 14 is not running
in CI at all** — `test_ja_lexicon_check.py` pins, `audit_content_templates` + its pins,
`audit_learner_copy` + its pins, and the newly wired `test_qa_stories.py` pins. The repo's
python gate leg has been silently half-disabled for at least the last 45 CI runs.

Board graph direction: this card has **no prerequisites** and dispatches now;
`FIX-QA-STORIES-CI-WIRING-001` is its CHILD and is blocked until this lands — its only
remaining acceptance item is banking the step-16 excerpt from the first green schemas run.
(No ROADMAP `dependencies` edge from this card to that one — the validator requires listed
prerequisites to be `done`, and the blocked card is not; the card carries `dependencies: []`
and the direction lives in the board graph.)

## Measured state (HEAD f419bc7a, 2026-12-14)

- `scripts/check_ja_lexicon.py` exits **1** with **67** `[VIOLATION]` lines.
  Reproduced locally under BOTH interpreters with byte-identical violation sets
  (`.venv/bin/python` and system `python3` 3.14.9) — not an environment artifact.
- CI history (45 most recent `ci.yml` runs, back to 2026-12-01): the step is **never**
  `success` — `failure` on every SHA that reached it, `skipped` when an earlier step died.
- Per-file violation counts: `supply-2026-12-03-ja2.jsonl` 43, `supply-2026-11-30.jsonl` 24,
  singles in `city.jsonl`, `health.jsonl`, `leisure.jsonl`, `transport.jsonl`.
  All 67 rows have `part_of_speech = "verb"`.
- The gate was wired into CI by `8f5770c6` (FIX-PACK-K65-001, 2026-11-27) reporting
  **0 hard violations** then (see the FIX-M1-CONTENT-JA-001 / FIX-PACK-K65-001 ledger rows).
  The flagged rows come from the later supply batches.

## The rule and the suspicion to test (do not assume it)

`scripts/check_ja_lexicon.py` docstring: *"V1 a verb row's primary kana form must EQUAL its
kana reading"*, written to lock out the 2026-10-05 ai-screening `fix_reading` corruption
(class: real-but-wrong `-masu` readings such as かえりざく for "to go back"). As coded:

```python
kana_reading = next((x["text"] for x in readings if x.get("script") == "hiragana"), None)
primary = next((x["text"] for x in forms if x.get("is_primary")), "")
if kana_reading and primary != kana_reading:      # V1
```

Measured shape of the flagged rows — ordinary, dictionary-correct verb entries:

| id | primary form | kana form | kana reading |
|---|---|---|---|
| `ja.lex.sup2.relationships.yurusu` | 許す | ゆるす | ゆるす |
| `ja.lex.sup2.comm.hayameru` | 早める | はやめる | はやめる |
| `ja.lex.sup2.parcel.shuuka` | 集荷 | しゅうか | しゅうか |

So V1 as written fires on **every kanji-primary verb row**, which is the intended pack
shape, while the corruption class it targets is a mismatch between the row's kana FORM and
its kana READING (ゆるす vs かえりざく). Two candidate causes, and the lane must decide
between them **with evidence**, not by preference:

- **H1 — the rows are wrong.** The supply batches declared suru-nouns / wrong POS or wrong
  form/reading pairs, and the pack's own convention (learned from the FIX-M1-CONTENT-JA-001
  rows) requires something the supply rows do not satisfy. Fix = correct the rows + re-bake
  affected audio per `lts-pack-audio-qa`.
- **H2 — the rule is over-broad.** V1 should compare the row's kana form against its kana
  reading (still catching かえりざく/かえる) instead of demanding a kana *primary* form.
  Fix = narrow the rule **and prove the narrowing with a positive control**: a synthetic
  row of the original corruption class must still FAIL, and the 8-test suite
  `scripts/test_ja_lexicon_check.py` must pin both the new positive and the new negative.

**Gate-integrity rule (binding):** do not add rows to the `ALLOW` allow-list to get green,
and do not relax V1 without (a) per-row or per-class dictionary evidence and (b) a positive
control pinning the corruption class still red. The ratchet in
`scripts/test_ja_lexicon_check.py` exists precisely so the allow-list can only shrink.
A rule change is a gate change: it needs the evidence in this card's `gates.log` and the
paired review card, like any other gate edit.

## Scope

In scope: `scripts/check_ja_lexicon.py`, `scripts/test_ja_lexicon_check.py`, the ja-JP
lexicon rows the decision touches (`languages/ja-JP/lexicon/*.jsonl`), the media manifest /
re-bakes if any learner surface changes, `state/evidence/FIX-JA-LEXICON-V1-CI-RED-001/`.

Out of scope: `.github/workflows/ci.yml`, `scripts/ci.sh` (already wired; the qa_stories and
ja_lexicon_check steps need no change), RU content, catalog/publish/version bumps.

## Acceptance

1. `python3 scripts/check_ja_lexicon.py` exits **0** locally (repo venv and system python
   both, violation set empty) with the decision (H1 rows fixed, or H2 rule narrowed) written
   up in `state/evidence/FIX-JA-LEXICON-V1-CI-RED-001/gates.log`, including the per-class
   evidence for every one of the 67 rows (or the group argument plus a per-file table).
2. `python3 -m unittest discover -s scripts -p 'test_ja_lexicon_check.py'` green, and if the
   rule was narrowed, the suite gains a **positive-control** test proving the original
   `-masu` corruption class still violates.
3. A CI `ci.yml` **schemas** job reaches and passes `Run python scripts/check_ja_lexicon.py`,
   with the run id + the steps 14-20 excerpt banked in the same `gates.log` — the visible
   proof that the whole python tail is enforced again (`test_ja_lexicon_check.py`,
   `test_qa_stories.py`, `audit_content_templates`, `audit_learner_copy` all `success`).
4. `python3 tools/validate_handoff.py --require-explicit-ledger-records` green.
5. Ledger close: task-state + KANBAN row + this card's ROADMAP record; no publish, no tag,
   no version bump.

## Context pointers

- `state/evidence/FIX-QA-STORIES-CI-WIRING-001/gates.log` — the discovery, CI step table,
  history scan, local reproduction, row shapes.
- `state/notes/FIX-M1-CONTENT-JA-001.md` and the FIX-PACK-K65-001 / FIX-M1-CONTENT-JA-001
  rows in `tasks/KANBAN.md` — why the gate exists, the D-009 corruption class, the
  allow-list history (4 rows allow-listed, ratcheted by tests).
- `docs/review/ai-screening-2026-10-05/applied.jsonl` — the original corruption source.
- `languages/ja-JP/lexicon/supply-2026-11-30.jsonl`, `supply-2026-12-03-ja2.jsonl` — the
  batches carrying 67 of the flagged rows; `FIX-SUPPLY-JA-BATCH-AUDIT-001` graded the
  11-30 batch for a different defect class (text/reading/gloss alignment), not this one.
