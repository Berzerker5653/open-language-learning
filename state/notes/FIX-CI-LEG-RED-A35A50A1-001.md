# FIX-CI-LEG-RED-A35A50A1-001 — three CI legs red at a35a50a1: classification + root fixes

Board card `t_12928386`. Base HEAD `04884ffe` (the failing run's head `a35a50a1` is an
ancestor of it). CI evidence: run `51464440802` (a35a50a1) — non-success jobs
`rust-test (1..4)`, `rust-conformance`, `desktop-smoke`, `security`; prior run
`51456591722` (d95c618f) — same except `desktop-smoke` SUCCESS.

## Classification (measured, not recalled)

### Leg group A — rust-test (4 shards) + rust-conformance: ONE root, two stacked causes

1. **CI restored-tree cache overwrites the tracked manifest (the poison).**
   `.github/workflows/ci.yml` caches `languages/ja-JP/media` + `languages/ru-RU/media`
   (the WHOLE directories, which include the TRACKED `media/manifest.jsonl`) under key
   `pack-media-${{ hashFiles('catalog/packs.json') }}`. The ru supply batch (23020cef
   2026-12-22 "RU supply batch 5 audio — 160 media rows" + f53a0903 2026-12-22 est row)
   changed the tracked manifest WITHOUT touching `catalog/packs.json`, so cache keys are
   unchanged and a cache built before the batch restores a manifest ~176 rows stale on
   top of the fresh checkout. Every later consumer reads the stale manifest:
   - `rust-conformance` → `validate languages/ru-RU` → `error[media_asset_missing]
     176 audio-addressable item(s) have no media manifest row ... ru.lex.food.est,
     ru.lex.sup5.moch, ru.lex.sup6.cp01.*` (CI log, fetched).
   - `rust-test (1..4)` → five install-reference-pack tests panic in
     `install_reference_pack_fast(...).unwrap()` with byte-identical text:
     `pack has 1 validation error(s); fix before build (first: 176 audio-addressable
     item(s) have no media manifest row ... ru.lex.food.est, ru.lex.sup5.moch,
     ru.lex.sup6.cp01.blizkiy, ...)` — `current_offer_flips_to_review_first_when_a_review_is_due`,
     `current_offer_rotates_daily_across_review_due_units`,
     `capstone_node_runs_the_full_ladder_on_the_reference_pack`,
     `beginner_plan_never_serves_a_locked_units_content`,
     `a_contrast_the_app_cannot_measure_stays_listening_practice`.
   **The card's premise "the current_offer test is mainline rot" is FALSIFIED**: at the
   working base with real audio on disk the test PASSES
   (`cargo test -p lts-desktop --lib current_offer_flips_to_review_first_when_a_review_is_due`
   → `test result: ok. 1 passed ... 306 filtered out`), and
   `cargo run -q -p lts-langpack-cli -- validate languages/ru-RU` → `0 error(s),
   0 warning(s)` at HEAD with identical tracked bytes (`git diff --stat a35a50a1 HEAD --
   languages/ru-RU` empty; manifest 6088 rows at both shas; the three cited ids present
   at a35a50a1). The red is the CI cache, not the tests.

2. **The published 0.5.7 archive predates the December-22 batch (the residual).**
   `gh release view org.openlanguage.ru-ru.reference-0.5.7` createdAt
   **2026-12-17T04:27:29Z**; the batch commits are **2026-12-22**. So once the cache
   stops lying, `scripts/fetch-pack-audio.sh` will demand wavs for all 6088 rows and the
   archive physically cannot supply the ~176 clips baked on 2026-12-22 —
   `fetch-pack-audio: copy: <id>: the archive carries no <file> matching the manifest
   row` → restore step fails. Fixing this leg fully requires republishing the ru pack
   (0.5.8) — a publish, an owner gate (O-05). Filed as **REPUBLISH-RU-058-001**.

Fix shipped here (root 1): the restored-tree cache may only carry the GITIGNORED wav
bytes, and the key must pin the manifests those wavs answer to —
`languages/*/media/*.wav` paths + `hashFiles('catalog/packs.json', manifest.jsonl × 2)`.
Applied to all three jobs that declare the step pair (rust-test, rust-conformance,
desktop-smoke). `scripts/fetch-pack-audio.sh` untouched — it never writes the manifest;
it was the cache, not the script.

### Leg B — security `JS dependency audit`: pnpm's OWN advisory

`pnpm audit --audit-level=high` fails with 1 critical: **GHSA-jg5c-8mvg-5wph** against
`pnpm` itself (`packageManagerDependencies>pnpm`), vulnerable `>=12.0.0 <12.10.0`,
patched `>=12.10.0`. `packageManager` pin was `pnpm@12.8.1`; `pnpm/action-setup@v4`
(installed without an explicit version) reads that pin, so CI runs the vulnerable
version. This is NOT the nested-dev-dep shape `overrides:` fixes. Root fix: bump the
`packageManager` pin. (Also confirmed: no `pnpm` block in package.json, so the
pnpm@12 frozen-lockfile hard-error trap does not apply.)

### Leg C — desktop-smoke `walkthrough-error:Error: hub card "Kanji" missing`

Introduced by the Kanji lane itself (green at d95c618f, red at a35a50a1 — the lane's own
ledger commit). FIX-UX-KANJI-PHANTOM-READY-001 (6d952535) deliberately retired the
phantom card: the hub now offers Kanji ONLY on an explicit yes (`hub.tsx` abstain-first,
engine test `the_hub_gate_for_the_kanji_drill_comes_from_the_pack_not_from_the_card_list`
pins "a pack that teaches no characters must not advertise the drill"). The smoke
walkthrough (`apps/desktop/src/app/walkthrough.tsx`) installs the FIRST bundled pack and
unconditionally drilled all eight hub cards, so it had been walking the phantom the lane
just removed — the superseded pin left lying. Re-pin (test-code fix, never a weakening):
the Kanji leg now reads the same engine truth the hub gate uses (`kanji_available`) and
asserts BOTH arms — card present iff the pack says yes, and card ABSENT (throwing on
presence) when the pack does not, marking `hub-absent:Kanji` as evidence.

## Gate integrity

No test, gate script, or audit allow-list was weakened. The stale pins were rewritten to
assert the NEW shipped contract. The ru audio leg stays red until the owner gates the
republish — recorded loudly, not relaxed away.
