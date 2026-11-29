# REVIEW-FIX-M2-SUPPLY-RU-001 — two-axis review (SPEC + STANDARDS)

Reviewer: hermes-default (ai-assisted). Date: 2026-11-29. Board: t_8561cfed.

Scope reviewed: code commit `8bcb9b9d` (word drills rotate across two prompt
families, apps/desktop/src-tauri/src/lib.rs +191) and `8a8b34c6` (ladder
gradeability guard + RU/JA goals.yaml ladder data + fixtures + guard tests),
ledger close `95908f4e`, evidence `state/evidence/FIX-M2-SUPPLY-RU-001/`
incl. RUN 5 re-walk (evidence commits 8a3bece7, 4a7c0613). Explicitly NOT
re-reviewed here: `4a9ae24e` (listening rotation) — belongs to
FIX-M2-BANDLEAK-002, reviewed under REVIEW-FIX-M2-BANDLEAK-002 (t_1da54a70).

## Verdict

**approved-with-notes** — SPEC PASS, STANDARDS PASS with notes. One proposed
FIX card (audit tooling, not engine), below.

## Axis (a) SPEC — PASS

**Mechanism genuinely widens the earned-item pool; not relabeling.**
1. The rotation makes one word two honest prompts, not two relabelings: forward
   shows the word and the answer is the gloss; reverse shows the gloss and the
   answer is the word (`practice_build` prompt/answer/option/dedup/reading/
   display all swap together; `reading` is None in reverse so no answer leak).
   The prompt sides and the graded answer sides are different — a genuinely
   different task, matching the documented policy
   (docs/assessment/MASTERY_POLICY.yaml `min_distinct_prompts: 2`, line 126;
   revision 0.2.0 R04 fallback-to-activity-identity is exactly the cap the fix
   addresses: repetitions of one task could no longer masquerade as diversity,
   so real diversity had to be added, not re-tagged).
2. The widened pool is measured at the consumer end, not at the family stamp:
   m2probe replay 1/60 → 36/60 hard edges satisfied (all evidenced
   recall-meaning edges cross Independent, was 0), then the RUN 5 clean-worktree
   60-day walk serves 296 DISTINCT new non-review plan items over days 31-60
   (chained first-seen parser; fidelity gate: reproduces the official M2
   exp-metrics [3,2,0×28] exactly from committed raw logs before any new number
   was trusted). I re-verified the table arithmetic independently:
   sum(per_day)=296, days_with_new=30/30, max starvation run=0. The items come
   from newly unlocked units, not from drill-family relabels.
3. Independent corroboration beyond the card's own evidence: LEARNER-REVIEW-M3
   re-measured days 61-90 on the fixed engine — 293 new non-review, 30/30 days,
   run 0. The mechanism holds a full month past the acceptance window.

**Defaults preserve old-pack behavior.** No pack-schema field, no version gate:
rotation keys only on (content_id, utc_day), so every existing pack works
unchanged data-wise; repo pack versions rode the data fix (ru 0.5.2 / ja 0.4.5).
The kanji claim in the code comment was verified in-tree: `practice_build`
dispatches kanji ids to `kanji_task_build` for BOTH `RecallMeaning` (7960-7965)
and `OrthographyRecognition` BEFORE the lexicon word-drill code, and the
submit-side stamp is gated on `lexicon_entries(...).any(id)`, so kanji ids keep
the item-as-prompt rule exactly as the comment says — the wall-clock-keyed
`kanji_drill_uses_existing_dimensions_and_srs_gates_resurfacing` test (no
DrillDayGuard) is therefore not day-sensitive. The pre-existing full-suite runs
after the rotation (FIX-M3 lane, 2026-11-29, full `cargo test -p lts-desktop`,
268/267 passed with the single failure pre-existing at be50dc21 and tracked as
FIX-JA-LADDER-TEST-001) give no counter-evidence.

**Out-of-scope additions: none found.** The choice-dedup change (`seen` set +
trim-empty filter, replacing `e.gloss != entry.gloss`) is required for correct
reverse-direction choice construction; the reading/display swaps are the
answer-leak guard. Both are in-mechanism. 8bcb9b9d touches exactly lib.rs.

**The M4 key-conflict class (139 ru / 109 ja `answer.key-conflict`): the engine
lane DID straddle it — deliberately, and correctly.** The rotation by design
gives one content id two different correct-answer keys (gloss vs word) on
different days. That is the whole point (two honest prompts) and the engine is
proven right per-occurrence: 1447/1447 graded choice submits with server
`correct_choice` in that serving's choices, 0 violations
(M4 mech-pass/keyconflict-occurrence-proof.json). The defect is in the audit
tooling, which keys its answers file per content id and therefore flags a
correct engine as a conflict — third recurrence of the same class
(M2-D-004 → M3-D-007 → M4-D-009, adjudicated known-limit each time).
=> proposed FIX card below.

**Omission check — untested rotation parity:** the shipped test
(`word_drills_span_two_prompt_families_and_reach_independent`) covers family
rotation over a fortnight, both task directions, evidence naming the direction,
and `Independent` deriving from one success per family — the binding-constraint
invariant, well chosen. Not covered (accepted, recorded as notes, not defects):
cross-item parity of the fnv1a%2 split (statistical, not contract), and the
non-firing of the submit branch for non-lexicon ids (code-gated by
`lexicon_entries(...).any()`, verified by reading).

## Axis (b) STANDARDS — PASS with notes

- Commit/ledger hygiene: code commits separate from ledger close 95908f4e
  (task-state + KANBAN.md only); evidence paths in task-state all EXIST on
  disk (listed, verified); task-state flip honest (done backed by MEASURED
  acceptance + parser fidelity gate; attempts 5 = parent runs 1-2, takeover-1
  RUN 3, takeover-2 RUN 4, takeover-3 shipped — matches notes history);
  RUN 3's acceptance FAILURE recorded honestly in gates.log instead of buried.
  `python3 tools/validate_handoff.py --require-explicit-ledger-records` re-run
  at HEAD for this review: PASSED (pre-existing optional WARNs only).
- Commit messages assert only verifications that ran; the takeover commit of
  the dead lane's WIP says so explicitly and points at
  state/evidence/FIX-M2-BANDLEAK-002/sibling-takeover-gates.log (exists, real
  cargo output: fmt exit 0 + the two named tests ok with timings).
- Guard code (graph.rs) is deterministic, declarative (runner table mirrors
  ADR-0018/0036, dispatch by declared pack data, no script literals), ships a
  fail fixture + both-reference-packs-clean pin — matches AGENTS.md "treat
  content as code" and the third-party-packs-untrusted rule.
- Gate-tier discipline: lane-scoped gates only; GATE INTEGRITY statement in
  gates.log ("no test, gate script or sim script modified") consistent with
  the observed diff.
- Tests assert behavior (two prompt directions + evidence + derive), not
  implementation trivia.

Notes (not defects):
1. The takeover-commit 8bcb9b9d was gated with fmt + the two targeted tests
   only, not the full scoped-package suite; the gap closed downstream (RUN 5
   exercised the shipped binary end-to-end; FIX-M3 lane later ran the full
   lts-desktop package suite green-with-known-failure twice). Process note for
   takeover-commits: run `cargo test -p <pkg>` before committing lib.rs WIP.
2. 8a8b34c6 rides rca.md inside the code commit (convention prefers a separate
   evidence commit). Harmless; message references it.
3. The new validator errors (goal_ladder_unrunnable_dimension /
   goal_ladder_unsatisfiable) tighten install validation: previously-published
   archive versions whose ladder data predates the fix could now be rejected
   by install-time validation on new builds. Reference packs are pinned clean
   by goal_ladder_gradeable tests, so this only touches published archives —
   verify at the owner-gated republish (already pending for other reasons).
4. Rotation keys on wall-clock UTC day; every day-sensitive drill assertion
   must keep using DrillDayGuard (established K-04 convention) or it becomes a
   half-day flake class. All new tests do.
5. Kanji recall-meaning drills stay single-family (kanji_task_build, no
   rotation). Harmless today — ladder edges anchor on shared words, no pack
   gates on kanji recall-meaning — but a pack that did would hit the old
   single-family cap. Watch-list only.
6. Answer-slot position is identical across the two directions for a given
   word (pos hashes item_id, which excludes the family). Pre-existing
   determinism, not introduced by this diff; cosmetic at most.

## Proposed FIX card (engine lane straddle, tooling-side defect)

**FIX-MECH-KEYS-SCOPE-001** (tooling, priority P3): scope the
`scripts/month1_mech_pass.py` answer-keys aggregation by
(content_id, prompt family / serving side) instead of content id alone. The
two-family drill rotation (word `.drill-*` per 8bcb9b9d, listening
`.listen-to-*` per 4a9ae24e) intentionally serves two different correct keys
per content id across days; the keys-file aggregation flags them as
`answer.key-conflict` + `item.shape-drift` — 139 ru / 109 ja occurrences in
the M4 window, third recurrence of the class (M2-D-004 → M3-D-007 → M4-D-009),
each month costing a full per-occurrence re-proof (latest: 1447/1447 clean).
Acceptance: mech pass over a committed M4-window sim dir reports zero
key-conflict findings; month1_mech_pass.py itself stays gate-integrity-clean
(change is additive key scoping in the TOOL, never weakening a product gate);
learner-facing behavior untouched.

## Record

review-record.jsonl (same dir) — outcome approved-with-notes.
