# FIX-QA-STORIES-CI-WIRING-001 — wire the qa_stories regression pins into CI

## Origin
Found by REVIEW-FIX-JA-STORIES-QA-BAND-001 (finding F-1, board t_b83f6b83,
2026-12-14). The pins exist and pass (`./.venv/bin/python -m unittest
scripts/test_qa_stories.py` → 5/5) but NOTHING runs them in CI: the python
job enumerates script tests file-by-file — `scripts/ci.sh` lines ~123-131
(test_new_pack, test_derive_kanji_radicals, test_voice_guard,
test_build_aux_lexicon, test_audit_content_templates, test_audit_learner_copy)
and `.github/workflows/ci.yml` ~394-401 (test_new_pack, test_ja_lexicon_check,
test_qa_asr, test_check_ru_stress_paradigm). A future lane could break the
band-resolution or pack-script-skip behavior of tools/qa_stories.py and CI
would stay green.

## Scope (small, two files)
Add one discover line each, mirroring the sibling pattern exactly:
- `scripts/ci.sh`: `.venv/bin/python -m unittest discover -s scripts -p 'test_qa_stories.py'`
- `.github/workflows/ci.yml` (the python/schemas job that runs the other
  scripts/test_*.py files): `python -m unittest discover -s scripts -p 'test_qa_stories.py'`
Nothing else. Do NOT touch tools/qa_stories.py, the pin file, the schema, or
pack data. Do NOT convert the pins to pytest.

## Acceptance
1. Both files carry the line; local `bash scripts/ci.sh` python leg (or the
   two added commands run directly on the repo venv) green 5/5.
2. Push and confirm the next CI python job run executes the new line
   (gh run view --log-failed / the step shows the discover command).
3. Ledger: this card is tooling-only — no ROADMAP acceptance beyond the card
   itself; ledger close with the CI run id as evidence (write a gates.log
   under state/evidence/FIX-QA-STORIES-CI-WIRING-001/ with the run id + step
   excerpt) and validate_handoff --require-explicit-ledger-records green.
4. SIM hook: harness change → one ~/.hermes/sim/lts.md entry.

## Context pointers
- Pin file docstring states the repo-venv requirement (pymorphy3); the CI
  python job already installs tools/requirements.txt into .venv (check the
  job's venv setup line and match how sibling script tests are invoked there).
- Behavior being protected (pins, do not edit): explicit story band key wins,
  id-segment fallback, unknown_band safety net armed, sections_skipped named
  NOTE for non-Cyrillic packs, sections RUN for Cyrillic packs.

## Close — 2026-12-14 (run 3, board t_2131a3e9)
Wiring f419bc7a shipped unchanged; both acceptance legs now met.
- Leg 1: local `./.venv/bin/python -m unittest discover -s scripts -p
  'test_qa_stories.py'` → Ran 5 tests / OK, exit 0 (confirmed three times:
  runs 1-2 at f419bc7a, run 3 at the resume HEAD 482e78b7).
- Leg 2: CI run 49307758291 (headSha 8d01295a, schemas job 151716725032,
  conclusion success) executes step 16 `python -m unittest discover -s
  scripts -p 'test_qa_stories.py'` → Ran 5 tests in 0.830s / OK on the
  runner's Python 3.12.16; reproduced in the post-ledger run 49311460517
  (job 151729844185, 0.912s / OK). Steps 14-20 all success, so the whole
  python tail is enforced again.
- Runs 1-2 blocked the card on acceptance item 2: pre-existing step 14
  `check_ja_lexicon.py` failed the fail-fast job, leaving step 16 enumerated
  but skipped (run 49298169193). The red gate was NOT relaxed and the card
  touched no checker, pin, lexicon row, schema or pack data; the wait was
  filed as FIX-JA-LEXICON-V1-CI-RED-001 (board t_60c9a32f, parent of this
  card) and closed on its own V1 narrowing.
- Full step tables, job-log excerpts, the 45-run attribution scan of the
  pre-existing red and the local re-runs:
  state/evidence/FIX-QA-STORIES-CI-WIRING-001/gates.log (RESUME POINT).
