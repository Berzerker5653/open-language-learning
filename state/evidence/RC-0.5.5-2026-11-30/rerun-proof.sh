#!/usr/bin/env bash
# Re-run of the install-gate proofs (2026-11-30) after fixing the argv-order bug in
# build-rc-both.sh's proof() python (size/pid swapped → catalog entry never re-pinned
# to the candidate version → fetch failed at catalog resolution, no download attempted).
# All seven gates + ladder-guard + build + inspect + install round-trips were green in
# the first pass; this re-run covers ONLY install-gate-proof(fetch-script) per pack,
# against the SAME archives (main-tree dist/, sha256 recorded in SUMMARY).
set -uo pipefail
MAIN=/home/hunter/game-dev/LTS
WT=/home/hunter/.hermes/cache/scratch/lts-pub-ru055-ja0410/work
E_RU=$MAIN/state/evidence/RC-0.5.5-2026-11-30
E_JA=$MAIN/state/evidence/RC-0.4.10-2026-11-30
CATALOG_LIVE=$MAIN/catalog/packs.json

proof() { # proof <pack> <pack_id> <version> <E> <archive>
  local pack=$1 pid=$2 ver=$3 E=$4 archive=$5
  {
    echo
    echo "== install-gate proof RERUN (argv-order fix, same archive) =="
    PROOF=$WT/tmp/proof-$pack-2
    rm -rf "$PROOF"; mkdir -p "$PROOF/pack"
    cp -al "$MAIN/languages/$pack" "$PROOF/pack/$pack"
    find "$PROOF/pack/$pack" -name '*.wav' -delete   # unlink only; main-tree bytes untouched
    local sha_local size_local
    sha_local=$(sha256sum "$archive" | cut -d' ' -f1)
    size_local=$(stat -c%s "$archive")
    python3 - "$CATALOG_LIVE" "$PROOF/catalog.json" "file://$archive" "$sha_local" "$size_local" "$pid" "$ver" <<'PY'
import json, sys
cat = json.load(open(sys.argv[1]))
for p in cat["packs"]:
    if p["pack_id"] == sys.argv[6]:
        p["version"] = sys.argv[7]
        p["url"] = sys.argv[3]
        p["sha256"] = sys.argv[4]
        p["size_bytes"] = int(sys.argv[5])
json.dump(cat, open(sys.argv[2], "w"), indent=2)
PY
    echo "\$ scripts/fetch-pack-audio.sh --pack-dir $PROOF/pack/$pack --catalog $PROOF/catalog.json --work-dir $PROOF/dl"
    "$MAIN/scripts/fetch-pack-audio.sh" --pack-dir "$PROOF/pack/$pack" --catalog "$PROOF/catalog.json" --work-dir "$PROOF/dl"
    echo "PROOF_EXIT=$?"
  } >>"$E/install-gate-proof.txt" 2>&1
  local pc; pc=$(sed -n 's/^PROOF_EXIT=//p' "$E/install-gate-proof.txt" | tail -1)
  # replace the last proof line in SUMMARY (append corrected line, mark old as superseded)
  sed -i 's/^install-gate-proof(fetch-script)             exit=1$/install-gate-proof(fetch-script)             exit=1 (SUPERSEDED: build-script argv-order bug, see RERUN block below)/' "$E/SUMMARY.txt"
  printf '%-44s exit=%s\n' "install-gate-proof(fetch-script) RERUN" "$pc" >>"$E/SUMMARY.txt"
  echo "$pack proof rerun exit=$pc"
}

proof ru-RU org.openlanguage.ru-ru.reference 0.5.5 "$E_RU" "$MAIN/dist/rc-0.5.5/ru-ru-reference-0.5.5.lpk"
proof ja-JP org.openlanguage.ja-jp.reference 0.4.10 "$E_JA" "$MAIN/dist/rc-0.4.10/ja-jp-reference-0.4.10.lpk"
echo PROOF_RERUN_DONE
