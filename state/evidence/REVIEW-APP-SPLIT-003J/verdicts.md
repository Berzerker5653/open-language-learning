# REVIEW-APP-SPLIT-003J — two-axis Pocock review verdicts (hermes-default, 2026-12-15)

Subject lane: APP-SPLIT-003J story/reader wiring slice. Code 4f516103, evidence 0f566844,
ledger 1825b5ae (board t_802ce392, done 2026-12-14 18:59 MST). Base for the byte-identity
audit: 4f516103^ = 9da48d8d (rev-parse confirmed; App.tsx last moved by 003I's 9a46faf7).
Reviewer method: independent re-derivation (different proof algorithm than the lane's
committed runner), reviewer-run gate re-runs in a clean scratch worktree at the code commit,
three eslint placement probes, ledger claims re-derived from git. Reviewer fixed NO code.

## OUTCOME: approved  (both axes PASS, zero defects, 2 non-blocking observations, no FIX cards)

## AXIS A — SPEC: PASS

- Scope is exactly the card: `git show --stat 4f516103` touches exactly two files —
  `apps/desktop/src/App.tsx` (153 lines) and `apps/desktop/src/app/story-wiring.ts` (237, new).
  App.tsx diff is exactly three hunks: import block +10 (7 run fns + `type StoryWiringDeps`),
  the seven-handler region 137 -> 32 lines, and the `storyWiringDeps` bundle construction +24.
  No JSX hunk, no hook hunk, no other file. Evidence: `git show 4f516103 -- apps/desktop/src/App.tsx`.
- All 7 handlers behind `StoryWiringDeps`, all 7 App-side wrappers one-line delegations
  (reviewer-enumerated, verify.log BLOCK 1): openReading/openStory/playSentenceClip/playStoryAudio/
  openStoryWordCard/playStoryWordAudio/closeStoryWordCard -> `await runX(storyWiringDeps, ...)`.
- BYTE-IDENTITY AUDITED, not re-run: reviewer proof (different algorithm — strict drop-region
  classifier + line-by-line comparison + exact-indent dedent, see verify.log BLOCK 1) reproduces
  7/7 `exact_identical=True` on 101 moved body lines with per-handler line counts identical to
  the lane's banked `pure-move-proof.txt` (15/9/12/1/45/7/12). The ONLY textual deviations are
  the 4 mechanically-forced intra-cluster call rewrites, individually quoted in verify.log BLOCK 2
  (old App.tsx:1995/2014/2041/2059 -> story-wiring.ts:79/102/137/168). Reviewer normalization
  set = dedent + destructure-drop + these call rewrites; the reviewer needed NO cast-prefix
  normalization because the shipped code keeps plain `typeof X` bytes, as the lane's runner
  docstring declares its cast rule to be a defensive no-op.
- Destructure drop regions classified line-by-line (verify.log BLOCK 2): every dropped line is a
  comment, a `const { ... } = deps;` specifier, or the one inserted blank — no old body line was
  hidden in the drop region (all old lines are on the compared side).
- Hand-verification (contract requirement): openStory hand-audited line-by-line — old App.tsx
  2010-2018 <-> new story-wiring.ts 98-106 exact modulo dedent, single rewrite at old:2014 ->
  new:102; openStoryWordCard (the 45-line handler) read in full old and new and machine-paired
  (verify.log BLOCK 1 shows zero diff ops).
- No omissions: reader state/hooks ownership independently scanned in App.tsx at 4f516103 —
  storyList/storyActive/storyWord/storyError useStates, storyWordGenRef/storyWordAudioRef/
  storyWordAnchorRef refs, the WORDCARD-OFFSCREEN-001 focus contract, all present (verify.log
  BLOCK 1 ownership section). No moved engine command string (`story_list` `story_view`
  `story_audio` `word_card` `story_word_audio`) survives inline in App.tsx (empty residue list).
- Nothing extra moved or changed: `apps/desktop/src/app/mine-wiring.ts` (the other
  `playSentenceClip` consumer) untouched by the lane; the shared `story_audio` playback path
  stays shared through the App-side wrapper dep (App.tsx bundle passes `playSentenceClip`).
- 003C TDZ claim independently checked: the bundle is built at App.tsx:2396 while the hoisted
  wrappers sit earlier; reviewer enumerated every wrapper call site — JSX event handlers,
  `openMode` (1893) and `switchLearning` (961) only; no render-body or boot-effect call.
  The green journey battery (which mounts App) is the empirical backstop.

## AXIS B — STANDARDS: PASS

- Commit/ledger trio separation holds: 4f516103 touches only `apps/` product files; 0f566844
  only `state/evidence/APP-SPLIT-003J/` (3 files: runner, proof, gates.log — no stray harness);
  1825b5ae only `state/task-state.json`, `tasks/KANBAN.md`, `state/notes/APP-SPLIT-001.md`.
- Commit-message gate assertions ALL reproduce at the code commit in a clean scratch worktree
  (node_modules symlinked; packages/ + pnpm-lock.yaml proven drift-free over 4f516103..HEAD):
  `tsc --noEmit` RC=0; `vitest run` **87 files / 747 tests, RC=0** (identical to the lane claim);
  `eslint --max-warnings 0` RC=0; `eslint` RC=0; `prettier --check` RC=0. LOC 3592 -> 3521 (-71)
  matches `wc -l` of `git show` on both sides. No completed-tense claim without a run behind it.
- The "App.tsx byte-unchanged from 9a46faf7 (003I code) to the 003J base 9da48d8d" claim in the
  parent slice table and the KANBAN row (the justification for inheriting the 003I measurement):
  `git diff --stat 9a46faf7 9da48d8d -- apps/desktop/src/App.tsx` is empty — TRUE, so the
  pick-by-measurement requirement was honestly satisfied at the base.
- task-state evidence paths exist by exact name (`state/evidence/APP-SPLIT-003J/gates.log`,
  `pure-move-proof.txt`); JSON-level diff of 1825b5ae^..1825b5ae shows the ONLY semantic change
  is the APP-SPLIT-003J entry; `validate_handoff.py --require-explicit-ledger-records` at the
  close commit exits 0 in two independent reviewer runs (reduced-symlink worktree "7551 data
  files checked"; full worktree and the main tree "14507" — the counter is environment-sensitive;
  the audited claims, exit code 0 and zero new FAILs, are identical in every run; WARNs are the
  pre-existing set). attempts=1 with the run-1 cap
  death recorded in notes prose matches the 003H/003I precedent (both were two-board-run slices
  recorded attempts=1).
- The 003J type-only-deps eslint-disable trap — placement proven the ONLY correct shape, not just
  asserted (verify.log BLOCK 3, three probes on worktree copies; ESLint 10.12.0, repo config):
  - shipped file passes `eslint --max-warnings 0` (RC=0) — and since this eslint reports unused
    disable directives by default (empirically confirmed by probe C), zero warnings already proves
    both directives suppress real reports at their positions.
  - Probe A (openReading, multi-line block): deleting the in-block directive fires exactly
    `'storyList' is assigned a value but only used as a type` at the SPECIFIER line (68:5) —
    the per-specifier reporting the lane's comment claims, so the directive must ride inside the
    block directly above the specifier, exactly as shipped.
  - Probe B (openStory, single-line shape): deleting the above-statement directive fires
    `'storyActive' ... only used as a type` — for the single-line shape above-the-line IS the
    only position, and it sits before the drop region's destructure, so no body line is affected.
  - Probe C (the recorded trap): moving the directive above the multi-line `const {` line yields
    BOTH `Unused eslint-disable directive` AND the per-specifier error — empirically confirming
    the lane's recorded rationale; no `typeof deps.X` rewrite exists anywhere in the shipped file.
- Pin hygiene: no source-text pin covers any moved handler name — repo-wide grep outside
  App.tsx/story-wiring.ts finds only the mine-wiring dep reference (not a pin), so "nothing
  re-pinned, no pin weakened" is TRUE (nothing existed to re-pin). The journey-coverage claim is
  real: `src/journeys/content-confirm.journey.tsx` pins `word_card` and `story_word_audio` invoke
  args (lines 109, 117) and asserts a `story_audio` zero-call (130), driving the moved surface.
- Log hygiene: the lane's gates.log records explicit rc lines and full tool summaries (no
  pipe-swallowed assertions); the reviewer re-runs were unpiped with rc lines in verify.log.

## OBSERVATIONS (non-blocking, no FIX card warranted)

- OBS-1 (ledger commit hygiene): 1825b5ae also normalized trailing-space padding on three
  FOREIGN task-state keys (`CONTENT-SUPPLY-JA-003`, `CONTENT-SUPPLY-RU-003`,
  `REVIEW-FIX-SEC-AUDIT-SERDE-001`: `"KEY":     {` -> `"KEY": {`). JSON-identical (semantic diff
  above proves zero content change) and validator-green; purely cosmetic, but lane discipline
  would keep foreign entries out of the hunk.
- OBS-2 (wording): the code commit message and gates.log headline say "byte-identical modulo the
  dedent + deps destructure" without enumerating the 4 intra-cluster call rewrites; the committed
  runner's docstring DOES name them explicitly (normalization (c)) and the KANBAN row names the
  mechanism, so the evidence trail is honest — the shorthand just lives one file away from the
  headline. A future slice's message can say "modulo dedent, destructure and intra-cluster call
  plumbing" for a fully self-contained claim.

## FIX cards: none. Both axes PASS with zero defects.
