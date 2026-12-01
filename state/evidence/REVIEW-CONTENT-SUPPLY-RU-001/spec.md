# REVIEW-CONTENT-SUPPLY-RU-001 — axis (a) SPEC

Review of the RU frontier supply close: data lane `c806b37f` + audio lane `edb6f9e0`
(board t_af9fe825, closed 2026-11-30, ledger `15ef3f82`). Contract:
`state/notes/CONTENT-SUPPLY-RU-001.md` + the 2026-11-30 close row in `tasks/KANBAN.md`.
Every number below was measured on the merged tree by the reviewer, not copied from prose.

**Verdict: SPEC — PASS.** Every acceptance clause verified green; no scope additions, no omissions.

## Measured checks

| # | Contract clause | Reviewer measurement | Result |
|---|---|---|---|
| 1 | Frontier rows claimed by the 10 frontier units | All 259 shipped supply ids appear in the 10 `*-02.yaml` unit activities; measured claimed 259/259, unclaimed 0 (claimed-by-ladder rule satisfied) | PASS |
| 2 | Every shipped row carries a baked+ASR-gated media row | `lexicon/supply-2026-11-30.jsonl` 139 rows + `sentences/supply-2026-11-30.jsonl` 120 rows = 259; `media/manifest.jsonl` contains exactly 259 supply rows (139 lex + 120 sent), 0 content rows without media, 0 orphan supply media rows, 0 duplicate manifest ids | PASS |
| 3 | Dropped id `ru.lex.supply.travel.otel` fully removed | `git grep ru.lex.supply.travel.otel` over tracked files: hits only in immutable evidence + task-state narrative (correct — drop records); absent from lexicon shard, absent from `121-travel-02.yaml` (content_ref + allowed_vocab); no `*otel*` wav on disk | PASS |
| 4 | Census frontier A1+A2 ≥ 550 | `census-pre.json` 296 (matches POOL-DEPTH-AUDIT-001 frozen number) → `census-post.json` 556 → `census-final-2026-11-30.json` `ru.frontier_A1_A2_content_singleband` = **555** ≥ 550. Arithmetic honest: +260 −1 (otel) | PASS |
| 5 | ADR-0024 defect actually repaired | Test exists and names it: `fn installing_a_pack_warms_its_content_for_the_first_visit` @ `apps/desktop/src-tauri/src/lib.rs:24126`; both `gates.log` (controller re-run, 99.34 s exit 0) and `gates-audio-lane-2026-11-30.md` record the post-drop re-run green. Reviewer verified existence + recorded green claims; did not re-run cargo (lane-tier rule) | PASS |
| 6 | Count arithmetic honest | 260 planned − 1 dropped = 259 shipped = measured. Media sha sweep re-run by reviewer: 259/259 on-disk wavs sha256-match manifest rows, 0 mismatch, 0 missing. On-disk supply wavs exactly 259 = exactly the listed set — no cap-rejected or exhausted-engine wav recorded or left on disk | PASS |
| 7 | Out-of-scope additions | None. Both lanes touch only: 10 unit yamls, the two supply shards, `media/manifest.jsonl`, evidence dir, `tools/pool_census.py` (census reproduction tool, see note), and task-state active_task (data lane). `manifest.yaml` 0.5.5→0.5.6 bump belongs to `7d599bf3` (RU-ASR-REPAIR-002), NOT either reviewed commit — neither lane's file list touches it. No publish/tag/push (rides owner-gated RU-REPUBLISH-055-001) | PASS |
| 8 | Omissions | None: no manifest row without verified wav (259/259 sha + ASR 259/259 ok after the recorded `ru.sent.sup.problems.07` duration repair via bake-bestof K=8, `asr-p07-repair.jsonl`); no reference to the dropped id in any shard | PASS |

## Scope notes (judged acceptable, not defects)

- `tools/pool_census.py` is a new repo tool added by the data lane. The card's acceptance
  demanded re-running the frozen POOL-DEPTH-AUDIT-001 census; promoting the census program to
  `tools/` with byte-identical pre-output (296) is legitimate reproducible instrumentation,
  and the audio lane's gates.log proves the final re-run is byte-identical to the recorded
  evidence. Flagged here so the orchestrator knows the tool now lives in-tree.
- The lex drop precedent (JA-001 run-6) was correctly followed: an audio-addressable row
  without verified audio is not pack-legal, so removal (not keep-without-audio) was right.
