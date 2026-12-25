# REPUBLISH-RU-058-001 — republish the ru reference pack (0.5.8) with the December-22 supply-batch audio

Board: canonical `t_6122ef3b` (dir workspace; grant MUST be stamped there). Dispatch run 1
happened on the superseded duplicate `t_71b43f60` (planner created both; dispose comment on that
row). Repo branch: main, ledger convention, skill lts-concurrent-lane-commits.
Origin lane: FIX-CI-LEG-RED-A35A50A1-001 — `state/notes/FIX-CI-LEG-RED-A35A50A1-001.md` +
its gates.log carry the measured root: published 0.5.7 was cut 2026-12-17T04:27:29Z
(tag `1ac141008a63a04861e5fed01e346e397b7ac3d6`); supply batch 5 + est split
(`23020cef`, `f53a0903`, 2026-12-22) added 176 manifest rows (5912 -> 6088) whose wavs the
archive physically lacks. CI arbiter (run 51470771990): rust-test x4 + rust-conformance +
desktop-smoke die honestly at the restore step with
`176 manifest row(s) could not be restored from ru-ru-reference-0.5.7.lpk`.
The CI cache bug is fixed (64890502) — do NOT reopen it.

## Scope split (owner gate O-05 covers the PUBLISH ONLY)
1. Agent-doable (this lane, no grant): `scripts/fetch-pack-audio.sh --pack-dir languages/ru-RU
   --verify-only` green (all 6088 rows on disk) — bank output; manifest.yaml 0.5.7 -> 0.5.8;
   full RC battery -> `.lpk` with sha256 + size_bytes; surgical catalog/packs.json pin; ALL
   publish-adjacent commits held LOCALLY (never pushed before the grant).
2. HARD GATE O-05: `gh release create` + pushing the bump/pin chain require an explicit owner
   grant comment stamped on board `t_6122ef3b` (mirror RU-0.5.7-PUBLISH: grant recorded verbatim
   in publish evidence + commit messages). No grant yet -> block needs_input.
3. After the pin lands: fresh CI run green for ru restore + rust-test x4 + rust-conformance +
   desktop-smoke; bank fetched job logs; ledger close (task-state done, KANBAN row, docs/13
   provenance paragraph, code and ledger separate commits).

## Publish sequence AT GRANT TIME (the remaining commands — run in THIS order)
The held local chain on main is, bottom->top: bump (manifest 0.5.8) -> evidence (RC battery) ->
pin (catalog) -> ledger (blocked-flip/handoff). Push in two steps so the release exists BEFORE
the catalog pin goes live (playbook: bake -> publish -> restore):
1. `git -C /home/hunter/game-dev/LTS fetch origin && git -C /home/hunter/game-dev/LTS log --oneline origin/main..main`
   (chain intact? no sibling ru-content commits since freeze anchor `18a7be78`? if yes, REBUILD, do not publish)
2. `git push origin <EVIDENCE_SHA>:main`   # publishes bump+evidence; tag target for the release
3. `gh release create org.openlanguage.ru-ru.reference-0.5.8 dist/rc-0.5.8/ru-ru-reference-0.5.8.lpk \
     --title "Russian Reference Pack 0.5.8" \
     --notes-file state/evidence/REPUBLISH-RU-058-001/release-notes-0.5.8.md`
4. Read-back BEFORE pin push (immutable releases!): `gh release view org.openlanguage.ru-ru.reference-0.5.8 --json isDraft,isPrerelease,isImmutable,assets` —
   non-draft, non-prerelease, asset digest `sha256:<catalog sha>`; `git ls-remote origin refs/tags/org.openlanguage.ru-ru.reference-0.5.8`
   == the EVIDENCE_SHA pushed in step 2 (tag lands on remote head; languages tree is bump-identical).
5. `git push origin main`   # pin + ledger land; CI restore legs go green on the next run
6. Watch the NEWEST run (`gh run list --limit 1 --json databaseId,headSha,status` after the
   push; poll `gh run view <id> --json status,conclusion`), bank fetched job logs into
   `state/evidence/REPUBLISH-RU-058-001/ci/`, then ledger close.

## State at run 1 (2026-12-23, dispatched on t_71b43f60)
- verify-only GREEN: `rows checked=6088 files valid=6088 rows failing=0`
  (`state/evidence/REPUBLISH-RU-058-001/verify-only-manifest.log`).
- Battery: `state/evidence/RC-0.5.8-2026-12-23/build-rc-ru-0.5.8.sh` (copy of the RC-0.5.7
  playbook, renumbered sentinel-safe; baseline = RC-0.5.7 members list; CARGO_TARGET_DIR
  `tmp/cargo-rc` warm).
- Archive: `dist/rc-0.5.8/ru-ru-reference-0.5.8.lpk` (durable main-tree copy; scratch prunes 24h).
- Pin: `state/evidence/REPUBLISH-RU-058-001/repin-catalog.py` (line-surgical, 4-field, 4-line).
- HARD STOPS honored: no lexicon content touched, no publish, no other pins (ja untouched).

## RUN 1 CLOSED FOR THE DAY (2026-12-23, board block needs_input O-05)
Pushed (pre-chain, no publish surface): b3424964 ceremony, ba065424 verify-only evidence.
HELD local chain (rev-list 3): 6b2af2c8 bump -> 511f3eff RC evidence -> 1762d9eb catalog pin.
Archive: dist/rc-0.5.8/ru-ru-reference-0.5.8.lpk  347596761 B
  sha256 5086d73bd84c27a4501628c2bf58f14e556a52248a11e0e9bf59cfdecf3c9674
Grant-time publish sequence = the section above; run step 1 first (freeze re-check).
The 0.5.7 rollback release stays untouched; ja entry byte-identical in the pin.

## RUN 3 (GRANT RUN, 2026-12-24) — state
- O-05 grant stamped on t_6122ef3b (owner: "Publish it."). Executing comment-429 sequence.
- Rebuild battery green (RC-0.5.8-2026-12-24/, unit lts-rc-ru058r2): all gates exit=0,
  6087/6087 rows, DROP_ABSENT VERIFIED, install-gate proof green, verify-only green.
- NEW archive: dist/rc-0.5.8-r2/ru-ru-reference-0.5.8.lpk  347564947 B
  sha256 346bb373a0e6b4810fa9e3e3f63ec8b0d2e291091c0c56b49b8de88dbb3d7288
- OLD archive dist/rc-0.5.8/ (sha 5086d73b...) is DEAD (contains the dropped clip): never
  upload; delete at card close (bytes re-derivable from pre-drop tree if ever needed).
- Publish order: evidence push -> gh release create -> read-back (non-draft, non-prerelease,
  digest == 346bb373...) -> pin commit + push -> CI watch -> ledger close.

## RUN 3 RESULT (2026-12-25): PUBLISHED + PINNED; last CI clause dependency-blocked
- Release LIVE: org.openlanguage.ru-ru.reference-0.5.8 (tag 174b420a), asset digest
  sha256:346bb373... == pin; catalog pushed 1a3b0c78->9bc9ec9d->174b420a->bc031df8->12188d5b.
- CI 51726440726: restore step green x6, fetch summary restored=6087, rust-test x4 +
  rust-conformance GREEN; desktop-smoke red POST-restore (Kanji walkthrough leg) ->
  FIX-SMOKE-KANJI-WALKTHROUGH-001 (board t_65a06500). Card blocked kind=dependency on it.
- CLEANUP DONE (was "delete at card close"): dead dist/rc-0.5.8/ archive REMOVED; both RC
  scratch worktrees removed+pruned. Resume recipe unchanged: when t_65a06500 is done, watch
  the newest CI run (desktop-smoke green + fetch-pack-audio still green), bank its step table
  in state/evidence/REPUBLISH-RU-058-001/ci/, then ledger close: task-state done + KANBAN.md
  row + docs/13 provenance paragraph (0.5.7 paragraph style) as separate commits.

## RUN 4 (CLOSE, 2026-12-24) — DONE
t_65a06500 (FIX-SMOKE-KANJI-WALKTHROUGH-001) completed; card auto-resumed from the dependency
block. Executed the resume recipe verbatim — NO republish/rebuild (the 0.5.8 release + catalog
pin were already live from RUN 3).
- Live release re-read via gh: org.openlanguage.ru-ru.reference-0.5.8 non-draft/non-prerelease/
  isImmutable, asset 347564947 B digest sha256:346bb373...d7288 == the bc031df8 catalog pin.
- CI arbiter run 51734416058 (headSha 18da5f2c; carries the 0.5.8 pin; ancestor of main tip
  6d6543c5): WHOLE matrix success. desktop-smoke ru restore green (rows checked=6087
  files valid=6087 failing=0) -> SMOKE OK (13 routes walked) with hub-absent:Kanji +
  kanji-both-arms markers, zero walkthrough-error. rust-test x4 + rust-conformance green.
  Step table banked: state/evidence/REPUBLISH-RU-058-001/ci/ci-run-51734416058-close-arbiter.txt.
- Ledger close (this commit): task-state REPUBLISH-RU-058-001 -> done (summary + RUN 4 note +
  new evidence path), KANBAN.md CLOSED row, docs/13 0.5.8 provenance paragraph (0.5.7 style),
  gates.log RUN 4 arbiter section.
HARD STOPS honored: no publish (done in RUN 3), no lexicon content touched, no cache-bug reopen.
