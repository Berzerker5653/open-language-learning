# REVIEW-FIX-ERROR-TEXT-HOME-001 — two-axis verdicts (Pocock SPEC + STANDARDS)

Subject: FIX-ERROR-TEXT-HOME-001 — canonical `errorMessage(e, context?)` home in
`apps/desktop/src/app/primitives.ts`, raw engine text killed at the learner surface.
Code `da72d903`, ledger-open `787b7b36`, evidence+close `60d00636`; contract
`state/notes/FIX-ERROR-TEXT-HOME-001.md`; board `t_a5157768`. Reviewer:
hermes-default (AI-assisted). Date: 2026-12-15. Review card: `t_e0125d0e`.
Method: every load-bearing lane claim re-measured with a reviewer-written proof that is a
**different algorithm** than the lane's (hunk-pair copy folding with render-expression
canonicalization — `reviewer_proof_error_copy.py`; engine-path census
`f1_wrapper_census.py`; shipped-rule trace `f1_token_hole_trace.js`), plus lane-tier
gates re-run unpiped at HEAD. All command output and exit codes: `verify.log`.

## OUTCOME: approved (AXIS A PASS, AXIS B PASS) — 4 numbered findings routed to 2 proposed FIX cards; F-1 is learner-visible and should run next

No defect makes the shipped state worse than its base: the diff strictly reduces raw
engine text on the learner surface, is gate-green under independent re-runs, and matches
its frozen contract. The findings are gaps the contract's own measurement instrument and
frozen composition could not see, so they go forward as FIX cards rather than back as
rework.

## AXIS A — SPEC: PASS

1. **Diff scope = contract scope.** The code commit touches exactly 15 files, all under
   `apps/desktop/src` (14 converted sites + the new test file); across the whole lane
   range `787b7b36^..60d00636` the grep for `\.rs$|^languages/|journeys/|harness\.tsx`
   matches **zero** files (verify.log §2–3) — acceptance criterion 3 (zero Rust, no
   pack/harness/journeys) holds by measurement. The one voluntary extra,
   `onboarding.tsx:810`'s `err.message` render, is named in the contract's own last
   section, so it is declared scope, not drift. No other additions: the App.tsx import
   reorder (`EMPTY_PLAN` moved, `errorMessage` added) is the import block the lane had to
   touch anyway.
2. **The helper is the frozen design.** `errorMessage(e: unknown, context?: string)` in
   `primitives.ts` next to `explainPackAbsence`, composing
   `explainPackAbsence → ENGINE_COMMAND_NOISE strip → context prefix`, with
   `ENGINE_COMMAND_NOISE = /^[a-z][a-z0-9]*(?:-[a-z0-9]+)+ failed:\s*/`. The one text
   difference from the contract's quoted regex is `\s*` for the literal space — required
   to preserve byte-identity at the site whose rule moved into the home
   (`pack-wiring.ts` had `replace(/^install-catalog-pack failed:\s*/, "")`, contract
   bucket 6), and pinned by the multi-space case in the new test.
3. **Nothing less: the sweep is complete against its own measure.** Base tree measured
   independently (`git grep 'String(e)' da72d903^` minus tests/journeys) = **100** lines;
   HEAD = **11**, and `keep_list_check.py` PASSes 11/11 with per-line reasons
   (reviewer re-run, verify.log §4–5). Routing completeness proved a second way: the
   per-file count of removed `String(e)` occurrences equals the per-file count of added
   `errorMessage(` calls in **every** file (19/7/2/2/11/16/5/8/8/3/6/4 = 91), so no site
   was dropped or silently merged (verify.log §6).
4. **Learner copy byte-identity AUDITED, not re-run.** Reviewer proof
   (`reviewer_proof_error_copy.py`, different algorithm: parse the diff into removed/added
   hunk runs, collapse whitespace, canonicalize every render expression —
   `String(e)`, `errorMessage(e)`, `errorMessage(e, "P")`, the old
   `e instanceof Error ? e.message : String(e)` — to one placeholder, then require string
   equality): **86 of 95 hunk pairs fold to identical copy**; the 9 residues are each
   classified in verify.log §7–8 (4 import-list lines, 1 prettier wrap with a trailing
   comma, the new test file, the home + its comments, the pack-wiring rule move, the
   settings-wiring dynamic-`label` prefix, the onboarding `err.message` conversion).
   **Zero unexplained copy change.**
5. **Behaviour deltas are exactly the declared three.** Traced through the shipped rules
   read out of the source (`f1_token_hole_trace.js`): kebab command ids cut
   (`story-list failed: no such unit` → `no such unit`), prose roots kept
   (`fetch failed: connection reset` unchanged), the media-missing chain un-buried
   (`speech-audio failed: media-asset-missing: …` → `isMediaMissing` true,
   `audioFailureMessage` = the engine sentence — verified against
   `speech-readiness.tsx:18-33`, which splits at the *first* `": "`, exactly the defect
   the strip repairs), and the bare pack-absence token translated on non-IPC paths. No
   fourth delta found.
6. **Contract-scope hole recorded, not charged to the diff** — see F-2: three
   learner-facing raw renders of the *shape the lane did convert elsewhere* remain in
   `settings.tsx`, invisible to the contract's `String(e)` instrument.

## AXIS B — STANDARDS: PASS (with findings)

1. **Tests assert behaviour, not trivia.** 8 pins (`grep -c '  it('` = 8) at the helper's
   boundary: Error vs non-`Error` throws (`"boom"`, `undefined`), prefix composition in
   one spelling, token→sentence, kebab strip incl. multi-space, prose roots *kept*, the
   media-missing chain asserted end-to-end through `isMediaMissing`/`audioFailureMessage`
   (not just the strip), and "prefix a sanitized message, not the engine internals". No
   source-text snapshots, no constants echoed. The lane introduced **zero** skips/only:
   grep for `it.skip|test.skip|describe.skip|.only(|expect.any|xit (` on the added lines =
   no matches (verify.log §13b). No pre-existing test file is touched by the code commit
   (verify.log §16), which is what "no test expectation needed editing" claims — true.
2. **Gates re-ran green at HEAD, nothing weakened.** Reviewer-run: `tsc --noEmit` RC 0;
   `vitest run` RC 0 at **88 files / 754 tests** — the lane's exact number (746 baseline +
   8 pins); `prettier --check` over all 15 touched files RC 0; `eslint src/app
   src/App.tsx src/onboarding.tsx` RC 0; `keep_list_check.py` PASS;
   `validate_handoff.py --require-explicit-ledger-records` PASSED (14528 data files,
   exit 0). The lane's `gates.log` is unpiped, names its RCs, and banks the checker's
   observed **failure** path (both branches) rather than only the green run — the
   validator's §6 block exists, so the "appended by the ledger commit" promise was kept.
3. **Learner-copy standard.** No ticket id, ADR id, bare unit id or non-US spelling
   reaches copy: the only added string literals are a doc comment and the test file, and
   every render site keeps its en-US sentence structure (byte-identity proof, §A4). The
   one copy *improvement* (honest audio sentence instead of a raw chain) is the K-78/
   ADR-0024 rule the repo already enforces in `speech-readiness.tsx`.
4. **Privacy / offline / a11y unchanged.** No new collection or upload path; error text
   stays on-device; no DOM/semantics change (only the strings handed to the same
   `set*Error` states), so text scale, labels and keyboard behaviour are untouched.
   Offline paths are unaffected — the home is pure and synchronous.
5. **Ledger + commit hygiene.** `docs(ledger)` open and `evidence+ledger` close present
   with matching ids; `updated` is an ISO date; the `in_progress` slot and `active_task`
   were consistent at open and cleared at close (HEAD: `active_task: null`, zero
   `in_progress`); task-state `evidence` entries are three existing file paths; ROADMAP
   entry + `optional_tasks` pairing + `tasks/KANBAN.md` row all exist; the validator is
   green at HEAD, which covers all of that mechanically. Commit messages assert only
   verifications that ran — with the single exception of counts (F-3).

## FINDINGS (numbered; FIX follow-ups proposed, deliberately not created here)

**F-1 — P1, learner-visible dead end: the pack-absence token survives whenever the engine
wraps it.** `errorMessage` translates *before* it strips
(`explainPackAbsence(e).replace(ENGINE_COMMAND_NOISE, "")`), so a wrapped token is not in
the token table, gets stripped, and the learner is handed the raw token
`no active language pack` — the exact copy `NO_ACTIVE_PACK` exists to replace ("a dead end
with a way out is not a dead end", D7). Proof: 17 engine functions emit the bare token and
**8 kebab wrappers demonstrably wrap them** (`story-list`, `story-view`, `story-audio`,
`word-card`, `dictation-audio`, `shadowing-items`, `ime-candidates`, `story-word-audio`;
`f1_wrapper_census.py`), and the shipped-code trace prints
`errorMessage(new Error("story-list failed: no active language pack"))` →
`"no active language pack"` (`f1_token_hole_trace.js`). Not a regression (pre-lane the same
path printed `story-list failed: no active language pack`), and it implements the contract's
frozen §3 composition faithfully — but it undercuts the lane's purpose and the note's
behaviour-delta 3. **Proposed `FIX-ERROR-TEXT-HOME-002`**: translate *after* the strip (or
re-apply `explainPackAbsence` to the stripped message), plus the pin
`expect(errorMessage(new Error("story-list failed: no active language pack"))).toBe(NO_ACTIVE_PACK)`
and the `word-card`/`story-view` shapes. One-line change, one pin, no call-site churn.

**F-2 — P2, scope hole in the contract's instrument: raw engine `e.message` still reaches
the learner in the LAN-access settings panel.** `settings.tsx:1038`, `:1048`, `:1067` set
`setLanError(e instanceof Error ? e.message : …)` / `text: e instanceof Error ? e.message :
…`, and `lanError` renders at `settings.tsx:1100-1102`. That is the *same shape* the lane
converted one file over (`onboarding.tsx:810`), and it is invisible to a `String(e)` grep,
so a raw-engine-text site survived a card titled "kill raw-engine-text-to-learner sites".
**Proposed `FIX-ERROR-TEXT-HOME-002` (same card, second leg)**: route those three through
`errorMessage(e)` while keeping the non-`Error` fallback literals (same rule as the pairing
fallback — an object throw must not print `[object Object]`), and extend
`state/evidence/FIX-ERROR-TEXT-HOME-001/keep_list_check.py` (or its successor) to grep the
`instanceof Error ? \w+\.message :` family too, so a new site fails the gate instead of the
eye.

**F-3 — P3, evidence arithmetic: the banked counts under-report by two.** Measured:
**91** `String(e)` occurrences removed, each replaced 1:1 by an `errorMessage(` call (so
92 learner-facing sites share the home including the `err.message` one), and the arithmetic
closes exactly: 100 base − 91 routed + 2 new prose lines in `primitives.ts` = 11 remaining.
The note says "89 of the 100 … Total 90"; task-state says "6 code + 5 comment"; the note's
keep table says "`primitives.ts` ×2". Measured classification of the 11 is **7 code +
4 comment**, with `primitives.ts` contributing **4** lines (1 code at :51, 3 comment at
:45/:67/:71). The count 11 and the checker's per-line reasons are right; the prose splits
are not. `gates.log` is immutable lane evidence — leave it and let this review's numbers
stand beside it; correct the "After the lane" paragraph of
`state/notes/FIX-ERROR-TEXT-HOME-001.md` (a live contract) and let the planner reconcile
the task-state note. Fold into either FIX card as a docs leg.

**F-4 — P3, hygiene: a now-false comment on the surface of the new home.**
`primitives.ts:44-47` still asserts "Every route renders its failure through `String(e)`,
so translating once at the IPC boundary …" — the lane made that untrue, and it is why
`keep_list_check.py` labels that line "prose in the canonical home's own doc comment" when
it is actually the pre-existing `PACK_ABSENCE_TOKENS` note. One-line refresh: name the home
as the render path, keep the D7 rationale, fix the checker's label. Same follow-up card.

## OBSERVATIONS (non-blocking, no cards)

- `practice-wiring.ts:153-158` computes `errorMessage(e)` three times in one branch.
  Correct and byte-identical; hoist to a `const msg` the next time the file is touched.
- `settings-wiring.tsx:94` moved a dynamic `label` into `context`
  (`fails.push(errorMessage(e, label))`). Semantically identical for every current call
  (all four `soft()` labels are non-empty literals), but note the contract: a falsy
  `context` drops the prefix entirely, so an empty label would render the bare message
  where the old template rendered `": " + message`.
- This review card has no `state/task-state.json` / `tasks/ROADMAP.yaml` record yet (the
  planner scaffolds those; the same held for REVIEW-APP-SPLIT-003K and was reconciled in a
  later planner pass). Validator is green without it, so nothing blocks.
- **SIM:** nothing appended to `~/.hermes/sim/lts.md`. This card adds only verdict docs
  under `state/evidence/` (precedent: `2f3efb74` REVIEW-APP-SPLIT-003J and `30f42abd`
  REVIEW-APP-SPLIT-003K appended nothing), and the reviewed lane touched no
  harness/config/skills/tooling — all 15 files are product code under `apps/desktop`.
- **Pairing:** satisfied — this is the single REVIEW card for the code-changing
  `FIX-ERROR-TEXT-HOME-001`, per the Pocock pairing rule.

## ARTIFACTS IN THIS DIR

- `verdicts.md` — this record.
- `review-record.jsonl` — schema-valid (`schemas/v0.2/review-record.schema.json`)
  machine line, outcome `approved`, `reviewer_category: ai-assisted`.
- `verify.log` — reviewer command log with exit codes.
- `reviewer_proof_error_copy.py` — the byte-identity proof (different algorithm).
- `f1_wrapper_census.py` — engine token/wrapper census behind F-1.
- `f1_token_hole_trace.js` — F-1 trace over the shipped rules.
