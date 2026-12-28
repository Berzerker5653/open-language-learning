# ARCH-HOTSPOT-2026-12-28 — implementation contract

Board: t_a74949c6
Kind: optional architecture hygiene, planner step 4c
Cooldown: the previous ARCH-HOTSPOT-2026-12-27 card closed on 2026-12-27 and the 24-hour cooldown has elapsed; the ready queue is under 4.

Read first:
- state/evidence/ARCH-HOTSPOT-2026-12-28/planner-measurement.txt
- state/evidence/ARCH-HOTSPOT-2026-12-27/gates.log and sites.txt for the banked candidate pool
- state/evidence/ARCH-HOTSPOT-2026-12-23/dup_probe.py
- tasks/KANBAN.md next-order rows

Contract:
1. First run the shared-tree guard: `git log --oneline -5 && git status --short && git remote -v`. Confirm the expected checkout and origin; leave another card's WIP untouched and stage only this card's explicit paths.
2. Re-measure the 14-day churn and the duplication/entanglement census before choosing. Re-measure the planner's error-offer fixture candidate and the banked pool; do not assume either is still a hotspot.
3. Choose ONE measured FE duplication/entanglement hotspot. Either land a small reviewable fix or file a note with exact file and line evidence. A measured no-hotspot/LEAVE-IT close is valid. Do not attempt all candidates and do not widen into a refactor.
4. The candidate family is `apps/desktop/src/writing.test.tsx:133-140` and `apps/desktop/src/dictation.test.tsx:160-167`, normalized-identical 8-line OFFER declarations, plus the same six values in the typed declaration at `apps/desktop/src/error-review.test.tsx:19-26`. If this family is selected, one shared-fixture fold must preserve values and assertions verbatim; if it is not selected, record why with fresh evidence.
5. Closed ladders and previously adjudicated candidates stay closed unless fresh measurement shows drift. Do not re-litigate the App.tsx destructure residuals.
6. If FE code changes, run `npx tsc --noEmit`, `npx vitest run`, and the card-named targeted checks. No cargo workspace sweep and no release-tier sweep. Use scratch worktrees and symlink both node_modules farms if needed; never run pnpm install in a worktree.
7. Load `references/reviewer-probe-harness.md` before writing any scratch probe.

Acceptance:
- The 14-day churn, census, candidate, and banked pool are re-measured rather than recalled.
- Exactly one measured FE hotspot is selected and either fixed in a small diff or documented with exact file and line evidence; a measured LEAVE-IT/no-hotspot outcome is explicit.
- Any code change has the FE lane-tier gates and a committed evidence record under `state/evidence/ARCH-HOTSPOT-2026-12-28/`.
- This card's task-state, ROADMAP, and KANBAN records are closed honestly.
- `kanban_complete` names the actual commit shas and gates.
- If budget is exhausted, a numbered resume recipe is committed and the card blocks with exactly: `partial - resume recipe committed`.

## Planner opening measurement

At HEAD `c4aa7e93`, the committed `dup_probe.py` scanned 168 frontend files and reported 0 mutual-import pairs and 0 SCCs of size >= 2. The largest duplicate regions are the already-adjudicated App.tsx destructure residuals. The new candidate family and its exact normalized hash are recorded in `state/evidence/ARCH-HOTSPOT-2026-12-28/planner-measurement.txt`.
