#!/usr/bin/env bash
# Release-candidate build (2026-12-16) for board t_55446456 (RU-REPUBLISH-057-001).
# OWNER GRANT (verbatim, board t_55446456 comment 2026-12-16 21:24 MST, war-room):
#   "Yeah go ahead and publish."
# Card acceptance (owner directive 2026-12-15, RU-first lock-in): publish ru 0.5.7
# once all three dependency cards are CLOSED (they are: t_0cc13ed0 0ab4eab5,
# t_751eec10/t_868ecd22 b96dafdc, audit t_881e86fd ab1b1c80) + owner sign-off.
# Payload vs published 0.5.6 (tag 6c4e2f43, 22 ru content commits since):
#   RU-004 sup4 batch (135 lex + 42 sent + audio), R2 audit re-bakes (13 ids,
#   kokoro-ru-v2 dima), sup5 open-class batch (19 rows), slomat/ustat rows,
#   forms-gap + homograph + p34 data fixes, version 0.5.6 -> 0.5.7 (ff18cc08).
# Baseline (published, KEEP forever as rollback target): ru 0.5.6.
# NO gh release create, NO tag, NO catalog re-pin in this script — those run
# separately after this battery is green (under the recorded grant, read-back gated).
# Playbook: skill lts-pack-audio-qa references/pack-release-publication.md,
# script precedenced by RC-0.5.6-2026-12-01/build-rc-ru-0.5.6.sh.
set -uo pipefail
MAIN=/home/hunter/game-dev/LTS
WT=${RC_WT:-/home/hunter/.hermes/cache/scratch/lts-pub-ru057/work}
E=${RC_E:-$MAIN/state/evidence/RC-0.5.7-2026-12-16}
D=${RC_D:-$WT/dist/rc-ru057}
P=$MAIN/state/evidence/RC-0.5.6-2026-12-01   # published 0.5.6 member list (KEEP)
PUB_TAG_SHA=6c4e2f433385cd0fc11090d857664b78d4bff5c5  # 0.5.6 release tag
ANCHOR=9f7e9929   # latest ru content commit at dispatch (R2 audit close media)
CATALOG_LIVE=$MAIN/catalog/packs.json
mkdir -p "$(dirname "$WT")" "$E"
SHA=$(git -C "$MAIN" rev-parse HEAD)
[ "$SHA" = "$(git -C "$MAIN" rev-parse origin/main)" ] || { echo "RC_RU_PREFLIGHT_FAIL HEAD!=origin/main"; exit 1; }

# FREEZE PREFLIGHT (card step b + controller-note semantics 2026-12-15):
# freeze = no ru content commits after the anchor DURING the publish run.
NEW_CONTENT=$(git -C "$MAIN" log --oneline "$ANCHOR..$SHA" -- languages/ru-RU | wc -l)
if [ "$NEW_CONTENT" -ne 0 ]; then
  echo "RC_RU_PREFLIGHT_FAIL freeze violated: $NEW_CONTENT ru content commits after anchor $ANCHOR"
  git -C "$MAIN" log --oneline "$ANCHOR..$SHA" -- languages/ru-RU
  exit 1
fi

if [ ! -e "$WT/.git" ]; then
  git -C "$MAIN" worktree add --detach "$WT" "$SHA"
fi
cd "$WT"
export PATH="$HOME/.cargo/bin:$HOME/.npm-global/bin:$HOME/.local/bin:/usr/local/bin:/usr/sbin:/usr/bin:/bin"
export CARGO_TARGET_DIR=/home/hunter/.hermes/cache/scratch/lts-cargo-rc-057
mkdir -p "$D"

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
  echo "freeze anchor=$ANCHOR (latest ru content commit at dispatch); ru content commits anchor..HEAD = $NEW_CONTENT"
  echo "media hardlinked from $MAIN (gitignored bytes; manifest tracked at HEAD)"
  echo "--- manifest as shipped ---"
  printf '%s  %s\n' "$(sha256sum languages/ru-RU/manifest.yaml | cut -c1-64)" "languages/ru-RU/manifest.yaml"
  grep -m1 '^version:' languages/ru-RU/manifest.yaml
  grep -m1 'content_license:' languages/ru-RU/manifest.yaml
  grep -q '^version: "0.5.7"' languages/ru-RU/manifest.yaml && echo "VERSION_STAMP_OK 0.5.7" || echo "VERSION_STAMP_MISMATCH expected 0.5.7"
} >"$E/state.txt" 2>&1
: >"$E/SUMMARY.txt"
cat "$E/state.txt" >>"$E/SUMMARY.txt"

src=languages/ru-RU
for gate in validate lint test audit-curriculum audit-lexicon audit-licenses audit-sources; do
  sec "rc-ru-$gate" cargo run -q -p lts-langpack-cli -- "$gate" "$src"
done
archive="$D/ru-ru-reference-0.5.7.lpk"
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

# member-level accounting against the PUBLISHED 0.5.6 archive (KEEP as rollback)
{
  echo "--- ru-RU: PUBLISHED 0.5.6 (KEEP as rollback) -> CANDIDATE 0.5.7 (bytes + 12-hex hash + path) ---"
  echo "published 0.5.6 members = $(wc -l <"$P/members-ru.txt")   candidate 0.5.7 members = $entries"
  echo "identical (size+hash)   = $(LC_ALL=C comm -12 "$P/members-ru.txt" "$E/members-ru.txt" | wc -l)"
  echo "added in 0.5.7:"; LC_ALL=C comm -13 "$P/members-ru.txt" "$E/members-ru.txt"
  echo "removed in 0.5.7:"; LC_ALL=C comm -23 "$P/members-ru.txt" "$E/members-ru.txt"
} >"$E/diff-056-to-0.5.7-ru-RU.txt" 2>&1
head -8 "$E/diff-056-to-0.5.7-ru-RU.txt" >>"$E/SUMMARY.txt"

store="$D/store-ru"; rm -rf "$store"
sec "rc-install-ru" cargo run -q -p lts-langpack-cli -- install "$archive" --store "$store"
{
  echo "store layout: $(find "$store" -maxdepth 2 -mindepth 1 | sort | tr '\n' ' ')"
  echo "current pointer: $(cat "$store"/*/current 2>/dev/null | tr -d '\n')"
  echo "media files in installed tree: $(find "$store" -path '*/media/*' -name '*.wav' | wc -l)"
  echo "sidecar in installed tree: $(find "$store" -name words.jsonl | wc -l)"
} >>"$E/install-ru.txt" 2>&1
head -6 "$E/install-ru.txt" >>"$E/SUMMARY.txt"

# install round-trip byte truth: every manifest row's sha+bytes matches the INSTALLED wav
# (card step c: every manifest row sha256+bytes vs archive contents)
{
  echo "-- installed wav sha256+bytes vs manifest rows --"
  python3 - "$store" "$src/media/manifest.jsonl" <<'PY'
import hashlib, json, sys, pathlib
store = pathlib.Path(sys.argv[1]); man = sys.argv[2]
wavs = {p.name: p for p in store.rglob("media/*.wav")}
bad = 0; n = 0
for line in open(man, encoding="utf-8"):
    line = line.strip()
    if not line:
        continue
    n += 1
    r = json.loads(line)
    name = r["file"].split("/")[-1]
    p = wavs.get(name)
    if p is None:
        print("MISSING", name); bad += 1; continue
    if p.stat().st_size != r["bytes"] or hashlib.sha256(p.read_bytes()).hexdigest() != r["sha256"]:
        print("SHA/bytes MISMATCH", name); bad += 1
print("rows_checked=%d installed_mismatches=%d" % (n, bad))
PY
} >>"$E/install-ru.txt" 2>&1
tail -1 "$E/install-ru.txt" >>"$E/SUMMARY.txt"
echo "$archive" > "$D/latest-ru.archive"
echo "$store" > "$D/latest-ru.store"

# card spot checks: trv03.04 final v2 sha + flagged-id carry + media invariance
{
  echo "== card spot checks (owner comment 2026-12-16 21:24) =="
  store=$(cat "$D/latest-ru.store")
  python3 - "$store" "$src/media/manifest.jsonl" "$E/members-ru.txt" "$PUB_TAG_SHA" "$MAIN" <<'PY'
import hashlib, json, sys, pathlib, subprocess
store_dir, man_path, memb_new, tag_sha, repo = sys.argv[1:6]
wavs = {p.name: p for p in pathlib.Path(store_dir).rglob("media/*.wav")}

# (1) trv03.04 final v2 spot check (owner-named sha)
WANT = "2250d8056c6edc7e7da05bd2f409a956e2013faf0faa3523d239bf6facdc70a4"
p = wavs.get("ru.sent.sup4.trv03.04.wav")
if p is None:
    print("TRV03.04 SPOTCHECK FAIL: not in installed archive")
else:
    got = hashlib.sha256(p.read_bytes()).hexdigest()
    print(f"TRV03.04 SPOTCHECK {'VERIFIED' if got == WANT else 'FAIL'}: installed sha {got[:16]}… want {WANT[:16]}…")

# (2) flagged-id carry: comment-flag list must ride the archive
flagged = ["ru.lex.instructions.slomat", "ru.lex.wellbeing.ustat"] + [
    f"ru.lex.sup5.{s}" for s in ["ochen","kazhdy","kotoryy","proiti","odnazhdy","teper",
    "stoyat","vtoroy","prinesti","nachatsya","sidet","predlozhit","pervyy","gromkiy",
    "lezhat","drugoy","dolgii","nastoyashchii","mnogo"]]
members = set()
for l in open(memb_new, encoding="utf-8"):
    parts = l.split()
    if len(parts) >= 3:
        members.add(parts[-1])
missing = [f for f in flagged if f"media/{f}.wav" not in members]
print(f"FLAGGED_ID_CARRY {'VERIFIED' if not missing else 'FAIL'}: {len(flagged)-len(missing)}/{len(flagged)} flagged ids present in archive"
      + (f" MISSING={missing}" if missing else ""))

# (3) media invariance: every changed wav (vs published 0.5.6) must have its
# manifest row changed between the 0.5.6 tag and HEAD (no silent byte drift).
old_members = {}
for l in open(pathlib.Path(repo) / "state/evidence/RC-0.5.6-2026-12-01/members-ru.txt", encoding="utf-8"):
    parts = l.split()
    if len(parts) >= 3:
        old_members[parts[-1]] = (parts[0], parts[1])  # size, hash12
new_members = {}
for l in open(memb_new, encoding="utf-8"):
    parts = l.split()
    if len(parts) >= 3:
        new_members[parts[-1]] = (parts[0], parts[1])
changed = [m for m in new_members
           if m in old_members and m.endswith(".wav")
           and old_members[m] != new_members[m]]
added = [m for m in new_members if m not in old_members]
removed = [m for m in old_members if m not in new_members]
print(f"media accounting: changed={len(changed)} added={len(added)} removed={len(removed)}")

old_man = subprocess.run(["git", "-C", repo, "show", f"{tag_sha}:languages/ru-RU/media/manifest.jsonl"],
                         capture_output=True, text=True, check=True).stdout
old_rows = {}
for line in old_man.splitlines():
    line = line.strip()
    if not line:
        continue
    r = json.loads(line)
    old_rows[r["id"]] = r
new_rows = {}
for line in open(man_path, encoding="utf-8"):
    line = line.strip()
    if not line:
        continue
    r = json.loads(line)
    new_rows[r["id"]] = r

drift = []
for m in changed:
    rid = m.split("/")[-1][:-4]
    o, n = old_rows.get(rid), new_rows.get(rid)
    if o is None:
        drift.append(f"{rid}: changed wav but row ABSENT at 0.5.6 tag (should be added, not changed)")
    elif o.get("sha256") == n.get("sha256"):
        drift.append(f"{rid}: wav bytes CHANGED but manifest sha256 unchanged (silent drift)")
if drift:
    print("MEDIA_INVARIANCE FAIL:")
    for d in drift:
        print("  ", d)
else:
    print(f"MEDIA_INVARIANCE VERIFIED: all {len(changed)} changed wavs have their manifest row rewritten tag..HEAD")
for m in changed:
    print("  changed:", m.split("/")[-1])
PY
} >"$E/spotchecks.txt" 2>&1
grep -E "SPOTCHECK|FLAGGED_ID_CARRY|MEDIA_INVARIANCE" "$E/spotchecks.txt" >>"$E/SUMMARY.txt"

# draft catalog for the fresh archive
{ echo "\$ cargo run -q -p lts-langpack-cli -- catalog <ru-0.5.7.lpk> --file $D/packs.json ..."; \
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
  python3 - "$CATALOG_LIVE" "$PROOF/catalog.json" "file://$archive" "$sha_local" "$size_local" "org.openlanguage.ru-ru.reference" "0.5.7" <<'PY'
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
mkdir -p "$MAIN/dist/rc-0.5.7"
cp -f "$(cat "$D/latest-ru.archive")" "$MAIN/dist/rc-0.5.7/"
sha256sum "$MAIN/dist/rc-0.5.7/"*.lpk | tee -a "$E/SUMMARY.txt"

# exit=127 guard (systemd-run PATH trap)
if grep -q "exit=127" "$E/SUMMARY.txt"; then
  echo "WARNING: exit=127 rows present in SUMMARY — PATH trap, evidence untrustworthy" >>"$E/SUMMARY.txt"
fi
echo "RC_RU_DONE" >>"$E/SUMMARY.txt"