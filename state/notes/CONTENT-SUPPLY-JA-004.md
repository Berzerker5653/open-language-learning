# CONTENT-SUPPLY-JA-004 — JA rolling supply batch #4 (contract)

Origin: standing cadence row in `tasks/KANBAN.md` next-order (`content-supply-ja-002+`).
`CONTENT-SUPPLY-JA-003` CLOSED 2026-12-14 run 4 (board t_e89f8cf8): JA frontier A1+A2
419 -> **626** (floor 520 met; 158 lex + 49 sent sup3 rows across 10 A2 frontier units,
207 clips baked on BOSGAME + ASR-gated, 12 lex rows dropped: 4 duration-cap runaways +
8 ASR-exhausted at K=8; `state/evidence/CONTENT-SUPPLY-JA-003/census-post.json`). This
batch's census floor is **>=730** (the standing row's step toward >=900). Read first:
`state/evidence/ESCALATE-R15-DEPTHS-001/remedy-plan.md` (D1-a/D1-b — the JA ladder
softening already landed at `27d91274`; **depth**, not breadth, is the JA constraint),
`docs/design/SUPPLY-CADENCE-2026-11.md`, and the JA-003 evidence dir for the shape of a
closed batch.

Worker protocol (standard): gaming guard -> read notes/acceptance -> LANE-tier gates ->
heartbeat ~10 min -> ledger commit -> kanban_complete with gates+sha. Never `git add -A`;
stage only your own paths. jmdict verification is required for every new row (cite the
ent_seq in the row provenance, per pack convention).

Supply-audit-scope note (mandatory, carried per the standing row): nothing here is
published. The batch rides the owner-gated archive republish, and **any 0.4.15 archive
needs the whole-batch audit lane (FIX-SUPPLY-JA-BATCH-AUDIT-001 precedent) first** —
state plainly in gates.log whether this batch's rows need their own audit pass before
the republish window; do not assume the earlier a2-supply audit covers new bytes.

Provenance-shape pitfall (learned from batch #3, recorded in the
lts-concurrent-lane-commits skill): every `sources[]` entry must be a source-registry id
defined in `languages/ja-JP/sources.jsonl` (e.g. `jmdict-simplified` — the id, not a
release string). The ent_seq / license prose belongs in the row's `notes` field. A
compound or prose string in `sources[]` is an unresolved_reference ERROR only at install
validation — copy an existing installed row's source shape, never invent a citation string.

## Scope

Frontier supply batch for JA: **>=130 lexicon rows + >=40 sentence rows** (jmdict-cited),
claimed by activities of **>=6 distinct unlocked A2/B1 frontier units** (wave-spreading —
spread the claims, do not stack them on one unit). Sentence rows go to
`languages/ja-JP/sentences/supply-<date>-ja4.jsonl`, lexicon to
`languages/ja-JP/lexicon/supply-<date>-ja4.jsonl` (id-keyed; grep existing ids first —
content ids are `[a-z0-9._-]` only, romanized, never a kana slug).

## Acceptance

1. >=130 new `ja.lex` rows + >=40 new `ja.sent` rows, jmdict-verified, claimed by A2/B1
   frontier unit activities across >=6 distinct units, `qa_stories` 0 FAIL.
2. Audio baked + ASR-gated per the `lts-pack-audio-qa` skill (bakes run on BOSGAME, never
   on the 5090); media manifest rows for landed audio only (never record a manifest row
   for a rejected/over-cap clip; bake-cap FAILED clips leave runaway wavs on disk —
   `--force` regen overwrites, never let a row be recorded for one).
3. Pack gates green: `qa_stories`, langpack build, and the desktop pack-install test that
   installs the dev pack (the unit-claim validator runs in the install path, not in the
   langpack suite — a content lane that skips it ships a pack every desktop install
   refuses).
4. Frontier census re-run against the lts-m11 JA chain (JA banding via unit `goal_id`;
   the pool_census regex is RU-id-specific — see the method note in
   `state/evidence/ESCALATE-R15-DEPTHS-001/census-day330.json`) lands with frontier
   A1+A2 **>= 730**; write `state/evidence/CONTENT-SUPPLY-JA-004/census-post.json` in
   the same shape as the JA-003 file.
5. `gates.log` under `state/evidence/CONTENT-SUPPLY-JA-004/`; ledger close (task-state
   flip + KANBAN row); **no publish, no tag, no version bump**.

Cadence bookkeeping: on close, update the standing `content-supply-ja-002+` row in
`tasks/KANBAN.md` with the new frontier number and name the next batch card.
