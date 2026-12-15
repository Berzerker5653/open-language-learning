#!/usr/bin/env bash
# Release-candidate build (2026-12-15) for board t_4f539074 (JA-REPUBLISH-0418-001).
# OWNER GRANT: owner decision 2026-12-15 in chat — freeze-publish ja 0.4.18 as-is
# (recorded verbatim in the board card body; this is the ONLY authorized JA card).
#   ja-JP 0.4.18 — payload vs published 0.4.13:
#     ff18cc08 manifest bump + JA-MEDIA-BAKE-001 (ja2: 190 sup2 clips)
#     FIX-A2-SUPPLY-JA-DEFECTS-001 (e98f8ea4 surviving a2-supply defects + re-bakes)
#     12-14 fix lanes touching ja packs (suru-vs-pos, kana-drift, kachou re-bake)
#     29dfa4bd CONTENT-SUPPLY-JA-003 (sup3: 158 lex + 49 sent, 207 clips)
#     933c3c9a CONTENT-SUPPLY-JA-004 (sup4: 140 lex + 47 sent, 187 clips)
# Baseline (published, KEEP forever as rollback target): ja 0.4.13 (catalog-pinned).
# NO gh release create, NO tag, NO catalog re-pin in this script — those run
# separately after this battery is green (still under the grant, read-back gated).
# Playbook: state/evidence/RC-0.4.13-2026-12-01/build-rc-ja-0.4.13.sh (precedent).
set -uo pipefail
MAIN=/home/hunter/game-dev/LTS
WT=${RC_WT:-/home/hunter/.hermes/cache/scratch/lts-pub-ja0418/work}
E=${RC_E:-$MAIN/state/evidence/RC-0.4.18-2026-12-15}
D=${RC_D:-$WT/dist/rc-ja0418}
P=$MAIN/state/evidence/RC-0.4.13-2026-12-01   # published 0.4.13 (catalog-pinned, KEEP)
CATALOG_LIVE=$MAIN/catalog/packs.json
mkdir -p "$(dirname "$WT")"
SHA=$(git -C "$MAIN" rev-parse HEAD)
[ "$SHA" = "$(git -C "$MAIN" rev-parse origin/main)" ] || { echo "RC_JA_PREFLIGHT_FAIL HEAD!=origin/main"; exit 1; }
if [ ! -e "$WT/.git" ]; then
  git -C "$MAIN" worktree add --detach "$WT" "$SHA"
fi
cd "$WT"
export PATH="$HOME/.cargo/bin:$HOME/.npm-global/bin:$HOME/.local/bin:/usr/local/bin:/usr/sbin:/usr/bin:/bin"
export CARGO_TARGET_DIR=/home/hunter/.hermes/cache/scratch/lts-cargo-rc-0418
mkdir -p "$E" "$D"

# media bytes are gitignored: hardlink ONLY the wavs into the worktree's
# checked-out media dir (tracked manifest.jsonl/words.jsonl stay HEAD's).
cp -al "$MAIN/languages/ja-JP/media/"*.wav "$WT/languages/ja-JP/media/"
# lts-desktop build needs the gitignored UI dist — hardlink the current main-tree copy
rm -rf "$WT/apps/desktop/dist"
cp -al "$MAIN/apps/desktop/dist" "$WT/apps/desktop/dist"

# hard preflight: worktree wav count == manifest rows (media-nesting trap)
rows0=$(wc -l <"languages/ja-JP/media/manifest.jsonl")
wavs0=$(ls "languages/ja-JP/media/"*.wav 2>/dev/null | wc -l)
printf 'PREFLIGHT ja-JP manifest_rows=%s media_wav_files=%s\n' "$rows0" "$wavs0"
[ "$rows0" -eq "$wavs0" ] || { echo "RC_JA_PREFLIGHT_FAIL media nesting/missing"; exit 1; }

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
  printf '%s  %s\n' "$(sha256sum languages/ja-JP/manifest.yaml | cut -c1-64)" "languages/ja-JP/manifest.yaml"
  grep -m1 '^version:' languages/ja-JP/manifest.yaml
  grep -m1 'content_license:' languages/ja-JP/manifest.yaml
  grep -q '^version: "0.4.18"' languages/ja-JP/manifest.yaml && echo "VERSION_STAMP_OK 0.4.18" || echo "VERSION_STAMP_MISMATCH expected 0.4.18"
} >"$E/state.txt" 2>&1
: >"$E/SUMMARY.txt"
cat "$E/state.txt" >>"$E/SUMMARY.txt"

src=languages/ja-JP
for gate in validate lint test audit-curriculum audit-lexicon audit-licenses audit-sources; do
  sec "rc-ja-JP-$gate" cargo run -q -p lts-langpack-cli -- "$gate" "$src"
done
sec "rc-ja-JP-ladder-guard" python3 scripts/check-goal-ladder-reachability.py --pack-dir "$src"
archive="$D/ja-jp-reference-0.4.18.lpk"
rm -f "$archive"
sec "rc-build-ja-JP" cargo run -q -p lts-langpack-cli -- build "$src" -o "$archive"
{
  echo "archive: $archive"
  stat -c 'bytes=%s' "$archive"
  sha256sum "$archive"
} >"$E/archive-ja-JP.txt" 2>&1
cat "$E/archive-ja-JP.txt" >>"$E/SUMMARY.txt"
sec "rc-inspect-ja-JP" cargo run -q -p lts-langpack-cli -- inspect "$archive"
grep -E '^ *[0-9]+ +[0-9a-f]{12} ' "$E/rc-inspect-ja-JP.txt" | norm | LC_ALL=C sort >"$E/members-ja-JP.txt"
entries=$(wc -l <"$E/members-ja-JP.txt")
media=$(grep -cE ' media/[^ ]+\.wav$' "$E/members-ja-JP.txt")
printf 'archive members=%s media_members=%s\n' "$entries" "$media" >>"$E/SUMMARY.txt"
rows=$(wc -l <"languages/ja-JP/media/manifest.jsonl")
printf 'manifest_rows=%s media_members=%s delta=%s\n' "$rows" "$media" "$((rows - media))" >>"$E/SUMMARY.txt"
[ "$rows" -eq "$media" ] || echo "ROW/MEMBER MISMATCH ja-JP" >>"$E/SUMMARY.txt"
sidecar=$(grep -cE ' media/words\.jsonl$' "$E/members-ja-JP.txt")
printf 'words_sidecar_member=%s\n' "$sidecar" >>"$E/SUMMARY.txt"

# member-level accounting against the PUBLISHED archive (catalog-pinned, KEEP)
if [ -f "$P/members-ja-JP.txt" ]; then
  {
    echo "--- ja-JP: PUBLISHED 0413 (KEEP as rollback) -> CANDIDATE 0.4.18 (bytes + 12-hex hash + path) ---"
    echo "published 0413 members = $(wc -l <"$P/members-ja-JP.txt")   candidate 0.4.18 members = $entries"
    echo "identical (size+hash)   = $(LC_ALL=C comm -12 "$P/members-ja-JP.txt" "$E/members-ja-JP.txt" | wc -l)"
    echo "added in 0.4.18:"; LC_ALL=C comm -13 "$P/members-ja-JP.txt" "$E/members-ja-JP.txt"
    echo "removed in 0.4.18:"; LC_ALL=C comm -23 "$P/members-ja-JP.txt" "$E/members-ja-JP.txt"
    LC_ALL=C comm -12 <(cut -d' ' -f3- "$P/members-ja-JP.txt" | LC_ALL=C sort) <(cut -d' ' -f3- "$E/members-ja-JP.txt" | LC_ALL=C sort) | while read -r m; do
      a=$(grep " $m\$" "$P/members-ja-JP.txt"); b=$(grep " $m\$" "$E/members-ja-JP.txt")
      [ "$a" = "$b" ] || printf 'CHANGED %s\n    0.4.18: %s\n    0.4.13: %s\n' "$m" "$b" "$a"
    done > "$E/diff-0413-to-0.4.18-ja-JP.changes.txt"
    echo "changed-bytes (present on both sides, different size/hash): changed_paths=$(grep -c '^CHANGED ' "$E/diff-0413-to-0.4.18-ja-JP.changes.txt")"
    cat "$E/diff-0413-to-0.4.18-ja-JP.changes.txt"
    echo
  } >"$E/diff-0413-to-0.4.18-ja-JP.txt" 2>&1
  head -8 "$E/diff-0413-to-0.4.18-ja-JP.txt" >>"$E/SUMMARY.txt"
else
  printf 'accounting: no published 0.4.13 member list at %s/members-ja-JP.txt\n' "$P" >>"$E/SUMMARY.txt"
fi

store="$D/store-ja-JP"; rm -rf "$store"
sec "rc-install-ja-JP" cargo run -q -p lts-langpack-cli -- install "$archive" --store "$store"
{
  echo "store layout: $(find "$store" -maxdepth 2 -mindepth 1 | sort | tr '\n' ' ')"
  echo "current pointer: $(cat "$store"/*/current 2>/dev/null | tr -d '\n')"
  echo "media files in installed tree: $(find "$store" -path '*/media/*' -name '*.wav' | wc -l)"
  echo "sidecar in installed tree: $(find "$store" -name words.jsonl | wc -l)"
} >>"$E/install-ja-JP.txt" 2>&1
head -6 "$E/install-ja-JP.txt" >>"$E/SUMMARY.txt"

# install round-trip byte truth: EVERY manifest row's sha+bytes verified from the
# INSTALLED archive (card acceptance 1: every manifest row sha256+bytes from the
# built archive, 0 drift — this loop checks all rows, not a sample)
{
  echo "-- installed wav sha256 vs manifest rows --"
  python3 - "$store" "$src/media/manifest.jsonl" <<'PY'
import hashlib, json, sys, pathlib
store = pathlib.Path(sys.argv[1]); man = sys.argv[2]
wavs = {p.name: p for p in store.rglob("media/*.wav")}
bad = 0
checked = 0
for line in open(man, encoding="utf-8"):
    line = line.strip()
    if not line:
        continue
    checked += 1
    r = json.loads(line)
    name = r["file"].split("/")[-1]
    p = wavs.get(name)
    if p is None:
        print("MISSING", name); bad += 1; continue
    if p.stat().st_size != r["bytes"] or hashlib.sha256(p.read_bytes()).hexdigest() != r["sha256"]:
        print("SHA/bytes MISMATCH", name); bad += 1
print("rows_checked=%d installed_mismatches=%d" % (checked, bad))
PY
} >>"$E/install-ja-JP.txt" 2>&1
tail -1 "$E/install-ja-JP.txt" >>"$E/SUMMARY.txt"
echo "$archive" > "$D/latest-ja.archive"
echo "$store" > "$D/latest-ja.store"

# card spot-checks against the INSTALLED archive:
#  (1) the three unshipped supply batches (sup2/sup3/sup4) carry their rows with
#      correct sha — JA-002/003/004 landed bytes frozen into the archive.
#  (2) ladder softening 27d91274 present in the built pack's goals.yaml.
{
  echo "-- supply-row accounting + spot check (installed 0.4.18 archive vs HEAD manifest) --"
  store=$(cat "$D/latest-ja.store")
  python3 - "$store" languages/ja-JP/media/manifest.jsonl "$P/members-ja-JP.txt" <<'PY'
import hashlib, json, sys, pathlib
store, man, memb_old = sys.argv[1:4]
rows = []
for l in open(man, encoding="utf-8"):
    l = l.strip()
    if l: rows.append(json.loads(l))
import collections
pref = collections.Counter()
for r in rows:
    i = r["id"]
    for tag in ("ja.lex.sup4.", "ja.sent.sup4.", "ja.lex.sup3.", "ja.sent.sup3.",
                "ja.lex.supply.a2", "ja.lex.supply."):
        if i.startswith(tag):
            pref[tag] += 1
            break
wavs = {p.name: p for p in pathlib.Path(store).rglob("media/*.wav")}
old_paths = set()
for l in open(memb_old, encoding="utf-8"):
    parts = l.split(None, 2)
    if len(parts) == 3: old_paths.add(parts[2].strip())
bad = 0; missing_old = 0; spot_ids = []
for r in rows:
    i = r["id"]
    if i.startswith(("ja.lex.sup4.", "ja.sent.sup4.", "ja.lex.sup3.", "ja.sent.sup3.")):
        p = wavs.get(r["file"].split("/")[-1])
        if p is None: print("MISSING-IN-ARCHIVE", i); bad += 1; continue
        if hashlib.sha256(p.read_bytes()).hexdigest() != r["sha256"] or p.stat().st_size != r["bytes"]:
            print("SHA/bytes MISMATCH", i); bad += 1
        if f"media/{r['file'].split('/')[-1]}" not in old_paths: missing_old += 1
# per-batch sample presence (first id of each cohort present + verified above)
for tag in ("ja.lex.sup4.", "ja.sent.sup4.", "ja.lex.sup3.", "ja.sent.sup3."):
    s = [r for r in rows if r["id"].startswith(tag)][:1]
    spot_ids.append((tag, s[0]["id"] if s else "NONE"))
for t, sid in spot_ids: print(f"spot {t} -> {sid}")
print("batch-row counts (installed archive):", dict(pref))
sup_new = [r for r in rows if r["file"].split("/")[-1] not in
           {p for p in old_paths if p.startswith("media/")} ]
print(f"sup3+sup4_rows_checked_and_verified sha+bytes: mismatches={bad} net_new_vs_published_0.4.13={missing_old}")
print("SUPPLY_ROWS_SPOTCHECK", "VERIFIED" if bad == 0 and missing_old > 0 else "FAIL")
PY
  echo "-- ladder softening spot check (27d91274 in built pack's curriculum/goals.yaml) --"
  python3 - languages/ja-JP/curriculum/goals.yaml <<'PY'
import sys, yaml
data = yaml.safe_load(open(sys.argv[1], encoding="utf-8"))
goals = {g["id"]: g for g in data["goals"]}
same_hard_recall = 0; cross_hard = 0; cross_hard_cl = 0; same_hard_other = 0
for g in data["goals"]:
    for e in g.get("prerequisites") or []:
        if e.get("strength") != "hard":
            continue
        t = e.get("target", "")
        if t in goals:
            if goals[t]["band"] == g["band"]:
                if e.get("dimension") == "recall-meaning": same_hard_recall += 1
                else: same_hard_other += 1
            else:
                cross_hard += 1
                if e.get("dimension") == "comprehension-listening": cross_hard_cl += 1
print(f"same_band_goal_to_goal_hard_recall_meaning={same_hard_recall} (expected 0)")
print(f"cross_band_goal_to_goal_hard={cross_hard} (expected >0: cross-band hard gates remain)")
print(f"same_band_hard_non_recall={same_hard_other} (expected 0)")
print(f"cross_band_hard_comprehension_listening={cross_hard_cl} (expected 3: the 3 comprehension-listening anchors per 27d91274)")
ok = same_hard_recall == 0 and cross_hard_cl == 3 and cross_hard >= cross_hard_cl
print("LADDER_SOFTENING_SPOTCHECK", "VERIFIED" if ok else "FAIL")
PY
} >"$E/supply-and-ladder-spotcheck.txt" 2>&1
tail -1 "$E/supply-and-ladder-spotcheck.txt" >>"$E/SUMMARY.txt"
grep -E "SUPPLY_ROWS_SPOTCHECK|LADDER_SOFTENING_SPOTCHECK|batch-row counts|net_new_vs_published|same_band|cross_band" "$E/supply-and-ladder-spotcheck.txt" >>"$E/SUMMARY.txt"

# draft catalog for the fresh archive
{ echo "\$ cargo run -q -p lts-langpack-cli -- catalog <ja-0.4.18.lpk> --file $D/packs.json ..."; \
  cargo run -q -p lts-langpack-cli -- catalog "$(cat "$D/latest-ja.archive")" \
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
  echo "== install-gate proof: fetch-pack-audio.sh against RC archive (ja-JP) =="
  PROOF=$WT/tmp/proof-ja
  rm -rf "$PROOF"; mkdir -p "$PROOF/pack"
  cp -al "$MAIN/languages/ja-JP" "$PROOF/pack/ja-JP"
  find "$PROOF/pack/ja-JP" -name '*.wav' -delete   # unlink only; main-tree bytes untouched
  archive=$(cat "$D/latest-ja.archive")
  sha_local=$(sha256sum "$archive" | cut -d' ' -f1)
  size_local=$(stat -c%s "$archive")
  python3 - "$CATALOG_LIVE" "$PROOF/catalog.json" "file://$archive" "$sha_local" "$size_local" "org.openlanguage.ja-jp.reference" "0.4.18" <<'PY'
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
  echo "\$ scripts/fetch-pack-audio.sh --pack-dir $PROOF/pack/ja-JP --catalog $PROOF/catalog.json --work-dir $PROOF/dl"
  "$MAIN/scripts/fetch-pack-audio.sh" --pack-dir "$PROOF/pack/ja-JP" --catalog "$PROOF/catalog.json" --work-dir "$PROOF/dl"
  echo "PROOF_EXIT=$?"
} >"$E/install-gate-proof.txt" 2>&1
pc=$(sed -n 's/^PROOF_EXIT=//p' "$E/install-gate-proof.txt" | tail -1)
printf '%-44s exit=%s\n' "install-gate-proof(fetch-script)" "$pc" >>"$E/SUMMARY.txt"

# archive to durable main-tree location (scratch is 24h-pruned)
mkdir -p "$MAIN/dist/rc-0.4.18"
cp -f "$(cat "$D/latest-ja.archive")" "$MAIN/dist/rc-0.4.18/"
sha256sum "$MAIN/dist/rc-0.4.18/"*.lpk | tee -a "$E/SUMMARY.txt"

echo "RC_JA_DONE" >>"$E/SUMMARY.txt"
