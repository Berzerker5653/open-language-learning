# REVIEW-FIX-UX-INSTALL-SELECT-DEADEND-001 — verdicts

Two-axis (Pocock) review of FIX-UX-INSTALL-SELECT-DEADEND-001 (lane board
t_56e883f1; ceremony `43b909b6`, code `c7387f18`, evidence `2be5ce56`,
ledger close `d95c618f`; base = code parent `43b909b6`, product tree ==
sweep-archive `39d64595`). Reviewer board t_f9961230, run 2026-12-24 MST.

## VERDICT: APPROVED both axes — 0 blocking defects, 0 FIX cards, 4 OBS

Oldest standing review-debt item DISCHARGED (carried since the lane closed
2026-12-23, named in the debt lines of REVIEW-FIX-ASR-LANE-RUNBOOK-MCGATE-001
and REVIEW-UX-WIREID-SPEECH-MODEL-PROSE-001). Reviewer fixed nothing.

## AXIS A — SPEC: PASS

1. **Diff == contract.** `c7387f18` is exactly two hunks in
   `apps/desktop/src/app/onboarding-slice.ts` (dup-install branch:
   `setSelectedPack(id)` inside the re-confirm early-return, before any
   dispatch; fresh branch: `setSelectedPack(id)` after `await
   refreshInstalled()` confirms) + one new journey file. Both hunks carry the
   card-id comment naming the decision (acceptance bullet 4). `onboarding.tsx`
   byte-identical base→tip → zero copy drift; the owner-gated wording/
   truncation asks untouched.
2. **Rule REUSED, not duplicated.** The repo's own rule is
   `locatePackOnboarding`'s `setSelectedPack(imported.pack_id)` (:306); both
   fix call-sites use the very same state-setter symbol — no second selection
   mechanism, no duplicated logic (static probe branch-placement: dup-select
   offset 733 after the `if (fresh?.some(` re-check and before
   `setInstallingPack(id);`, fresh-select offset 2094 after the last
   `await refreshInstalled();`).
3. **Premise re-derived at base with DIFFERENT method families** than the
   lane's interactive-element asserts (reviewer-deadend-probe.journey.tsx):
   - STATIC byte-slice (indexOf extraction, no render, no regex): base
     install-body `setSelectedPack` count = **0** while the rule source
     (locatePackOnboarding) carries exactly 1 — the mechanism asymmetry the
     premise claims; tip count = **2**, both correctly placed.
   - BEHAVIORAL navigation OUTCOME (h1 heading + `#packs-continue-note`
     presence — never a disabled/checked property): at base, after a fresh
     Install click (with `install_pack {packId: JA}` proven dispatched and
     the row in its Installed state), the Continue click leaves the wizard on
     "Choose a language pack" **with the explanatory note still present**;
     the dup-install arm strands identically (no `install_pack` dispatched,
     still stuck). At tip both arms land on "Microphone (optional)" with the
     note gone.
   - NON-VACUITY: the same probe file in both modes in both trees — 4/4 runs
     behaved exactly as designed; both wrong-mode controls reddened
     (base tree in tip mode: 3/3 red; tip tree in base mode: 3/3 red).
4. **Lane's red proof re-run** (its own `install-select.journey.tsx` copied
   into the reviewer's detached base worktree): **2 failed / 2** exit 1,
   name-for-name identical to the banked `red-proof.log` — same two test
   names, same assertion sites (`:63:29`, `:93:29`), same
   "expected false to be true" shape.
5. **Nothing weakened.** Whole-range diff `39d64595..d95c618f` = 16 files,
   product files exactly the two above; the three pre-existing drivers
   (`first-run.journey.tsx`, `dup-install.journey.tsx`, `onboarding.test.tsx`)
   and `onboarding.tsx` are **byte-identical** base→tip. Deleted-assertion
   set: **empty** (the only deleted product line is the `return;` of the
   replaced dup-guard condition, re-emitted inside the new block). Test-count
   delta 88f/785t → 89f/787t = exactly the one new file and its two tests.

## AXIS B — STANDARDS: PASS

1. **Epochs monotonic**: sweep-archive `39d64595` 15:40:08 < ceremony
   `43b909b6` 15:44:00 < code `c7387f18` 15:44:13 < evidence `2be5ce56`
   15:45:22 < ledger close `d95c618f` 15:46:33 (author dates). The ceremony
   honestly discloses that code+red-test were already in the working tree —
   permitted (no implementation COMMIT precedes the card; the red proof was
   recorded against pre-fix code).
2. **Commit separation clean**: ceremony = 4 ledger files only; code = 2
   product files only; evidence = 10 evidence files only; close = 3 ledger
   files. No cross-type sweep.
3. **optional_tasks pairing**: `required_for_desktop_1_0: false` + listed in
   `execution_scope.optional_tasks` — verified by `yaml.safe_load`, and the
   validator passes.
4. **Evidence paths exist**: all 12 task-state evidence paths resolve at tip
   (10 evidence-dir files + notes + the sweep FINDINGS.md); the sweep probe
   JSON cited in gates.log exists too.
5. **Zero foreign ledger lines**: every deleted line in both lane ledger
   commits is the card's own (active_task, updated_at, its own status/notes/
   evidence fields, its own KANBAN row).
6. **Validator green**: `validate_handoff --require-explicit-ledger-records`
   PASSED at tip (reviewer re-run in the detached tip worktree, exit 0; the
   `N data files checked` counter is environment-sensitive — 7822 here vs
   14754 banked by the lane — the skill's rule is to audit the exit code and
   FAIL set, both identical).
7. **Reviewer machine pass at tip** (`d95c618f` detached worktree, full
   symlink farm: repo-root + apps/desktop node_modules + all five
   packages/*/node_modules; `packages/` + `pnpm-lock.yaml` drift base..tip
   measured EMPTY before running). Full un-piped logs in this dir:
   `npx tsc --noEmit` exit 0; full `npx vitest run` **89 files / 787 tests**
   exit 0 — **exact match** to the lane's claimed totals; `npx eslint . --max-warnings 0`
   exit 0 (whole repo — stronger than the lane's apps/desktop run);
   `npx prettier --check .` exit 0 (whole repo — stronger than the lane's
   two touched files); `python3 tools/audit_learner_copy.py` 0 findings;
   `validate_handoff` exit 0. Farm provenance note: node_modules from the
   current main tree (post-dates the lane; the only toolchain touch since
   tip is `6abac4f6` packageManager-pin bump — no dependency drift is
   evidenced: every lane-claimed count reproduced exactly).

## SPECIAL CHECK — phantom incident: PASS (byte-level, not trust)

The lane disclosed ~1.5h executed against a phantom view (origin
`Grimmerium/openlanguage-trainer`) before redo-clean at `37a5cc14`.

1. The strings `Grimmerium`/`openlanguage-trainer` appear in the lane's
   diffs **only in disclosure prose** (notes, task-state notes, gates.log,
   KANBAN row); the CODE commit `c7387f18` diff has **zero hits**. At tip the
   strings live in exactly the 4 disclosure files, nothing else in the tree.
2. The phantom-era shas quoted in gates.log (`74c803e4`, `404c0070`) are
   **non-existent in the real object DB** (`git cat-file -t` → fatal) —
   nothing from the phantom window ever landed; no commit references them.
3. Evidence dir at tip = **exactly the 10 claimed files**; every A-status
   path across all four lane commits is lane-owned (notes, journey, evidence
   logs); working-tree lane dirs clean — no stray scratch, no foreign-origin
   artifact.
4. SHA-token sweep over the lane's evidence+notes: every sha-like token
   resolves except the two disclosed phantom ids and `172669da5894` —
   measured **not a sha** but the live `lts-ux-sweep` cron job id cited as
   provenance (verified present in `hermes cron list`).
5. The reviewer's own run started on the real repo (origin
   `Berzerker5653/open-language-learning` verified at first step).

## OBS (no FIX cards)

- **OBS-1 (ledger cosmetics, live at HEAD):** the CLOSED KANBAN row at
  `d95c618f` splices the close summary in front of the old OPEN row and
  leaves the entire original OPEN description re-appended verbatim after the
  phantom-disclosure clause — a dangling seam reads `...redone clean at
  37a5cc14` + `(board t_56e883f1): onboarding Install/Continue dead end ...`
  (duplicated but still-true prose). One-line rewrite candidate next time
  the row is touched; no claim is false, so no FIX card.
- **OBS-2:** the lane's validate log says "14754 data files checked" vs the
  reviewer's 7822 at the same tree — environment-sensitive counter per the
  lane-commits skill; exit code and FAIL set identical. Record the
  convention; change nothing.
- **OBS-3 (defense-in-depth):** the pack-step Continue gate is the button's
  `disabled` attribute alone — `onboarding.tsx:640-641` wires
  `onClick={p.onContinue}` unguarded. Real user input cannot bypass DOM
  disabled semantics (verified in jsdom too: a programmatic `.click()` on a
  disabled control is a spec no-op), so this is not a defect, but an
  unguarded handler would be the single point of failure if the button
  gating ever moves to CSS/ARIA only. Same "defense-in-depth" class banked
  by REVIEW-UX-MYWORDS-METER-DAY0-001.
- **OBS-4:** the dup-install select fires when `refreshInstalled()` CONFIRMS
  the pack; when the re-check read itself FAILS (`fresh === null`) the
  branch correctly proceeds to a real install instead of selecting an
  unconfirmed pack — correct polarity, worth keeping in mind if the install
  flow is ever re-ordered.

## Artifacts

Reviewer files in this dir: probe source `reviewer-deadend-probe.journey.tsx`,
probe logs (base run / tip run / two wrong-mode controls),
P-lines files, `reviewer-red-proof-rerun-base.log`, tip battery
(`reviewer-tip-*.log`), `reviewer-phantom-checks.log`,
`validate-at-review-tree.log`, `validate-post-flip.log`,
`review-record.jsonl`, `verify.log`. Worktrees:
`~/.hermes/cache/scratch/review-deadend-{base,tip}` (scratch, removed after
close). Reviewer fixed nothing.
