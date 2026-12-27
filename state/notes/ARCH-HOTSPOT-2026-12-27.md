# ARCH-HOTSPOT-2026-12-27 — implementation contract

Board: t_e20082ab
Kind: optional architecture hygiene, planner step 4c
Cooldown: the previous ARCH-HOTSPOT-2026-12-26 card closed before this pass; the 24-hour cooldown has elapsed.

Read first:
- state/evidence/ARCH-HOTSPOT-2026-12-26/gates.log section S3
- tasks/KANBAN.md next-order rows

Contract:
1. Inspect git log --name-only --since='14 days' and run a duplication/entanglement guard census before choosing a hotspot.
2. Re-measure the banked candidates: the ScenarioPanelProps pair, settings.test.tsx versus settings-test-fixture.ts parity drift, the fake-engine bootstrap pair, and the dashed-circle SVG duplication. Do not assume any candidate is still a hotspot.
3. Choose ONE measured FE duplication/entanglement hotspot. Either land a small reviewable fix or file a note with exact file and line evidence. Do not attempt all candidates and do not widen into a refactor.
4. If FE code changes, run npx tsc --noEmit, npx vitest run, and the card-named targeted checks. No cargo workspace sweep and no release-tier sweep. Use scratch worktrees and symlink both node_modules farms if needed; never run pnpm install in a worktree.
5. Load references/reviewer-probe-harness.md before writing any scratch probe.

Acceptance:
- The 14-day churn and candidate pool are re-measured, not recalled.
- Exactly one measured FE hotspot is selected and either fixed in a small diff or documented with exact file and line evidence.
- Any code change has the FE lane-tier gates and a committed evidence record under state/evidence/ARCH-HOTSPOT-2026-12-27/.
- This card's task-state, ROADMAP, and KANBAN records are closed honestly.
- kanban_complete names the actual commit shas and gates.
- If budget is exhausted, a numbered resume recipe is committed and the card blocks with exactly: partial - resume recipe committed.

## Outcome

The fresh census selected the ScenarioPanelProps inert-props pair: an exact 11-line normalized match in `scenario.test.tsx:71-81` and `a11y.test.tsx:82-92` at base `033356544adb5117faaf29e0b68510b49d8ca4d0`. The pair was folded into `scenario-test-fixture.ts` as `scenarioPanelStubProps`; call-site scenarios/active values and all test assertions are unchanged. The settings override, fake-engine bootstrap, and dashed-circle SVG remain banked with exact spans in `state/evidence/ARCH-HOTSPOT-2026-12-27/sites.txt`.

Code commit: `52009046`. Full desktop vitest was 91 files / 799 tests at both base and tip; tsc, ESLint, Prettier, the move proof, and the pre-ledger handoff validator all passed. See `state/evidence/ARCH-HOTSPOT-2026-12-27/gates.log`.
