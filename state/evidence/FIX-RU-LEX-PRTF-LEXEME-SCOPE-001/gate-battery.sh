#!/usr/bin/env bash
# FIX-RU-LEX-PRTF-LEXEME-SCOPE-001 gate battery (ru lane).
# Same 10 steps as the parent lane's state/evidence/FIX-RU-SUP4-BRUISE-FORMS-001/gate-battery.sh,
# plus this card's own locks. Run against the isolated worktree so every exit code
# is attributable to THIS lane (the shared tree carries another lane's uncommitted
# lexicon+audio WIP and cannot give attributable results).
# $1 = worktree root, $2 = output directory
set -uo pipefail
WT=$1
OUT=$2
mkdir -p "$OUT"
cd "$WT" || exit 1
VENV=/home/hunter/game-dev/LTS/.venv-py312/bin/python   # pinned pymorphy3 env (outside the worktree)
export CARGO_TARGET_DIR=/home/hunter/game-dev/LTS/target  # reuse the shared build cache
: > "$OUT/gates.log"
: > "$OUT/exits.tsv"
run() {
  local name=$1; shift
  echo "== STEP: $name :: $*" | tee -a "$OUT/gates.log"
  "$@" >> "$OUT/gates.log" 2>&1
  local rc=$?
  echo "-- exit $rc: $name" | tee -a "$OUT/gates.log"
  printf '%s\t%s\n' "$rc" "$name" >> "$OUT/exits.tsv"
  return 0
}
run validate_handoff     "$VENV" tools/validate_handoff.py --require-explicit-ledger-records
run ru_stress_gate       "$VENV" scripts/check-ru-stress-paradigm.py --check
run ru_stress_tests      "$VENV" scripts/test_check_ru_stress_paradigm.py
run derive_forms_check   "$VENV" scripts/derive-ru-forms.py --check
run langpack_validate    cargo run -q -p lts-langpack-cli -- validate languages/ru-RU
run langpack_lint        cargo run -q -p lts-langpack-cli -- lint languages/ru-RU
run langpack_test        cargo run -q -p lts-langpack-cli -- test languages/ru-RU
run qa_stories           "$VENV" tools/qa_stories.py --pack languages/ru-RU
run audit_content_tpl    "$VENV" tools/audit_content_templates.py languages/ja-JP languages/ru-RU
run audit_learner_copy   "$VENV" tools/audit_learner_copy.py
# --- this card's own locks ---
run policy_proof         "$VENV" state/evidence/FIX-RU-LEX-PRTF-LEXEME-SCOPE-001/verify_policy.py
run repair_idempotence   "$VENV" state/evidence/FIX-RU-LEX-PRTF-LEXEME-SCOPE-001/check_idempotence.py
run sweep_wt_root        "$VENV" state/evidence/FIX-RU-LEX-PRTF-LEXEME-SCOPE-001/sweep_pos_forms_wtroot.py
run writing_practice_pin cargo test -p lts-desktop --lib -- --exact tests::writing_check_ru_inflected_forms_light_usage_chips
echo "== summary (exit<TAB>step) ==" | tee -a "$OUT/gates.log"
cat "$OUT/exits.tsv" | tee -a "$OUT/gates.log"
awk -F'\t' '$1!=0{bad++} END{print "nonzero steps:", bad+0}' "$OUT/exits.tsv" | tee -a "$OUT/gates.log"
