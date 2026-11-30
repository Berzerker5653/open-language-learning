# RU-REPUBLISH-055-001 — owner-gated dual publish window (ru 0.5.5 + ja 0.4.10)

Board: t_b9628f10 (lts). Companion ledger card: JA-REPUBLISH-0410-001 (same window,
same owner grant — the CI audio-restore red has been on the ja leg since cc653380;
the ru drift is masked behind it). Playbook: skill `lts-pack-audio-qa`
references/pack-release-publication.md. Precedents: RU-REPUBLISH-054-001
(state/evidence/RC-0.5.4-2026-11-29/) + JA-REPUBLISH-047-001 (RC-0.4.7-2026-11-29/).

## Frozen contract

- OWNER GATE O-05: no `gh release create`, no tag, no catalog re-pin, no docs/13
  publish rows until the owner's verbatim grant is stamped as a COMMENT on board
  card t_b9628f10. Record the grant verbatim in both gates.log files, the publish
  commit message(s), and publish-summary.md.
- One GitHub release per pack: tags `org.openlanguage.ru-ru.reference-0.5.5` and
  `org.openlanguage.ja-jp.reference-0.4.10`; assets
  `dist/rc-0.5.5/ru-ru-reference-0.5.5.lpk` (281,924,872 B,
  sha256 ca104123d3d7216ddd6f004f4e883695b3a21126e473bacf043b64d42ea21cd2) and
  `dist/rc-0.4.10/ja-jp-reference-0.4.10.lpk` (297,885,933 B,
  sha256 9df33e8c548e29381c76bd2cc6a2b80d329d15f0f8cb173dc64cdde719903645).
  Releases are immutable + tag ruleset active: verify size+sha locally BEFORE
  upload; read back isDraft/isPrerelease/isImmutable + asset digest EQUALS local
  sha; public re-download byte-identical; `git ls-remote` tag sha == HEAD at
  create time (both bumps are already on pushed main @ a2e7bca8).
- Catalog re-pin: `python3 state/evidence/RC-0.5.5-2026-11-30/repin-catalog.py
  catalog/packs.json <sha-ru> <size-ru> <sha-ja> <size-ja>` — line-surgical, asserts
  pack-id set unchanged, only the 4 allowed fields per entry, exactly 8 changed
  lines (dry-run with --dry first). README line 21 pin sentence corrected to
  measured truth (re-measure from catalog + gh release list, not prose).
- docs/13: append publish rows for BOTH archives (provenance: HEAD a2e7bca8,
  archive bytes, sha, member accounting vs published predecessor, grant text).
- Acceptance per ROADMAP card: fetch-pack-audio.sh CI-equivalent green against the
  freshly published archives (re-run `state/evidence/RC-0.5.5-2026-11-30/rerun-proof.sh`
  after publish against the PUBLIC URL catalog to prove the live path, per the
  0.5.4 precedent's live-proof step), CI audio-restore legs green on a FRESH run
  at the catalog commit, gates.log + ledger under
  state/evidence/RU-REPUBLISH-055-001/ and state/evidence/JA-REPUBLISH-0410-001/.
- 0.5.4 and 0.4.7 stay published forever (rollback targets). Never reuse a
  version number.

## RC state (built 2026-11-30, unit rc-055-0410, worktree @ a2e7bca8)

- ru 0.5.5: 7 gates exit=0; members 5987 vs 5987 (5980 identical; 7 changed:
  3 repaired wavs + manifest.jsonl `ee01f4b5`, manifest.yaml bump, words.jsonl
  `6f18d54d` FIX-RU-SIDECAR-DELIVERY-001 spans ride-along, licenses.jsonl
  `d8f94d9f` FIX-RU-VOICE-LICENSE-001); round-trip 5032/5032; ee01f4b5
  repaired-row spot check VERIFIED (all 3 installed bytes differ from the
  published 0.5.4 members hashes — the fix is IN the archive).
- ja 0.4.10: 7 gates + ladder guard exit=0; members 5922 (0.4.7 was 5925):
  5887 identical, 35 added / 38 removed / 29 changed — attributed to `490471f9`
  + `9078796f` + `13495364`; round-trip 4932/4932.
- install-gate proof: first battery pass failed on a build-script argv-order bug
  (catalog entry never re-pinned to candidate version — fetch never attempted
  the download); rerun with corrected logic green for BOTH packs
  (`rerun-proof.sh`, rerun blocks appended to both install-gate-proof.txt).
- Build script: `build-rc-both.sh` (corrected in-place; rerun is NOT needed —
  archives + round-trips + gates all landed green in the first pass).

## Worker protocol

- Card-first artifacts landed WITH the RC evidence (code-first admitted): ROADMAP
  cards RU-REPUBLISH-055-001 + JA-REPUBLISH-0410-001, task-state entries, KANBAN
  owner-window row, this note.
- On grant arrival: execute the contract above top to bottom; verify CI by a fresh
  run at the catalog-commit sha (`gh run list --limit 1 --json databaseId,headSha`
  after push, poll to completed); ledger flips both task-state entries done with
  evidence, README/docs-13 in the publish commit; then kanban_complete.
- If the grant covers only one pack: publish that one, keep the other RC ready
  (archives are immutable, gates stay valid until HEAD moves in ways that touch
  the pack — if it does, rebuild).
