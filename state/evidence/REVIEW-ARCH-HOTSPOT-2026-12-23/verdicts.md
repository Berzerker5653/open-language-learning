# REVIEW-ARCH-HOTSPOT-2026-12-23 — verdicts

Reviewer: hermes-default (ai-assisted). Date: 2026-12-24.
Board card `t_d2e8cf0e`. Reviewed lane ARCH-HOTSPOT-2026-12-23
(board `t_56668e02`; card-first `f7006978`, code `41fe1970`, ledger
close `b4eda18d`, base `b27bb579`). Third recorded review-debt item.

## OVERALL: AXIS A SPEC PASS + AXIS B STANDARDS PASS — 0 blocking defects, 0 FIX cards, 3 OBS

The fold is exactly what the card asked: the 3x-duplicated
OnboardingProps base fixture folded into one module, verbatim defaults,
per-test explicit overrides, zero assertion edits — every load-bearing
claim re-measured by the reviewer, not read from the lane's tables.

---

## AXIS A — SPEC

### A1 Scope: PASS
`git show --stat 41fe1970`: exactly 4 files — new
`apps/desktop/src/onboarding-fixture.ts` (+47) and the three consumer
tests (−22/−22/−22, +3/+3/+4); +57/−66. Zero product code, zero pack
data, zero engine (`src-tauri`), zero gate-script files. The new module
is a test helper in the exact placement the contract named.

### A2 No leftover local copies: PASS
At HEAD: `grep -rn "const base: OnboardingProps\|const onboarding:
OnboardingProps"` over `apps/desktop/src` test tree → NONE.
`grep -rln "onStartSpeech: () =>"` over `apps/desktop/src` → exactly
one file, `onboarding-fixture.ts`. The no-op-handler core survives
solely inside the factory.

### A3 Parity proof re-run by the reviewer: PASS
Scratch worktree `--detach 41fe1970` with BOTH node_modules symlink
levels; `packages/` + `pnpm-lock.yaml` proven byte-identical
`b27bb579..41fe1970` so the symlinked workspace resolutions are valid.
The committed runner (which only lands at `b4eda18d`) executed from the
HEAD checkout against the worktree's tip sources:
`python3 verify_fixture_parity.py b27bb579` → exit 0 —
`factory defaults: 20 keys`; `PASS` x3; key accounting per file
22 old == 20 defaults + 2 overrides / 20 + 2 / 20 + 3 — line-for-line
identical to the banked `parity-proof.txt`
(`parity-reviewer.txt` in this dir).

### A4 Negative control (reviewer-run): PASS
Second scratch worktree (`wt-archhot-mut`), never the live tree: one
factory default mutated `profileName: "" -> "X"` → proof FAILS all
three consumers, each with the exact diff `old: "" new: "X"`, exit 1
(`parity-negative-control.txt`). `git checkout --` restore, sha256 of
the restored file byte-equal to the pristine worktree copy
(`8587a0054f8f…`), re-proof exit 0. The proof is load-bearing, not
vacuous.

### A5 Zero assertion edits (machine-classified): PASS
`git diff -U0 b27bb579 41fe1970` over the three consumers: +10/−66
lines. Classification pass (regex over
expect/toBe/toEqual/toThrow/toMatch/toHaveLength/toBeTruthy/toContain/
query*/getBy*/fireEvent/screen./vi./it(/test(/describe()): ZERO diff
lines (added or removed) match; every removed line is fixture-literal
content (key: value pairs / const decl / closing brace); every added
line is an import or the factory call. Per-file assertion-token line
counts are invariant base vs tip: 133/133, 83/83, 42/42.

### A6 Guard-census drift claim: PASS (zero drift verified)
The 2026-12-21 committed classifier
(`state/evidence/ARCH-HOTSPOT-2026-12-21/classify_guard_shapes.py`)
re-run verbatim by the reviewer at `41fe1970`: 24 bare return / 3
set-state-then-return / 1 return null / 1 throw, TOTAL 29.
`sha256(reviewer rerun) == sha256(ARCH-HOTSPOT-2026-12-23/
guard-shapes.txt) == sha256(ARCH-HOTSPOT-2026-12-21/guard-shapes.txt)`
= `d81981ee6074e243c576c85eb172765bdf7a5088b71dd581d6f0341870b3bc8f`.
The LEAVE-IT record is not stale; adjudication untouched.

### A7 Residuals recorded with enough detail to act on: PASS, with OBS-3
All three gates.log §3 residuals carry measurements a FIX author can
execute without re-scan: (2) WRITE_COMMANDS pair — exactly 2 declaring
files tree-wide, byte-exact 320-char bodies, harness.tsx verbatim-fold
recipe; (3) childNodes/collectButtons — 659 chars, unified diff in
deep-measure.txt proves every difference is leading whitespace; (4)
the import cycle — SCC edges enumerated line by line, `modalityLabel`
identified as the sole reverse edge with a consumption census (only
`goal-map.tsx` imports it), the move-into-goal-map recipe collapsing
the SCC to a DAG, and the test-import caveat for the FIX author.
Home: notes residual section (d) + gates.log §3(4) + the closed KANBAN
row. **However, no dedicated OPEN board card exists for the import
cycle at review time (board list grep empty)** — recorded here per the
review contract so the next planner pass can stock the card; the note
home carries the measured premise.

---

## AXIS B — STANDARDS

### B1 AGENTS.md / CODING_STANDARDS.md: PASS
Machine gates for the FE lane all re-ran green by the reviewer (B5).
Judgement list: tests assert behavior (fixture moved verbatim —
machine-proven by A3–A5); no engine/language data touched; no persisted
data or pack schema; no privacy surface; commits task-scoped, append-only,
no history rewrite; no out-of-scope additions (A1); no docs claims
beyond measured artifacts (gates.log numbers all reproduced).

### B2 Fixture naming/placement: PASS
`onboarding-fixture.ts` sits in `apps/desktop/src` directly beside
`mine-fixture.ts` and `path-node-fixture.ts` — the exact precedent
family the contract cites; naming matches the `<surface>-fixture.ts`
convention. Exported factory + required-override typing documented in
the module's own header (the tsc-caught Partial-widening fix is
recorded in gates.log §5 and the module docblock — honest placement).

### B3 Commit shape: PASS
Separation: `f7006978` = ledger + evidence only (zero `src/` files);
`41fe1970` = code only (4 `src/` files); `b4eda18d` = evidence +
ledger close. Card-first by author date: 02:16:44 < 02:20:07 <
02:21:52.

### B4 Ledger hygiene: PASS
`state/task-state.json` ARCH-HOTSPOT-2026-12-23: status done, 8/8
evidence entries resolve as EXISTING files at HEAD. ROADMAP read_first:
2/2 existing files. `yaml.safe_load`: `required_for_desktop_1_0:
false` AND the id is present in `execution_scope.optional_tasks`
(pairing verified programmatically). Foreign-line audit: deleted lines
in `f7006978` = 2 (its own `active_task` flip + JSON brace reflow); in
`b4eda18d` = 5 (its own in-progress notes/status/active_task/KANBAN
row replacement) — every deleted line belongs to this card, zero
foreign lines swallowed.

### B5 Gate integrity — reviewer re-ran the battery at 41fe1970: PASS
Base-green-before-edit claim is BANKED (gates.log §4) with the lane's
own self-disclosed `tail -8` caveat, not recalled. Reviewer battery in
the detached scratch worktree (full un-piped logs in this dir):
- `npx tsc --noEmit` (apps/desktop) exit 0 (`tsc-apps-desktop.log`).
  Reviewer's first attempt at the repo root exited 1 printing tsc help
  — there is no root tsconfig; harness shape recorded honestly, apps
  invocation is the project's own `typecheck` script shape.
- `npx vitest run` (apps/desktop) exit 0 — `Test Files 88 passed
  (88)`, `Tests 785 passed (785)` — EXACT match to the lane's counts
  (`vitest-full.log`).
- `npx eslint --max-warnings 0` on the 4 touched files exit 0;
  `npx prettier --check` on the 4 touched files exit 0
  (`eslint-prettier.log`).
- `validate_handoff.py --require-explicit-ledger-records` at HEAD
  (`712e9553`, pre-ceremony) PASSED, 14758 data files, exit 0
  (`validate-at-HEAD-pre-ceremony.log`); re-run green after this
  card's ceremony + close (see verify.log tail).

---

## OBS (non-blocking, no FIX cards)

- **OBS-1** The `41fe1970` commit message embeds a literal `<sha>`
  placeholder where the proof runner's sha should sit
  (`verify_fixture_parity.py <sha> proves`), and the proof runner +
  parity-proof.txt landed only at the close commit `b4eda18d` — the
  "Committed proof" claim is true at close, not at that commit
  instant. Evidence logs are immutable; a dated addendum next time
  this lane is touched is the correct repair, no rewrite.
- **OBS-2** Base baseline vitest was captured through `tail -8` so the
  Test-Files line sits outside the logged window — self-disclosed by
  the lane in gates.log §4 and independently reproduced by the
  reviewer at 88 files / 785 tests at tip.
- **OBS-3** The import-cycle residual (and its two sibling residuals)
  have a measured note home but no OPEN board card yet — recommend
  the next planner pass stock FIX cards from gates.log §3(2)(3)(4)
  (the cycle carries a one-symbol-move recipe; smallest first).

## Defects → FIX cards

None. Found defects: 0. Nothing fixed by this review lane; live tree
was never mutated outside the ledger ceremony for this card.
