# FIX-A2-SUPPLY-JA-DEFECTS-001 — implementation contract

Card: FIX-A2-SUPPLY-JA-DEFECTS-001 · board idempotency key `lts-FIX-A2-SUPPLY-JA-DEFECTS-001` ·
milestone M12 · P1 · required_for_desktop_1_0 **false** (in `execution_scope.optional_tasks`).

This is the **a2-supply scope extension** that `FIX-SUPPLY-JA-BATCH-AUDIT-001` (board `t_358a62b1`, closed
via takeover `t_edfc0825`) named but did not ship, plus the two new month-12 rows in the same file.
Sources of truth: `state/evidence/LEARNER-REVIEW-M11-001/defect-ledger.md` (rows M11-D-003/-004/-008/-011/
-014/-015 and the -005 record), `state/evidence/FIX-SUPPLY-JA-BATCH-AUDIT-001/gates.log` (the FP override),
`state/evidence/LEARNER-REVIEW-M12-001/defect-ledger.md` (rows M12-D-008, M12-D-009), and the M11 review
comment on board `t_358a62b1` (the surviving-string list).

One file owns almost all of it: `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` (185 rows).

## Scope — measured live at HEAD on 2026-12-14 (line numbers are the planner measurement; enumerate by id)

| row | id (line) | defect as recorded | media row |
|---|---|---|---|
| M11-D-003 | `ja.sent.a2sup.food.02` (56) | `しおでし` is not a valid sequence in `まぜるやさいにはしおでしたあじをつけました。` | manifest 4669 |
| M11-D-004 | `ja.sent.a2sup.city.04` (29) | `ゴミはこ` — intended `ゴミ箱` (ごみばこ) | manifest 4642 |
| M11-D-008 | `ja.sent.a2sup.admin.15` (15) | tail `かきかれました` does not parse with `げんきんではらう` | manifest 4628 |
| M11-D-011 | `ja.sent.a2sup.shop.03` (128) | `まとめかい` parses to no word (jmdict 0 entries) | manifest 4741 |
| M11-D-014/-015 | `ja.sent.a2sup.sport.08` (149) | `一点点` duplicated-点 typo — the cloze **and** the answer side are both wrong (see `state/evidence/LEARNER-REVIEW-M11-001/review/adjudication.json` ja-066); fix the PAIR, not one side | manifest 4762 |
| M12-D-008 | `ja.sent.a2sup.food.04` (58) | reading `みじんきりり` doubled り → `みじんぎり` (text is `みじん切りにしました`) | manifest 4671 |
| M12-D-009 | `ja.sent.a2sup.shop.10` (135) | `くつ下をお手洗いで直しました。` — `お手洗い` = restroom used as the mending instrument; misleading collocation | manifest 4748 |
| M11-D-005 | `ja.sent.a2sup.weather.06` (170) | **RE-ADJUDICATE, DO NOT AUTO-FIX.** The M11 ledger flagged the reading `あめがやむのをおくないで`; the audit lane later recorded it as a FALSE POSITIVE (`gates.log` lines ~44-51: jmdict lists 屋内 with exactly one reading `おくない`; in-row notes were corrected to record the override) and line ~86 tells month-12 to drop the re-count. Month 12 re-flagged it anyway. Re-read both records, decide once, and write the decision plus the citation into `fix-records.md`. If FP is confirmed the content stays byte-identical and the ledger is corrected instead. | manifest 4783 |

Also keep: 4 a2-supply defects the audit lane already repaired (`なきで`, `よろびました`, `電車が悪くて`,
`しちゃくをことっています`) — do not regress them; the month-12 zero-surface count says the batch still has
survivors, so re-scan the file for the full defect-ledger string set rather than trusting the 8 rows above.

## Mechanism rules

1. Field-aware JSON round-trip per row: `text`, `reading`, `romaji`, `gloss`, `cloze_targets`/answer payloads
   and any `notes` must be re-aligned together (a reading fix without the romaji fix is a half-fix).
   `notes` stays documentation — never the carrier of a learner-facing string.
2. Every audio-bearing row gets its clip re-rendered under the best-of-K lane rules (skill `lts-pack-audio-qa`;
   JA clips are baked on BOSGAME with the scoped offload — `ssh bosgame`, the box runs **fish**, so wrap every
   compound command in `bash -lc '...'`). Manifest row rewritten by the lane tool; manifest sha == disk sha;
   never record a manifest row for a duration-cap FAILED wav.
3. Republish gate honesty: the owner was told 0.4.15+ must not republish until this batch is clean. Record the
   post-fix zero-surface scan in this card's evidence so the owner decision can be made on measurement. This
   card does **not** publish and does **not** bump pack versions.
4. Cloze/answer pairs must stay verbatim-consistent with the pack loader checks, and a `content_ref` stays in
   its unit's `generation_contract.allowed_vocab`. Run a desktop test that installs the dev pack — the pack
   install validator does not run in `cargo test -p lts-langpack`.
5. Stage only your explicit paths. NEVER `git add -A`; a sibling lane may hold other `languages/**` paths.

## Acceptance (evidence dir `state/evidence/FIX-A2-SUPPLY-JA-DEFECTS-001/`)

1. `fix-records.md`: per-row before → after with the citation (jmdict headword + sense, access date) and the
   M11-D-005 re-adjudication verdict.
2. `zero-surface.json` + the scan output: over a detached-HEAD worktree of the fix commit, NONE of the
   pre-fix defect strings remains in any learner-facing field of the pack (provenance notes excluded, listed
   and justified).
3. `gates.log` full output: ja `tools/qa_stories.py` green (it is green since FIX-JA-STORIES-QA-BAND-001 — a
   new red here means this lane broke something), ru `qa_stories` byte-identical result, langpack suite,
   desktop dev-pack-install tests, media manifest rows == wavs sha-verified, `cargo fmt --all --check`,
   scoped clippy `-D warnings`.
4. Ledger: task-state `done` with existing evidence paths, `tasks/KANBAN.md` row,
   `validate_handoff --require-explicit-ledger-records` green, `kanban_complete` naming code + ledger shas.

## Budget and handoff

~45 min. Land rows incrementally (one row, one proof, one commit-able checkpoint) so a death costs one row.
Under iteration pressure: numbered REMAINING RECIPE here + block `--kind transient`. Committable paths:
`languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl`, `languages/ja-JP/media/manifest.jsonl`,
`languages/ja-JP/media/*.wav` for the ids you re-baked, `state/evidence/FIX-A2-SUPPLY-JA-DEFECTS-001/**`,
this file, `state/task-state.json`, `tasks/KANBAN.md`.
