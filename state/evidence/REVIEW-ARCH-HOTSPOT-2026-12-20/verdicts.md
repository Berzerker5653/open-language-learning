# REVIEW-ARCH-HOTSPOT-2026-12-20 — two-axis review verdicts

Reviewer: hermes-default (ai-assisted). Date: 2026-12-21. Board card t_3d13359f
(parent card t_a9a517eb). Method: Pocock two-axis (SPEC + STANDARDS) with an
independent reviewer proof using a DIFFERENT ALGORITHM FAMILY than the lane
runner (tokenizer vs line-for-line), plus reviewer-invented negative controls,
all run in a detached scratch worktree (never the live tree).

## Verdict

**SPEC: PASS. STANDARDS: PASS. 0 defects, 0 FIX cards, 3 non-blocking
observations.** The fold is exactly the card's named hotspot, moved verbatim
at token level, parametrized only on each journey's own sentence constant,
and every ledger-hygiene item verifies clean.

## 1. Subject and lineage (verified, not recalled)

- Card-first contract 222ad83a (ROADMAP entry + notes + measurement probe,
  **zero code**), CODE 7fdfac10 (exactly 3 files, all under
  apps/desktop/src/journeys/), ledger close 4a9c6ab1. Ancestry is a strict
  chain: 7a197fcb -> 222ad83a -> 7fdfac10 -> 4a9c6ab1 (`git log --format=%p`),
  so the contract provably precedes the code.
- Zero drift: `git diff 7fdfac10..HEAD -- apps/desktop/src/journeys/` is
  empty at review time — everything checked at 7fdfac10 is byte-current to
  main.
- Diff measured by the reviewer: harness.tsx +63, ru-modality -27 net,
  upperband-sequence -25 net; 77 insertions / 60 deletions total.

## 2. Axis A — SPEC

- **Right hotspot**: the ROADMAP acceptance names the two FIX-JOURNEYS-banked
  blocks (guided-speaking card-shape + record-then-dictation_check); the code
  folds exactly those two and nothing else.
- **Nothing out of scope**: code commit touches only the two consuming
  journeys + harness.tsx. Zero product code, zero renames of existing
  symbols, zero other helper changes. The `wavFacts` import drops in both
  journeys are the mechanical consequence of the local pins moving
  (eslint would fail otherwise) — same class as 003O's
  audioFailureMessage removal, proven mechanical.
- **Nothing missing**: reviewer greps at CODE prove no local copy survived —
  "Say the sentence aloud" and `wavFacts` appear in the journeys tree ONLY
  inside harness.tsx; both journeys call both helpers with their own sentence
  (RU_SENTENCE / J1). The third-site census is measured in measurement.md
  and spot-verified by the reviewer: no-speech-model.journey.tsx is the JA
  dictation-panel flow (`Stop and check`, pack JA, own inline decode) —
  adjudicated out with its measurement, not by prose.
- **Behavior preserved**: see §4 token proof — the executed per-journey
  assertion list is identical (9 card-shape + 3 dictation expects, same
  selectors, same expected values), and §5 NCs prove each journey still runs
  every shared assertion against its OWN sentence.
- Expect census re-measured by the reviewer with an independent `git grep -o`
  sweep: base 7a197fcb = tree 549 / harness 8 / ru 35 / upper 42; CODE = 537
  / 20 / 23 / 30 — exactly the recorded 549->537 (-12 = one duplicated 12-
  expect copy written once), and the per-file deltas (35->23, 42->30, 8->20)
  match the task-state record digit-for-digit.

## 3. Axis B — STANDARDS (CODING_STANDARDS.md + AGENTS.md checklist)

- Card-first ordering: PASS (strict ancestry above).
- Code and ledger as separate commits: PASS (3 commits, disjoint files;
  ledger commit 4a9c6ab1 touches state/ + tasks/ only).
- No `git add -A` sweep: PASS — `git show --name-only` on all three commits
  lists only this card's own paths.
- Shared-ledger diff swallows no foreign lines: PASS — `git diff
  7a197fcb..4a9c6ab1` on ROADMAP/task-state is purely ADDITIVE (new card
  block + optional_tasks entry + new task-state entry + updated_at bump).
  KANBAN.md: the arch-hotspot-2026-12-19 shared row was rewritten; a
  char-level difflib of the -/+ line pair shows **opcodes = {insert} only,
  0 deleted characters** — the 12-19 row content is 100% preserved and the
  12-20 close is a pure insertion (the repo's established in-row handoff
  pattern).
- No duplicate ROADMAP map key: PASS — strict `yaml.compose` node walk (the
  check PyYAML's silent-last-wins loader cannot do) finds 0 duplicate mapping
  keys anywhere in ROADMAP.yaml; 428 `- id:` cards, 0 duplicate ids.
  task-state.json re-parsed with a duplicate-key hook: 0.
- `tools/validate_handoff.py --require-explicit-ledger-records` RE-RUN by the
  reviewer in a detached worktree at 7fdfac10: **PASSED** (14678 files; only
  the pre-existing optional-task WARNs).
- Every evidence path referenced by the task-state record exists by exact
  name: gates.log, measurement.md, state/notes/ARCH-HOTSPOT-2026-12-20.md —
  all present.
- No test weakened: PASS — the token proof (§4) shows every base assertion
  survives with the same matcher/expected structure; the expect census drops
  only by the duplicated copy. A reviewer re-run of the lane's committed
  probe at 222ad83a reproduces the banked measurement.md byte-for-byte except
  the probe's own base-sha provenance line.
- Task-state notes describe only what actually ran: PASS — every number in
  the notes (census per file, vitest 88/775 before AND after, gates exits,
  3/3 probes, sentence ids ru.sent.b2.j3 / ru.sent.a2.j1) appears in
  gates.log with matching values; the reviewer independently reproduced the
  census, validate_handoff, and the gates.log shape.

## 4. Reviewer proof — different algorithm family (verify.log, exit 0, 17 PASS / 0 FAIL)

`reviewer_proof.py`: a string/comment/REGEX-aware JS tokenizer (backtick and
quote states, escaped chars, regex-literal heuristic for `/` after operator
context) producing normalized token streams; helper bodies carved by
top-level-brace line scan; blocks selected by raw-line anchors only, so the
tokenizer, not the lane's line-for-line compare, carries the identity claim.
Exactly two documented normalizations: N1 sentence identifier map
(RU_SENTENCE|J1|sentence -> <S>) and N2 removal of a trailing comma
immediately before a closing bracket (a prettier wrap artifact; JS-legal
either way). No reflow rule exists in the proof — therefore the stream
equality below PROVES the hoisted `labels` 3-line->1-line reflow is
token-preserving. Claims proven:

1. block1 code token streams identical between the two journeys at base (170
   tokens) + comment streams identical (2 comment tokens) — the card's
   "byte-identical including comments" premise holds token-exact.
2. block2 comment delta is the ONE recorded prose delta (6 vs 4 comment
   tokens, first line shared) — matches the lane's disclosure.
3. expectGuidedSpeakingCard body == BOTH base block1 streams (170 tokens
   each); expectRecordedDictationCheck body == BOTH base block2 streams
   (113 tokens each) — the move is token-identical.
4. expect-token counts: 9 card-shape + 3 dictation — no assertion lost or
   softened.
5. RAW (pre-normalization) identifier diffs are limited to exactly
   [('RU_SENTENCE','sentence')] / [('J1','sentence')] in both blocks —
   NOTHING else was parametrized; the pack pin is the literal `RU`
   identifier in the shared helper (measured, not assumed).
6. The shared dictation helper's comment set == ru-modality's base comment
   set exactly (the fuller sweep-finding-23 wording kept, as recorded).
7. No leftover local copies in either journey at CODE (anchors + wavFacts
   absent from both files).

## 5. Reviewer negative controls (negative-controls.log, 5/5 detected + clean control)

Reviewer NCs mutate DIFFERENT SITES than the lane's probes A/B/C (which broke
the h2 pin, the target pin, and the no-Check absence INSIDE the harness):

- clean control (worktree @ 7fdfac10): 2 files / 3 tests PASS — the harness
  worktree is healthy, so every red below is mutation-caused.
- NC1 card-shape Play-the-sentence LABEL pin flipped -> BOTH journey tests
  FAIL (2 failed | 1 passed).
- NC2 dictation PACK pin flipped (`RU` -> `RU + "-MUTANT"`) -> BOTH journeys
  FAIL, actual = 'org.openlanguage.ru-ru.reference' — the shared pack pin is
  load-bearing for both.
- NC3 ru-modality CALL SITE perturbed (`RU_SENTENCE + "X"` into
  expectGuidedSpeakingCard) -> ru FAILS; the expected echo carries ru's own
  sentence (ru.sent.b2.j3 surface) — the card-shape sentence parameter is
  honest per journey.
- NC4 upperband CALL SITE perturbed (`J1 + "X"` into
  expectRecordedDictationCheck) -> upperband FAILS with actual = its OWN
  recorded target 'Вчера вечером мы были в театре, а пот…'
  (ru.sent.a2.j1 surface).
- NC5 ru-modality dictation CALL SITE perturbed -> ru FAILS with actual =
  its own 'Перед отправкой письма сверьте цифры:…' surface.
- All mutations reverted after each probe (`git checkout --`; end-state:
  zero modified tracked files; the one untracked entry was the reviewer's
  own node_modules symlink). Worktree removed after the battery.

## 6. Non-blocking observations (no FIX card owed)

- OBS-1 (disclosure was correct, wording nuance): the commit message says
  "moved VERBATIM" — true at token level; at raw-byte level one hoisted
  `labels` line reflows 3->1 at the helper's shallower indent (prettier).
  The lane did NOT hide it: gates.log records PRETTIER_EXIT[after]:1 ->
  --write -> after2:0 and names it "one token-identical reflow". §4 proves
  the claim true. Future move cards should keep disclosing reflows exactly
  this way.
- OBS-2: the dictation helper's pack pin is hardcoded `RU` (contract-legal:
  "pack pin stays RU as measured"). If a future non-RU journey ever reuses
  the helper, the pack id becomes the next honest parameter — do not widen
  it speculatively now.
- OBS-3 (reviewer-recipe note): N2 exists because the base 4-indent wrap
  carried a prettier trailing comma inside the wrapped `.map(...)` call that
  the 2-indent single-line join legally drops. A byte-compare proof without a
  trailing-comma rule would false-red on this fold; a token compare WITH a
  reflow rule would miss a real token change. The
  no-reflow-rule-plus-N2 combination is the safe reviewer shape.

## 7. Ledger disposition

Review verdicts + proofs only; this review changes zero product code and zero
ledger files beyond its own evidence dir (mirrors the REVIEW-APP-SPLIT-003O
evidence-only close convention — no task-state entry for review cards).
Zero defects found: 0 FIX cards created. Numbers: token proof 17 PASS / 0
FAIL; reviewer NCs 5/5 detected + 1 clean control; hygiene checks 9/9 PASS.
