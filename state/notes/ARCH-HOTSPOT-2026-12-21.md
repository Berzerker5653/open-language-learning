# ARCH-HOTSPOT-2026-12-21

Architecture hygiene scan (planner step 4c). Board card `t_b0dc2da2`, lane
`lts`, worker profile `default`. Card-first ceremony owned by the worker (the
2026-12-21 planner pass stocked only the `tasks/KANBAN.md` row).

## Contract (worker-executed at base fcd670a7)

Scan first, decide second, per the card body. Raw output banked in
`state/evidence/ARCH-HOTSPOT-2026-12-21/gates.log` + re-runnable
`classify_guard_shapes.py` + `guard-shapes.txt` BEFORE the decision.

1. 14-day churn re-scan: closed-ladder hot files (lib.rs 18, App.tsx 17)
   skipped by lane ownership (SPLIT-RUST-LIBRS-001 / APP-SPLIT-003), pack
   jsonl treated as data. Divergence from planner numbers recorded: App.tsx
   moved 16 -> 17 through SPLIT-D, and the guard in settings-wiring.tsx
   MOVED to app/profile-restore-slice.ts with the restore flow (code
   c22487a2) — so settings-wiring.tsx carries 0 exact-guard sites and the
   t_43be8b79 exclusion is recorded moot.
2. Guard census: 29 exact `if (!inv)` (planner total confirmed), widened to
   33 occurrences with positive-form (`if (inv) {`, onboarding-slice:223/247)
   and fused (`!deps.inv || !deps.profileId`, home-wiring:217/276) variants.
   Shape census (re-runnable script): 24 bare return, 3 set-state-then-return
   (capture-wiring, three different result payloads), 1 return null
   (pack-wiring:88), 1 throw (shadow-wiring:86). `inv: Invoke | null`
   declared in 8 deps interfaces (planner count confirmed).
3. DECISION: **option (b) — measured LEAVE-IT, no code.** Full adjudication
   in gates.log §4. Summary: a throw-helper changes observable behavior at 28
   of 33 sites (null-inv is the *designed* local/serve-unpaired abstention,
   per detectInvoke's own contract) and the suite cannot even witness the
   change; a callback wrapper rewrites ~24 bodies into closures and reorders
   the deliberate setOnboardError-before-guard ordering at
   onboarding-slice:283/:474; a type-predicate wrapper saves zero lines; the
   8 interface declarations are per-module contracts, and unifying them is
   the card's own named scope-creep. The repetition is the TypeScript
   narrowing idiom for a deliberately-nullable engine handle — the shapes
   ARE the behavior. Precedent: 12-19 measured-leave closes.

## Residuals carried to the next pass (filed, not acted)

- onboarding-slice:223/:247 positive-form guards: the real fix is deps-
  injected non-null `inv` (SPLIT ladder territory), not a helper.
- Re-run `classify_guard_shapes.py` next pass: total reaching 0 is the fix;
  total ~29 means the decision to leave it re-affirms.

## Close record

- No code. Lanes gates run at base as a vacuous-green base record: tsc
  exit 0; vitest desktop 88 files / 785 tests passed; zero test files
  touched; eslint/prettier vacuous (no source file in the delivery).
- Ledger: this note + ROADMAP entry (+ optional_tasks pairing) + task-state
  done record + KANBAN.md row closed, in one evidence + ledger commit.
