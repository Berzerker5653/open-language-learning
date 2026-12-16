#!/usr/bin/env bash
# FIX-RU-LEX-PRTF-LEXEME-SCOPE-001 — re-run of the two battery steps that failed
# for WORKTREE ENVIRONMENT reasons, not content reasons:
#   langpack_test        error[media_unbuilt] 5892 assets "none present" — pack audio
#                        is not committed (CI restores it from the published archives);
#                        mirrored into the worktree as symlinks from the audio store.
#   writing_practice_pin proc-macro panic: tauri::generate_context!() needs the built
#                        frontend at apps/desktop/dist, which exists only in the shared
#                        tree; mirrored as a symlink.
# Same commands, same tree, nothing about the lexicon changed between runs.
set -uo pipefail
WT=$1
OUT=$2
cd "$WT" || exit 1
VENV=/home/hunter/game-dev/LTS/.venv-py312/bin/python
export CARGO_TARGET_DIR=/home/hunter/game-dev/LTS/target
: > "$OUT/exits-rerun.tsv"
run() {
  local name=$1; shift
  echo "== RERUN STEP: $name :: $*" | tee -a "$OUT/gates.log"
  "$@" >> "$OUT/gates.log" 2>&1
  local rc=$?
  echo "-- rerun exit $rc: $name" | tee -a "$OUT/gates.log"
  printf '%s\t%s\n' "$rc" "$name" >> "$OUT/exits-rerun.tsv"
  return 0
}
run langpack_test        cargo run -q -p lts-langpack-cli -- test languages/ru-RU
run writing_practice_pin cargo test -p lts-desktop --lib -- --exact tests::writing_check_ru_inflected_forms_light_usage_chips
echo "== rerun summary (exit<TAB>step) ==" | tee -a "$OUT/gates.log"
cat "$OUT/exits-rerun.tsv" | tee -a "$OUT/gates.log"
# combined final view: original exits with the two mirrored-asset steps replaced
awk -F'\t' 'NR==FNR{r[$2]=$1; next}{v=($2 in r)?r[$2]:$1; print v"\t"$2}' \
  "$OUT/exits-rerun.tsv" "$OUT/exits.tsv" | sort -k2 > "$OUT/exits-final.tsv"
echo "== FINAL (mirrored-asset steps replaced by their rerun) ==" | tee -a "$OUT/gates.log"
cat "$OUT/exits-final.tsv" | tee -a "$OUT/gates.log"
awk -F'\t' '$1!=0{bad++} END{print "nonzero steps:", bad+0}' "$OUT/exits-final.tsv" | tee -a "$OUT/gates.log"
