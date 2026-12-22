# REVIEW-FIX-RU-LEX-EST-SPLIT-001 — two-axis review verdict

Card reviewed: FIX-RU-LEX-EST-SPLIT-001 (board t_24739c80; ceremony `253179ff`,
content1 `f53a0903`, close `634cad75`, base `80b617dd`).
Reviewer board: t_33ee6ebd. Reviewer run: 2026-12-22.

## VERDICT: APPROVED — both axes PASS. 0 blocking defects, 0 FIX cards, 5 OBS.

Every number below is reviewer-re-measured at the shipped tree in isolated
detached worktrees (`wt-est-review`, `wt-est-runner` under the scratch dir);
the lane's banked logs were never accepted as proof. The live tree was not
modified (it carries the planner's foreign KANBAN.md WIP; it was only read).

Transport protocol honored: the reviewer typed zero Cyrillic anywhere. All
58 surfaces / 21 distinct characters were read from repo blobs or subprocess
output and compared programmatically; codepoint audit of primary + verdict-57
from disk: all chars U+0430..U+044F (Cyrillic block), no foreign chars.

## AXIS A — SPEC: PASS

Re-derived independently (state of tip `634cad75`):

1. **The 58-surface set.** food.est `forms[]` (58) == base family.est `forms[]`
   (58) as multisets; food forms minus primary == the verdict's 57 list == the
   holdout `held[]` — set equality both directions, no extras on either side;
   the holdout list preserves the verdict's order; the primary surface appears
   exactly once in the row and NOT in the held/verdict set
   (`rev-spec-check` output in this dir's battery log context / verdict text).
2. **Existential shrink per D2.** Field-by-field diff base-vs-tip family.est:
   ONLY `forms` (58 -> 1) and `notes` changed. `id`/`units`/`readings`/
   `glosses`/`sources`/`generation`/`part_of_speech`/`status` byte-identical.
   The appended note records the dated SPLIT, names this card and the measured
   verdict, points at the new row, and cites the pinning holdout file.
3. **New row per verdict.** `ru.lex.food.est` in food.jsonl: gloss
   "to eat", POS verb, primary object byte-equal to the existential row's
   primary, readings equal, sources `["ru-original","zalizniak-2010"]`,
   dated AI-generation note + split provenance notes, status draft.
4. **Media.** wav sha256/bytes re-hashed from disk and match the new manifest
   row exactly (23084 B, sha `1450a7dc…`, 0.522 s, ruslan-medium). Manifest
   rows 6072 -> 6073; the only added id is the new row; zero removals.
   `manifest.jsonl` and `words.jsonl` blobs are **identical** across
   `f53a0903..634cad75` (zero other manifest/words line changed at close) and
   the `words.jsonl` blob is untouched across the whole range.
5. **Ship order.** half1 `f53a0903`: food.est row (58 forms) + clip manifest
   line (+1); family.est still 58. half2 `634cad75`: family.est shrink +
   holdout data + generator + ledger; food.jsonl blob unchanged at half2.
   Matches D5 (new row+audio first, removal next, ceremony first).
6. **D6.** No version-ish file in the full range diff; newest tags
   `ru-ru.reference-0.5.7` (2026-12-16) / `ja-jp.reference-0.4.18`
   (2026-12-15) — zero tags created on or after 2026-12-22; no publish.

## AXIS B — STANDARDS: PASS (incl. the generator change)

**Ledger hygiene.** Ceremony-first commit ordering proven
(`253179ff` -> `f53a0903` -> `634cad75`). task-state entry carries a
STRUCTURED `evidence` array (the defect class the prior review caught) — all
12 listed paths exist at the tip; ROADMAP card + optional_tasks pairing
present; all four `read_first` paths exist (no deleted-file pointers — the
other prior defect class); KANBAN row landed. `git diff --name-status`
full range == the card's changed_files list exactly: no strays.

**Generator change (scripts/derive-ru-forms.py, +98 diff lines).** The ~70
enforcement lines are in-convention and minimal: holdout loader (missing file
== no holdouts, documented), `held_surfaces()` returns None for record-free
rows so every other row keeps the exact old code path, the `derive()` skip is
one guarded `continue`, and the `--check`/`--write` violation gate is one
block. Deslop/thermo: no new imports, no defensive try/catch beyond the
documented FileNotFoundError semantic, docstring prose matches this file's
established verbosity, and the abstraction earns its keep (the measurement
that a shrunk row is not a fixed point of `derive()` makes a data pin the
narrowest encoding; the LEXEME-WALK precedent bars a rule). Signature change
`process() -> 3-tuple` has exactly one call site (its own `main()`);
`tools/vocab_coverage_census.py` imports the module but touches no changed
symbol (module import stays light).

**Commit-3 gates re-measured at the TIP** (`battery-tip.log`/`exits-battery-tip.tsv`,
this dir; 16-step RU-005 shape byte-copied from the committed battery):
13/16 exit 0; `validate_handoff` exit 1 with FAIL set **IDENTICAL to base**
(2 REFACTOR-VALIDATE-TESTS-001 lane records; zero added by this card —
in-battery diff line); media census `rows 6073 drift 0 missing 0 orphan 0`;
derive `--check` green; langpack lint/validate ru+ja/test, fmt, clippy -D
warnings, qa_stories, stress gate+tests, build, both audits — green.
The two other reds were reviewer-harness gaps in the first fresh worktree,
NOT lane defects, and both flip green with the inputs restored
(`battery-tip-rerun.log`/`exits-battery-tip-rerun.tsv`): (a) desktop_install
needs the gitignored `apps/desktop/dist` FE build for
`tauri::generate_context!` — present in the live tree, hardlinked in;
(b) langpack_build `--out target/…` needs a `target/` parent dir — absent
because CARGO_TARGET_DIR was shared. Corrected posture: **15/16 exit 0,
sole nonzero = validate_handoff == base FAIL set** — exactly the posture the
lane claims, re-measured by the reviewer at the tip.

## INDEPENDENT RE-PROOFS (different algorithm family than the lane's proofs)

The lane's claims rest on proofs [A]-[F] (`derive-pin-proof.log`). The reviewer
re-proved the same properties with a DIFFERENT algorithm family
(`rev-prove-holdout.py`, output `rev-prove-holdout.log`, this dir):

- **[R0]** new generator `--check` at the tip worktree: exit 0.
- **[R1] old-vs-new bit-identity, per-line multiset audit:** old generator
  (base `80b617dd` blob; proven blob-identical to the lane's f53a0903 "old
  gen") and the new generator were each run `--write` over TWO independent
  full-lexicon copies of the final tree; then EVERY line of EVERY shard was
  compared as a line multiset. Result: 90/91 shards old-vs-new byte-stable;
  `family.jsonl` is the only differing shard; on the est row the old-gen
  adds exactly the 57 held surfaces (delta == held set both directions;
  new-gen output == committed tree on every shard — reviewer's own [E]).
- **[R2] red-run violation set == the held surfaces exactly:** with the base
  58-form est row restored (blob read from `git show 80b617dd`) + the new
  generator, `--check` exits 1 with exactly 57 HOLDOUT VIOLATION lines, all
  on `ru.lex.family.est`; the surfaces parsed from the captured stderr equal
  the disk-held 57 both directions (unique, no extras).
- **[R3] red + `--write`:** gate fails (57 violations, exit 1) AND zero
  shards are rewritten — `--write` cannot resurrect, it just refuses to pass.
- **[R4]** `--report-lexeme-siblings` stays exit 0 even on the RED tree
  (read-only adjudication mode ungated by contract, extension of [F]).
- **Committed proof-runner re-run at the shipped tree:**
  `verify_holdout_enforcement.py` re-executed at the tip in `wt-est-runner`
  with two reviewer adaptations (see OBS-1): `REPO` -> the worktree and the
  `git show HEAD:` pins -> `80b617dd`. [A]-[F] ALL PASS; every quoted value
  (sha256 prefixes a3396e2e/21b61b3b, family sha 906dfcbd, 4741 no-new-forms
  rows, 57 violations) matches the banked `derive-pin-proof.log` — adapted
  runner and log in this dir (`rev-runner-rerun-adapted.py`,
  `rev-runner-rerun.log`).

## OBSERVATIONS (no FIX card; for the planner's debt slot)

- **OBS-1** `verify_holdout_enforcement.py` pins the "undone split" row via
  `git show HEAD:` — true when the lane ran it (HEAD `f53a0903` still carried
  the 58-form row) but self-destructing if re-run verbatim at the close tip
  (HEAD's row is already shrunk -> [B] finds no violations -> assert fails).
  A future re-runnable version should pin the pre-split sha or take the base
  ref as an argument. The reviewer's re-run used the `80b617dd` pin.
- **OBS-2** The committed battery header + `gates-commit3.log` claim systemd
  unit `lts-est-gates4`, but the journal shows that unit's spawn failed
  (status 127) and the completed run was `lts-est-gates5` (as the completion
  metadata says). Prose-only provenance slip; the log's content is genuine —
  the reviewer re-ran the battery independently at the tip.
- **OBS-3** The repo convention gives generators sibling unit tests
  (`scripts/test_derive_kanji_radicals.py` for the JA twin);
  `derive-ru-forms.py` has none, at base or now, so the +70-line gate's
  behavior is pinned only by this card's one-shot proof runner (see OBS-1
  for its re-run caveat). A small `scripts/test_derive_ru_forms_holdouts.py`
  (loader missing-file path, `held_surfaces` normalization, violation gate on
  a stub row) would follow convention. Recommend a planner slot, not a FIX
  card (zero shipped behavior is in question).
- **OBS-4** Style nit, no change requested: in `process()` the per-row check
  calls `held_surfaces()` and then re-looks the record up via
  `holdouts()[…]`; returning the record alongside the set would remove the
  second lookup.
- **OBS-5** Standing context, NOT this card's defect (do not re-flag):
  `tasks/KANBAN.md` carries the planner's uncommitted 07:21-pass WIP
  (foreign reverts); `fetch-pack-audio.sh` CI audio-restore stays
  archive-drift-red until the owner-gated republish (D6 consequence, the
  supply lane's filed standing mechanism).

## Reviewer scope statement

Reviewer fixed nothing: no product byte was edited; all red steps found were
in the reviewer's own harness and are documented above with their fixes.
If a future change removes the holdout data file or the enforcement block,
`derive --check` reddens with the row-lists-held-surface violation — the
split is pinned in both directions.

## CORRECTION 2026-12-22 (reviewer self-report, same day)

My own close commit `2ece2942` added **one new validate_handoff FAIL**
(`task-state: unknown task REVIEW-FIX-RU-LEX-EST-SPLIT-001`): I wrote the
task-state record without the ROADMAP entry + optional_tasks pairing the
validator requires for task-state keys — the same ledger-hygiene class this
review found zero defects in on the reviewed lane. Fixed in the follow-up
commit (review-card ROADMAP entry mirroring REVIEW-REFACTOR-VALIDATE-TESTS-001);
`vh-at-ledger-tip.log` in this dir documents the 3-FAIL state of my close
commit and this correction's re-run shows FAIL set back to the base 2
(REFACTOR-VALIDATE-TESTS-001 lane records only). Zero product bytes involved;
the review verdict above is unaffected.
