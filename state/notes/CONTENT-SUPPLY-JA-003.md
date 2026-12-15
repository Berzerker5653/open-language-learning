# CONTENT-SUPPLY-JA-003 — JA rolling supply batch #3 (contract)

Origin: standing cadence row in `tasks/KANBAN.md` next-order (`content-supply-ja-002+`).
`CONTENT-SUPPLY-JA-002` closed 2026-12-13: JA frontier A1+A2 unintroduced 229 -> **419**
(`state/evidence/CONTENT-SUPPLY-JA-002/census-post.json`, measured at head
`a54f792f`, 140 lex + 50 sent = 190 rows, 190 clips baked). The cadence target is
frontier >= 900, so a third batch is due now. Read first:
`state/evidence/ESCALATE-R15-DEPTHS-001/remedy-plan.md` (D1-a/D1-b — the JA ladder
softening already landed at `27d91274`; **depth**, not breadth, is the JA constraint) and
`docs/design/SUPPLY-CADENCE-2026-11.md`.

Worker protocol (standard): gaming guard -> read notes/acceptance -> LANE-tier gates ->
heartbeat ~10 min -> ledger commit -> kanban_complete with gates+sha. Never `git add -A`;
stage only your own paths. jmdict verification is required for every new row (cite the
ent_seq in the row source field, per pack convention).

## Scope

Frontier supply batch for JA: **>=130 lexicon rows + >=40 sentence rows** (jmdict-cited),
claimed by activities of **>=6 distinct unlocked A2/B1 frontier units** (wave-spreading —
spread the claims, do not stack them on one unit). Sentence rows go to
`languages/ja-JP/sentences/supply-<date>-ja3.jsonl`, lexicon to
`languages/ja-JP/lexicon/supply-<date>-ja3.jsonl` (id-keyed; grep existing ids first —
content ids are `[a-z0-9._-]` only, romanized, never a kana slug).

Republish-lane note (carry it in gates.log): nothing here is published. The batch rides
the owner-gated archive republish, and the `FIX-SUPPLY-JA-BATCH-AUDIT-001` whole-batch
audit lane (`t_358a62b1`) has already closed for the a2-supply-2026-11-30 batch — state
plainly in gates.log whether this batch's rows need their own audit pass before that
republish window, and do not assume the earlier audit covers new bytes.

## Acceptance

1. >=130 new `ja.lex` rows + >=40 new `ja.sent` rows, jmdict-verified, claimed by A2/B1
   frontier unit activities across >=6 distinct units, `qa_stories` 0 FAIL.
2. Audio baked + ASR-gated per the `lts-pack-audio-qa` skill; media manifest rows for
   landed audio only (never record a manifest row for a rejected/over-cap clip).
3. Pack gates green: `qa_stories`, langpack build, and the desktop pack-install test that
   installs the dev pack (the unit-claim validator runs in the install path, not in the
   langpack suite — a content lane that skips it ships a pack every desktop install
   refuses).
4. Frontier census re-run against the lts-m11 JA chain (JA banding via unit `goal_id`;
   the pool_census regex is RU-id-specific — see the method note in
   `state/evidence/ESCALATE-R15-DEPTHS-001/census-day330.json`) lands with frontier
   A1+A2 **>= 520**; write `state/evidence/CONTENT-SUPPLY-JA-003/census-post.json` in the
   same shape as the JA-002 file.
5. `gates.log` under `state/evidence/CONTENT-SUPPLY-JA-003/`; ledger close (task-state
   flip + KANBAN row); **no publish, no tag, no version bump**.

Cadence bookkeeping: on close, update the standing `content-supply-ja-002+` row in
`tasks/KANBAN.md` with the new frontier number and name the next batch card.
