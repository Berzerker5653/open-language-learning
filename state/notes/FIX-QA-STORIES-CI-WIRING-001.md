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
