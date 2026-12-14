# REVIEW-FIX-JA-STORIES-QA-BAND-001 — two-axis review record (Pocock pattern)

Reviewed card: FIX-JA-STORIES-QA-BAND-001 (board t_cfd94e72, task-state done, attempts 1).
Diff under review: fix `915fdfda` (14 files: tools + schema + 3 story docs + pins + docs row + evidence),
ledger `356abbf3` (ROADMAP card + optional_tasks pairing + task-state + KANBAN row).
Frozen contract: board t_cfd94e72 body (SCOPE + DECIDED 1-3 + ACCEPTANCE) + `state/notes/FIX-JA-STORIES-QA-BAND-001.md`.
Reviewer: default (board t_b83f6b83), 2026-12-14, HEAD at review start `b76cee69`.
Line numbers are the shipped tree at review time (verified by grep, not prose).
Reviewer re-runs: `verify.log` (this dir). Machine record: `review-record.jsonl`.

## Axis A — SPEC: **PASS**

The card scoped exactly three mechanisms plus acceptance; every one shipped, nothing beyond it.

| Contract bullet | Where shipped | Verification |
| --- | --- | --- |
| (1) optional explicit `band:` key; tool uses it when present, else id third segment; ru run stays 20/0 | `tools/qa_stories.py:192-193` (`band = d.get("band") or (sid.split(".")[2] ...)`) | Reviewer re-ran ru 20/0 exit 0 (verify.log §2) AND isolated the tool change: OLD tool (worktree at `915fdfda^`=c9c6726a) vs NEW tool against the SAME current ru pack → stdout diff EMPTY (verify.log §3). ru story docs set no key (grep: `^band:` exists only in the 3 ja files). |
| (2) band VALUES derived, not guessed: sentences → hosting units → goal_id → goals.yaml band (pool_census ja-chain mapping), frontier-most on spans, recorded | `languages/ja-JP/stories/at-the-shop.yaml:4` a2, `first-day.yaml:4` a1, `my-day.yaml:4` a1; record `state/evidence/FIX-JA-STORIES-QA-BAND-001/band-derivation.md` + `sim/ja-band-derivation.json` | Reviewer wrote an INDEPENDENT re-derivation from the mapping stated in `tools/pool_census.py:49-52,80-85` (fresh program, lane's script not reused): all three landed bands **MATCH**, and every per-sentence hosting/band row of band-derivation.md reproduces (verify.log §6). `ja.sent.greet-day` UNHOSTED independently confirmed (not in any unit content_refs). |
| (3) investigate the vocab/stress sections; if they cannot see ja text, gate by pack script with an explicit reason comment, named not silent | `tools/qa_stories.py:57` (`CYRILLIC_RE`), `:158-159` (`pack_cyrillic = any(CYRILLIC_RE.search(s.get("text","")) for s in sentences.values())`), `:216-221` (NOTE), `:222` (`for ... in (texts if pack_cyrillic else ())`), reason comments `:148-157` | Predicate reads the PACK'S OWN SENTENCE TEXT, not a pack name/path. Reviewer confirmed the loudness: every ja story prints `NOTE sections_skipped` in stdout (verify.log §1). Old-tool ja run reproduces the pre-fix 3× `unknown_band` FAIL — the fix changed exactly band resolution + the named skip (verify.log §4). |
| Schema: optional band added with `additionalProperties` staying false | `schemas/v0.2/story.schema.json:12-16` (enum a1/a2/b1/b2/cp); `:7` `additionalProperties: false` unchanged by the diff | Machine-exercised: `crates/langpack/src/schema.rs:53-54` embeds this schema and the langpack suite validates BOTH real packs (the 3 band-bearing ja docs included) in Scaffold+Install modes; reviewer re-ran `cargo test -p lts-langpack` (verify.log §9). |
| Acceptance: ja exit 0 with bands shown / ru 20/0 / pins green via repo venv / sim entry / ledger green | verify.log §1/§2/§5; `~/.hermes/sim/lts.md:217` entry present | All reviewer-re-run green (this card's verify.log + validate result appended at close). |

Out-of-scope additions: **none material.** The two additions beyond the literal bullet list are
both mandated by AGENTS.md, and both are disclosed in the lane's own gates.log:
- `scripts/test_qa_stories.py` (new, 5 pins) — AGENTS.md "every feature change must include the
  narrowest useful automated test"; substitution recorded at `gates.log` LEG 3 (card named the
  unittest conditionally, "grep first" — grep at HEAD found none, so the file was added).
- `docs/PACK_AUTHORING_CONTRACT.md` story-row cell — AGENTS.md "update docs in the same change
  when you alter the public language-pack schema"; one table cell, no churn.

Omissions: **none.** `docs/PACK_AUTHORING_CONTRACT.md:59` documents the key + the fallback +
where the derivation record lives. The engine-ignored claim is grep-true: `band` appears nowhere
in `crates/` Rust sources (reviewer grep; the story docs are schema-validated, never read by name).

## Axis B — STANDARDS: **PASS with one non-blocking note**

- **GATE INTEGRITY (the axis this card exists to test): no gate was weakened.** Three independent
  proofs, all reviewer-run:
  1. *ru behavior unchanged under the tool change alone* — old tool vs new tool, same current ru
     pack, stdout byte-identical (verify.log §3); `pack_cyrillic=True`, 0 sections_skipped across
     all 20 ru stories in the JSON report.
  2. *the RU-morphology sections are still armed* — positive-control probe on a synthetic Cyrillic
     pack through the NEW tool: `uncovered_lemma` (out-of-pool lemma) and `stress_conflict`
     (marked token vs lexicon reading) both still ERROR, exit 1 (verify.log §7). This is stronger
     than the lane's own pin, which only asserts absence of the skip NOTE.
  3. *the skip is keyed on measurable pack script, never on a pack name* — `tools/qa_stories.py:158`
     scans `sentences.values()` text; the only name-shaped thing is a comment example ("e.g. ja-JP").
  And what stays ACTIVE for a skipped (non-Cyrillic) pack: structure (required keys, unique ids,
  ref resolution, dup sentence ids, cloze-verbatim — all computed before the gate), band/budget
  RESOLUTION (`limit = vb.BUDGET.get(lvl)` / `unknown_band` ERROR at `:262-264` — outside the gated
  loop; pinned by `scripts/test_qa_stories.py:84` with a no-band ja-style pack), and the skip itself
  is loud: NOTE-level findings print (only INFO is suppressed, `:307`), visible in §1 stdout.
  Honest residual, disclosed by the lane and accepted: for a non-Cyrillic pack the *counting* half
  of the vocab budget can never fire (empty `new`), so ja coverage there stays vacuous until a
  kana/kanji-aware gate exists — that future card is named in `state/notes/FIX-JA-STORIES-QA-BAND-001.md`
  follow-ups, and disabling the RU check would have been the dishonest move.
- **Tests pin behavior, not implementation trivia.** All 5 pins drive the real tool as a subprocess
  (`run_tool`) against synthetic packs and assert observable stdout/exit — fallback (`:64`),
  explicit-wins with a deliberately garbage id segment that only a key-honoring tool can pass
  (`:73`), safety-net-armed (`:84`), skip named (`:97`), skip absent for Cyrillic (`:109`).
  Repo-venv requirement documented in the file docstring (pymorphy3). PASS.
- **Commit/ledger hygiene.** Code+evidence `915fdfda` and ledger `356abbf3` separate, as the card
  ordered. task-state record: status done, attempts 1, `updated` date-only, all 5 `evidence` entries
  EXISTING file paths (reviewer `ls`-verified). ROADMAP card carries `required_for_desktop_1_0:
  false` + the paired `execution_scope.optional_tasks` entry (`tasks/ROADMAP.yaml` FIX-JA-STORIES-QA-BAND-001
  + optional_tasks line — the validator rule), read_first points at EXISTING files, acceptance
  bullets are quoted plain scalars. No `git add -A` sweep residue: the fix commit touches only
  lane files (14-file stat reviewed). No post-fix drift: `git log 356abbf3..HEAD -- <lane files>`
  empty (reviewer-run). PASS.
- **Evidence paths exist and match claims.** `state/evidence/FIX-JA-STORIES-QA-BAND-001/` holds
  gates.log, band-derivation.md, sim/ja-band-derivation.json, rust-gates.log, gate-battery-run.log,
  gate-battery.sh (repro script). gates.log LEG 0 records the 0/1090 Cyrillic measurement that the
  gate predicate cites; LEG 2 records the byte-identical comparison with the correct same-tree
  methodology. `~/.hermes/sim/lts.md:217` carries the harness entry (tools change → required). PASS.
- **Docs claims measured, not copied** — the 0-of-1090 figure has a command in gate-battery.sh /
  gates.log LEG 0, not prose. PASS.
- **NOTE (non-blocking, CI wiring):** the 5 pins are not yet merge-blocking — the python job
  enumerates script tests file-by-file (`scripts/ci.sh:123-131`, `.github/workflows/ci.yml:394-401`
  pattern; every sibling script-test has a line) and `test_qa_stories.py` is absent from both.
  The card only required running them ("grep first" condition), so this is not a SPEC break;
  per AGENTS.md testing-minimum intent they should ride CI. Follow-up card filed (see disposition).

### Findings

- **F-1 (minor, CI integration):** `scripts/test_qa_stories.py` green locally but absent from
  `scripts/ci.sh` + `.github/workflows/ci.yml` — one discover-line each, following the sibling
  pattern. Filed as FIX-QA-STORIES-CI-WIRING-001; no product impact.

### Reviewer's disposition

**approved-with-notes.** Both axes PASS. No product or gate change is warranted by anything found;
F-1 is a two-line CI follow-up (own card, own notes contract). The band values are correct by
independent re-derivation, and the sections_skipped mechanism is script-keyed, loud, and
verifiably leaves the RU gate armed while keeping structural + band-resolution checks active.

## Reviewer verification log (commands actually run this review)

See `verify.log` in this directory (full outputs), plus:
`git show 915fdfda` / `git show 356abbf3` (full diffs read), `kanban_show t_cfd94e72` (frozen
contract), `git worktree add --detach <scratch> 915fdfda^` (old-tool baseline; removed after),
grep line-citation sweep, `git log 356abbf3..HEAD -- <lane files>` (empty),
`python3 -c` schema probe (additionalProperties False, enum correct),
`python3 tools/validate_handoff.py --require-explicit-ledger-records` (result appended in verify.log §10).
