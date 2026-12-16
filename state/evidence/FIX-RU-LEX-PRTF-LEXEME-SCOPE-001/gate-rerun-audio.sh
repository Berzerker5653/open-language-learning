#!/usr/bin/env bash
# FIX-RU-LEX-PRTF-LEXEME-SCOPE-001 — pass 3 of the two external-asset steps.
# Why a third pass was needed, in one line: the worktree's audio symlinks pointed
# at the SHARED TREE's clip store, and FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001
# (t_670a6543) has re-baked two clips there WITHOUT COMMITTING either the wav or
# its manifest row, so the tree's audio no longer matches HEAD:
#   ru.lex.synthesis4.zamer.wav  disk 0a5e2de3…  HEAD manifest 19df44d8…
#   ru.lex.critical3.ustav.wav   disk 0f4bba92…  HEAD manifest 9b63a502…
# Both "disk" hashes are recorded in that card's own handoff as its new takes, so
# the mismatch is attributable to their in-flight work, not to this lane (which
# touches neither row nor the manifest). The two clips are therefore re-pointed at
# the PUBLISHED-PACK copies under dist/variants/, whose sha256 equals exactly what
# the committed manifest declares — i.e. the worktree now holds HEAD audio + HEAD
# manifest + this lane's lexicon change, nothing else.
set -uo pipefail
WT=$1
OUT=$2
AUDITED=/home/hunter/game-dev/LTS/dist/variants/packs/resources/packs/org.openlanguage.ru-ru.reference/media
cd "$WT" || exit 1
for id in ru.lex.synthesis4.zamer ru.lex.critical3.ustav; do
  ln -sfn "$AUDITED/$id.wav" "$WT/languages/ru-RU/media/$id.wav"
  printf 'repointed %s -> audited copy, sha256 %s\n' "$id" "$(sha256sum "$WT/languages/ru-RU/media/$id.wav" | cut -d' ' -f1)"
done
VENV=/home/hunter/game-dev/LTS/.venv-py312/bin/python
export CARGO_TARGET_DIR=/home/hunter/game-dev/LTS/target
: > "$OUT/exits-rerun2.tsv"
run() {
  local name=$1; shift
  echo "== RERUN2 STEP: $name :: $*" | tee -a "$OUT/gates.log"
  "$@" >> "$OUT/gates.log" 2>&1
  local rc=$?
  echo "-- rerun2 exit $rc: $name" | tee -a "$OUT/gates.log"
  printf '%s\t%s\n' "$rc" "$name" >> "$OUT/exits-rerun2.tsv"
  return 0
}
run langpack_test        cargo run -q -p lts-langpack-cli -- test languages/ru-RU
run writing_practice_pin cargo test -p lts-desktop --lib -- --exact tests::writing_check_ru_inflected_forms_light_usage_chips
echo "== pass-3 summary ==" | tee -a "$OUT/gates.log"; cat "$OUT/exits-rerun2.tsv" | tee -a "$OUT/gates.log"
# final view: base exits, overridden by rerun, overridden by rerun2
awk -F'\t' 'FNR==1&&NR!=1{} NR==FNR{r[$2]=$1;next}{v=($2 in r)?r[$2]:$1;print v"\t"$2}' \
  <(cat "$OUT/exits.tsv"; tail -n +1 "$OUT/exits-rerun.tsv"; tail -n +1 "$OUT/exits-rerun2.tsv") \
  "$OUT/exits.tsv" | sort -k2 > "$OUT/exits-final.tsv"
echo "== FINAL (all external-asset steps replaced by their last pass) ==" | tee -a "$OUT/gates.log"
cat "$OUT/exits-final.tsv" | tee -a "$OUT/gates.log"
awk -F'\t' '$1!=0{bad++} END{print "nonzero steps:", bad+0}' "$OUT/exits-final.tsv" | tee -a "$OUT/gates.log"
