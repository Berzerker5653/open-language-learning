# REVIEW-APP-SPLIT-003O — two-axis review verdicts

Reviewer: hermes-default (ai-assisted). Date: 2026-12-20. Board card t_f0280743
(lane slice card t_dc6770ea; ladder parent APP-SPLIT-001). Method: Pocock
two-axis (SPEC + STANDARDS) with an independent reviewer proof that uses a
DIFFERENT ALGORITHM than the lane runner, run against a detached scratch
worktree (never the live tree), per the 003J/003K review recipe.

## Verdict

**SPEC: PASS. STANDARDS: PASS. 0 defects, 0 FIX cards, 3 non-blocking
observations.** The slice is a proven pure move: App.tsx 3097 -> 3071 (-26),
module 129 lines, exactly as the contract states.

## 1. Subject and lineage (verified, not recalled)

- Code commit 6ed9deca "refactor(app-split-003o): move the shadowing wiring
  slice out of App.tsx (pure move, zero behavior change)" — subject verified
  via `git show`; **proof base d9b0292a == 6ed9deca^ EXACTLY** (the
  `git diff --stat d9b0292a 6ed9deca^` between base and parent is empty, so
  base and parent trees are identical and no intermediate drift exists).
- Evidence commit faee4f6c (runner + banked outputs + gates.log), ledger
  close a789a39c (ROADMAP/task-state/KANBAN/parent slice table/notes
  contract). Reviewer worktree pinned at a789a39c.
- Zero drift: `git diff 6ed9deca..HEAD` on App.tsx + shadow-wiring.ts is
  empty at review time (HEAD 4a9c6ab1) — every byte checked at the pinned
  tree is byte-current to main.
- Diff measured by the reviewer: 2 files, 164 insertions / 61 deletions;
  App.tsx alone +35/-61 = -26 net. No other file in the code commit.

## 2. Tolerance set as declared in the runner header (enumerated)

The lane runner's docstring declares exactly three tolerances:
(a) the injected deps destructure drop **and its optional blank line**;
(b) the uniform **2-space dedent**; (c) **THREE fixed intra-cluster call
rewrites, exact-line substitution from a fixed table, never fuzzy**:

1. in runOpenShadowing: `    releaseShadowClip();` ->
   `  runReleaseShadowClip(deps);`
2. in runPlayShadowModel: `      const url = await shadowClipUrl(item);` ->
   `    const url = await runShadowClipUrl(deps, item);`
3. in runPlayShadowWord: `      const url = await shadowClipUrl(item);` ->
   `    const url = await runShadowClipUrl(deps, item);`

Per the 003J-review doctrine these mechanically-forced sibling-call rewrites
are NOT deviations. The reviewer reproduced the count independently: exactly
3 rewrite sites live in the base bodies, each matched as an exact whole-line
substitution with per-handler counts asserted (open 1, model 1, word 1,
shadowClipUrl 0, releaseShadowClip 0).

## 3. Axis A — SPEC verdicts (every contract claim reproduced)

- **Five moved decls accounted, 49-statement family**: bodies of
  releaseShadowClip/openShadowing/shadowClipUrl/playShadowModel/
  playShadowWord moved; the contract's 49 = non-blank non-comment statements,
  the runner's 52 = raw body lines (shadowClipUrl 20 raw = 17 statements +
  3 in-body K-65b comment lines) — conventions reconcile.
- **Byte identity**: reviewer proof (different algorithm, §4) reproduces it.
  Per decl: strict drop-region classifier (the module region above the first
  moved statement contains ONLY the one `const {…} = deps;` destructure —
  all five are the one-line prettier shape — with zero stray/extra lines,
  comments or blanks); per-line EXACT-INDENT reassembly (every line:
  `base_line == "  " + module_line` asserted byte-exactly; blanks "" both
  sides); whitespace-independent TOKEN-STREAM equality; difflib residue
  EMPTY on all five.
- **shadowClipUrl NO-wrapper rule**: `function shadowClipUrl(` and
  `runShadowClipUrl` are both ABSENT from App.tsx; its only base callers were
  the two moved siblings (token delta -3 = decl + 2 call sites).
- **Four kept wrappers**: exact base signature lines retained
  (`  const releaseShadowClip = () => {`, `  async function openShadowing() {`,
  `  async function playShadowModel() {`, `  async function playShadowWord(span: WordSpan) {`)
  with a single-statement exact delegation:
  `runReleaseShadowClip(shadowingWiringDeps);` /
  `await runOpenShadowing(shadowingWiringDeps);` /
  `await runPlayShadowModel(shadowingWiringDeps);` /
  `await runPlayShadowWord(shadowingWiringDeps, span);` (span forwarded).
- **App keeps every hook/state/effect**: the five shadowing state decls, the
  route-leave effect line `if (route !== "shadowing") releaseShadowClip();`
  and all JSX surfaces (onRetry/onPlayModel/onPlayWord props) present in the
  head bytes; call-site token deltas exact: openShadowing/playShadowModel/
  playShadowWord ±0, releaseShadowClip −1 (the moved sibling call).
- **Engine-command accounting**: `"shadowing_items"` and `"speech_audio"`
  each occur once in base, once inside a moved body, 0 in head App.tsx,
  1 in the module. Reproduced.
- **003J typeof trap does NOT fire — independently verified**: `as typeof`
  occurs ZERO times in the ENTIRE base App.tsx bytes (stronger than the
  five-decl span claim). Zero `eslint-disable` directives in either file.
- **003C TDZ rule holds**: `const shadowingWiringDeps: ShadowWiringDeps = {`
  sits directly after the storyWiringDeps bundle's close (between them: only
  blank + its own explanatory comment, zero statements); all 12 dep names
  lexically declared earlier (playBlobUrl resolves inside the earlier
  `useCaptureWiring` destructure block); the bundle is read in exactly 4
  places in App.tsx — the four wrapper bodies — which fire only from JSX
  event handlers, openMode and the route-leave effect, never during render.
- **Deps bundle is exactly 12**: interface fields == bundle literal keys ==
  12 documented names, and per-handler destructures equal exactly the set of
  dep names that handler's body references (union 12; computed from token
  streams, not prose).
- **audioFailureMessage removal IS a mechanical consequence** (contract's
  out-of-scope-looking deletion): base App.tsx has exactly 3 lines with the
  name (1 import + 2 catch uses) and both uses lie inside moved bodies; the
  module imports it directly and uses it 2x; head App.tsx has zero
  occurrences. With eslint --max-warnings 0 an unused import is a hard error,
  so removal is forced, not discretionary. Verified end to end.
- **Nothing more / nothing less (whole-file accountability)**: difflib over
  base->head App.tsx: EVERY deleted line position falls inside a documented
  moved region (import line, releaseShadowClip body, the contiguous
  openShadowing..before-playShadowWord-comment run, playShadowWord body);
  the DELETED non-blank multiset equals the documented multiset EXACTLY
  (60 lines: import 1 + rel 3 + open 11 + shadowClipUrl comment-block+decl
  27 + model 9 + word 9); the ADDED multiset equals import block (7) +
  wrapper lines (4) + deps-bundle block (24) exactly. Zero residue either
  direction. Comment accounting pinned separately: the 5-line `/// WORD-
  TIMING-001` shadowClipUrl doc block moved dedented(2) verbatim directly
  above runShadowClipUrl; the K-11 comment and the playShadowWord doc block
  stayed in App.tsx.
- **Doc claims measured, not copied**: 3097/3071/129 line counts, 35/61
  add/delete, and the -26 net were each recomputed from the committed bytes.

## 4. Reviewer proof (different algorithm family) + negative controls

`review_verify_003o.py` (this dir): string/template/comment-aware JS
tokenizer with block comments tracked ACROSS lines; brace-DEPTH-AWARE decl
carving (never the lane's sentinel `  }` line matching); strict drop-region
classifier; per-line exact-indent reassembly with difflib residue dump;
token-stream equality; positional + multiset whole-file accountability;
token-level call-site deltas; TDZ resolution; sweeps. **54 PASS / 0 FAIL,
exit 0.**

Negative controls **6/6 DETECTED**: NC1 one-char body-string flip, NC2 extra
statement in the drop region, NC3 wrong indent (4-space), NC4 out-of-table
identifier rename, NC5 moved doc-comment damage, NC6 fat wrapper; plus the
structural-scan baseline sanity check passing on unmutated bytes.

## 5. Lane-artifact re-run + gates re-run (pinned worktree a789a39c)

- `verify_pure_move.py d9b0292a...`: exit 0, RESULT: PURE MOVE PROVEN;
  re-run output **byte-identical** to banked pure-move-proof.txt
  (exit-line-normalized diff empty).
- `independent_check.py d9b0292a...`: exit 0, CROSS-CHECK: PASS; re-run
  **byte-identical** to banked independent-check.txt.
- `npx tsc --noEmit`: exit 0. `npx eslint --max-warnings 0` on both touched
  files: exit 0. `npx prettier --check` both files: clean. `npx vitest run`
  full desktop suite: see verify.log (expect 88 files / 775 tests,
  zero failures).

## 6. Axis B — STANDARDS

- Commit hygiene: code/evidence/ledger split matches the lane pattern; all
  three task-scoped; no publish/tag/version bump (matches contract).
- Commit message asserts only verifications with banked outputs; gates.log
  carries the full lane-tier record incl. the single eslint finding (the
  dead import) and the honest journey-coverage statement. CODING_STANDARDS
  §B "commits assert only verifications that actually ran": upheld — every
  check in the message was independently re-run or byte-compared by this
  review (§5).
- J8 (never weaken a gate): upheld — no test deleted/re-pinned (none needed:
  reviewer sweeps confirm zero test files mention any of the five names or
  the run* names, the App.tsx source-pin tests name other surfaces, and zero
  journey files mention shadowing).
- Judgement-call list (CODING_STANDARDS §B): no persisted-data/pack-schema/
  privacy/offline/a11y surface touched (pure in-render TS handler move);
  no third-party/pack code involved; out-of-scope additions: none (whole-file
  accountability §3).
- Evidence discipline: runner takes the base sha and is re-runnable; banked
  outputs match re-runs byte-for-byte; the independent cross-check is a
  genuinely different algorithm and this review adds a third family.
- Review-record honesty: this record + review-record.jsonl carry real scope
  and numbers; nothing promoted beyond APPROVED for the slice (self-
  certification limits unchanged — product approval remains an owner gate
  per AGENTS.md/`docs/15`).

## 7. Non-blocking observations (no FIX card)

- OBS-1 (ladder end-state, policy-level): this slice adds the ladder's
  next 12-field pass-through deps bundle and 4 zero-logic wrappers — the
  exact shape PROGRAM-REVIEW-2026-12-15 item 5 already critiques and routes
  to the Wave-B slice-hook redesign. The slice executed the standing
  contract; the critique belongs to the ladder policy, not this card.
- OBS-2 (measurement-convention nuance for future reviewers): contract
  family "49" vs runner "52 moved body lines" differ ONLY by the 3 in-body
  K-65b comment lines in shadowClipUrl (17 statements vs 20 raw). Both
  figures are correct under their stated conventions; the reconciliation is
  stated in the contract and reproduced here.
- OBS-3 (reviewer-recipe note): difflib re-pairs the base blank lines at the
  moved-run boundaries against the wrapper-side blanks (raw deleted-line
  count 61 vs the documented full-span 63; the 2-line delta is pure blank-
  line alignment). The same duplicated-edge-line class REVIEW-J/K recorded.
  Future proofs should compare NON-BLANK multisets plus file arithmetic
  (3097 − 61 + 35 = 3071) and leave blanks to positional region checks.

## 8. What this review did NOT do

No product code changed by this review (verdicts/evidence only). No FIX card
opened (none warranted). No publish/tag. The worktree's node_modules were
symlinks to the live tree's (read-only tooling reuse); the worktree was
detached and clean throughout.
