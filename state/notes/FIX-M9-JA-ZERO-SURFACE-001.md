# FIX-M9-JA-ZERO-SURFACE-001 — implementation contract

Card: FIX-M9-JA-ZERO-SURFACE-001 · board idempotency key `lts-FIX-M9-JA-ZERO-SURFACE-001` ·
milestone M12 · P2 · required_for_desktop_1_0 **false** (in `execution_scope.optional_tasks`).

One-row zero-surface follow-up found by the month-12 review close: `FIX-M9-CONTENT-JA-001` landed
(commit `22949668`, board `t_ee70a86a`) but **missed a lexicon surface**, so a month-9 defect string is
still served in month 12. Recorded in `state/evidence/LEARNER-REVIEW-M12-001/defect-ledger.md` (Dedup
section) and `state/evidence/LEARNER-REVIEW-M12-001/experience-review.md` headline **R-21 (queue-gap fix
verification: PARTIAL)**.

Precedent for the shape of this lane (measurement, evidence, retirement wording):
`state/evidence/FIX-M11-RU-ZERO-SURFACE-001/gates.log` and `state/evidence/FIX-M11-RU-ZERO-SURFACE-001/sim/`.

## Measured live at HEAD on 2026-12-14 (planner scan — enumerate by id, do not trust these line numbers)

* `languages/ja-JP/lexicon/formal2.jsonl:10` — `ja.lex.formal2.iansho`, primary form `いあんしょ`
  (hiragana), reading `いあんしょ` + romaji `iansho`, en-US gloss **"condolence letter"**,
  `sources: jf-standard, ai-drafted-extension`, `generation.method: ai-assisted`, notes say a dictionary or
  reviewer source must be added before verified status.
* `languages/ja-JP/media/words.jsonl:1622` — lexeme word row for `ja.lex.formal2.iansho`.
* `languages/ja-JP/media/manifest.jsonl:1650` — `media/ja.lex.formal2.iansho.wav` (audio-bearing → any
  surface change needs a re-bake).
* `languages/ja-JP/curriculum/units/623-diplomatic-style.yaml` — **claims this lexeme** (unit claim and
  `generation_contract.allowed_vocab`). Retiring or re-keying the row without updating the unit fails the
  pack-install validator.

Related context, measured: the same lexicon file already carries the letter-type series
`ja.lex.formal2.shoukaijo` (紹介状), `ja.lex.formal2.mimaijo` (見舞い状), `ja.lex.formal2.gankajou`,
`ja.lex.formal2.chuuomimai`, `ja.lex.formal2.houmonsho` (retargeted to しつもんじょう by the M9 lane) and
`ja.lex.formal2.ansho` — the month-9 ledger row for M9-D-008 is `あんしょ を だしました。` (jmdict 暗所
"dark place" — `暗所を出す` is meaningless; ledger intent: 提案/ていあん), which the M9 lane fixed on the
sentence side only.

## The decision the lane must make (with citations, not vibes)

`いあんしょ` is not an attested headword, and a gloss of "condolence letter" overlaps the existing
`ja.lex.formal2.mimaijo`. Pick ONE of, and record why, with jmdict/国語辞典 citations plus access date:

1. re-target the lexeme to an attested term that is **not already in the pack** (surface + reading + gloss),
2. or retire `ja.lex.formal2.iansho` and re-point unit `623-diplomatic-style` to an existing attested lexeme
   in the same series, deleting the phantom row and its media rows.

Do not add a second lexeme whose gloss duplicates `mimaijo` or `shoukaijo`. Do not mark it `verified` —
qualified human review is a human gate (AGENTS.md); keep `status: draft` with the added dictionary source.

## Mechanism rules

1. Field-aware JSON round-trip; `forms` / `readings` / `glosses` are learner-facing, `notes` is documentation.
   Retirement wording describes the pre-fix surface without quoting it as a learner surface (the
   FIX-M11-RU-ZERO-SURFACE-001 precedent), signed with this card id.
2. If you re-key the id, sweep every reference repo-wide (excluding `.git`, `node_modules`, `target`, `dist`):
   `media/words.jsonl`, `media/manifest.jsonl`, `media/lemmas.jsonl` / `labels.jsonl` if present, the unit
   yaml, and `curriculum` claims. Renaming an id is not free: the audio file name follows the id.
3. Audio: re-bake under the best-of-K lane rules (skill `lts-pack-audio-qa`); JA clips bake on BOSGAME
   (`ssh bosgame`, fish shell → wrap in `bash -lc '...'`); manifest row rewritten by the lane tool; manifest
   sha == disk sha. If the row is retired, remove the media rows **and** the wav, and prove nothing else
   referenced them.
4. Run a desktop test that installs the dev pack (the unit-claim / allowed_vocab validator lives there, not
   in `cargo test -p lts-langpack`), plus `tools/qa_stories.py` ja, langpack suite, `cargo fmt --all --check`,
   scoped clippy `-D warnings`. Full outputs in `gates.log`.
5. No pack version bump, no publishing (owner gate REL-001). Record that new bytes ride the pending republish.
6. Stage only your explicit paths, NEVER `git add -A`.

## Acceptance (evidence dir `state/evidence/FIX-M9-JA-ZERO-SURFACE-001/`)

1. `fix-records.md`: the decision, the citation(s), the surface list before → after, and the unit-wiring diff.
2. `zero-surface.json` + scan output over a detached-HEAD worktree of the fix commit: `いあんしょ` at ZERO
   learner-facing surfaces (provenance notes listed and justified separately), and unit `623-diplomatic-style`
   still fully satisfiable with every claim resolvable.
3. `gates.log` green per rule 4, incl. media manifest rows == wavs sha-verified (or == wavs with the retired
   row removed).
4. Ledger: task-state `done` with existing evidence paths, `tasks/KANBAN.md` row,
   `validate_handoff --require-explicit-ledger-records` green, `kanban_complete` naming code + ledger shas,
   and an R-21 correction note appended to this card's record so the month-12 headline is not left stale.

## Budget and handoff

Small card — one lexeme, three surfaces, one unit. If it grows (id re-key touching curriculum), ship the
honest partial: bank a numbered REMAINING RECIPE here and block `--kind transient`.

## R-21 CORRECTION (appended at close, 2026-12-14, FIX-M9-JA-ZERO-SURFACE-001)

The month-12 headline "R-21 (queue-gap fix verification): PARTIAL" is **superseded**.
Decision taken: RETIRE the phantom lexeme (contract option 2) — `いあんしょ` has 0 exact
jmdict-eng 3.6.2 headword entries, and the only attested condolence-letter term (悔やみ状
くやみじょう) sits in the gloss domain M12 flagged as duplicating mimaijo, so re-targeting
had no clean candidate. Unit 623's slot re-pointed to the attested, already-in-pack
`ja.lex.formal2.mimaijo` (見舞い状, jmdict gloss "get-well card, sympathy letter"); its
audio already exists (no re-bake). Surfaces retired: formal2.jsonl row, words.jsonl row,
manifest.jsonl row, gitignored wav (disk wavs 5539 == manifest rows 5539). No version bump,
no publish — new bytes ride the pending republish. Full citations, surface table and unit
diff: `state/evidence/FIX-M9-JA-ZERO-SURFACE-001/fix-records.md`; zero-surface scan:
`state/evidence/FIX-M9-JA-ZERO-SURFACE-001/zero-surface.json`; gates: `gates.log` in the
same dir. M9-D-008 is closed on ALL served surfaces (sentence side: 22949668; lexeme side:
this card). M12 evidence files keep their historical text; the correction pointer rides the
M12 task-state note and this card's ledger rows.
