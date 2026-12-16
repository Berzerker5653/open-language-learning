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
- [x] ci.sh + ci.yml each carry the five previously-missing steps (bullet 1-2).
- [x] 10 formerly-orphan tests execute green locally; counts in gates.log.
- [x] checker exits 0 on the landed tree; orphan or unapproved drift exits 1
      (proven red in BOTH directions by a deliberate one-step removal, restored).
- [x] ci.sh venv python == ci.yml pin (version proof in gates.log).
- [x] a CI schemas-job run shows the new steps executing (run id + step-table
      excerpt banked in gates.log). PARTIAL at run 2: run 49675795732 banks the
      wiring; execution past step 12 is fail-fast-skipped by the pre-existing
      RU-004 stress red (gates.log §8; full proof is recipe step 4 below).
      CLOSED at run 3: runs 49732101024 (head 9de972b6, first head carrying
      both parent fixes) + 49735057893 (cd5dbd5c) — schemas steps 1-35 ALL
      success, zero skipped (gates.log [12]).
- [x] ledger: this notes file + task-state + ROADMAP record.

## RUN 3 CLOSE (2026-12-15, board run 3 — recipe executed, card DONE)
Both dependency parents landed (FIX-RU-STRESS-SUP4-BRUISE-001 a5f582bf;
FIX-JA-SUP3-FULLWIDTH-001 d77f598c), both verified ancestors of the resume
head cd5dbd5c. Recipe executed 1:1: guard re-read drift: 0 at the new head;
full battery first attempt (unit lts-driftguard-ci003) went red at
web:fmt:check — a red of THIS card's making (versioned venv .venv-py312
missing from the prettier/eslint/git ignore lists; gates.log [11]), repaired
by b77a7216 (three ignore files, generated-artifact entries only), second
attempt (unit lts-driftguard-ci004, tree b77a7216) = "CI OK" CI_SH_EXIT=0
(ci-local-postfix.log; gates.log [10]); CI step-table proof banked from runs
49732101024 + 49735057893 (schemas steps 1-35 ALL success, zero skipped;
gates.log [12]). SIM entry NOT double-appended (appended at run-2 evidence
commit df0daed8, per the handoff). Foreign sibling WIP in the shared tree
(ux-live-walk.py, WORD-TIMING-001 jsonls, ADVERSARIAL-UX dir) never touched.

## RUN 2 HANDOFF (2026-12-15, board run 2; run 1 died at the 80/80 iteration cap)
All card code is merged: d938b1d3 (drift closure, 10 orphans wired both sides,
derived python pin, checker + pins) + f542a156 (R4 token-order fix). Evidence:
state/evidence/FIX-CI-DRIFT-GUARD-001/{gates.log,prove-red.log,
ci-local-2026-12-15-run2.log}. The card cannot self-verify its last two legs
because of THREE pre-existing, out-of-lane reds on main (gates.log §6-§8):
1. RU stress row ru.lex.sup4.wb05.bruise (a25fbf45) — owned by
   FIX-RU-STRESS-SUP4-BRUISE-001 (t_63425f07; duplicate t_4ead4655 pending
   archive). Red-ships CI schemas step 12 and now also the local mirror.
2. lint ja-JP warning on supply-2026-12-14-ja3.jsonl/100 form "ＡＳＣＩＩ"
   (29dfa4bd) — follow-up card FIX-JA-SUP3-FULLWIDTH-001 created run 2.
3. CI-only: catalog pins ru 0.5.7 while only 0.5.6 is published (owner gate
   O-05) — owned by RU-REPUBLISH-057-001 (t_55446456). Locally invisible
   (audio already present); red-ships 6 CI jobs' restore step.
This card's languages/** freeze + the JA-park directive make (1)/(2)
untouchable here; manufacturing green (allowlist, step removal, gate
weakening) is explicitly forbidden. Block is kind=dependency on (1)+(2).

### REMAINING RECIPE (run 3 — start only when BOTH t_63425f07 and
### FIX-JA-SUP3-FULLWIDTH-001 are done)
1. ~/gaming-active check; git pull; shared-tree sweep (git status --short;
   foreign WIP = comment only, never revert).
2. Re-run the guard: `python3 scripts/check_ci_step_inventory.py` on the new
   HEAD must read drift: 0 (content lanes like to touch ci files; a fresh
   drift finding here is a NEW card, not this one's).
3. Full battery detached: systemd-run --user --collect --unit=lts-driftguard-ci003
   bash -lc 'cd ~/game-dev/LTS && { bash scripts/ci.sh; echo CI_SH_EXIT=$?; }'
   — require the final "CI OK"; bank the log as
   state/evidence/FIX-CI-DRIFT-GUARD-001/ci-local-postfix.log; refresh the
   gates.log §6 numbers.
4. Poll the CI run on the last landed fix sha (gh run list --branch main);
   bank the schemas step table into gates.log §8: step 12 SUCCESS + steps 13-35
   EXECUTED (checker inventory, kanji/build-aux mirrors, finalize suites, the
   8 orphan python pins) + the run id. Other-job reds may persist (O-05,
   JS audit) — attribute, never "fix" them here.
5. If a wired step is newly red because of the fix commits: one repair pass
   per the contract (fix code, never weaken the pin); a red in a step this
   card wired that is NOT covered by the three known reds = investigate first.
6. Ledger: task-state FIX-CI-DRIFT-GUARD-001 → done (+summary, evidence paths),
   tick the last acceptance box above; commit
   `ledger(FIX-CI-DRIFT-GUARD-001): close — full battery CI OK + CI step-table proof`;
   push.
7. kanban_complete t_09358bf1 with gates+shas. The SIM entry was appended at
   the run-2 evidence commit (tooling card) — do NOT double-append.
