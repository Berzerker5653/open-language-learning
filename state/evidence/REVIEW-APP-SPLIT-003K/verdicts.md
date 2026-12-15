# REVIEW-APP-SPLIT-003K — two-axis verdicts (Pocock SPEC + STANDARDS)

Subject: APP-SPLIT-003K settings/audio-device wiring slice — the eleventh measured
pure-move slice of the APP-SPLIT-001 residual. Code `989c8493`, evidence `7165d911`,
ledger `2affb96a`; lane proof base `f55b2739`; App.tsx 3521 -> 3477; board t_3d33d149.
Reviewer: hermes-default (AI-assisted). Date: 2026-12-15.
Method: byte-identity AUDITED (independently re-derived with a reviewer-written proof
that is a different algorithm — strict drop-region classifier + per-line exact-indent
dedent with the indent asserted + difflib residue dumps; see `reviewer_proof_003K.py`
and `verify.log` beside this file), lane-tier gates re-run unpiped at HEAD, every
load-bearing lane claim measured rather than read.

## OUTCOME: approved (both axes PASS; zero defects; no FIX cards; OBS notes below)

## AXIS A — SPEC: PASS

1. **Diff scope = contract scope.** The code commit touches exactly three files:
   App.tsx (import prune x2, run-function imports +1, one deps-bundle comment block,
   14 handlers -> 14 one-line delegations), the new `apps/desktop/src/app/settings-audio-wiring.ts`
   (278 lines, 14 run functions behind `SettingsAudioWiringDeps`), and
   `loading-feel.test.tsx` (the required moved-surface re-pin). No drive-by refactors,
   no out-of-scope additions (git show --stat 989c8493).
2. **Hooks + state slots: no omissions.** An inventory sweep of every
   useState/useRef/useMemo/useCallback/function declaration in App.tsx
   (f55b2739 vs now) shows **zero lost, zero gained** bindings — App.tsx keeps every
   hook, all settings/microphone/output state, `saveSetting`, `markSettingsSaved`,
   `primeSettingsReads`, and the inline `pickMicrophoneSetting` (body byte-unchanged,
   reviewer-diffed). All 14 wrappers are single-statement delegations
   `await runX(settingsAudioWiringDeps, ...)` with argument mapping re-derived from
   the ORIGINAL signatures (Section 3 of verify.log).
3. **Family choice follows measurement, not the stale note.** The reviewer
   re-measured every ranked family at the lane's own base f55b2739 with the lane's
   metric AND a stricter statements-only metric: settings/audio-device 113 (107 stmt)
   > progress+writing 103 (94) > placement 96 (92) > pack/catalog 88 (86) > kanji 76
   (76) > shadowing 49 (46) > openMode 32 (32). The lane's per-family numbers
   reproduce exactly; settings/audio-device wins under BOTH metrics. The planner's
   carried numbers (progress+writing 111 winner) were correctly re-ranked, not reused.
4. **Byte-identity AUDITED, not re-run.** Independent reviewer proof
   (`reviewer_proof_003K.py`, different algorithm on all four load-bearing steps —
   region-local lexical tokenizing with relative-depth closers, strict drop-region
   classifier, per-line exact-indent dedent-2 assertion, derived keeps-check):
   **14/14 handlers exact on all 108 moved lines**, per-handler line counts identical
   to the lane's banked table (17/11/13/10/12/9/13/1/5/1/1/5/5/5). Every line before
   the first moved statement classifies as blank or a single `const {…} = deps;`
   destructure in one of the three known prettier shapes (A x12, B x1 openSettings,
   C x1 loadProfilePrefs — the third shape the lane log describes fired for real and
   the classifier handled it). Zero residue; the tolerance set was never needed beyond
   the sanctioned dedent + destructure-drop.
5. **Intra-cluster call rewrites: zero, verified.** The reviewer scanned all 14 base
   bodies for calls to any of the 15 family members: ZERO sites, so zero old->new
   rewrite pairs exist to quote — mechanically confirmed because once the siblings
   moved, none of them actually called each other (openSettings' `primeSettingsReads()`
   and primeSettingsReads' own `refreshMicrophones()/refreshOutputs()` reference
   App-owned functions that stayed, so they correctly stayed unwritten).
6. **Hand-audit (openSettings)** — line-by-line quote of old App.tsx body (12 lines)
   vs runOpenSettings at settings-audio-wiring.ts:142-166 with the block destructure
   of exactly the body's 8 free identifiers is in verify.log Section 2: every line =
   old minus exactly 2 spaces.
7. **pickMicrophoneSetting exclusion measured, not assumed.** Reviewer recomputed the
   joined form (97 chars, 99 at module indent — reproduces the lane's number) and ran
   the project's own prettier against the exact byte-identity dedent candidate:
   prettier JOINS the call (diff in verify.log Section 5) => no prettier-stable
   byte-identical dedent exists; inline is the only contract-preserving option.
   `pickMicrophoneSetting` body is byte-unchanged in App.tsx and pin-tested there.
8. **The 38-line loading-feel.test.tsx touch is the required re-pin, not a weakened
   pin.** Pin 1 ("openSettings primes with settingsLoading and finally clears it"):
   keeps BOTH `setSettingsLoading(true)`/`(false)` assertions at the body's new
   location AND adds the wrapper-delegation assertion — strictly stronger. Pin 2
   ("the six Settings setters mark a saved tick on success"): keeps pickMicrophone-
   Setting's inline pin untouched, adds wrapper-delegation assertions for the four
   moved setters, and asserts the routing invariant at each body's new location with
   `toContain("saveSetting<")` — a STRICTER substring than the previous
   `toContain("saveSetting")`. Six setters still covered, nothing deleted, nothing
   weakened. Both tests re-run at HEAD by name (verify.log Section 6) and pass.

## AXIS B — STANDARDS: PASS

1. **Trio hygiene.** code 989c8493 (apps/ only), evidence 7165d911 (only
   state/evidence/APP-SPLIT-003K/), ledger 2affb96a (task-state + KANBAN row +
   parent slice table) — path-clean separation. The task-state evidence paths
   (`gates.log`, `pure-move-proof.txt`) exist by exact name; the ledger notes carry
   code/evidence shas; the KANBAN 003 row and the parent table row exist and agree
   with the measured facts (113 ranking, 14 handlers, 3521->3477, board t_3d33d149).
2. **Commit-message honesty.** Every gate the code message asserts is in gates.log
   AND was re-run independently by the reviewer at HEAD (HEAD touches no
   apps/desktop path since 989c8493): tsc RC=0, eslint RC=0 (0 errors),
   prettier --check RC=0, vitest **87 files / 747 tests RC=0** — identical counts,
   LOC claim reproduced by wc. No unrun gate is claimed.
3. **003J type-only-deps trap correctly absent.** The slice ships ZERO eslint-disable
   directives (module + App diff greps: none) because no dep is read only in a type
   position, and no `typeof deps.X` rewrite exists. The 003J placement rule could not
   be violated because the directive was never needed — verified empirically by the
   clean eslint re-run.
4. **Re-pin in the same commit** — loading-feel.test.tsx is part of 989c8493 itself
   (not a follow-up), as the doctrine requires.
5. **Logs unpiped.** gates.log records each command with explicit exit codes; no
   `| tail` anywhere; the proof runner invocation is recorded with `exit 0` and its
   full output banked beside it (pure-move-proof.txt). The journey-coverage statement
   is honest and real: src/journeys/settings-prime.journey.tsx clicks Settings, drives
   runOpenSettings -> primeSettingsReads -> the moved device-refresh bodies, and
   asserts the partial-failure alert + the rendered device selects; it re-ran green at
   HEAD by name. (The vitest NAMES requirement: the default dot reporter hides names
   even for the lane, so the reviewer's named verbose re-run supplies the evidence —
   see OBS-3.)
6. **003C TDZ placement re-derived.** Bundle at App.tsx:1205: every state/ref dep is
   declared above it; the only below-bundle deps (`applyPlan`@318 hoisted function;
   `primeSettingsReads`@1259, `saveSetting`@1288 hoisted functions) are function
   declarations, initialized before the object literal executes. The 16
   `settingsAudioWiringDeps` mentions are the bundle + the 14 wrappers + the comment;
   none inside useEffect/useMemo/useCallback wiring — no boot-path read.
7. **Import pruning correct and safe.** `listMicrophones`/`listOutputs`/`after` are
   gone from App.tsx (zero references; module imports them itself) while `after`
   survives untouched in the independent `export { … } from "./app/primitives"`
   re-export block, so sibling importers keep working.

## OBSERVATIONS (non-blocking, no FIX cards — planner judgment if desired)

- **OBS-1** The lane's asserted "independent shell+awk cross-check (14/14, zero
  diffs)" has no archived implementation, so that secondary assertion is not
  reproducible from the archive. Non-blocking: the card's cross-check contract is
  fully met by the reviewer's archived independent pass (this directory's
  `reviewer_proof_003K.py`, exit 0). Future lanes: bank the cross-checker script.
- **OBS-2** Ledger commit 2affb96a removed the trailing newline at EOF of
  state/task-state.json ("\ No newline at end of file"). JSON-identical, validator
  green, purely cosmetic — same class as the 003J review's OBS-1.
- **OBS-3** gates.log's vitest block carries summary counts only (the default dot
  reporter prints no test names even for the lane). The moved-surface test NAMES
  required by the contract are established by this review's verbose re-run
  (verify.log Section 6), but a future lane can satisfy the doctrine directly with
  `--reporter=verbose` (or a `-t` narrowed run) in its own checkpoint log.

## Files in this evidence set

- `verdicts.md` — this file (AXIS A / AXIS B, outcome).
- `verify.log` — claim surface, independent proof output, hand-audit quote,
  ranking re-measurement, prettier probe, unpiped gate re-runs with RCs,
  validate_handoff re-run, inventory sweep.
- `reviewer_proof_003K.py` — the reviewer's independent proof (reproducible:
  `python3 state/evidence/REVIEW-APP-SPLIT-003K/reviewer_proof_003K.py f55b2739`).
- `review-record.jsonl` — schema-valid record (schemas/v0.2/review-record.schema.json,
  reviewer_category `ai-assisted`).

No code was fixed by the reviewer (none needed). No publish, no tag, no ledger flip
(review-card close stays with the planner per the 003J precedent).
