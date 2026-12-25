# REVIEW-FIX-SMOKE-KANJI-WALKTHROUGH-001 — two-axis verdicts

Reviewer: Hermes `default` (fresh pairing seat, board `t_0c0d2476`).
Reviewed lane FIX-SMOKE-KANJI-WALKTHROUGH-001 (board `t_65a06500`):
ceremony `62a19c54`, code `92c40b47` + `18da5f2c`, ledger close `6d6543c5`,
base = `92c40b47^` = `62a19c54`. Reviewer fixed nothing.

**VERDICT: APPROVED — AXIS A SPEC PASS, AXIS B STANDARDS PASS.
0 blocking defects, 0 FIX cards, 5 OBS.**

---

## AXIS A — SPEC (the diff is exactly what the card asked)

### Gate re-arm on BOTH landing paths — PASS

- Arm 1 (install, `92c40b47`): `engineProgress.operation === "install-pack"
  && stage === "record"` bumps `packDataRev`; the probe effect gains it as a
  dep. Independently verified the event wiring: `engineProgress` comes from
  `useServeProbe` (app/serve-probe.ts), whose effect registers the Tauri
  `engine-progress` listener when `__TAURI_INTERNALS__` is in the window
  (and subscribes the serve bridge in serve mode) — the SAME listener K-62
  already proves delivers the `record` stage in the real debug binary
  (`for stage in prepare install record` gate, pre-existing). The vitest
  blindness claim (no listener without Tauri/bridge → pinned counts hold)
  is true as written in the comment, and was re-verified empirically by
  the full-suite re-run (P10).
- Arm 2 (onboarding, `18da5f2c`): the step effect bumps `packDataRev` when
  `step === "done"` iff `kanjiProbeRefused.current` (set in the probe's
  catch, cleared in its then). Both shipped Finish paths cross that edge
  (onboarding-slice.ts:466/505) and so does the smoke handshake
  (walkthrough.tsx:174). An answered probe (returning learner, every pack
  switch via selectedPack) never re-triggers — abstain-first untouched.

### Foreign-instance refusal — PASS

`smoke-desktop.sh` at tip refuses to launch (`exit 1`, loud) while a stale
`target/debug/lts-desktop` runs. Bracket regex proven not to self-match.

### Both hub arms drilled LIVE — PASS

The pack-switch leg installs + switches to the next bundled candidate,
requires the engine to answer the OPPOSITE, asserts the hub card matches,
walks the drill when that arm is the drill arm, and THROWS if no candidate
offers the opposite arm — the coverage cannot silently degrade. Hard gate
`^smoke-ok kanji-both-arms:` in smoke-desktop.sh. Independently verified
the banked CI marker stream (`smoke-ok kanji-both-arms:loop=drill,
switch=abstain`, `smoke-ok hub-absent:Kanji`, `route:Kanji` walked) AND
re-read run 51734416058 live from the GitHub API: `head_sha 18da5f2c...`
`CI completed success` (P11).

### Premise re-derived at base by DIFFERENT methods — PASS

The lane proved the premise by live smoke; this review proved it from the
engine side and the structure of the base FE instead (never re-running
their method):
1. Engine refuses pre-onboarding probes: `kanji_available_at` =
   `active.first().ok_or(NO_ACTIVE_PACK)?` (lib.rs:5032-5034 at base).
2. Who writes the active pack at base: production writers are exactly
   `finish_onboarding`/`complete_onboarding` (catalog.rs:293-320, the only
   `set_active_pack` in catalog.rs) and `switch_pack` (packs.rs:1223-1233);
   every other `set_active_pack` occurrence sits inside `#[cfg(test)]
   mod tests` (verified for lib.rs:10103/10249/13199). `install_pack` never
   writes it. So EVERY probe the base wizard/smoke path can fire before
   `complete_onboarding` (boot, radio select, install-record) must refuse.
3. FE at base latches: the probe catch sets `kanjiAvailable=false` and the
   effect deps were exactly `[inv, profileId, selectedPack]` — no install
   event, no step edge re-fires it → abstain-first hides the card for the
   whole session; the base walkthrough then asserts the card
   (`setSelectedPack` even drove the probe pre-install).
4. Class-blindness of the unit suite (why CI was the first arbiter):
   the probe-pinning journeys pass GREEN at base — `idle-stability +
   language-switch + kanji-both-arms`-adjacent `kanji-availability` =
   3 files / 9 tests, exit 0 (P12).

### Nothing more — PASS

Union of the two code commits touches exactly App.tsx (kanji-gate region
only), app/walkthrough.tsx (smoke handshake only), scripts/smoke-desktop.sh
(smoke gates only). No other product hunks in either commit.

### Two-commit coherence — PASS

Scope discovery mid-lane, exactly the pattern the card pre-authorized: arm 1
was measured INSUFFICIENT by the lane's own smoke-run2 (banked) and arm 2
completed the mechanism; the pair shares one counter (`packDataRev`) and
one flag discipline (`kanjiProbeRefused`). Final shape is coherent.

## AXIS B — STANDARDS

- Card-first epochs — PASS: topology ceremony `62a19c54` → code `92c40b47`
  → code `18da5f2c` → close `6d6543c5` linear, `merge-base --is-ancestor`
  proven (P01). OBS-1: ceremony and code1 share identical author+commit
  timestamps (22:26:27) — scripted pass; ordering is topological, honest.
- Commit separation — OBS-2/OBS-3: `92c40b47` pure code; `18da5f2c` mixes
  code + five own-card smoke logs + notes edits; close `6d6543c5` mixes
  evidence + ledger. Deviation from the repo's prevailing shape (recent
  lanes keep fix commits product-only + separate `evidence(...)`); additive,
  self-labeled, zero foreign content — non-blocking.
- Evidence paths exist by exact name — PASS: all 9 task-state paths (P04).
- Zero foreign ledger lines — PASS: ceremony + close task-state diffs carry
  only this card's record + the active_task flips (0 deletion lines touching
  foreign records, P05). The ceremony's one foreign-block touch is the
  REL-001 `dependencies:` append — machine-proven REQUIRED: deleting that
  line at the close sha flips the validator to
  `FAIL roadmap: required task FIX-SMOKE-KANJI-WALKTHROUGH-001 is not gated
  by REL-001` (P09, counter-test banked).
- Smoke gate not weakened — PASS: full-script read at tip; every pre-existing
  leg (marker, walkthrough-error, paint-stall, routes-complete, >=12 acks,
  route-ms stall guard, goal-map, aligner, scenario, mic-picker, fresh-plan,
  first-run, K-62 stage trio) intact; the two new gates only ADD refusal
  (stale instance, kanji-both-arms). `bash -n` rc=0 (P08).
- validate_handoff green at close — PASS: re-run at `6d6543c5` in a detached
  worktree: HANDOFF VALIDATION PASSED (pre-existing WARNs only) (P07).
- Reviewer battery at the shipped tip `18da5f2c` (detached worktree, symlink
  farm, packages/+lock drift base..tip proven empty) — PASS: tsc 0; FULL
  vitest 91 files / 796 tests all green — claim-for-claim vs the lane's
  91/796; eslint touched FE files `--max-warnings 0` 0; prettier clean on the
  parseable touched files (shell has no parser — repo fmt:check excludes it,
  matching the lane's banked gates.log note); `bash -n` 0 (P06/P10).
- Ledger honesty of the close record — PASS: task-state close notes match
  the banked CI markers and this review's independent re-measures
  (kanji-both-arms:loop=drill,switch=abstain; ru-RU restore 6087/6087).
- The lane's self-filed planner OBS (single-instance guard matches debug
  paths only; a foreign release instance can still swallow a LOCAL run —
  CI unaffected) — endorsed as a real residual, planner's call (OBS-4).

## OBS (all non-blocking)

1. Ceremony + code1 share identical timestamps to the second — DAG order
   satisfies card-first; same-second pass noted.
2. `18da5f2c` carries code + evidence logs + notes in one commit.
3. Close `6d6543c5` mixes evidence + ledger in one commit.
4. Single-instance guard matches debug paths only (lane self-filed; a
   release-profile foreign instance can still swallow a local run).
5. App.tsx arm-2 comment says `finish_onboarding` "is what writes" the
   active pack; strictly, `switch_pack` (packs.rs:1223) is the second
   production writer — wizard-scoped the claim is exactly right, and the
   switch path is already covered by the selectedPack dep. Comment
   completeness nit, zero behavioral impact.

## Dispositions

No FIX cards: every axis passed; OBS 1-3 are hygiene (planner may adopt a
stricter shape at the next ceremony), OBS 4 already lives in the lane's
gates.log as a planner OBS, OBS 5 is a one-word comment nit a future lane
can fix inline. The shipped abstain-first hub contract is now machine-gated
live on both arms and was independently re-derived and re-verified.
