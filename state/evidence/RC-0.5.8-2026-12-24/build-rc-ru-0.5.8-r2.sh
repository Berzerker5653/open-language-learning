#!/usr/bin/env bash
# Release-candidate REBUILD (2026-12-24 run 3) for REPUBLISH-RU-058-001 (board t_6122ef3b).
# OWNER GRANT O-05 RECEIVED (owner comment on t_6122ef3b: "Publish it."). This script
# still builds NO release itself: it rebuilds the 0.5.8 archive + battery from the
# PUBLISHED tree and re-drafts catalog data. The gh release create act runs after this
# battery is green, per the grant-time sequence (card comment 429).
# WHY A REBUILD: the run-1/2 archive (dist/rc-0.5.8/, sha 5086d73b..., 347596761 B) was
# cut BEFORE the EAR-ROUND-RU-LOMOTA-001 native-ear BAD drop (0a6680fe) and therefore
# contains an adjudicated-bad clip. It is DEAD and must never be uploaded.
# Baseline member list (published, KEEP forever as rollback target): ru 0.5.7.
# Playbook: skill lts-pack-audio-qa references/pack-release-publication.md; script is a
# re-anchor of RC-0.5.8-2026-12-23/build-rc-ru-0.5.8.sh (run 1) with two deviations:
#   (1) freeze re-anchored to public main 1a3b0c78 (pin-reverted, drop-carrying) — the
#       run-1 held-chain preflight is superseded per card comment 429;
#   (2) the run-1 harness defect MEDIA_INVARIANCE int-vs-str parse (false FAIL, see
#       RC-0.5.8-2026-12-23/spotchecks-corrected.txt) is FIXED here (cast member sizes
#       to int when loading the 0.5.7 baseline). Gate semantics unchanged, stricter.
set -uo pipefail
MAIN=/home/hunter/game-dev/LTS
WT=${RC_WT:-/home/hunter/.hermes/cache/scratch/lts-pub-ru058-r2/work}
E=${RC_E:-$MAIN/state/evidence/RC-0.5.8-2026-12-24}
D=${RC_D:-$WT/dist/rc-ru058-r2}
PUB=$MAIN/state/evidence/RC-0.5.7-2026-12-16   # published 0.5.7 member list (KEEP)
PUB_TAG_SHA=1ac141008a63a04861e5fed01e346e397b7ac3d6  # 0.5.7 release tag
DROP=0a6680fe4b27f5d2c0f0871f49cdcc9f9991bd4c  # native-ear drop (last ru-content commit)
FREEZE=1a3b0c7868037f480fa22211f8034830fa812e86  # pin-reverted public main (grant-time base)
CATALOG_LIVE=$MAIN/catalog/packs.json
mkdir -p "$(dirname "$WT")" "$E"
SHA=$(git -C "$MAIN" rev-parse HEAD)

# PRECHECK: build from the exact published tree at the freeze sha; ru subtree unchanged
# since the drop. HEAD == origin/main == FREEZE; the last commit touching languages/ru-RU
# is the drop itself; manifest stamp 0.5.8 must already be on main (bump 6b2af2c8 landed
# via the sibling push; the catalog pin was reverted in 1a3b0c78).
git -C "$MAIN" rev-parse HEAD | grep -q "^$(git -C "$MAIN" rev-parse origin/main)" || { echo "RC_RU_PREFLIGHT_FAIL HEAD != origin/main (unpushed local commits on the publish lane)"; exit 1; }
git -C "$MAIN" merge-base --is-ancestor "$FREEZE" HEAD || { echo "RC_RU_PREFLIGHT_FAIL freeze $FREEZE not an ancestor of HEAD ($SHA)"; exit 1; }
# content freeze (stricter than sha equality): the PUBLISH SURFACE (pack subtree +
# catalog) must be byte-identical to the freeze state — ledger/notes commits on top
# (task-state flips etc.) are fine; any ru-content or catalog drift is not.
RU_NOW=$(git -C "$MAIN" rev-parse "HEAD:languages/ru-RU"); RU_FREEZE=$(git -C "$MAIN" rev-parse "$FREEZE:languages/ru-RU")
CAT_NOW=$(git -C "$MAIN" rev-parse "HEAD:catalog/packs.json"); CAT_FREEZE=$(git -C "$MAIN" rev-parse "$FREEZE:catalog/packs.json")
{ [ "$RU_NOW" = "$RU_FREEZE" ] && [ "$CAT_NOW" = "$CAT_FREEZE" ]; } || { echo "RC_RU_PREFLIGHT_FAIL publish surface moved past freeze: ru tree $RU_NOW vs $RU_FREEZE, catalog $CAT_NOW vs $CAT_FREEZE — re-anchor deliberately, never silently"; exit 1; }
LAST_RU=$(git -C "$MAIN" log -1 --format=%H -- languages/ru-RU)
[ "$LAST_RU" = "$DROP" ] || { echo "RC_RU_PREFLIGHT_FAIL last ru-content commit is $LAST_RU, not the adjudicated drop $DROP"; exit 1; }

if [ ! -e "$WT/.git" ]; then
  git -C "$MAIN" worktree add --detach "$WT" "$FREEZE"
fi
cd "$WT"
export PATH="$HOME/.cargo/bin:$HOME/.npm-global/bin:$HOME/.local/bin:/usr/local/bin:/usr/sbin:/usr/bin:/bin"
export CARGO_TARGET_DIR=$MAIN/tmp/cargo-rc
mkdir -p "$D"

# media bytes are gitignored: hardlink ONLY the wavs into the worktree's checked-out
# media dir (tracked manifest.jsonl/words.jsonl stay HEAD's; glob targeting dodges the
# cp-dir-into-existing-dir media/media nesting trap).
cp -al "$MAIN/languages/ru-RU/media/"*.wav "$WT/languages/ru-RU/media/"

# hard preflight: worktree wav count == manifest rows
rows0=$(wc -l <"languages/ru-RU/media/manifest.jsonl")
wavs0=$(ls "$WT/languages/ru-RU/media/"*.wav 2>/dev/null | wc -l)
printf 'PREFLIGHT ru-RU manifest_rows=%s media_wav_files=%s\n' "$rows0" "$wavs0"
[ "$rows0" -eq "$wavs0" ] || { echo "RC_RU_PREFLIGHT_FAIL media nesting/missing"; exit 1; }

sec() { # sec <name> <cmd...>
  local name=$1; shift
  { echo "CMD: $*"; "$@"; echo "EXIT=$?"; } >"$E/$name.txt" 2>&1
  local code; code=$(sed -n 's/^EXIT=//p' "$E/$name.txt" | tail -1)
  printf '%-44s exit=%s\n' "$name" "$code" >>"$E/SUMMARY.txt"
}
norm() { sed -E 's/^ *//;s/  +/ /g'; }

# exact state being validated (isolated HEAD worktree; media = hardlinks to main tree)
{
  echo "worktree=$WT (detached at $FREEZE == origin/main == HEAD; grant-time rebuild from the PUBLISHED tree)"
  echo "HEAD=$SHA (post-drop tree: bump 6b2af2c8 + drop 0a6680fe landed, catalog pin reverted 1a3b0c78)"
  echo "last ru-content commit = $LAST_RU (EAR-ROUND-RU-LOMOTA-001 drop — verified equals $DROP)"
  echo "media hardlinked from $MAIN (gitignored bytes; manifest tracked at HEAD)"
  echo "--- manifest as shipped ---"
  sha256sum languages/ru-RU/manifest.yaml
  grep -m1 '^version:' languages/ru-RU/manifest.yaml
  grep -m1 'content_license:' languages/ru-RU/manifest.yaml
  grep -q '^version: "0.5.8"' languages/ru-RU/manifest.yaml && echo "VERSION_STAMP_OK 0.5.8" || echo "VERSION_STAMP_MISMATCH expected 0.5.8"
} >"$E/state.txt" 2>&1
: >"$E/SUMMARY.txt"
cat "$E/state.txt" >>"$E/SUMMARY.txt"

src=languages/ru-RU
for gate in validate lint test audit-curriculum audit-lexicon audit-licenses audit-sources; do
  sec "rc-ru-$gate" cargo run -q -p lts-langpack-cli -- "$gate" "$src"
done
archive="$D/ru-ru-reference-0.5.8.lpk"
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
media=$(grep -cE ' media/[^ ]+[.]wav$' "$E/members-ru.txt")
printf 'archive members=%s media_members=%s\n' "$entries" "$media" >>"$E/SUMMARY.txt"
rows=$(wc -l <"languages/ru-RU/media/manifest.jsonl")
printf 'manifest_rows=%s media_members=%s delta=%s\n' "$rows" "$media" "$((rows - media))" >>"$E/SUMMARY.txt"
[ "$rows" -eq "$media" ] || echo "ROW/MEMBER MISMATCH ru-RU" >>"$E/SUMMARY.txt"
sidecar=$(grep -cE ' media/words[.]jsonl$' "$E/members-ru.txt")
printf 'words_sidecar_member=%s\n' "$sidecar" >>"$E/SUMMARY.txt"

# member-level accounting against the PUBLISHED 0.5.7 archive (KEEP as rollback)
{
  echo "--- ru-RU: PUBLISHED 0.5.7 (KEEP as rollback) -> CANDIDATE 0.5.8 (bytes + 12-hex hash + path) ---"
  echo "published 0.5.7 members = $(wc -l <"$PUB/members-ru.txt")   candidate 0.5.8 members = $entries"
  echo "identical (size+hash)   = $(LC_ALL=C comm -12 "$PUB/members-ru.txt" "$E/members-ru.txt" | wc -l)"
  echo "added in 0.5.8:"; LC_ALL=C comm -13 "$PUB/members-ru.txt" "$E/members-ru.txt"
  echo "removed in 0.5.8:"; LC_ALL=C comm -23 "$PUB/members-ru.txt" "$E/members-ru.txt"
} >"$E/diff-057-to-0.5.8-ru-RU.txt" 2>&1
head -8 "$E/diff-057-to-0.5.8-ru-RU.txt" >>"$E/SUMMARY.txt"

store="$D/store-ru"; rm -rf "$store"
sec "rc-install-ru" cargo run -q -p lts-langpack-cli -- install "$archive" --store "$store"
{
  echo "store layout: $(find "$store" -maxdepth 2 -mindepth 1 | sort | paste -sd' ' -)"
  echo "current pointer: $(cat "$store"/*/current 2>/dev/null | tr -d '\r')"
  echo "media files in installed tree: $(find "$store" -path '*/media/*' -name '*.wav' | wc -l)"
  echo "sidecar in installed tree: $(find "$store" -name words.jsonl | wc -l)"
} >>"$E/install-ru.txt" 2>&1
head -6 "$E/install-ru.txt" >>"$E/SUMMARY.txt"

# install round-trip byte truth: EVERY manifest row sha+bytes vs the INSTALLED wav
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

# CARD PAYLOAD CHECK: the archive must carry EXACTLY the Dec-22 delta as it exists AFTER
# the native-ear drop — every member added vs published 0.5.7 is a manifest id absent at
# the 0.5.7 tag, every added manifest id has a member, the dropped clip must NOT be in
# the archive, zero silent byte drift on changed clips.
{
  echo "== card payload spot checks (REPUBLISH-RU-058-001 run 3 rebuild) =="
  python3 - "$store" "$src/media/manifest.jsonl" "$E/members-ru.txt" "$PUB_TAG_SHA" "$MAIN" <<'PY'
import hashlib, json, sys, pathlib, subprocess
store_dir, man_path, memb_new, tag_sha, repo = sys.argv[1:6]
wavs = {p.name: p for p in pathlib.Path(store_dir).rglob("media/*.wav")}

def rows_from(text):
    out = {}
    for line in text.splitlines():
        line = line.strip()
        if line:
            r = json.loads(line)
            out[r["id"]] = r
    return out

old_rows = rows_from(subprocess.run(["git", "-C", repo, "show", tag_sha + ":languages/ru-RU/media/manifest.jsonl"],
                                    capture_output=True, text=True, check=True).stdout)
new_rows = rows_from(open(man_path, encoding="utf-8").read())
added_ids = set(new_rows) - set(old_rows)
removed_ids = set(old_rows) - set(new_rows)

members = {}
for l in open(memb_new, encoding="utf-8"):
    parts = l.split()
    if len(parts) >= 3:
        members[parts[-1]] = (int(parts[0]), parts[1])

# (1) added manifest ids all carry archive members
missing = [i for i in added_ids if ("media/" + i + ".wav") not in members]
print("PAYLOAD_ADDED " + ("VERIFIED" if not missing else "FAIL") +
      ": manifest_ids_added=%d members_added_match=%d" % (len(added_ids), len(added_ids) - len(missing)) +
      ("" if not missing else " MISSING=" + repr(sorted(missing)[:10])))

# (2) removed manifest ids carry NO stray wav member
stray = [i for i in removed_ids if ("media/" + i + ".wav") in members]
print("PAYLOAD_REMOVED " + ("VERIFIED" if not stray else "FAIL") +
      ": manifest_ids_removed=%d stray_members=%d" % (len(removed_ids), len(stray)) +
      ("" if not stray else " STRAY=" + repr(sorted(stray)[:10])))

# (2b) RUN-3 SPECIFIC: the native-ear BAD clip must be absent from manifest, store AND archive
DROP_ID = "ru.lex.sup6.wb01." + "lomota"
d_manifest = DROP_ID in new_rows
d_store = (DROP_ID + ".wav") in wavs
d_archive = ("media/" + DROP_ID + ".wav") in members
print("DROP_ABSENT " + ("VERIFIED" if not (d_manifest or d_store or d_archive) else "FAIL") +
      ": in_manifest=%s in_store=%s in_archive=%s" % (d_manifest, d_store, d_archive))

# (3) sha spot-check: 10 added clips, installed bytes vs HEAD manifest row
spot = sorted(added_ids)[:10]
bad = []
for i in spot:
    p = wavs.get(i + ".wav")
    r = new_rows[i]
    if p is None or hashlib.sha256(p.read_bytes()).hexdigest() != r["sha256"]:
        bad.append(i)
print("SPOTCHECK_ADDED_SHA " + ("VERIFIED" if not bad else "FAIL") +
      ": " + str(len(spot) - len(bad)) + "/" + str(len(spot)) + ("" if not bad else " BAD=" + repr(bad)))

# (4) media invariance: every changed member wav (vs published 0.5.7 members) must have
# its manifest row rewritten between the 0.5.7 tag and HEAD (no silent byte drift).
# RUN-3 FIX: sizes parsed as int on BOTH sides (run 1 compared int vs str -> false FAIL).
old_members = {}
for l in open(pathlib.Path(repo) / "state/evidence/RC-0.5.7-2026-12-16/members-ru.txt", encoding="utf-8"):
    parts = l.split()
    if len(parts) >= 3:
        old_members[parts[-1]] = (int(parts[0]), parts[1])
changed = [m for m in members
           if m in old_members and m.endswith(".wav")
           and old_members[m] != members[m]]
drift = []
for m in changed:
    rid = m.split("/")[-1][:-4]
    o, n = old_rows.get(rid), new_rows.get(rid)
    if o is None or n is None:
        drift.append(rid + ": changed wav but row absent at one of the two manifest states")
    elif o.get("sha256") == n.get("sha256"):
        drift.append(rid + ": wav bytes CHANGED but manifest sha256 unchanged (silent drift)")
print("MEDIA_INVARIANCE " + ("VERIFIED" if not drift else "FAIL") +
      ": changed_members=" + str(len(changed)))
for d in drift:
    print("  ", d)
PY
} >"$E/spotchecks.txt" 2>&1
grep -E "PAYLOAD|SPOTCHECK|MEDIA_INVARIANCE|DROP_ABSENT" "$E/spotchecks.txt" >>"$E/SUMMARY.txt"

# draft catalog for the fresh archive
{ echo "CMD: cargo run -q -p lts-langpack-cli -- catalog <ru-0.5.8.lpk> --file $D/packs.json ..."; \
  cargo run -q -p lts-langpack-cli -- catalog "$(cat "$D/latest-ru.archive")" \
    --file "$D/packs.json" \
    --url-template 'https://github.com/Berzerker5653/open-language-learning/releases/download/{pack_id}-{version}/{filename}' \
    --platform-reports docs/platform/PLATFORM_REPORTS.yaml; echo "EXIT=$?"; } >"$E/rc-draft-catalog.txt" 2>&1
cc=$(sed -n 's/^EXIT=//p' "$E/rc-draft-catalog.txt" | tail -1)
printf '%-44s exit=%s\n' "rc-draft-catalog" "$cc" >>"$E/SUMMARY.txt"
cp "$D/packs.json" "$E/rc-draft-catalog.json"
grep -E '"(pack_id|version|sha256|size_bytes)"' "$D/packs.json" >>"$E/SUMMARY.txt"

# install-gate proof: fetch-pack-audio.sh against the RC archive via a file://
# catalog pin, run on a wav-stripped copy of the pack tree (fresh-checkout sim).
# THIS is the exact CI leg that is red today; it must go green against 0.5.8.
{
  echo "== install-gate proof: fetch-pack-audio.sh against RC archive (ru-RU 0.5.8) =="
  PROOF=$WT/tmp/proof-ru
  rm -rf "$PROOF"; mkdir -p "$PROOF/pack"
  cp -al "$MAIN/languages/ru-RU" "$PROOF/pack/ru-RU"
  find "$PROOF/pack/ru-RU" -name '*.wav' -delete   # unlink only; main-tree bytes untouched
  archive=$(cat "$D/latest-ru.archive")
  sha_local=$(sha256sum "$archive" | cut -d' ' -f1)
  size_local=$(stat -c%s "$archive")
  python3 - "$CATALOG_LIVE" "$PROOF/catalog.json" "file://$archive" "$sha_local" "$size_local" "org.openlanguage.ru-ru.reference" "0.5.8" <<'PY'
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
  echo "CMD: $MAIN/scripts/fetch-pack-audio.sh --pack-dir $PROOF/pack/ru-RU --catalog $PROOF/catalog.json --work-dir $PROOF/dl"
  "$MAIN/scripts/fetch-pack-audio.sh" --pack-dir "$PROOF/pack/ru-RU" --catalog "$PROOF/catalog.json" --work-dir "$PROOF/dl"
  echo "PROOF_EXIT=$?"
} >"$E/install-gate-proof.txt" 2>&1
pc=$(sed -n 's/^PROOF_EXIT=//p' "$E/install-gate-proof.txt" | tail -1)
printf '%-44s exit=%s\n' "install-gate-proof(fetch-script)" "$pc" >>"$E/SUMMARY.txt"

# re-run of acceptance bullet 1 against the post-drop tree (verify-only on main tree)
{ echo "CMD: $MAIN/scripts/fetch-pack-audio.sh --pack-dir $MAIN/languages/ru-RU --verify-only"; \
  "$MAIN/scripts/fetch-pack-audio.sh" --pack-dir "$MAIN/languages/ru-RU" --verify-only; \
  echo "EXIT=$?"; } >"$E/verify-only-post-drop.txt" 2>&1
vc=$(sed -n 's/^EXIT=//p' "$E/verify-only-post-drop.txt" | tail -1)
printf '%-44s exit=%s\n' "verify-only-post-drop" "$vc" >>"$E/SUMMARY.txt"

# archive to durable main-tree location (scratch is 24h-pruned). NEW dir on purpose:
# the run-1 archive in dist/rc-0.5.8/ is DEAD (contains the dropped clip) — never upload it.
mkdir -p "$MAIN/dist/rc-0.5.8-r2"
cp -f "$(cat "$D/latest-ru.archive")" "$MAIN/dist/rc-0.5.8-r2/"
sha256sum "$MAIN/dist/rc-0.5.8-r2/"*.lpk | tee -a "$E/SUMMARY.txt"
stat -c '%n %s' "$MAIN/dist/rc-0.5.8-r2/"*.lpk >>"$E/SUMMARY.txt"

# exit=127 guard (systemd-run PATH trap)
if grep -q "exit=127" "$E/SUMMARY.txt"; then
  echo "WARNING: exit=127 rows present in SUMMARY — PATH trap, evidence untrustworthy" >>"$E/SUMMARY.txt"
fi
echo "RC_RU_058_R2_DONE" >>"$E/SUMMARY.txt"
