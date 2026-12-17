#!/usr/bin/env bash
# RU-REPUBLISH-057-001 publish act (immutable release) — board t_55446456.
# OWNER GRANT (verbatim, board comment 2026-12-16 21:24 MST): "Yeah go ahead and publish."
# Runs AFTER the RC battery is green. Preconditions checked here:
#   - freeze still holds (no ru content commits after anchor 9f7e9929)
#   - origin/main carries the 0.5.7 manifest bump (ff18cc08 ancestor) so the
#     tag lands on the source it stamps
#   - the RC archive exists at dist/rc-0.5.7/ with a recorded sha256
# Steps: gh release create -> asset-state poll -> read-back (immutable/draft/
# prerelease/digest) -> public download-back byte-compare -> mark 0.5.6
# SUPERSEDED (body edit only; release kept published as rollback target, per
# 0.4.7 precedent) -> publish.log with release URL + asset sha measured from
# the PUBLISHED asset (not from disk).
set -uo pipefail
MAIN=/home/hunter/game-dev/LTS
E=$MAIN/state/evidence/RU-REPUBLISH-057-001
ARCHIVE=$MAIN/dist/rc-0.5.7/ru-ru-reference-0.5.7.lpk
TAG=org.openlanguage.ru-ru.reference-0.5.7
PREV_TAG=org.openlanguage.ru-ru.reference-0.5.6
REPO=Berzerker5653/open-language-learning
ANCHOR=9f7e9929
export PATH="$HOME/.cargo/bin:$HOME/.local/bin:/usr/local/bin:/usr/sbin:/usr/bin:/bin"
cd "$MAIN"

: >"$E/publish.log"
{
  echo "# RU-REPUBLISH-057-001 — publish log (immutable release act, 2026-12-16)"
  echo
  echo "## Preconditions"
  NEW_CONTENT=$(git log --oneline "$ANCHOR..HEAD" -- languages/ru-RU | wc -l)
  echo "freeze recheck: ru content commits $ANCHOR..HEAD = $NEW_CONTENT (must be 0)"
  [ "$NEW_CONTENT" -eq 0 ] || { echo "PUBLISH ABORT: freeze violated"; exit 1; }
  git merge-base --is-ancestor ff18cc08 origin/main && echo "bump ff18cc08 (manifest 0.5.7) IS ancestor of origin/main: OK" || { echo "PUBLISH ABORT: bump not on pushed main"; exit 1; }
  echo "origin/main head: $(git rev-parse origin/main)"
  [ -f "$ARCHIVE" ] || { echo "PUBLISH ABORT: archive missing"; exit 1; }
  LOCAL_SHA=$(sha256sum "$ARCHIVE" | cut -d' ' -f1)
  LOCAL_SIZE=$(stat -c%s "$ARCHIVE")
  echo "local archive: $ARCHIVE"
  echo "local sha256: $LOCAL_SHA"
  echo "local size:   $LOCAL_SIZE"
} >>"$E/publish.log" 2>&1 || exit 1

echo "## gh release create" >>"$E/publish.log"
{
  gh release create "$TAG" "$ARCHIVE" \
    --title "RU reference pack 0.5.7" \
    --notes-file "$E/release-notes-0.5.7.md"
  echo "GH_EXIT=$?"
} >"$E/publish-create.log" 2>&1
GH_EXIT=$(sed -n 's/^GH_EXIT=//p' "$E/publish-create.log" | tail -1)
echo "GH_EXIT=$GH_EXIT" >>"$E/publish.log"
cat "$E/publish-create.log" >>"$E/publish.log"
[ "$GH_EXIT" = "0" ] || { echo "PUBLISH ABORT: gh release create failed"; exit 1; }

echo >>"$E/publish.log"
echo "## asset upload poll + read-back" >>"$E/publish.log"
for i in $(seq 1 40); do
  STATE=$(gh release view "$TAG" --json assets -q '.assets[0].state' 2>/dev/null)
  [ "$STATE" = "uploaded" ] && break
  sleep 15
done
{
  echo "asset state after poll: $STATE (iterations: $i)"
  gh release view "$TAG" --json databaseId,name,isDraft,isPrerelease,assets,targetCommitish \
    -q '"release_id=\(.databaseId) name=\(.name) draft=\(.isDraft) prerelease=\(.isPrerelease) target=\(.targetCommitish) asset=\(.assets[0].name) size=\(.assets[0].size) digest=\(.assets[0].digest)"'
} >>"$E/publish.log" 2>&1

READL_SHA=$(gh release view "$TAG" --json assets -q '.assets[0].digest' 2>/dev/null | sed 's/^sha256://')
READL_SIZE=$(gh release view "$TAG" --json assets -q '.assets[0].size' 2>/dev/null)
{
  echo "read-back sha (GitHub-computed digest): $READL_SHA"
  echo "read-back size (asset API):             $READL_SIZE"
  if [ "$READL_SHA" = "$LOCAL_SHA" ]; then echo "DIGEST_MATCHES_LOCAL: OK"; else echo "DIGEST_MATCHES_LOCAL: FAIL"; fi
  if [ "$READL_SIZE" = "$LOCAL_SIZE" ]; then echo "SIZE_MATCHES_LOCAL: OK"; else echo "SIZE_MATCHES_LOCAL: FAIL"; fi
} >>"$E/publish.log" 2>&1

echo >>"$E/publish.log"
echo "## public download-back (measure FROM the published asset)" >>"$E/publish.log"
REDL=/home/hunter/.hermes/cache/scratch/lts-pub-ru057/redl-057.lpk
mkdir -p "$(dirname "$REDL")"
{
  curl -fsSL "https://github.com/$REPO/releases/download/$TAG/ru-ru-reference-0.5.7.lpk" -o "$REDL"
  echo "CURL_EXIT=$?"
} >>"$E/publish.log" 2>&1
REDL_SHA=$(sha256sum "$REDL" | cut -d' ' -f1)
REDL_SIZE=$(stat -c%s "$REDL")
{
  echo "downloaded sha256: $REDL_SHA"
  echo "downloaded bytes:  $REDL_SIZE"
  if cmp -s "$REDL" "$ARCHIVE"; then echo "cmp vs local archive: REDOWNLOAD_BYTE_IDENTICAL"; else echo "cmp vs local archive: MISMATCH"; fi
} >>"$E/publish.log" 2>&1

echo >>"$E/publish.log"
echo "## tag placement" >>"$E/publish.log"
{
  echo "\$ git ls-remote origin refs/tags/$TAG"
  git ls-remote origin "refs/tags/$TAG"
} >>"$E/publish.log" 2>&1

echo >>"$E/publish.log"
echo "## 0.5.6 superseded (body edit; release NOT deleted, assets kept — 0.4.7 precedent)" >>"$E/publish.log"
{
  gh release view "$PREV_TAG" --json body -q .body > /home/hunter/.hermes/cache/scratch/lts-pub-ru057/prev-body.md
  echo "PREV_BODY_FETCH_EXIT=$?"
  {
    echo "SUPERSEDED — replaced by RU reference pack 0.5.7 (RU-REPUBLISH-057-001, owner directive 2026-12-15 RU-first lock-in); use $TAG. Kept published as rollback target."
    echo
    cat /home/hunter/.hermes/cache/scratch/lts-pub-ru057/prev-body.md
  } > /home/hunter/.hermes/cache/scratch/lts-pub-ru057/prev-notes-new.md
  gh release edit "$PREV_TAG" --notes-file /home/hunter/.hermes/cache/scratch/lts-pub-ru057/prev-notes-new.md
  echo "EDIT_EXIT=$?"
  echo "--- read-back (first 2 lines) ---"
  gh release view "$PREV_TAG" --json body -q .body | head -2
} >>"$E/publish.log" 2>&1

{
  echo
  echo "## RESULT"
  echo "Release URL: https://github.com/$REPO/releases/tag/$TAG"
  echo "Tag: $TAG"
  echo "Asset sha256 (published, download-back): $REDL_SHA"
  echo "Asset size (published asset API):        $READL_SIZE"
  echo "Catalog pin source: MEASURED FROM PUBLISHED ASSET (download-back sha + asset API size)"
} >>"$E/publish.log" 2>&1
echo "PUBLISH_DONE" >>"$E/publish.log"