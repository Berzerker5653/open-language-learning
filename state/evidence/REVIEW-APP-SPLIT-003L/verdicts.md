# REVIEW-APP-SPLIT-003L — two-axis Pocock review verdicts

Review of APP-SPLIT-003L (board `t_1642b4a3`, done): code `1aa8113d`, evidence `4adee600`, ledger `05eb3937`, base `95356221`.
Reviewer: `hermes-default` (GamingPC lead brain), fresh session, 2026-12-16. Reviewer fixed NO code.

## VERDICT: APPROVED-WITH-NOTES — AXIS A PASS · AXIS B PASS

One non-blocking defect (F-1, stale comment) routed to `FIX-APP-SPLIT-003L-STALE-CMT-001`; three observations (no cards). Full raw evidence: `verify.log`; independent proof: `reviewer_proof_003L.py` (exit 0).

## AXIS A — SPEC (does exactly the card asked, nothing more, nothing less): PASS

A1. **Diff scope = contract scope.** Code commit touches exactly 2 files (M `apps/desktop/src/App.tsx`, A `apps/desktop/src/app/progress-writing-wiring.ts`); evidence commit exactly the 3-file evidence dir; ledger commit the ledger 4 (+gates.log append). No drive-bys (`--name-status` in verify.log).

A2. **Byte-identity independently RE-DERIVED** with a different algorithm than the lane runner (both sides read from git blobs only; string/comment-aware brace-depth matcher; strict drop-region classifier — every module line before the first statement classifies as blank/comment/member of exactly one `const {…} = deps;`; per-line exact-indent dedent assertion `indent(base) − 2 == indent(mod)` AND `base[2:] == mod` byte-for-byte with NO whitespace-normalization fallback). Result: **4/4 handlers PASS, zero residue** (destructure prettier shapes B/B/A/B). The lane runner's own re-run at `4adee600` exits 0 and its output is byte-identical to the banked `pure-move-proof.txt`.

A3. **INTRA-CLUSTER CALL REWRITE census: ZERO pairs** — all four base bodies scanned for calls to the other three family handlers, all module bodies scanned for `run*(` rewrites: none found, confirming the lane's "no intra-cluster calls, zero call-rewrite tolerance used" claim. Nothing to quote because nothing exists; the tolerance was NOT silently used.

A4. **Wrappers:** each App.tsx wrapper signature line is BYTE-IDENTICAL to the base handler signature; each body is exactly one line equal to the expected delegation (`await runX(progressWritingWiringDeps);`, sync `showWritingHint` delegates WITHOUT await — same call semantics). No `startswith` slack in this check.

A5. **Change census (every +/- line classified):** base→code App.tsx diff = 8 non-equal hunks, 50 added / 110 removed. Every added line classifies as import block / deps bundle / delegation / slice comment / blank; every removed line lies inside the four moved handler regions (incl. their above-signature comment blocks). No behavior-carrying line changed anywhere else. Moved comment blocks above the two documented signatures compare identical modulo dedent(2).

A6. **LOC claims confirmed:** App.tsx 3461 → 3401 (−60) measured from the git blobs; matches commit message, gates.log, task-state, KANBAN row and the runner output. Module measures 237 lines at the commit (gates.log banks 243 — OBS-1).

A7. **At-base family ranking re-measured independently:** lane metric (body lines) reproduces EXACTLY — progress+writing 103 > placement 96 > switchLearning 90 > kanji 76 > shadowing 49 > session-bridge 25. Under a stricter statement-only metric (comment/blank-free) the order also holds (94 > 92 > 88 > 76 > 46 > 25). The pick-the-largest-still-pure-move choice is correct; the honesty note about the first placement carve is consistent with all evidence (nothing of it is in any commit).

A8. **App keeps every hook + all state:** `useState(` 56→56, `useMemo(` 3→3, `useEffect(` 15→15, `useRef(` 3→3 base→code; the module has zero react imports (cannot call hooks); deps bundle carries exactly 27 specifiers as claimed; all kept-state/bundle/JSX STAYS present.

A9. **TDZ (003C):** every call site of the four handlers at the code commit is event-driven (JSX `onClick`/`onSubmit`/`onHint`, or `void openWriting();` inside the `openMode()` switch); no mount/boot effect reads `progressWritingWiringDeps`.

A10. **003J typeof trap correctly ABSENT:** zero `eslint-disable` directives and zero `typeof deps.X` rewrites in the module.

## AXIS B — STANDARDS (conventions + ledger hygiene): PASS

B1. Commit hygiene: implementation (`refactor(desktop)`) / evidence / ledger separation honored; explicit-path staging (lane's comment records the pre-push `--name-status` audit; matches observed trees); no completed-tense-before-execution violation — the validate_handoff output was appended to gates.log BY the ledger commit exactly as the rule requires.

B2. Task-state entry shape correct (`status/attempts/updated/notes/evidence`), the three evidence paths exist by exact name.

B3. KANBAN.md done row and the parent slice table row (`state/notes/APP-SPLIT-001.md`) agree with every measured fact (module path, −60 delta, zero-tolerance note, runner-up ranking).

B4. ROADMAP card present (`tasks/ROADMAP.yaml` `APP-SPLIT-003L`, acceptance bullets match the shipped surface).

B5. **validate_handoff `--require-explicit-ledger-records` re-ran PASS (exit 0)** in a clean detached worktree at `05eb3937`. The file-count printed (7610) differs from the lane's banked 14543 — recorded environment-sensitive counter caveat; exit code + zero-FAIL set are the assertion, identical outcomes.

B6. **Reviewer gate battery re-ran at `05eb3937`** (worktree with both node_modules symlinked): `npx tsc --noEmit` exit 0; `eslint --max-warnings 0` exit 0; `prettier --check` clean; full desktop `vitest run` **88 files / 756 tests passed** — identical to every lane claim. The journeys that drive the moved surface (progress / free-writing / pack-install) are in the green 756.

B7. **No untracked residue left by the lane** (evidence dir fully committed; the sibling WIP seen in the live tree at review start belongs to other cards and was left untouched per protocol).

B8. CODING_STANDARDS §B judgement calls: no behavior change to test; nothing in the diff asserts implementation trivia; no privacy/pack/accessibility surfaces touched (frontend wiring move only); lane-tier gate scope correct.

## FINDINGS

**F-1 (minor, non-blocking) → `FIX-APP-SPLIT-003L-STALE-CMT-001`:** the carve moved `runOpenProgress`'s above-signature comment block verbatim (byte-identity requires the move), leaving module lines 67–71 — a `// APP-SPLIT-003B: … bodies live in ./app/settings-wiring … App() passes settingsWiringDeps at each call site below.` — inside `progress-writing-wiring.ts`, where both statements are false (this is not settings-wiring; there is no call site below). Zero behavior impact; misleading to the next reader. Fix = replace the block with a correct 003L-appropriate comment (or delete it; the file header already documents the slice).

## OBSERVATIONS (no cards)

- **OBS-1** `gates.log` banks "Module: 243 lines" but the shipped module measures 237 — pre-prettier carve-emission count survived into the evidence file. Evidence-file drift only; do NOT rewrite banked history. Future lanes: measure the module AFTER prettier.
- **OBS-2** The KANBAN planner line attributes "App.tsx 3521 → 3461" to 003K's close; 003K's code commit `989c8493` landed 3521→**3477**, and 3461 is the re-measurement at `25bad570` after the later `da72d903`/`ebd8beed` lanes trimmed App.tsx. The parent slice table itself is accurate. Planner-summary looseness, outside this lane.
- **OBS-3** `WritingScaffold` is structurally mirrored in the module (App keeps its inline `useState` type). tsc enforces compatibility; acceptable per slice precedent — revisit if the scaffold shape ever grows.
