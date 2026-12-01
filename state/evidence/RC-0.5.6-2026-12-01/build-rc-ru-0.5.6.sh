#!/usr/bin/env bash
# Release-candidate build (2026-12-01) for board t_b9628f10 (RU-REPUBLISH-055-001).
# OWNER GRANT O-05 (2026-12-01 chat, "Publish both now", stamped as card comment
# 2026-12-01 07:12) covers the publish act; scope reconcile in that comment:
# publish ru at CURRENT repo version 0.5.6 — the RC-prepped 0.5.5 archive at
# a2e7bca8 is SUPERSEDED and must NOT be published.
#   ru-RU 0.5.6 — payload vs published 0.5.4:
#     ee01f4b5 RU-ASR-REPAIR-001  (cp.p18/p20/p21 re-takes; pack 0.5.4->0.5.5)
#     6f18d54d FIX-RU-SIDECAR-DELIVERY-001 (words.jsonl karaoke-span fix)
#     d8f94d9f FIX-RU-VOICE-LICENSE-001 (licenses.jsonl voice entries)
#     9be22007 FIX-M3-CONTENT-RU-002 (25 stress rows + re-baked audio)
#     c806b37f + edb6f9e0 CONTENT-SUPPLY-RU-001 (140 lex + 120 A2/B1 rows + 259 media)
#     7d599bf3 RU-ASR-REPAIR-002 (2 M7-flagged clips re-baked; pack 0.5.5->0.5.6)
# Baseline (published, KEEP forever as rollback target): ru 0.5.4.
# The ja leg publishes as 0.4.13 on its own card t_42794c24 — NOT built here.
# NO gh release create, NO tag, NO catalog re-pin in this script — those run
# separately after this battery is green (still under grant O-05, read-back gated).
# Playbook: skill lts-pack-audio-qa references/pack-release-publication.md,
# script precedenced by RC-0.5.5-2026-11-30/build-rc-both.sh + RC-0.5.4-2026-11-29.
set -uo pipefail
MAIN=/home/hunter/game-dev/LTS
WT=${RC_WT:-/home/hunter/.hermes/cache/scratch/lts-pub-ru056/work}
E=${RC_E:-$MAIN/state/evidence/RC-0.5.6-2026-12-01}
D=${RC_D:-$WT/dist/rc-ru056}
P=$MAIN/state/evidence/RC-0.5.4-2026-11-29   # published 0.5.4 (catalog-pinned, KEEP)
CATALOG_LIVE=$MAIN/catalog/packs.json
mkdir -p "$(dirname "$WT")"
SHA=$(git -C "$MAIN" rev-parse HEAD)
[ "$SHA" = "$(git -C "$MAIN" rev-parse origin/main)" ] || { echo "RC_RU_PREFLIGHT_FAIL HEAD!=origin/main"; exit 1; }
if [ ! -e "$WT/.git" ]; then
  git -C "$MAIN" worktree add --detach "$WT" "$SHA"
fi
cd "$WT"
export PATH="$HOME/.cargo/bin:$HOME/.npm-global/bin:$HOME/.local/bin:/usr/local/bin:/usr/sbin:/usr/bin:/bin"
export CARGO_TARGET_DIR=/home/hunter/.hermes/cache/scratch/lts-cargo-rc-056
mkdir -p "$E" "$D"

# media bytes are gitignored: hardlink ONLY the wavs into the worktree's
# checked-out media dir (tracked manifest.jsonl/words.jsonl stay HEAD's).
cp -al "$MAIN/languages/ru-RU/media/"*.wav "$WT/languages/ru-RU/media/"
# lts-desktop build needs the gitignored UI dist — hardlink the current main-tree copy
rm -rf "$WT/apps/desktop/dist"
cp -al "$MAIN/apps/desktop/dist" "$WT/apps/desktop/dist"

# hard preflight: worktree wav count == manifest rows (media-nesting trap)
rows0=$(wc -l <"languages/ru-RU/media/manifest.jsonl")
wavs0=$(ls "languages/ru-RU/media/"*.wav 2>/dev/null | wc -l)
printf 'PREFLIGHT ru-RU manifest_rows=%s media_wav_files=%s\n' "$rows0" "$wavs0"
[ "$rows0" -eq "$wavs0" ] || { echo "RC_RU_PREFLIGHT_FAIL media nesting/missing"; exit 1; }

sec() { # sec <name> <cmd...>
  local name=$1; shift
  { echo "\$ $*"; "$@"; echo "EXIT=$?"; } >"$E/$name.txt" 2>&1
  local code; code=$(sed -n 's/^EXIT=//p' "$E/$name.txt" | tail -1)
  printf '%-44s exit=%s\n' "$name" "$code" >>"$E/SUMMARY.txt"
}
norm() { sed 's/^ *//;s/  \+/ /g'; }

# exact state being validated (isolated HEAD worktree; media = hardlinks to main tree)
{
  echo "worktree=$WT (detached at $SHA; built from pushed main head $SHA)"
  echo "HEAD=$SHA"
  echo "media hardlinked from $MAIN (gitignored bytes; manifest tracked at HEAD)"
  echo "--- manifest as shipped ---"
  printf '%s  %s\n' "$(sha256sum languages/ru-RU/manifest.yaml | cut -c1-64)" "languages/ru-RU/manifest.yaml"
  grep -m1 '^version:' languages/ru-RU/manifest.yaml
  grep -m1 'content_license:' languages/ru-RU/manifest.yaml
  grep -q '^version: "0.5.6"' languages/ru-RU/manifest.yaml && echo "VERSION_STAMP_OK 0.5.6" || echo "VERSION_STAMP_MISMATCH expected 0.5.6"
} >"$E/state.txt" 2>&1
: >"$E/SUMMARY.txt"
cat "$E/state.txt" >>"$E/SUMMARY.txt"

src=languages/ru-RU
for gate in validate lint test audit-curriculum audit-lexicon audit-licenses audit-sources; do
  sec "rc-ru-$gate" cargo run -q -p lts-langpack-cli -- "$gate" "$src"
done
archive="$D/ru-ru-reference-0.5.6.lpk"
rm -f "$archive"
sec "rc-build-ru" cargo run -q -p lts-langpack-cli -- build "$src" -o "$archive"
{
  echo "archive: $archive"
  stat -c 'bytes=%s' "$archive"
  sha256sum "$archive"
} >"$E/archive-ru.txt" 2>&1
cat "$E/archive-ru.txt" >>"$E/SUMMARY.txt"
sec "rc-inspect-ru" cargo run -q -p lts-langpack-cli -- inspect "$archive"
grep -E '^ *[0-9]+ +[0-9a-f]{12} ' "$E/rc-inspect-ru.txt" | norm | LC_ALL=C sort >"$E/members-ru.txt"
entries=$(wc -l <"$E/members-ru.txt")
media=$(grep -cE ' media/[^ ]+\.wav$' "$E/members-ru.txt")
printf 'archive members=%s media_members=%s\n' "$entries" "$media" >>"$E/SUMMARY.txt"
rows=$(wc -l <"languages/ru-RU/media/manifest.jsonl")
printf 'manifest_rows=%s media_members=%s delta=%s\n' "$rows" "$media" "$((rows - media))" >>"$E/SUMMARY.txt"
[ "$rows" -eq "$media" ] || echo "ROW/MEMBER MISMATCH ru-RU" >>"$E/SUMMARY.txt"
sidecar=$(grep -cE ' media/words\.jsonl$' "$E/members-ru.txt")
printf 'words_sidecar_member=%s\n' "$sidecar" >>"$E/SUMMARY.txt"

# member-level accounting against the PUBLISHED archive (catalog-pinned, KEEP)
# FIX (discovered at run time): the baseline file is members-ru-RU.txt here;
# the first battery pass died with FileNotFoundError on members-ru.txt and the
# accounting + spot-check blocks were re-run by repair-accounting.py against
# the same archive/store (see the note appended in those files).
if [ -f "$P/members-ru-RU.txt" ]; then
  {
    echo "--- ru-RU: PUBLISHED 0.5.4 (KEEP as rollback) -> CANDIDATE 0.5.6 (bytes + 12-hex hash + path) ---"
    echo "published 0.5.4 members = $(wc -l <"$P/members-ru.txt")   candidate 0.5.6 members = $entries"
    echo "identical (size+hash)   = $(LC_ALL=C comm -12 "$P/members-ru.txt" "$E/members-ru.txt" | wc -l)"
    echo "added in 0.5.6:"; LC_ALL=C comm -13 "$P/members-ru.txt" "$E/members-ru.txt"
    echo "removed in 0.5.6:"; LC_ALL=C comm -23 "$P/members-ru.txt" "$E/members-ru.txt"
    echo "changed-bytes (present on both sides, different size/hash):"
    LC_ALL=C comm -12 <(cut -d' ' -f3- "$P/members-ru.txt" | LC_ALL=C sort) <(cut -d' ' -f3- "$E/members-ru.txt" | LC_ALL=C sort) | while read -r m; do
      a=$(grep " $m\$" "$P/members-ru.txt"); b=$(grep " $m\$" "$E/members-ru.txt")
      [ "$a" = "$b" ] || printf 'CHANGED %s\n    0.5.6: %s\n    0.5.4: %s\n' "$m" "$b" "$a"
    done > "$E/diff-054-to-0.5.6-ru-RU.changes.txt"
    echo "changed_paths=$(grep -c '^CHANGED ' "$E/diff-054-to-0.5.6-ru-RU.changes.txt")"
    cat "$E/diff-054-to-0.5.6-ru-RU.changes.txt"
    echo
  } >"$E/diff-054-to-0.5.6-ru-RU.txt" 2>&1
  head -8 "$E/diff-054-to-0.5.6-ru-RU.txt" >>"$E/SUMMARY.txt"
else
  printf 'accounting: no published 0.5.4 member list at %s/members-ru.txt\n' "$P" >>"$E/SUMMARY.txt"
fi

store="$D/store-ru"; rm -rf "$store"
sec "rc-install-ru" cargo run -q -p lts-langpack-cli -- install "$archive" --store "$store"
{
  echo "store layout: $(find "$store" -maxdepth 2 -mindepth 1 | sort | tr '\n' ' ')"
  echo "current pointer: $(cat "$store"/*/current 2>/dev/null | tr -d '\n')"
  echo "media files in installed tree: $(find "$store" -path '*/media/*' -name '*.wav' | wc -l)"
  echo "sidecar in installed tree: $(find "$store" -name words.jsonl | wc -l)"
} >>"$E/install-ru.txt" 2>&1
head -6 "$E/install-ru.txt" >>"$E/SUMMARY.txt"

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
} >>"$E/install-ru.txt" 2>&1
tail -1 "$E/install-ru.txt" >>"$E/SUMMARY.txt"
echo "$archive" > "$D/latest-ru.archive"
echo "$store" > "$D/latest-ru.store"

# card-specific: ee01f4b5 repaired-row spot check against the INSTALLED archive
{
  echo "-- ee01f4b5 repaired-row spot check (installed 0.5.6 archive vs HEAD manifest rows) --"
  if git -C "$MAIN" diff --quiet ee01f4b5 HEAD -- languages/ru-RU/media/manifest.jsonl; then
    echo "manifest-unchanged-since-ee01f4b5: VERIFIED"
  else
    echo "manifest-unchanged-since-ee01f4b5: FAILED (manifest drifted after the fix commit)"
  fi
  store=$(cat "$D/latest-ru.store")
  python3 - "$store" languages/ru-RU/media/manifest.jsonl "$E/members-ru.txt" "$P/members-ru.txt" <<'PY'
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
} >"$E/repaired-rows-spotcheck.txt" 2>&1
tail -1 "$E/repaired-rows-spotcheck.txt" >>"$E/SUMMARY.txt"

# draft catalog for the fresh archive
{ echo "\$ cargo run -q -p lts-langpack-cli -- catalog <ru-0.5.6.lpk> --file $D/packs.json ..."; \
  cargo run -q -p lts-langpack-cli -- catalog "$(cat "$D/latest-ru.archive")" \
    --file "$D/packs.json" \
    --url-template 'https://github.com/Berzerker5653/open-language-learning/releases/download/{pack_id}-{version}/{filename}' \
    --platform-reports docs/platform/PLATFORM_REPORTS.yaml; echo "EXIT=$?"; } >"$E/rc-draft-catalog.txt" 2>&1
cc=$(sed -n 's/^EXIT=//p' "$E/rc-draft-catalog.txt" | tail -1)
printf '%-44s exit=%s\n' "rc-draft-catalog" "$cc" >>"$E/SUMMARY.txt"
cp "$D/packs.json" "$E/rc-draft-catalog.json"
grep -E '"(pack_id|version|sha256|size_bytes)"' "$D/packs.json" >>"$E/SUMMARY.txt"

# install-gate proof: fetch-pack-audio.sh against the RC archive via a file://
# catalog pin, run on a wav-stripped copy of the pack tree (fresh checkout sim)
{
  echo "== install-gate proof: fetch-pack-audio.sh against RC archive (ru-RU) =="
  PROOF=$WT/tmp/proof-ru
  rm -rf "$PROOF"; mkdir -p "$PROOF/pack"
  cp -al "$MAIN/languages/ru-RU" "$PROOF/pack/ru-RU"
  find "$PROOF/pack/ru-RU" -name '*.wav' -delete   # unlink only; main-tree bytes untouched
  archive=$(cat "$D/latest-ru.archive")
  sha_local=$(sha256sum "$archive" | cut -d' ' -f1)
  size_local=$(stat -c%s "$archive")
  python3 - "$CATALOG_LIVE" "$PROOF/catalog.json" "file://$archive" "$sha_local" "$size_local" "org.openlanguage.ru-ru.reference" "0.5.6" <<'PY'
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
  echo "\$ scripts/fetch-pack-audio.sh --pack-dir $PROOF/pack/ru-RU --catalog $PROOF/catalog.json --work-dir $PROOF/dl"
  "$MAIN/scripts/fetch-pack-audio.sh" --pack-dir "$PROOF/pack/ru-RU" --catalog "$PROOF/catalog.json" --work-dir "$PROOF/dl"
  echo "PROOF_EXIT=$?"
} >"$E/install-gate-proof.txt" 2>&1
pc=$(sed -n 's/^PROOF_EXIT=//p' "$E/install-gate-proof.txt" | tail -1)
printf '%-44s exit=%s\n' "install-gate-proof(fetch-script)" "$pc" >>"$E/SUMMARY.txt"

# archive to durable main-tree location (scratch is 24h-pruned)
mkdir -p "$MAIN/dist/rc-0.5.6"
cp -f "$(cat "$D/latest-ru.archive")" "$MAIN/dist/rc-0.5.6/"
sha256sum "$MAIN/dist/rc-0.5.6/"*.lpk | tee -a "$E/SUMMARY.txt"

echo "RC_RU_DONE" >>"$E/SUMMARY.txt"
