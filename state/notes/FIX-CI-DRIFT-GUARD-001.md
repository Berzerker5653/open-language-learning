# FIX-CI-DRIFT-GUARD-001 — close both-direction CI drift, wire 10 orphan tests, add step-inventory drift checker

Source: PROGRAM-REVIEW-2026-12-15 §3 (state/notes/PROGRAM-REVIEW-2026-12-15.md), Wave A.
Board card: t_09358bf1 (lts).

## Measured starting state (review, re-verified at card start)
- CI-side steps the local mirror never ran: `scripts/test_qa_asr.py`,
  `scripts/test_check_ru_stress_paradigm.py` (ci.yml schemas job; ci.sh had zero hits).
  Also measured this card: the two rust-static bash gates
  `scripts/test-stage-aligner-sidecar.sh` / `scripts/test-stage-pack-bundle.sh`
  ran in CI only (same drift direction).
- Local-only steps no workflow ran: `test_derive_kanji_radicals.py`,
  `test_build_aux_lexicon.py`, `scripts/build-aux-lexicon.py --check` (ci.sh only).
- 10 orphan test files invoked nowhere: scripts/test_bake_bestof.py,
  scripts/test_build_morphology_table.py, scripts/test_check_ja_reading_punct.py,
  scripts/test_fix_pack_transliterations.py, scripts/test_grammar_labels.py,
  scripts/test-finalize-appimage.sh, scripts/test-finalize-deb.sh,
  tools/test_qa_stories.py, tools/test_readability_gate.py, tools/test_word_timing.py.
- Python pin drift: CI pins 3.12 (actions/setup-python); ci.sh built `.venv`
  from host python (3.14.x here).
- `scripts/test-finalize-deb.sh` was RED at HEAD: its fixture mirrors the
  pre-7cd1fe49 tauri Depends line; finalize-deb.sh now hard-fails any package
  lacking gstreamer1.0-plugins-good (ADR-0024). A stale pin in a test nothing
  ran - precisely why the orphan class is dangerous.

## Frozen contract
1. ci.sh gains the two CI-side python steps + the two staging bash gates
   (at CI's position, before fmt).
2. ci.yml schemas job gains the three local-only steps (mirrored verbatim,
   including the discover shapes so step ids stay identical).
3. All 10 orphans wired into BOTH enumerations. Two adjunctions, each
   documented in-file:
   - tools/test_word_timing.py ported pytest-style -> unittest.TestCase
     (requirements.txt carries no pytest; unittest would collect the bare
     functions as ZERO tests - a vacuous green). Bodies byte-verified
     unchanged (AST first-statement + statement-count + line-presence).
   - scripts/test-finalize-deb.sh fixture Depends re-pinned to today's tauri
     output (auto-detected libs + configured gstreamer1.0-plugins-good);
     the gstreamer hard-requirement check itself is untouched - gate stays
     as strict or stricter.
4. ci.sh builds its venv from the python version parsed out of
   .github/workflows/ci.yml (single source; uv --seed venv `.venv-pyXY`,
   fallback pythonXY; no host-interpreter `python3 -m venv`).
5. New scripts/check_ci_step_inventory.py (stdlib-only, runs at the top of
   ci.sh and early in the CI python job) enforces:
   R1 every test file runs in CI AND ci.sh (no orphans);
   R2 CI steps must run locally unless an allow-list entry carries a reason;
   R3 local steps must run in CI (no local-only drift);
   R4 ci.sh derives its python pin from the workflows, never host venv;
   R5 allow-list entries that run in both/neither are stale -> fail.
   scripts/test_check_ci_step_inventory.py pins all rule classes on fixture
   trees plus a live-tree zero-findings assertion, wired into both enumerations.
6. Allow-list (CI-only, reasons in-file): scripts/smoke-desktop.sh, tools/sbom.py.

GATE INTEGRITY: this card names its gate-file changes (ci.sh, ci.yml).
Nothing is removed or relaxed; step counts go strictly up.

## Acceptance
- [ ] ci.sh + ci.yml each carry the five previously-missing steps (bullet 1-2).
- [ ] 10 formerly-orphan tests execute green locally; counts in gates.log.
- [ ] checker exits 0 on the landed tree; orphan or unapproved drift exits 1.
- [ ] ci.sh venv python == ci.yml pin (version proof in gates.log).
- [ ] a CI schemas-job run shows the new steps executing (run id + step-table
      excerpt banked in gates.log).
- [ ] ledger: this notes file + task-state + ROADMAP record.
