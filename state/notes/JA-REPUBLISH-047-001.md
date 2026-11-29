# JA-REPUBLISH-047-001 — publish ja-JP 0.4.7 (carries the supply fix)

**Owner gate:** CLEARED 2026-11-29 — owner answered "Yes, publish it" to the JA republish
question in the owner session (this chat). No further owner input needed for this task.

## Why
- Catalog + live releases serve ja-JP **0.4.6** (published 2026-11-28 18:23Z).
- The JA supply fix (FIX-M4-SUPPLY-JA-001, `be50dc21`, manifest bump to **0.4.7**) landed
  2026-11-29 09:28 MST — **after** the 0.4.6 archive was cut. Learners therefore still get
  the flat-6/day JA supply. M5 run-1 (f04691aa) verified the fix works on ja-0.4.7 chains
  (non-review 300, textnew 576, 30/30 days novelty). 0.4.7 must ship.

## Contract (from HEAD, nothing else in scope)
1. Tree must be clean at start; record base SHA. Do NOT merge or rebase other lanes mid-run.
2. `langpack build` ja-JP → archive with manifest version **0.4.7** (already bumped in
   `languages/ja-JP/manifest.yaml`; do not bump further). Verify the archive actually
   carries the be50dc21 ladder re-anchor data (spot-check one low-band goal ladder row
   against the shared everyday-word anchor, per the FIX-M4-SUPPLY-JA-001 contract).
3. Gates before upload (all must pass, log to `state/evidence/JA-REPUBLISH-047-001/gates.log`):
   - `langpack validate` + `langpack test` on the built pack (0 errors),
   - CI-equivalent audio-restore leg against the fresh archive,
   - ladder reachability guard exit 0.
4. Cut GitHub release `org.openlanguage.ja-jp.reference-0.4.7` (non-draft, non-prerelease;
   immutability applies once tagged — get gates right BEFORE the tag). Upload the .lpk.
   Read back `isImmutable: true`; re-download from the public URL and verify
   size + SHA-256 match the local archive (precedent: ru-052/ja-046 lanes, docs/13).
5. Re-pin `catalog/packs.json`: ja entry → url 0.4.7, new sha256, new size_bytes. RU entry
   stays untouched (0.5.3). Update README catalog sentence (ja-JP 0.4.6 → 0.4.7, date).
6. Live proof: pinned-catalog install test against the re-pinned catalog passes
   (`cargo test -p lts-desktop --lib -- --ignored both_pinned` or the current equivalent).
7. Ledger: `state/task-state.json` — set `current_release_candidate` note to the measured
   truth from artifacts (RU **0.5.3** already published 2026-11-28, tag a3ed01e7 line is
   stale — re-measure from `gh release list` + catalog, do not trust the old note), mark
   JA-REPUBLISH-047-001 done; KANBAN.md row; commit `ledger(JA-REPUBLISH-047-001)`
   staging only explicit paths. Push origin main (standing rule).

## Never
- No pack version bump beyond 0.4.7; no RU changes; no new content in this lane
  (content-freeze rule: this publish is HEAD-as-is, the M5/mech follow-ups are separate).
- Do not delete or touch prior release archives (rollback targets).

## Definition of done
Public release 0.4.7 live + catalog pinned + live install proof green + ledger committed
and pushed; evidence dir `state/evidence/JA-REPUBLISH-047-001/` with gates.log.
