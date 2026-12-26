# REVIEW-FIX-UX-SPEECH-PICKER-OPTION-ID-001 — review contract (reviewer ledger-open)

Two-axis (Pocock) review pairing of **FIX-UX-SPEECH-PICKER-OPTION-ID-001** — the global
Active-speech-model picker mapped-label lane (lane board `t_db0095c3`, closed 2026-12-24).
Board card `t_9a0287aa`. This is the next standing review-debt item per the newest closed
review rows in tasks/KANBAN.md.

## Reviewed artifact set (derived from git, not prose)

Lane commits in order (epochs 08:57:55 < 08:58:41 < 08:59:26 < 09:00:57 MST 2026-12-24):

| sha | epoch | role |
| --- | --- | --- |
| `93b8701a` | 2026-12-24 08:57:55 | ceremony (card-first: ROADMAP + optional_tasks + task-state + notes + KANBAN) |
| `e24c00ac` | 08:58:41 | code — settings.tsx one-line label map + settings.test.tsx +26-line scoped pin (pure addition, zero deletions) |
| `ec30594b` | 08:59:26 | test-shape follow-up — tsc-strict (`noUncheckedIndexedAccess`) capture extraction, assertions unchanged in strength |
| `08c15b58` | 09:00:57 | evidence — gates.log + red-proof/green-filter/vitest-full/tsc/lint-fmt/audit-learner-copy/validate-code-tree/validate-close |

Working base `8f7d9d0f` = `93b8701a^` (the parent review REVIEW-UX-WIREID-SPEECH-MODEL-PROSE-001
close, whose verdicts DEFECT-1 spawned this lane). Parent board `t_69b17934`; the defect:
`settings.tsx:736` global `#speech-model` select rendered the raw wire id as learner-visible
option TEXT while all five sibling sites rendered `SPEECH_MODEL_LABELS[m.id] ?? m.id`.

## Reviewer decision on the card body's "NO ROADMAP entry" clause

The card body says the ceremony is "task-state record + notes + KANBAN row; NO ROADMAP entry".
This is **unsatisfiable together with the same card's STANDARDS requirement**
`validate_handoff.py --require-explicit-ledger-records` green at close: the validator fails any
task-state id absent from ROADMAP (`unknown task`, validate_handoff.py task-state check) and an
`in_progress` entry must equal `active_task`, which must "identify an in_progress roadmap task"
(lines 406-408). Every precedent review lane (`REVIEW-UX-WIREID-SPEECH-MODEL-PROSE-001`
`d7659bc4`, `REVIEW-FIX-UX-KANJI-PHANTOM-READY-001` `3da6ebd1`, `REVIEW-FIX-CI-LEG-RED-A35A50A1-001`
`77edf9d0`) opened WITH a ROADMAP entry + optional_tasks pairing, the card body itself says
"follow the precedent review lanes", and the immediately preceding review banked this exact
tension as OBS-5 recommending the template clause be dropped. Decision: include the ROADMAP
entry + optional_tasks pairing; deviation disclosed here and in the KANBAN row.

## AXIS A (SPEC) method — DIFFERENT from the lane's

The lane established its census by direct read + `grep -rn` option-text shapes +
"{m.version} renders exactly once in apps/" + a hand-built near-miss ledger. Reviewer arms:

- **A1 static interpolation census (scanner, not grep).** A Python scanner over the git BLOBS
  of `apps/desktop/src/settings.tsx` at base `8f7d9d0f` and tip `ec30594b`: brace-matched
  extraction of every `{...}` JSX interpolation and `attr="…"` attribute expression touching
  the id-carrying symbols (`m.id`, `SPEECH_MODEL_LABELS`, `chosen.id`), classified
  TEXT-MAPPED / TEXT-RAW / ATTRIBUTE-PLUMBING / COMPARISON (plus a repo-wide
  `apps/`+`packages/` sweep for any other site rendering a speech-model id into JSX text).
  Expected and adjudicated: base TEXT-RAW = 1 (the select option, ~736), TEXT-MAPPED 5 -> 6
  at tip, TEXT-RAW 0 at tip, plumbing sites invariant base->tip; the settings.tsx
  base->tip byte diff = exactly one hunk, one line => siblings byte-identical, no regression.
- **A2 `??` polarity + plumbing.** Adjudicate every TEXT-MAPPED expression carries the
  `SPEECH_MODEL_LABELS[key] ?? raw` fallback shape (raw id reachable ONLY when the map misses,
  i.e. unknown ids), map key coverage vs the shipped catalog, and that `value={m.id}` renders
  unchanged at tip (id stays in option VALUES).
- **A3 scoped + non-vacuous pin.** Scoping proof by static analysis of the pin's regex vs the
  select-id census in settings.tsx (global select `id="speech-model"`; siblings are
  `speech-model-<locale>` — the pattern requires the closing quote, so siblings cannot match);
  assertions query the extracted option TEXTS/VALUES, never page innerText. Non-vacuity: re-run
  the red proof in a detached worktree at the shipped test shape — final `settings.test.tsx`
  from `ec30594b` against the PRE-FIX `settings.tsx` swapped from `8f7d9d0f`: exactly
  1 failed | 26 passed with the raw id visible in the received option texts (lane claim:
  1 failed | 26 passed pre-fix, 27/27 post). The reviewer's swap uses the FINAL shipped pin
  (post test-shape commit), a different (stronger) A/B than the lane's in-tree run of the
  pre-strict test shape.
- **A4 scope = exactly DEFECT-1.** File sets of `e24c00ac`/`ec30594b` classified; assertion-arm
  census of the pin before/after `ec30594b` (4 expect arms both shapes, literals byte-equal);
  zero out-of-scope additions, nothing less than DEFECT-1 (tip scanner shows the select TEXT mapped).

## AXIS B (STANDARDS) method

- Commit separation: epochs monotonic ceremony < code < test-shape < evidence; ancestry check;
  per-commit `git show --name-only` classification; card-first ledger ordering.
- Evidence-path existence: all 10 paths in the lane's task-state `evidence` list exist by exact name.
- Foreign-ledger-line census: deleted-line census of the only lane commit touching ledger files
  (`93b8701a`) — every `-` line must be card-owned; the code/evidence commits touch no ledger file.
- optional_tasks pairing: `FIX-UX-SPEECH-PICKER-OPTION-ID-001` in `execution_scope.optional_tasks`
  with `required_for_desktop_1_0: false` (yaml load, not grep).
- Battery re-run claim-for-claim in a detached worktree at the shipped tree `ec30594b` (FE bytes;
  `packages/` + `pnpm-lock.yaml` drift over `8f7d9d0f..ec30594b` proven empty first so the
  symlinked node_modules farm is byte-equivalent), full un-piped logs into this card's evidence
  dir: `npx tsc --noEmit` (claim 0), full `npx vitest run` (claim 91 files / 796 tests),
  `npx eslint src/settings.tsx src/settings.test.tsx --max-warnings 0` (claim 0),
  `npx prettier --check` same paths (claim 0), `python3 tools/audit_learner_copy.py` (claim 0 findings).
  Base full vitest re-run at `8f7d9d0f` (claim baseline 91/795 — independently re-measured, not
  taken from the ARCH-HOTSPOT bank the lane cited).
- `validate_handoff.py --require-explicit-ledger-records` green at reviewer close (verify.log).
- SIM hook: this card changes no harness/config/skills/tooling (product tree untouched; ledger
  and evidence only) — no `~/.hermes/sim/lts.md` entry per the pure-product-code rule.

## Resume recipe (if this run dies)

1. Worktrees under `~/.hermes/cache/scratch/rev-speech-picker/` (`wt-tip` @ `ec30594b`,
   `wt-base` @ `8f7d9d0f`; `git worktree remove --force` before re-adding). Red-proof swap:
   `git show 8f7d9d0f:apps/desktop/src/settings.tsx > wt-tip/apps/desktop/src/settings.tsx`
   then scoped vitest; restore with `git -C wt-tip checkout -- .` then scoped vitest.
2. Battery: run in `wt-tip` after `git checkout -- .`; logs land in
   `state/evidence/REVIEW-FIX-UX-SPEECH-PICKER-OPTION-ID-001/battery-*.log`.
3. Verdicts -> `verdicts.md` + `review-record.jsonl` in the evidence dir; ledger close
   (task-state done w/ evidence paths, KANBAN row closed), `validate_handoff` -> verify.log,
   evidence commit then ledger commit, board `t_9a0287aa` complete.

## Rules

Reviewer fixes NOTHING in the lane; found defects spawn FIX cards. Verdicts: APPROVED /
CHANGES-REQUESTED per axis, each claim with the fetched artifact path that proves it.
