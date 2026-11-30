#!/usr/bin/env bash
# Dual release-candidate build (2026-11-30) for board t_b9628f10
# (RU-REPUBLISH-055-001 + sibling ja 0.4.10 in the same owner-gated window):
#   ru-RU 0.5.5  — carries ee01f4b5 RU-ASR-REPAIR-001 (cp.p18/p20/p21 re-takes)
#   ja-JP 0.4.10 — carries FIX-M5-CONTENT-JA-001 + JA-INTONATION-LESSON-001 + FIX-M6-CONTENT-JA-001
# Baselines (published, KEEP forever as rollback targets): ru 0.5.4, ja 0.4.7.
# NO gh release create, NO tag, NO catalog re-pin in this script — the publish
# act stays owner-gated (grant must be stamped as a comment on t_b9628f10).
# Playbook: skill lts-pack-audio-qa references/pack-release-publication.md,
# scripts precedenced by RC-0.5.4-2026-11-29/build-rc-ru-0.5.4.sh + RC-0.4.7-2026-11-29.
set -uo pipefail
MAIN=/home/hunter/game-dev/LTS
WT=${RC_WT:-/home/hunter/.hermes/cache/scratch/lts-pub-ru055-ja0410/work}
E_RU=${RC_E_RU:-$MAIN/state/evidence/RC-0.5.5-2026-11-30}
E_JA=${RC_E_JA:-$MAIN/state/evidence/RC-0.4.10-2026-11-30}
D=${RC_D:-$WT/dist/rc-both}
P_RU=$MAIN/state/evidence/RC-0.5.4-2026-11-29     # published 0.5.4 (catalog-pinned, KEEP)
P_JA=$MAIN/state/evidence/RC-0.4.7-2026-11-29     # published 0.4.7 (catalog-pinned, KEEP)
CATALOG_LIVE=$MAIN/catalog/packs.json
mkdir -p "$(dirname "$WT")"
SHA=$(git -C "$MAIN" rev-parse HEAD)
[ "$SHA" = "$(git -C "$MAIN" rev-parse origin/main)" ] || { echo "RC_BOTH_PREFLIGHT_FAIL HEAD!=origin/main"; exit 1; }
if [ ! -e "$WT/.git" ]; then
  git -C "$MAIN" worktree add --detach "$WT" "$SHA"
fi
cd "$WT"
export PATH="$HOME/.cargo/bin:$HOME/.npm-global/bin:$HOME/.local/bin:/usr/local/bin:/usr/sbin:/usr/bin:/bin"
export CARGO_TARGET_DIR=/home/hunter/.hermes/cache/scratch/lts-cargo-shared-rc
mkdir -p "$E_RU" "$E_JA" "$D"

# media bytes are gitignored: hardlink ONLY the wavs into the worktree's
# checked-out media dir (tracked manifest.jsonl/words.jsonl stay HEAD's).
cp -al "$MAIN/languages/ru-RU/media/"*.wav "$WT/languages/ru-RU/media/"
cp -al "$MAIN/languages/ja-JP/media/"*.wav "$WT/languages/ja-JP/media/"
# lts-desktop build needs the gitignored UI dist — hardlink the current main-tree copy
rm -rf "$WT/apps/desktop/dist"
cp -al "$MAIN/apps/desktop/dist" "$WT/apps/desktop/dist"

# hard preflight: per-pack worktree wav count == manifest rows (media-nesting trap)
fail=0
for pack in ru-RU ja-JP; do
  rows0=$(wc -l <"languages/$pack/media/manifest.jsonl")
  wavs0=$(ls "languages/$pack/media/"*.wav 2>/dev/null | wc -l)
  printf 'PREFLIGHT %s manifest_rows=%s media_wav_files=%s\n' "$pack" "$rows0" "$wavs0"
  [ "$rows0" -eq "$wavs0" ] || fail=1
done
[ "$fail" -eq 0 ] || { echo "RC_BOTH_PREFLIGHT_FAIL media nesting/missing"; exit 1; }

sec() { # sec <E-dir> <name> <cmd...>
  local E=$1 name=$2; shift 2
  { echo "\$ $*"; "$@"; echo "EXIT=$?"; } >"$E/$name.txt" 2>&1
  local code; code=$(sed -n 's/^EXIT=//p' "$E/$name.txt" | tail -1)
  printf '%-44s exit=%s\n' "$name" "$code" >>"$E/SUMMARY.txt"
}
norm() { sed 's/^ *//;s/  \+/ /g'; }

# exact state being validated (isolated HEAD worktree; media = hardlinks to main tree)
state_note() { # state_note <E-dir> <pack> <ver>
  local E=$1 pack=$2 ver=$3
  {
    echo "worktree=$WT (detached at $SHA; built from pushed main head $SHA)"
    echo "HEAD=$SHA"
    echo "media hardlinked from $MAIN (gitignored bytes; manifest tracked at HEAD)"
    echo "--- manifests as shipped ---"
    printf '%s  %s\n' "$(sha256sum "languages/$pack/manifest.yaml" | cut -c1-64)" "languages/$pack/manifest.yaml"
    grep -m1 '^version:' "languages/$pack/manifest.yaml"
    grep -m1 'content_license:' "languages/$pack/manifest.yaml"
    grep -q "^version: \"$ver\"" "languages/$pack/manifest.yaml" && echo "VERSION_STAMP_OK $ver" || echo "VERSION_STAMP_MISMATCH expected $ver"
  } >"$E/state.txt" 2>&1
  cat "$E/state.txt" >>"$E/SUMMARY.txt"
}

pack_build() { # pack_build <pack> <archive-name> <version> <prev-ver-label> <E> <P> <extra-gate:0|1>
  local pack=$1 name=$2 V=$3 prevlab=$4 E=$5 P=$6 extra=$7
  : >"$E/SUMMARY.txt"
  state_note "$E" "$pack" "$V"
  local src=languages/$pack
  for gate in validate lint test audit-curriculum audit-lexicon audit-licenses audit-sources; do
    sec "$E" "rc-$pack-$gate" cargo run -q -p lts-langpack-cli -- "$gate" "$src"
  done
  if [ "$extra" = 1 ]; then
    sec "$E" "rc-$pack-ladder-guard" python3 scripts/check-goal-ladder-reachability.py --pack-dir "$src"
  fi
  local archive="$D/$name-$V.lpk"
  rm -f "$archive"
  sec "$E" "rc-build-$pack" cargo run -q -p lts-langpack-cli -- build "$src" -o "$archive"
  {
    echo "archive: $archive"
    stat -c 'bytes=%s' "$archive"
    sha256sum "$archive"
  } >"$E/archive-$pack.txt" 2>&1
  cat "$E/archive-$pack.txt" >>"$E/SUMMARY.txt"
  sec "$E" "rc-inspect-$pack" cargo run -q -p lts-langpack-cli -- inspect "$archive"
  grep -E '^ *[0-9]+ +[0-9a-f]{12} ' "$E/rc-inspect-$pack.txt" | norm | LC_ALL=C sort >"$E/members-$pack.txt"
  local entries media rows sidecar
  entries=$(wc -l <"$E/members-$pack.txt")
  media=$(grep -cE ' media/[^ ]+\.wav$' "$E/members-$pack.txt")
  printf 'archive members=%s media_members=%s\n' "$entries" "$media" >>"$E/SUMMARY.txt"
  rows=$(wc -l <"languages/$pack/media/manifest.jsonl")
  printf 'manifest_rows=%s media_members=%s delta=%s\n' "$rows" "$media" "$((rows - media))" >>"$E/SUMMARY.txt"
  [ "$rows" -eq "$media" ] || echo "ROW/MEMBER MISMATCH $pack" >>"$E/SUMMARY.txt"
  sidecar=$(grep -cE ' media/words\.jsonl$' "$E/members-$pack.txt")
  printf 'words_sidecar_member=%s\n' "$sidecar" >>"$E/SUMMARY.txt"

  # member-level accounting against the PUBLISHED archive (catalog-pinned, KEEP)
  if [ -f "$P/members-$pack.txt" ]; then
    {
      echo "--- $pack: PUBLISHED $prevlab (KEEP as rollback) -> CANDIDATE $V (bytes + 12-hex hash + path) ---"
      echo "published $prevlab members = $(wc -l <"$P/members-$pack.txt")   candidate $V members = $entries"
      echo "identical (size+hash)   = $(LC_ALL=C comm -12 "$P/members-$pack.txt" "$E/members-$pack.txt" | wc -l)"
      echo "added in $V:"; LC_ALL=C comm -13 "$P/members-$pack.txt" "$E/members-$pack.txt"
      echo "removed in $V:"; LC_ALL=C comm -23 "$P/members-$pack.txt" "$E/members-$pack.txt"
      echo "changed-bytes (present on both sides, different size/hash):"
      LC_ALL=C comm -12 <(cut -d' ' -f3- "$P/members-$pack.txt" | LC_ALL=C sort) <(cut -d' ' -f3- "$E/members-$pack.txt" | LC_ALL=C sort) | while read -r m; do
        a=$(grep " $m\$" "$P/members-$pack.txt"); b=$(grep " $m\$" "$E/members-$pack.txt")
        [ "$a" = "$b" ] || printf 'CHANGED %s\n    %s: %s\n    %s: %s\n' "$m" "$V" "$b" "$prevlab" "$a"
      done > "$E/diff-$prevlab-to-$V-$pack.changes.txt"
      echo "changed_paths=$(grep -c '^CHANGED ' "$E/diff-$prevlab-to-$V-$pack.changes.txt")"
      cat "$E/diff-$prevlab-to-$V-$pack.changes.txt"
      echo
    } >"$E/diff-$prevlab-to-$V-$pack.txt" 2>&1
    head -8 "$E/diff-$prevlab-to-$V-$pack.txt" >>"$E/SUMMARY.txt"
  else
    printf 'accounting: no published %s member list for %s at %s/members-%s.txt\n' "$prevlab" "$pack" "$P" "$pack" >>"$E/SUMMARY.txt"
  fi

  local store="$D/store-$pack"; rm -rf "$store"
  sec "$E" "rc-install-$pack" cargo run -q -p lts-langpack-cli -- install "$archive" --store "$store"
  {
    echo "store layout: $(find "$store" -maxdepth 2 -mindepth 1 | sort | tr '\n' ' ')"
    echo "current pointer: $(cat "$store"/*/current 2>/dev/null | tr -d '\n')"
    echo "media files in installed tree: $(find "$store" -path '*/media/*' -name '*.wav' | wc -l)"
    echo "sidecar in installed tree: $(find "$store" -name words.jsonl | wc -l)"
  } >>"$E/install-$pack.txt" 2>&1
  head -6 "$E/install-$pack.txt" >>"$E/SUMMARY.txt"

  # install round-trip byte truth: every manifest row's sha matches the INSTALLED wav
  {
    echo "-- installed wav sha256 vs manifest rows --"
    python3 - "$store" "$src/media/manifest.jsonl" <<'PY'
import hashlib, json, sys, pathlib
store = pathlib.Path(sys.argv[1]); man = sys.argv[2]
wavs = {p.name: p for p in store.rglob("media/*.wav")}
bad = 0
for line in open(man, encoding="utf-8"):
    line = line.strip()
    if not line:
        continue
    r = json.loads(line)
    name = r["file"].split("/")[-1]
    p = wavs.get(name)
    if p is None:
        print("MISSING", name); bad += 1; continue
    if p.stat().st_size != r["bytes"] or hashlib.sha256(p.read_bytes()).hexdigest() != r["sha256"]:
        print("SHA/bytes MISMATCH", name); bad += 1
print("rows_checked=%d installed_mismatches=%d" % (sum(1 for l in open(man, encoding='utf-8') if l.strip()), bad))
PY
  } >>"$E/install-$pack.txt" 2>&1
  tail -1 "$E/install-$pack.txt" >>"$E/SUMMARY.txt"
  echo "$archive" > "$D/latest-$pack.archive"
  echo "$store" > "$D/latest-$pack.store"
}

# ru 0.5.5 (baseline published 0.5.4) — label '054'; ja 0.4.10 (baseline 0.4.7) — label '047'
# NOTE: labels are diff-file naming only; comm logic is version-agnostic.
pack_build ru-RU ru-ru-reference 0.5.5 054 "$E_RU" "$P_RU" 0
pack_build ja-JP ja-jp-reference 0.4.10 047 "$E_JA" "$P_JA" 1

# card-specific: ru repaired-row spot check (ee01f4b5) against the INSTALLED archive
{
  echo "-- ee01f4b5 repaired-row spot check (installed 0.5.5 archive vs HEAD manifest rows) --"
  if git -C "$MAIN" diff --quiet ee01f4b5 HEAD -- languages/ru-RU/media/manifest.jsonl; then
    echo "manifest-unchanged-since-ee01f4b5: VERIFIED"
  else
    echo "manifest-unchanged-since-ee01f4b5: FAILED (manifest drifted after the fix commit)"
  fi
  store=$(cat "$D/latest-ru-RU.store")
  python3 - "$store" languages/ru-RU/media/manifest.jsonl "$E_RU/members-ru-RU.txt" "$P_RU/members-ru-RU.txt" <<'PY'
import hashlib, json, sys
store, man, memb_new, memb_old = sys.argv[1:5]
ids = ["ru.sent.cp.p18", "ru.sent.cp.p20", "ru.sent.cp.p21"]
want = {}
for line in open(man, encoding="utf-8"):
    line = line.strip()
    if not line: continue
    r = json.loads(line)
    if r["id"] in ids: want[r["id"]] = (r["sha256"], r["bytes"])
import pathlib
wavs = {p.name: p for p in pathlib.Path(store).rglob("media/*.wav")}
def member_hash(members_file, rid):
    for l in open(members_file, encoding="utf-8"):
        if l.rstrip().endswith(f" media/{rid}.wav"):
            return l.split()[1]
    return None
ok = True
for rid in ids:
    sha_want, bytes_want = want[rid]
    p = wavs[f"{rid}.wav"]
    got = hashlib.sha256(p.read_bytes()).hexdigest(); size = p.stat().st_size
    old12 = member_hash(memb_old, rid)
    drift = "CHANGED vs published" if old12 != sha_want[:12] else "SAME as published (BAD: fix missing!)"
    if got != sha_want or size != bytes_want: ok = False; verdict = "MISMATCH"
    else: verdict = "OK"
    print(f"{rid}: installed sha {got[:16]}… size {size} -> {verdict}; {drift} (0.5.4 members hash {old12})")
print("REPAIRED_ROWS_SPOTCHECK", "VERIFIED" if ok else "FAIL")
PY
} >"$E_RU/repaired-rows-spotcheck.txt" 2>&1
tail -1 "$E_RU/repaired-rows-spotcheck.txt" >>"$E_RU/SUMMARY.txt"

# single draft catalog covering BOTH fresh archives
{ echo "\$ cargo run -q -p lts-langpack-cli -- catalog <ru-0.5.5.lpk> <ja-0.4.10.lpk> --file $D/packs.json ..."; \
  cargo run -q -p lts-langpack-cli -- catalog "$(cat "$D/latest-ru-RU.archive")" "$(cat "$D/latest-ja-JP.archive")" \
    --file "$D/packs.json" \
    --url-template 'https://github.com/Berzerker5653/open-language-learning/releases/download/{pack_id}-{version}/{filename}' \
    --platform-reports docs/platform/PLATFORM_REPORTS.yaml; echo "EXIT=$?"; } >"$E_RU/rc-draft-catalog.txt" 2>&1
cc=$(sed -n 's/^EXIT=//p' "$E_RU/rc-draft-catalog.txt" | tail -1)
printf '%-44s exit=%s\n' "rc-draft-catalog" "$cc" >>"$E_RU/SUMMARY.txt"
cp "$E_RU/rc-draft-catalog.txt" "$E_JA/rc-draft-catalog.txt"
cp "$D/packs.json" "$E_RU/rc-draft-catalog.json"; cp "$D/packs.json" "$E_JA/rc-draft-catalog.json"
grep -E '"(pack_id|version|sha256|size_bytes)"' "$D/packs.json" >>"$E_RU/SUMMARY.txt"

# install-gate proof per pack: fetch-pack-audio.sh against the RC archive via a
# file:// catalog pin, run on a wav-stripped copy of the pack tree (fresh checkout sim)
proof() { # proof <pack> <pack_id> <candidate-version> <E>
  local pack=$1 pid=$2 ver=$3 E=$4
  {
    echo "== install-gate proof: fetch-pack-audio.sh against RC archive ($pack) =="
    PROOF=$WT/tmp/proof-$pack
    rm -rf "$PROOF"; mkdir -p "$PROOF/pack"
    cp -al "$MAIN/languages/$pack" "$PROOF/pack/$pack"
    find "$PROOF/pack/$pack" -name '*.wav' -delete   # unlink only; main-tree bytes untouched
    local archive; archive=$(cat "$D/latest-$pack.archive")
    local sha_local size_local
    sha_local=$(sha256sum "$archive" | cut -d' ' -f1)
    size_local=$(stat -c%s "$archive")
    python3 - "$CATALOG_LIVE" "$PROOF/catalog.json" "file://$archive" "$sha_local" "$size_local" "$pid" "$ver" <<'PY'
import json, sys
cat = json.load(open(sys.argv[1]))
for p in cat["packs"]:
    if p["pack_id"] == sys.argv[6]:
        p["version"] = sys.argv[7]   # fetch script resolves entry by pack_id AND manifest version
        p["url"] = sys.argv[3]
        p["sha256"] = sys.argv[4]
        p["size_bytes"] = int(sys.argv[5])
json.dump(cat, open(sys.argv[2], "w"), indent=2)
PY
    echo "\$ scripts/fetch-pack-audio.sh --pack-dir $PROOF/pack/$pack --catalog $PROOF/catalog.json --work-dir $PROOF/dl"
    "$MAIN/scripts/fetch-pack-audio.sh" --pack-dir "$PROOF/pack/$pack" --catalog "$PROOF/catalog.json" --work-dir "$PROOF/dl"
    echo "PROOF_EXIT=$?"
  } >"$E/install-gate-proof.txt" 2>&1
  local pc; pc=$(sed -n 's/^PROOF_EXIT=//p' "$E/install-gate-proof.txt" | tail -1)
  printf '%-44s exit=%s\n' "install-gate-proof(fetch-script)" "$pc" >>"$E/SUMMARY.txt"
}
# fetch verifies url->sha against manifest rows (entry version = candidate).
proof ru-RU org.openlanguage.ru-ru.reference 0.5.5 "$E_RU"
proof ja-JP org.openlanguage.ja-jp.reference 0.4.10 "$E_JA"

# archives to durable main-tree locations (scratch is 24h-pruned)
mkdir -p "$MAIN/dist/rc-0.5.5" "$MAIN/dist/rc-0.4.10"
cp -f "$(cat "$D/latest-ru-RU.archive")" "$MAIN/dist/rc-0.5.5/"
cp -f "$(cat "$D/latest-ja-JP.archive")" "$MAIN/dist/rc-0.4.10/"
sha256sum "$MAIN/dist/rc-0.5.5/"*.lpk "$MAIN/dist/rc-0.4.10/"*.lpk | tee -a "$E_RU/SUMMARY.txt" | tee -a "$E_JA/SUMMARY.txt"

echo "RC_BOTH_DONE" >>"$E_RU/SUMMARY.txt"
echo "RC_BOTH_DONE" >>"$E_JA/SUMMARY.txt"
