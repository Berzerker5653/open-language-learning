# REVIEW-SETTINGS-COLLAPSE-001 — two-axis review verdicts (2026-11-29)

Reviewer lane: board t_2b158341. Reviewed commits `158447dd` (code: Settings
pack-claims counts on the surface; posture caveat + review tally +
sources/licenses + notices line folded into three default-closed
`details.prose-note` disclosures; `language.test.tsx` region re-pins;
copy-polish C4 graft; new `scripts/settings-collapse-capture.mjs` harness),
`fc44fae9` (evidence) and `4bee7536` (ledger close). Judged from git objects,
the lane's evidence, and an independent detached worktree re-run at current
main (`c4d5675b`) — the shared tree's sibling WIP was never touched.

## AXIS (a) SPEC — PASS

Scope conformance — VERIFIED against the card, nothing more, nothing less:

- **Exactly the three disclosures.** The diff adds three
  `<details class="prose-note">` blocks in `apps/desktop/src/language.tsx`:
  posture caveat (summary states the honesty promise itself), review-posture
  tally, and sources/licenses with the NOTICE.md pointer. The counts
  (`ul.meta-list` of numbers) stay on the surface, outside every expander.
  No out-of-scope additions: the only files touched are the panel, its test,
  the copy-polish harness (C4 re-pin), and the new evidence harness.
- **Prose verbatim.** The diff is pure relocation: the caveat `<p><small>`,
  the posture `<ul>`, the provenance `<ul>` (all branches: attribution,
  license link, source link, access, retrieved) and the NOTICE.md line are
  byte-identical apart from reindentation. The `h4` texts became summary
  texts (reworded once, e.g. "Stated sources" → "Stated sources and licenses,
  as the pack reports them.") — this is the disclosure contract the card
  asked for, not scope creep; the "declares no sources" test still pins the
  "Stated sources" string inside the summary.
- **Fold is measured.** Harness SCC-6 measured the `.claims` block at
  390x844: 1406.2px fully expanded → 298.5px folded (21%). result.json
  carries the raw numbers; the two claims screenshots exist on disk.
- **Full prose provably in the DOM.** `language.test.tsx` K-43 re-pin asserts
  counts OUTSIDE the first fold, prose/posture-label/sources/NOTICE.md INSIDE,
  exactly three disclosures with three summaries, and none shipping `open`.
  The harness independently proves visibility semantics with the honest
  predicate (Chromium closed `<details>` bodies are `content-visibility:
  hidden`, not `display: none` — the harness uses `Element.checkVisibility()`,
  which I verified in the committed script, lines ~222).
- **Re-pins supersede honestly, not weakened.** The K-43 test's original
  assertions (pos 158447dd^) are ALL still present — the diff hunks into that
  test are pure additions. The old "declares no sources" region slice keyed on
  the replaced `h4`; the re-pin keys on the summary, adds a fold-location
  assertion the old test could not make, and keeps every old negative
  (`no <li>`, no `http`) and the unconditional NOTICE.md pointer. copy-polish
  C4 opens the fold before measuring so the run-on check keeps its teeth
  against real rendered text rather than the empty innerText of a closed node.
- **No stray sibling WIP.** The commit touches exactly 4 files, all
  settings-collapse surfaces. TODAY-SLIM-001's C1 hunks in
  `copy-polish-capture.mjs` are absent (graft blob `430822ed` = the committed
  file hash, per the gates.log hash-object/update-index recipe, and the graft
  hunk was re-applied to the sibling's dirty working copy — the sibling later
  shipped on top at `455ea8c7` with both hunks intact). Working tree shows no
  delta against HEAD for that file: the graft survived, nothing was reverted.

## AXIS (b) STANDARDS — PASS

- **Commit/ledger hygiene.** Clean three-commit split: code `158447dd`,
  evidence `fc44fae9`, ledger `4bee7536` — each scoped to its own paths.
  Ledger flips `task-state.json` ready→done with accurate numbers and the
  KANBAN.md row moved to CLOSED with the same numbers; evidence paths listed
  in task-state exist on disk (gates.log, result.json; the three PNGs are in
  the evidence dir). `attempts: 1` — honest single attempt.
- **Gate discipline.** Lane-tier only (tsc, desktop-scoped vitest, prettier,
  the lane's capture). The shared tree carried sibling WIP with red journeys,
  so the lane ran in a detached worktree at HEAD with only its files copied —
  the correct isolation, and gates.log says so explicitly, including the
  honest admission that run 1 was 742/743 because a stale region pin surfaced
  and was re-pinned in the same commit (a supersession, not a suppression).
- **Honest disclosure.** "no-vision session — PNGs for the sighted pass" is
  truthful: this reviewer's engine likewise has no image input (verified by
  attempt), so the owner's sighted pass on
  `settings-first-fold.png / settings-claims-closed.png /
  settings-claims-open.png` remains the open human step. The lane reused the
  existing `details.prose-note` CSS contract (styles verified present) — no
  new styling surface.

## INDEPENDENT VERIFICATION BY THIS REVIEW

- Detached worktree at current main `c4d5675b` (post-merge of TODAY-SLIM-001
  and FIX-DRILL-TEST-DATEFLAKES-001): `npx vitest run src/language.test.tsx`
  → **19/19 passed**. The folded contract survives the sibling lane's merge;
  no post-merge stranding.
- Harness audit: SCC-1..SCC-6 thresholds are real (rows >= 5, exactly 3 folds
  all closed, checkVisibility false while closed, opened prose height > 0,
  label+value contract with runon=false, wall comparison), and the recorded
  result.json values match the thresholds they claim to satisfy.

## MINOR observations (not defects, no FIX card proposed)

1. copy-polish C4 keeps a legacy `h4` branch in its selector alongside the
   new details branch — dead-code tolerance for a shape that no longer ships.
   Harmless; sweep it next time the file is touched.
2. SCC-2's "exactly 3 folds" and the test's 3-fold pin hold only for packs
   with non-empty `postures` (the tally fold is conditional by design). Fine
   as fixture-scoped pins; worth knowing if a posture-less pack ever joins the
   evidence fixture.

## Verdict

SPEC PASS / STANDARDS PASS. No defects. No FIX card proposed. Lane stands.
