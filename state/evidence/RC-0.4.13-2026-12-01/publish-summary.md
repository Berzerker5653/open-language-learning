# JA-REPUBLISH-013-001 — publish summary (ja-JP 0.4.13, 2026-12-01)

## Owner grant (verbatim, board t_42794c24 comment 2026-12-01 07:12)

> OWNER GRANT (2026-12-01, in chat): 'Publish both now' — grant covers this card's ja 0.4.13 publish exactly as specified in the body. Live measurement: repo ja manifest = 0.4.13, catalog pins published 0.4.7. Build the RC from current pushed head (the RC-prepped ja 0.4.10 archive at a2e7bca8 is SUPERSEDED — never tag 0.4.10). Acceptance per body: seven gates + install round-trip, gh release tag org.openlanguage.ja-jp.reference-0.4.13 on pushed bump sha, immutable read-back byte-verify, surgical catalog re-pin (ja entry; ru entry untouched by THIS card — ru 0.5.6 re-pin rides t_b9628f10), README sentence, spot-check ja.lex.supply.a2-sport.ekdek row+wav in archive, CI audio-restore green. If the goals.yaml ladder softening from t_3d973de3 lands before your RC build, it is part of this payload — build from head AFTER checking git log for it, and mention it in member accounting.

Companion comment (2026-12-01 07:24): ladder softening is on main as 27d91274
(goals.yaml only, 51 same-band prereq edges hard->helpful) — include in the
0.4.13 payload; verify zero same-band goal->goal hard recall-meaning edges in
the built pack.

This card executed exactly that: built from pushed head 7d9e1ab6 (27d91274
confirmed ancestor before build; ladder carried in the archive and spot-checked
against the installed tree), published ja 0.4.13, touched no ru catalog field.

## What was published

- Tag/release: `org.openlanguage.ja-jp.reference-0.4.13` ("JA reference pack 0.4.13")
  https://github.com/Berzerker5653/open-language-learning/releases/tag/org.openlanguage.ja-jp.reference-0.4.13
- Asset: `ja-jp-reference-0.4.13.lpk` — 334,124,249 B,
  sha256 `a0f40d9a74cc2931fd7e7c60cc77448322106d232d9e13db6d987755e21764e3`
- Read-back (`gh release view --json`): `isDraft:false`, `isPrerelease:false`,
  `isImmutable:true`, GitHub-computed asset digest
  `sha256:a0f40d9a…1764e3` == local sha == catalog pin.
- Tag placement: `git ls-remote` — tag and `refs/heads/main` both at
  `7d9e1ab66be10851a2565301696605250b496851` (the 0.4.13 manifest bump commit
  a36acd44 is an ancestor; the bump was already on pushed main, so the tag
  landed on the source it stamps). Release shows as "Latest".
- Public re-download byte-identical (`publish-redownload.txt`).
- The superseded ja 0.4.10 archive (a2e7bca8, 2026-11-30) was never uploaded;
  it remains only as prior-run evidence under RC-0.4.10-2026-11-30/.
- Rollback targets kept published: 0.4.7, 0.4.6, 0.4.4 (never touched).

## Pre-publish gates (this run, unit lts-rc-ja0413, SUMMARY.txt)

- PREFLIGHT manifest rows 5,350 == media wavs 5,350 (worktree, hardlinked bytes).
- Seven gates exit=0 (validate lint test audit-curriculum audit-lexicon
  audit-licenses audit-sources) + ladder-reachability guard exit=0;
  build/inspect/install exit=0; draft catalog exit=0.
- Install round-trip: 5,350/5,350 installed rows sha-match HEAD manifest, 0 mismatches.
- Supply-row spot check vs INSTALLED archive: VERIFIED — all 234 `ja.lex.supply.*`
  media rows present + sha-match, net-new vs published 0.4.7. Card-typo note
  in-file: the card named `ja.lex.supply.a2-sport.ekdek`, which is not a shipped
  id; the real a2-sport supply id checked is `ja.lex.supply.a2-sport.ekiden`
  (a2-sport family = 34 ids; full supply media = 418 rows across
  `ja.lex.supply.*` 233 + `ja.sent.a2sup.*` 185).
- Ladder-softening spot check: first-run FAIL was a CHECKER expectation error
  (the 3 comprehension-listening anchors of 27d91274 are cross-band edges, not
  same-band); corrected RERUN block, labeled in-file, VERIFIED against the
  INSTALLED tree's curriculum/goals.yaml: same-band goal→goal hard
  recall-meaning = 0, cross-band hard = 5 (3 comprehension-listening anchors +
  2 recall gates).
- Member accounting vs published 0.4.7 (`diff-047-to-0.4.13-ja-JP.txt`; path-set
  semantics, the raw comm blocks double-list changed paths): 5,925 → 6,342
  members, 5,858 byte-identical, 426 added (418 supply wavs 17ef6ee4 + 2 supply
  shards a36acd44 + 6 re-anchored drill wavs), 58 changed-bytes (23 wavs + 33
  data files incl. goals.yaml 27d91274, manifest.yaml bump chain, media
  manifest+sidecar), 9 removed (re-anchored lexicon ids).
- fetch-pack-audio CI-leg vs the fresh archive via file:// catalog: exit=0
  (`install-gate-proof.txt`).

## Post-publish

- Catalog re-pin: `repin-catalog.py` (surgical; asserted ja entry's 4 fields only,
  ru entry byte-identical, exactly 4 lines changed).
- `scripts/fetch-pack-audio.sh --pack-dir languages/ja-JP` against the PUBLISHED
  0.4.13 archive: recorded in `publish-fetch-proof.txt` — the card acceptance leg.
- README pack pins + ja size updated to measured truth; docs/13 provenance paragraph added.
- CI leg-by-leg attribution: `ci-restore-proof.txt` (written after the re-pin push).
