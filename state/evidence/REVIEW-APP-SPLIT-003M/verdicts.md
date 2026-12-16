# REVIEW-APP-SPLIT-003M — two-axis Pocock review verdicts

Review of APP-SPLIT-003M (board `t_7e3b17cd`, done): code `329f1304`, evidence+ledger `8d74af62`, base `9c0d9f26`.
Reviewer: `hermes-default` (GamingPC lead brain), fresh session, 2026-12-16. Reviewer fixed NO code.
Raw evidence: `verify.log`; independent proof: `reviewer_proof_003M.py` (exit 0, different algorithm than the lane runner).

## VERDICT: APPROVED — AXIS A PASS · AXIS B PASS — zero defects, zero FIX cards

## AXIS A — SPEC (does exactly the card asked, nothing more, nothing less): PASS

A1. **Diff scope = contract scope.** Code commit touches exactly 3 files: M `apps/desktop/src/App.tsx` (3 hunks: import block, deps-bundle insertion, handler-region replacement), A `apps/desktop/src/app/placement-wiring.ts` (203 lines), M `apps/desktop/src/loading-feel.test.tsx` (2 hunks — the superseded source-pin re-pin the doctrine requires in the same commit). No drive-bys. Evidence+ledger commit is the separate 8-file record (3 evidence + notes x2 + task-state + KANBAN + ROADMAP).

A2. **Byte-identity independently RE-DERIVED** with a different algorithm than the lane's runner: both sides read from **git blobs** (the lane runner reads the working tree); region carving via string/comment-aware brace-depth matching with the closer asserted; **strict drop-region classifier** — every module line before the first statement must classify as blank / comment / member of exactly ONE `const {…} = deps;` span (the lane runner blind-drops this region; the strict classifier found nothing hiding there); **per-line exact-indent dedent** asserting `indent(base) − 2 == indent(mod)` AND `base[2:] == mod` byte-for-byte with NO min-common-collapse and NO whitespace-normalization fallback (the lane runner's `ws_equal` fallback was not reused). Result: **3/3 handlers PASS, zero residue** (destructure prettier shape B/B/B; 49/19/28 statement lines exact).

A3. **INTRA-CLUSTER CALL REWRITE census: ZERO pairs** — all three base bodies scanned for calls to the other two family handlers, all module statement lists scanned for `run*(deps` rewrites: nothing found and nothing quoted. The lane's "zero call-rewrite tolerance — no intra-cluster calls" claim is confirmed; the tolerance was NOT silently used. (This is the strictest pure-move contract in the ladder: the rewrite-tolerance question the 003J review recipe warns about does not arise here, and the census proves that rather than trusting the shorthand.)

A4. **Wrappers:** each App.tsx wrapper signature line is byte-identical to the base handler signature; each body is exactly one line byte-equal to `    await runX(placementWiringDeps[, index]);` — no `startswith` slack. Every JSX/openMode call site hits the kept wrappers.

A5. **003J TYPEOF TRAP — correctly handled and proven:** `placementItems` is read in `runOpenPlacement` only via the kept-plain `as typeof placementItems` cast (0 `typeof deps.X` rewrites in the module); the specifier IS destructured; exactly ONE eslint-disable directive exists in the module and sits INSIDE the multi-line destructure block directly above the `placementItems` specifier. **Load-bearing is proven, not asserted:** a full-tree `npx eslint . --max-warnings 0` at the code commit exits 0 — ESLint 10 reports UNUSED disable directives at warn, so an inert or misplaced directive would fail that very gate (position probes not needed).

A6. **State/hooks kept, bundle placement, TDZ:** `useState(` 56→56, `useMemo(` 3→3, `useEffect(` 15→15, `useRef(` 3→3 base→code; every placement state declaration + the `PlacementCoverageNote` JSX + `void openPlacement()` boot-free call sites all STAYS present; `placementWiringDeps` use sites in App.tsx are ONLY the declaration plus the three wrapper bodies (event-driven call sites only — no boot effect reads the bundle; bundle sits directly after the `placementCoverage` useState, the earliest full-scope point per the 003C rule). Module imports carry no react (cannot call hooks).

A7. **Deps accounting exact:** 16 bundle keys == 16 interface keys == union of the three destructure lists, and each handler's destructure equals precisely its body's free dep-name reads.

A8. **Engine-command count accounting re-derived:** `placement_plan` 1→0, `placement_submit` 1→0, `placement_coverage` 1→0 (moved), `practice_task` 5→3 in App.tsx with exactly the 2 moved occurrences in the module — matches the lane claim.

A9. **All quoted numbers re-measured at the commits:** App.tsx 3401 → 3339 (parent of `329f1304` IS `9c0d9f26`); module 203 lines; vitest 88 files / 756 tests; family ranking at the base reproduced EXACTLY from the base blob, per-handler included: placement 96 (49:19:28) > switchLearning 90 (90) > kanji 76 (12:19:17:28) > shadowing 49 (11:20:9:9) > openMode 32 (32) > session-bridge 25 (16:6:2:1). The pick-the-largest-still-pure-move choice is correct. Every sha cited in both commit messages is an ancestor of HEAD (`merge-base --is-ancestor` in verify.log).

A10. **The loading-feel pin (the card's checkpoint question):** the pin went RED at the first checkpoint exactly as the 003K doctrine predicts (it regex-pinned the moved `openPlacement` BODY for `setPlacementLoading(true)/(false)`), and the same commit re-pinned it to wrapper-plus-new-location shape: the wrapper must exist in App.tsx AND delegate to `runOpenPlacement(placementWiringDeps)`, the flag pair is asserted on `runOpenPlacement` in `placement-wiring.ts`, and the JSX label pin (`"Starting…"/"Start placement"`) is kept verbatim. Same strength (arguably stronger: the delegation edge is now pinned too); nothing weakened. The re-pinned test passes at the code commit (targeted vitest 22/22 in a scratch worktree).

## AXIS B — STANDARDS (repo conventions + ledger hygiene): PASS

B1. **Commit hygiene:** implementation (`329f1304`) and evidence+ledger (`8d74af62`) are separate commits with honest completed-tense claims (all gates had actually run at message time; validate_handoff honestly deferred in gates.log to the ledger commit with the output appended by that same commit).

B2. **Ledger records validator-legal:** task-state `APP-SPLIT-003M` = `done`, `attempts: 1`, `updated` ISO date, all three `evidence` paths exist on disk; `active_task` is `null` at the ledger commit; ROADMAP card present with `dependencies: []` and paired in `execution_scope.optional_tasks`; KANBAN done row + parent `APP-SPLIT-001` slice-table row agree with the measured facts (3401→3339, 96-pick, 003J trap, journey coverage). `python3 tools/validate_handoff.py --require-explicit-ledger-records` exit 0 re-run by the reviewer in a clean detached worktree at `8d74af62`.

B3. **Lane gates re-run by the reviewer at the code commit** (scratch worktree at `329f1304` with BOTH `node_modules` symlinks — repo root and `apps/desktop`; `packages/`, `pnpm-lock.yaml` and every FE config file proven drift-free `329f1304..HEAD` first, so the symlinked resolutions are byte-equivalent): tsc RC=0; `eslint . --max-warnings 0` RC=0 (full-tree, stricter than the lane's 3-file run); prettier clean on all three touched files; targeted vitest (re-pinned pin + placement journey) 22/22; full desktop vitest **88 files / 756 tests**, identical to the lane claim and the recorded pre-change baseline. No harness artifacts (`ERR_MODULE_NOT_FOUND`/rc=127) occurred.

B4. **Lane proof reproducibility:** the committed lane runner re-executed at `8d74af62` exits 0; its output is byte-identical to the banked `pure-move-proof.txt` (single header-line difference: the banked run echoed the full 40-char base sha; proof lines themselves identical).

B5. **gates.log honesty on journey coverage — VERIFIED TRUE:** `src/journeys/ru-placement.journey.tsx` genuinely drives all three moved bodies through the live DOM: hub→Placement runs the moved `openPlacement` (asserts `placement_coverage` call + first `practice_task` args), the answer click runs the moved `answerPlacement` (asserts `placement_submit` args + "Correct"), and the two reveal-state continue clicks run the moved `nextPlacement` (repeated pair renders = second fetch; then the finished band "what you know / 2 of 2"). The journey executed green in the reviewer's run.

B6. **No untracked residue from the lane:** every 003M file is committed; the live tree's untracked/dirty paths all belong to sibling lanes (WORD-TIMING-001, ADVERSARIAL-UX, FIX-RU-VOCAB-COVERAGE-001) and were left untouched.

## OBSERVATIONS (no cards)

- **OBS-1** The ROADMAP card's acceptance bullet 1 names "the intra-cluster call rewrite" as ladder-contract boilerplate; this slice used ZERO rewrite tolerance (A3 census). The lane's own records state this correctly everywhere that matters; the ROADMAP bullet is the generic ladder wording, not a claim about this slice.
- **OBS-2** `validate_handoff` reports 7657 data files in the reduced worktree vs the banked 14587 on the full tree — the recorded environment-sensitive counter caveat; exit code + FAIL set are the assertion and both agree (PASSED).
- **OBS-3** The reveal-state continue affordance is labelled "Back to plan" inside the Placement section (it advances rather than exits pre-finish); the journey drives `nextPlacement` through it. Naming nuance predates this slice; noted for a future UX-eyes pass only.

## DISPOSITION

No defects. No FIX cards. `APPROVED` per review-record schema (`approved`, ai-assisted category — qualified-human review remains with the owner per repo policy; this review does not self-certify human sign-off). SIM: this card changed only review evidence under `state/evidence/` — no harness/config/skill/tooling edits; per precedent (003J–003L reviews) no `~/.hermes/sim/lts.md` entry.
