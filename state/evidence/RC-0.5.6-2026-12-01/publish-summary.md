# RU-REPUBLISH-055-001 — publish summary (ru-RU 0.5.6, 2026-12-01)

## Owner grant (verbatim, board t_b9628f10 comment 2026-12-01 07:12)

> OWNER GRANT O-05 (2026-12-01, in chat): asked 'Publish the two ready packs (RU 0.5.5 + JA 0.4.10) now, or stage for later?' -> owner chose 'Publish both now'. Grant covers the republish window. SCOPE RECONCILE (live measurement 2026-12-01): repo manifests now read ru 0.5.6 + ja 0.4.13 — the RC-prepped 0.5.5/0.4.10 archives at a2e7bca8 are SUPERSEDED, do NOT publish those bytes. This card publishes RU at the CURRENT repo version (0.5.6; payload = RU-ASR-REPAIR-001/002 repaired rows + words.jsonl karaoke-span fix ride-along + licenses.jsonl; re-run the RC battery from current pushed head per skill pack-release-publication, precedent evidence RC-0.5.5-2026-11-30). The JA leg publishes as 0.4.13 on its own card t_42794c24 (grant stamped there) — do NOT build or tag ja 0.4.10 here. If budget runs short, complete the ru leg and leave ja to t_42794c24.

This card executed the ru leg exactly per that reconcile: published ru 0.5.6 from
the current pushed head; built nothing for ja; touched no ja tag or catalog field.

## What was published

- Tag/release: `org.openlanguage.ru-ru.reference-0.5.6` ("RU reference pack 0.5.6")
  https://github.com/Berzerker5653/open-language-learning/releases/tag/org.openlanguage.ru-ru.reference-0.5.6
- Asset: `ru-ru-reference-0.5.6.lpk` — 306,410,093 B,
  sha256 `73da897bd12a202d6321a831977588f16a3371aae5b26f9be2ce5d9af802a5cf`
- Read-back (`gh release view --json`): `isDraft:false`, `isPrerelease:false`,
  `isImmutable:true`, GitHub-computed asset digest
  `sha256:73da897b…02a5cf` == local sha == catalog pin.
- Tag placement: `git ls-remote` — tag and `refs/heads/main` both at
  `6c4e2f433385cd0fc11090d857664b78d4bff5c5` (the 0.5.6 manifest bump commit
  7d599bf3 is an ancestor; the bump was already on pushed main, so the tag
  landed on the source it stamps).
- Public re-download byte-identical (`publish-redownload.txt`).
- The superseded RC-0.5.5 archive (a2e7bca8, 2026-11-30) was never uploaded;
  it remains only as prior-run evidence under RC-0.5.5-2026-11-30/.

## Pre-publish gates (this run, unit lts-rc-ru056, SUMMARY.txt)

- PREFLIGHT manifest rows 5,291 == media wavs 5,291 (worktree, hardlinked bytes).
- Seven gates exit=0 (validate lint test audit-curriculum audit-lexicon
  audit-licenses audit-sources); build/inspect/install exit=0; draft catalog exit=0.
- Install round-trip: 5,291/5,291 installed rows sha-match HEAD manifest, 0 mismatches.
- ee01f4b5 repaired-row spot check vs INSTALLED archive: VERIFIED (cp.p18/p20/p21
  all CHANGED vs published 0.5.4 bytes).
- fetch-pack-audio CI-leg vs the fresh archive via file:// catalog: exit=0.
- Member accounting vs published 0.5.4: 5,987 → 6,248; 5,930 byte-identical;
  57 changed-bytes paths + 261 net-added wavs; 0 net removed; attribution in
  `diff-054-to-0.5.6-ru-RU.txt` (see docs/13 paragraph for the per-commit map).
  Note: the battery's inline accounting block died on a baseline filename slip
  (`members-ru.txt` vs `members-ru-RU.txt`); `repair-accounting.py` re-ran that
  block and the spot check against the same archive/store — labeled in-file.

## Post-publish

- Catalog re-pin: `repin-catalog.py` (surgical; asserted ru entry's 4 fields only,
  ja entry byte-identical, exactly 4 lines changed).
- `scripts/fetch-pack-audio.sh --pack-dir languages/ru-RU` against the PUBLISHED
  0.5.6 archive: exit=0, rows checked 5,291, files valid 5,291, failing 0
  (`publish-fetch-proof.txt`) — the card acceptance leg.
- README pack pins + ru size updated to measured truth; docs/13 provenance paragraph added.
- CI leg-by-leg attribution: `ci-restore-proof.txt` (written after the re-pin push).
- Rollback targets kept published: 0.5.4, 0.5.3, 0.5.2 (never touched).
