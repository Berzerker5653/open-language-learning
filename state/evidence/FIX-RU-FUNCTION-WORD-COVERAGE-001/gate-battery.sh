#!/usr/bin/env bash
# FIX-RU-FUNCTION-WORD-COVERAGE-001 lane gate battery (ru lane).
# Identical invocation shape to the parent card's gate-battery.sh; $1 = log prefix directory.
set -uo pipefail
cd /home/hunter/game-dev/LTS
OUT=$1
VENV=.venv-py312/bin/python
: > "$OUT/gates.log"
run() {
  local name=$1; shift
  echo "== STEP: $name :: $*" | tee -a "$OUT/gates.log"
  "$@" >> "$OUT/gates.log" 2>&1
  local rc=$?
  echo "-- exit $rc: $name" | tee -a "$OUT/gates.log"
  printf '%s\t%s\n' "$rc" "$name" >> "$OUT/exits.tsv"
  return 0
}
: > "$OUT/exits.tsv"
run validate_handoff   "$VENV" tools/validate_handoff.py --require-explicit-ledger-records
run ru_stress_gate     "$VENV" scripts/check-ru-stress-paradigm.py --check
run ru_stress_tests    "$VENV" scripts/test_check_ru_stress_paradigm.py
run derive_forms_check "$VENV" scripts/derive-ru-forms.py --check
run langpack_validate  cargo run -q -p lts-langpack-cli -- validate languages/ru-RU
run langpack_lint      cargo run -q -p lts-langpack-cli -- lint languages/ru-RU
run langpack_test      cargo run -q -p lts-langpack-cli -- test languages/ru-RU
run qa_stories         "$VENV" tools/qa_stories.py --pack languages/ru-RU
run audit_content_tpl  "$VENV" tools/audit_content_templates.py languages/ja-JP languages/ru-RU
run audit_learner_copy "$VENV" tools/audit_learner_copy.py
echo "== summary (exit<TAB>step) ==" | tee -a "$OUT/gates.log"
cat "$OUT/exits.tsv" | tee -a "$OUT/gates.log"
awk -F'\t' '$1!=0{bad++} END{print "nonzero steps:", bad+0}' "$OUT/exits.tsv" | tee -a "$OUT/gates.log"