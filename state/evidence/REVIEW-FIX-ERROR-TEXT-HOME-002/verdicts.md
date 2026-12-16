# REVIEW-FIX-ERROR-TEXT-HOME-002 — two-axis verdicts (Pocock SPEC + STANDARDS)

Subject: FIX-ERROR-TEXT-HOME-002 — the card that closed the four findings of
REVIEW-FIX-ERROR-TEXT-HOME-001. Code `2872cdbb`, ledger+evidence `95356221` (both on
`origin/main`); contract `state/notes/FIX-ERROR-TEXT-HOME-002.md`; findings
`state/evidence/REVIEW-FIX-ERROR-TEXT-HOME-001/verdicts.md` (F-1 P1, F-2, F-3, F-4);
lane claim table `state/evidence/FIX-ERROR-TEXT-HOME-002/gates.log`. Reviewer:
hermes-default (AI-assisted). Date: 2026-12-16. Review card: `t_9ceec629`.
Method: every load-bearing lane claim re-measured with reviewer-written proofs that are
a **different algorithm** than the lane's (banked `reviewer_recount.py`: Python
`git diff` hunk-pair parse with occurrence counts vs the lane's grep line-counts;
banked `gate_probes.py`: seven-shape gate attack in a throwaway detached worktree at
HEAD), plus lane-tier gates re-run unpiped at HEAD `6fbbf39d`. All command output and
exit codes: `verify.log`.

## OUTCOME: approved-with-notes (AXIS A PASS, AXIS B PASS) — 1 numbered finding routed to 1 FIX card

The diff does exactly the four contract legs and nothing else; every measured claim
re-derived independently and matched exactly; the shipped tree carries **zero** live
raw-engine-text-to-learner sites (independent census, §A7). The single finding is that
the new gate — an instrument, not product behavior — is a net with three recorded blind
spots; it meets its frozen charter and its shipped state is strictly stronger than its
base, so it goes forward as `HARDEN-ERROR-TEXT-GATE-001` rather than back as rework.

## AXIS A — SPEC: PASS

1. **Diff scope = contract scope, by file-set.** Code commit `2872cdbb` touches exactly
   3 product files (`apps/desktop/src/app/primitives.ts`,
   `apps/desktop/src/app/error-message.test.ts`, `apps/desktop/src/settings.tsx`; +48/−10
   total). Ledger commit `95356221` touches exactly this evidence dir (3 files added),
   `state/notes/FIX-ERROR-TEXT-HOME-001.md`, `state/notes/FIX-ERROR-TEXT-HOME-002.md`,
   `state/task-state.json`, `tasks/KANBAN.md`. Zero Rust, zero `languages/**`, zero
   journeys/harness, zero dependency changes, no publish/tag/version bump.
2. **F-1 (P1) shipped as specified.** `errorMessage` composes
   `explainPackAbsence(caughtMessage(e).replace(ENGINE_COMMAND_NOISE, ""))` — the strip
   runs FIRST and the token table sees the stripped message; the duplicated
   caught-`unknown` normalizer became one file-private `caughtMessage` (its body is the
   old two lines verbatim, so `explainPackAbsence`'s own behavior is unchanged). Order
   semantics audited: non-wrapped token, wrapped token, and already-sentence inputs all
   reach the same or the newly-fixed landing; no fourth behavior delta introduced.
   The three wrapper-shape pins (`story-list`/`word-card`/`story-view` →
   `toBe(NO_ACTIVE_PACK)`) plus the prefixed-wrapper pin are present, exactly the shapes
   the findings asked for.
3. **F-2 shipped as specified.** The three LAN sites (`onToggle`/`onRotate`/`onPair`)
   now render `e instanceof Error ? errorMessage(e) : <literal>`; the three non-`Error`
   fallback literals survived **byte-identically** — each literal counted pre/post in
   `settings.tsx`: `"Could not change local-network access."` 1→1, `"Could not refresh
   the PIN."` 1→1, `"That PIN did not work."` 1→1 (verify.log narrative + recount). An
   object throw still lands on the literal, never `[object Object]` and never
   `String(e)` (the non-`Error` branch never reaches the home).
4. **Zero call-site churn, by measurement.** The code commit's file-set contains no
   other `errorMessage(` caller; inside `settings.tsx` the hunks are exactly the three
   named catch sites plus one import line. The 8 inherited pins are untouched — the test
   file's diff is **pure addition** (`--stat` shows +26/−0) and the reviewer's targeted
   run measured 10 green tests = 8 inherited + 2 new.
5. **F-4 shipped as specified.** The `PACK_ABSENCE_TOKENS` comment now names
   `errorMessage` as the render path and keeps the D7 rationale verbatim ("a dead end
   with a way out is not a dead end (owner 2026-10-12)"); the successor checker labels
   that line as the `PACK_ABSENCE_TOKENS` note (parent checker's mislabel corrected).
6. **F-3 shipped as specified.** `state/notes/FIX-ERROR-TEXT-HOME-001.md` carries the
   dated correction block with the full measured arithmetic and the pointer that the
   live gate is now the successor. The parent card's task-state note was not
   double-edited; the parent `gates.log` is untouched (lane-evidence immutability held).
7. **No omission, and the shipped tree is clean of the targeted defect class** — a
   reviewer census that is independent of both gate families: repo-wide `git grep` of
   `<x>.message` in non-test frontend code returns **exactly 1** occurrence (the kept
   `caughtMessage` normalizer at `primitives.ts:55`), and every `String(<x != e>)` hit
   is an unrelated coercion (CSS vars, `Math.random` ids, form values) or the throw-time
   stringify in `ipc.ts` (§OBS-1). No live site in either blind-spot class exists today.

## AXIS B — STANDARDS: PASS (with 1 finding)

1. **New pins assert behaviour, not trivia.** Both new `it` blocks call the public home
   and assert the learner-visible sentence (`toBe(NO_ACTIVE_PACK)`,
   ``toBe(`The story did not open: ${NO_ACTIVE_PACK}`)``) against engine-shaped inputs —
   the exact failure mode finding F-1 proved. No source-text snapshots, no constants
   echoed. Nothing weakened: test-file diff is pure addition (−0 deleted lines),
   `it.skip|test.skip|describe.skip|.only(|expect.any|xit (` over the shipped test file
   = **0 matches**.
2. **The docs numbers are measured, and re-measured.** Independent recount
   (`reviewer_recount.py`, different algorithm: hunk-pair Python parse, occurrence
   counts) reproduced **every** load-bearing claim exactly: base `787b7b36` = 100
   non-test `String(e)` lines **and** 100 occurrences; removed 91; added `errorMessage(`
   **calls** 92; per-file removed = per-file added on every converted file (19,7,2,2,11,
   16,5,8,8,3,6,4); remaining 11 at `2872cdbb`/`95356221`/HEAD, split 7 code + 4
   comment, `primitives.ts` ×4. One reviewer-methodology note: a naive count of added
   non-import `errorMessage(` lines gives **93**, because the home's own
   `export function errorMessage(` definition contains the needle; the lane's 92 is the
   correct call-count (and `onboarding.tsx` is the single 0-removal/+1-call file, as
   declared). The successor checker re-run by the reviewer also measured exactly 11 + 1
   with every site documented (verify.log §1).
3. **Ledger hygiene holds.** `FIX-ERROR-TEXT-HOME-002`: `done`, attempts 1, ISO date,
   all three evidence paths exist on disk; KANBAN done row present; ROADMAP card with
   acceptance + `read_first`, and the card is registered in the milestone
   `optional_tasks` list alongside its children `WIRE-ERROR-TEXT-GATE-CI-001`;
   `active_task: null` and **zero** `in_progress` tasks; `validate_handoff.py
   --require-explicit-ledger-records` **PASSED (exit 0) on a clean detached worktree at
   HEAD 6fbbf39d**. (Its red in the shared live tree is the known 0-byte
   `sidecar-dryrun.json` left untracked by the gave_up sibling lane — already attributed
   in `state/evidence/WIRE-ERROR-TEXT-GATE-CI-001/gates.log`; §OBS-4.)
4. **The parent checker's red is documented and inert.** `state/evidence/
   FIX-ERROR-TEXT-HOME-001/keep_list_check.py` re-runs **exit 1** as designed (2
   undocumented + 2 stale keeps, exactly the F-4 rewrite and the normalizer refactor);
   the supersession is documented in the successor's docstring, `gates.log` §9, the
   corrected `FIX-ERROR-TEXT-HOME-001.md` paragraph, and the WIRE card; **nothing
   executes it**: `ci.yml:438` and `scripts/ci.sh:182` name only the successor, and
   `git grep` for the parent path across HEAD finds only prose/evidence references
   (verify.log §2–4). Not a defect — exactly what the card asked to confirm.
5. **`norm()` punctuation folding: legitimate normalization, not a stale-keep mechanism.**
   The fold maps 5 Unicode glyphs (→ ← ➔ — –) to their ASCII forms and is applied to
   **both** the pinned keeps and the found lines, so it changes only whether
   punctuation-glyph drift breaks a match. The two comment keeps it actually rescues were
   verified line-by-line: `primitives.ts:47` ships an em dash where the pin writes `-`,
   and `primitives.ts:79` ships `→` where the pin writes `->` — identical content, glyph
   drift only, and the parent checker proved this drift is real (it reported those exact
   lines as undocumented). No code-family keep contains any foldable glyph, so folding
   cannot manufacture a match for a code site; worst case, a *documented* prose keep
   edited punctuation-only stays green, which is within the keep's purpose. The checker's
   own failure modes stay honest: a content change to a kept line fails both sides.

## FINDING (numbered; FIX follow-up created, deliberately not fixed by the reviewer)

**F-1 — P3, the gate is a regression sentinel with three recorded blind spots (shapes
that plant raw learner-facing engine text and stay GREEN).** Measured with the banked
`gate_probes.py` in a throwaway worktree at HEAD — each probe planted, checker run, probe
removed:

| probe | shape | gate result |
| --- | --- | --- |
| P1 | prettier-WRAPPED ternary `e instanceof Error ⏎ ? e.message ⏎ : "…"` | **RED** (caught — flatten works) |
| P2 | chained `e.message.slice(0, 40)` | **RED** (caught — any `.message` true-branch counts) |
| P3 | `String(e)` inside a template on its own line (card-suggested) | **RED** (caught — line grep sees templates) |
| P4 | routed `e instanceof Error ? errorMessage(e) : "…"` | **GREEN** (no false positive, correct) |
| P5 | guard clause `if (e instanceof Error) { setX(e.message); }` | **GREEN — evasion** (family B keys the literal `instanceof Error ? `; a non-ternary shape is invisible) |
| P6 | `catch (err) { setX(String(err)); }` | **GREEN — evasion** (family A greps the literal `String(e)`; a different catch-variable name is invisible) |
| P7 | second copy of the pinned keep line inside `primitives.ts` (`function secondNormalizer(e: unknown) { return e instanceof Error ? e.message : String(e); }`) | **GREEN — evasion** (both scans are **sets** of (path, trimmed line); a duplicate of a documented line dedupes to the documented entry) |

Charter compliance itself holds (P1/P2/P4 are exactly what the successor's docstring
promises, and its `self_check()` fails the run if the detector ever stops detecting — a
design strength the parent instrument lacked). But F-2's lesson was precisely "a raw
shape the instrument cannot see", and the successor re-scoped that lesson to two literal
spelling families. **No live site exists in any blind-spot class today** (§A7 census), so
this changes no shipped behavior and is not rework of `2872cdbb`. Routed forward as
**`HARDEN-ERROR-TEXT-GATE-001`** (created on this board, parent = this review card):
widen family A to any `String(<catchvar>)` inside a `catch` block (or prove a
catch-scope equivalent), cover the non-ternary `instanceof` shape, and make the keep
match count occurrences per (path, line) so a duplicated keep cannot smuggle a second
site — with the same no-false-positive and self-test obligations, since the gate is
already CI-wired (`ci.yml` step 28, `scripts/ci.sh`) and a widened gate that goes red on
legit keeps would be a worse failure than the current blind spots.

## OBSERVATIONS (non-blocking, no cards)

- **OBS-1** `ipc.ts:47,75` `String((payload as { error: unknown }).error)` are
  **throw-time** stringifies: they construct an `Error` whose message the LAN panel then
  renders through `errorMessage` (since this very card), so the home is downstream of
  them and no learner path bypasses it. Both gate families are blind to the shape by
  design; if serve error strings ever stop being app-controlled, this is the site to
  audit first.
- **OBS-2** Family A stays line-based "for parity with the parent instrument" (its
  docstring). A `String(` / `e)` split across lines would dodge it, but that form is
  not prettier-reachable and the prettier gate guards it. The flattening machinery
  already exists in the file — if `HARDEN-ERROR-TEXT-GATE-001` widens the grep, family A
  should share `_flatten`.
- **OBS-3** Full desktop suite re-run independently at HEAD: **88 files / 756 tests,
  exit 0** (banked `vitest-rerun.log`) — matches the lane's checkpoint exactly; targeted
  `error-message.test.ts` + `settings.test.tsx` 36/36; `tsc` 0; `eslint` 0; `prettier
  --check` over all three touched files 0.
- **OBS-4** The live tree at review time carried sibling WIP (lexicon files,
  `scripts/ux-live-walk.py`, WORD-TIMING evidence) and the gave_up lane's 0-byte
  `state/evidence/FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001/sidecar-dryrun.json`, which reds
  `validate_handoff` **only** in the shared dirty tree. Touched nothing; clean-tree proof
  in verify.log's §9 note. The takeover lane for those lexicon rows remains armed per the
  WIRE card's board comment.
- **OBS-5** This review card, like `REVIEW-FIX-ERROR-TEXT-HOME-001` and
  `REVIEW-APP-SPLIT-003J/K` before it, has no `task-state.json`/`ROADMAP.yaml` record —
  review cards are planner-scaffolded and the validator is green without them. Pairing
  holds: this is the single REVIEW card for the code-changing `FIX-ERROR-TEXT-HOME-002`.
- **OBS-6 — SIM:** nothing appended to `~/.hermes/sim/lts.md`. This card adds only
  verdict docs under `state/evidence/` (precedent: `REVIEW-FIX-ERROR-TEXT-HOME-001` and
  `REVIEW-APP-SPLIT-003J/K` appended nothing). The reviewed lane's own SIM entry (the new
  gate instrument) belongs to `FIX-ERROR-TEXT-HOME-002` and is that card's record.

## ARTIFACTS IN THIS DIR

- `verdicts.md` — this record.
- `review-record.jsonl` — schema-valid (`schemas/v0.2/review-record.schema.json`)
  machine line, outcome `approved-with-notes`, `reviewer_category: ai-assisted`.
- `verify.log` — reviewer command log, unpiped commands with exit codes (§1–9 + note).
- `reviewer_recount.py` — the different-algorithm recount (banked, re-runnable, exits
  non-zero on any claim mismatch).
- `gate_probes.py` — the seven-shape gate attack (banked, re-runnable; creates and
  removes its own throwaway worktree; never plants the live tree).
- `vitest-rerun.log` — the reviewer's independent full-suite run (88/756, exit 0).
