# FIX-RU-LEX-PRTF-LEXEME-SCOPE-001 — run 2: landing completed, independent re-verification

Board `t_c8a4fd7d`. Run 1 (same card) timed out at its iteration budget
**mid-landing**: it had built and committed the whole lane in the clean worktree
(code `423014cc`, ledger `be9620db`, evidence `d187f92e`), fast-forwarded the
shared `main` from `002e6fc2` to `d187f92e` via `git update-ref`, and then died —
its `land_shared_tree.py` false-aborted on the stale index a bare fast-forward
leaves behind (see write-up §12), so the shared working copy still held the BASE
content for this lane's paths while HEAD held the fix. Run 2 = finish the landing,
re-verify independently, push, close.

## 1. State found at start of run 2 (measured, not inferred)

- `HEAD = d187f92e` (3 commits ahead of `origin/main = 002e6fc2`, fast-forwardable).
- Shared index == BASE content for exactly this lane's 40 paths (porcelain
  reported them as staged reverts / staged deletions — the fast-forward artifact).
- Sibling lane `t_670a6543` (blocked, timed-out x2, **no live worker**) left
  uncommitted WIP: `critical3/sci3/shopping/study2/synthesis4.jsonl`,
  `media/manifest.jsonl`, `scripts/ux-live-walk.py`, `WORD-TIMING-001/*`, and the
  untracked `state/evidence/FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001/`.

## 2. Landing (completed by run 2)

`land_shared_tree.py` (v2, banked next to this note; run 1's copy stayed untracked
in the worktree and its abort log is banked as `land-shared-tree-run1-abort.log`).
Three fixes to run 1's script, each forced by observed behavior:

1. the staged-index guard now recognizes the bare-fast-forward artifact
   (staged set ⊆ this lane's own diff ⇒ the reconcile step repairs it; anything
   foreign is still a hard abort);
2. `git checkout HEAD --` now uses the path list **derived from
   `git diff --name-only 002e6fc2 d187f92e`** (run 1 used a hand-listed subset and
   silently skipped the evidence directory, which then sat deleted);
3. the row-identity check is per line (run 1's `zip` paired `ROW_IDS[1]` against
   the TIP line and could never pass), and the surgery is resumable (a line that
   already holds the TIP content is left byte-identical instead of aborting).

Result (`land-shared-tree-run2.log`, exit 0, 0 failures): index re-read from HEAD,
39 owned paths restored, the 2-row surgery applied to `critical3.jsonl`.
`critical3-landed-verify.txt`: worktree == HEAD for lines 32–33
(`ru.lex.critical3.podozrevaemyy` / `obvinyaemyy`, 39 forms each, scope note
present); the only worktree divergence from HEAD in that file is line 40
(`ustav`), the sibling's WIP, hash `9bd03e6da40078b4`, untouched and uncommitted.
All 8 other sibling paths logged hash-stable across the landing. Post-landing
`git status`: nothing staged; only the sibling's WIP dirty.

## 3. Independent re-verification at clean HEAD (this run, not run 1's numbers)

The gate battery (run 1's `gate-battery.sh`, unchanged) re-run fresh in the clean
worktree at `d187f92e` (media clips + `apps/desktop/dist` mirrored by symlink —
pack audio and the built frontend are not committed; same environment the parent
lane used): `battery-reverify/exits.tsv` + `battery-reverify/gates.log`.

**14/14 steps exit 0, nonzero steps: 0** — `validate_handoff
--require-explicit-ledger-records` (PASSED), `check-ru-stress-paradigm.py --check`,
its sidecar test, `derive-ru-forms.py --check` (`entries 4651, touched 0,
added_forms 0, multi_before 4406 == multi_after 4406`; skips identical to run 1
including the 6 `pos-mismatch` refusals GRND×3/NOUN/PRCL/VERB — the scope change
did not move the guard), langpack `validate`/`lint`/`test` (0 errors), `qa_stories`
(20 PASS 0 FAIL), `audit_content_templates`, `audit_learner_copy`, `policy_proof`
(`verify_policy.py`, 0 failures), `repair_idempotence` (0 rows out of policy),
`sweep_wt_root`, and the writing-practice pin
`tests::writing_check_ru_inflected_forms_light_usage_chips` (1 passed, 279
filtered out). Every number reproduces run 1's banked `battery/exits-final.tsv`.

## 4. Sweep counters re-banked (acceptance item)

`sweep_pos_forms_wtroot.py` differs from the parent's `sweep_pos_forms.py` by the
ROOT line only (diff banked in run 1's record; re-checked by this run). Fresh run
at clean HEAD (`sweep-after-run2.json`, `sweep-stdout-run2.txt`):

| counter | parent lane | this card |
|---|---|---|
| `B_other_pos_foreign_surfaces` | 23 | **4** |
| `B_rows_with_pos_impossible_surface` | 24 | **5** |
| `B_impossible_surface_count` | 479 | **137** |
| `A_top_parse_pos_mismatch` | 5 | 5 |

**The PRTF class this card owns is 0 rows**: the 4 `other_pos_foreign_surfaces`
survivors are `ustav / otliv / дорого́й / petlya` and the 5th flagged row is
`zamer` — all five are `t_670a6543`'s wrong-POS adjudications, not this class.

Secondary observation (`sweep-sharedtree-run2-with-sibling-WIP.*`, run unmodified
in the shared tree **including the sibling lane's uncommitted WIP**, exit 0,
attributable to neither lane): the B class reads **0** there — the sibling's
in-flight edits already repair all five surviving rows in the working copy;
`A_top_parse_pos_mismatch` moves 5→6 for their rows. Their lane must still prove
that with its own gates (audio rebake for `ustav`, per its own card body); this
lane neither committed nor judged it.

## 5. Audio

Forms-only, unchanged by run 2: run 1 measured `media/manifest.jsonl` and all 19
clips against the manifest (19/19 sha match) and run 2's landing touched no
reading, no manifest row, no clip — the landing restored committed files only
(`git diff --name-only 002e6fc2 d187f92e` excludes every media path except none:
the diff carries no `media/` path at all, re-confirmed this run). No re-bake,
no ASR re-gate.

## 6. Landing of the branch to origin

Run 2 pushed `main` to `origin/main` fast-forward from `002e6fc2` to the tip
containing `423014cc` (code), `be9620db` (ledger), `d187f92e` (evidence) and this
run's evidence commit; shas recorded in the kanban handoff and verified on
`origin/main` by `git ls-remote`.

## 7. Hotspots / next-lane notes

- `languages/ru-RU/lexicon/critical3.jsonl` — lines 32–33 (this card, now in HEAD)
  and line 40 (`ustav`, sibling's uncommitted WIP). The sibling lane MUST rebase
  on `main` and re-apply only its own line; its current disk copy is exactly that
  (verified hash above).
- The sibling's uncommitted sweep-visible repair (B class → 0 in the working copy)
  suggests `t_670a6543`'s WIP is close to done; whoever resumes it should land it
  promptly or stash it — a dirty lexicon in the shared tree makes every future
  lane's gate exits non-attributable (this card and the parent both had to work
  around it twice now).
