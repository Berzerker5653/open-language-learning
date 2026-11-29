# REVIEW-FIX-M2-BANDLEAK-002 — two-axis review verdicts (2026-11-28)

Reviewer lane: board t_1da54a70. Reviewed commits `4a9ae24e` (engine fix:
word listening proposed in both new-item streams on declared media; listening
drill rotates hear→gloss / hear→word on the sibling day key;
`practice_submit` stamps `{word}.listen-to-meaning` / `{word}.listen-to-word`;
acceptance test NEW) and `3f5df063` (ledger close). Sibling context:
`8bcb9b9d` (FIX-M2-SUPPLY-RU-001 engine lane, takeover-committed by this
lane). Judged from git objects + a detached worktree at `4a9ae24e` — the
shared tree carried TODAY-SLIM-001 WIP and was never touched.

## AXIS (a) SPEC — PASS WITH DEFECTS (1 MAJOR)

Scope conformance — VERIFIED, exactly the card's four pieces, no
out-of-scope additions, no pack/version/publish touched (diff is lib.rs only):
- `add_new_item_candidates` AND `progression_items` both push
  `ComprehensionListening` for lexicon ids gated on `media_ids(...)` (manifest,
  never a guess). `media_ids` is infallible (empty set ⇒ no listening — fail-closed
  in the right direction).
- `practice_build` extends the day-key rotation to `ComprehensionListening`;
  transcript hidden BOTH directions (`surface` is None unless RecallMeaning,
  `reading` None for listening) — and the reverse choice set is word forms
  (sound-to-form), forward is glosses. Playback path exists: `listening_audio_at`
  resolves `media/<word-id>.wav` ("both words and sentences are listenable").
- `practice_submit_inner` stamps the `.listen-*` namespace; recall uses
  `.drill-*` — disjoint by construction, dimension-collision impossible.
- Acceptance test NEW; `proposed_listening_items_point_at_audio_the_pack_declares`
  re-pinned to the stronger media-coverage contract; `claimed_orphan...`
  function body absent from the diff (UNEDITED claim verified).
- Full-walk reachability deferral is honest AND already honored downstream:
  FIX-M2-SUPPLY-RU-001 TAKEOVER-3 shipped the 60-day re-walk (30/30 days
  receiving new items) after this commit.

Earnability — INDEPENDENTLY RE-VERIFIED, not trusted from logs: the
acceptance test re-run in a detached worktree at `4a9ae24e` with hardlinked
media — `simulated_word_listening_practice_unlocks_the_hard_comprehension_rungs`
**ok** (165s): all 4 RU + 6 JA gate words derive Independent from exactly the
two listening families; 44/44 RU + 3/3 JA hard edges `prereq_satisfied`; the
test also re-pins that the packs still DECLARE 44/3. `claimed_orphan...` ok,
`word_drills_span_two_prompt_families...` ok, `proposed_listening_items...` ok.
Log: `verify-targeted-4a9ae24e.log`.

### DEFECT-1 (MAJOR, newly measured by this review) — day-flaky suite: 5 stranded forward-only drill tests
The card asks explicitly whether the lane strands now-stale assertions pinned
to the old contract. It found one class it did not fully repair. `8bcb9b9d`
made the word-drill prompt DIRECTION wall-clock dependent
(`lex_drill_reverse(content_id, drill_day())`, parity of UTC day). Five lexicon
drill tests read forward-only invariants (gloss among choices, furigana shown)
with NO `DrillDayGuard`, so they go red on every UTC day where the fixture
word's parity is reverse — deterministically ~half the days, reproducible on
main, not flaky-within-a-day:

Full lts-desktop lib suite re-run at `4a9ae24e` (lib.rs byte-identical to HEAD)
on UTC day 20786 = **262 passed; 5 FAILED; 2 ignored**
(`suite-utc29-red.log`; the same suite was 267/0/2 the previous UTC day
20785 in the lane's `suite-final.log` — the day key flipped ALL five fixture
words at 00:00 UTC between the two runs):
- `tests::recorded_attempts_keep_retry_practice_and_genuine_variation_apart`
  (lib.rs:22628 "the correct gloss is among the choices") — the lane
  RE-PINNED this test's family assertion but left the day-blind gloss lookup
  upstream of it; the re-pin itself is correct.
- `tests::running_the_authored_stages_makes_independent_reachable` (:13587, same panic)
- `tests::new_profile_gets_first_lessons_and_runner_records_evidence` (:19557 `t1.choices.contains("hello")`)
- `tests::listening_runner_hides_transcript_and_schedules_listening_row` (:20473 unwrap on None choice index)
- `tests::reader_fades_scaffolds_and_reveals_record_support` (:22765 furigana None — `reader_display` is only served on forward days)

Root cause sits in `8bcb9b9d` (sibling card), but the BANDLEAK lane owned the
stranded-pin sweep for this exact mechanism (its own commit message names it
"stranded bookkeeping of the 8bcb9b9d takeover") and repaired 1 of the class.
Proposed FIX card (controller to create; NOT created here per protocol):
**FIX-DRILL-TEST-DATEFLAKES-001** — make the five wall-clock lexicon-drill
tests day-aware: wrap in `DrillDayGuard::new(day)` (both parities where the
test cares about direction), or pick the expected answer from
`lex_drill_reverse(content_id, drill_day())`; acceptance: suite green run on
two consecutive UTC days (a forward and a reverse parity day for the fixture
words — konnichiwa flips at 20786/20787 boundary, verify per day).

## AXIS (b) STANDARDS — PASS (one inherited hygiene note)

- Code commit `4a9ae24e` vs ledger commit `3f5df063` cleanly separated; commit
  messages assert only verifications that ran (run-history section is candid:
  RUN 1 cap death, both failed reachability test variants, the deferred census).
- Evidence paths in task-state all exist on disk and match their names;
  suite-prepatch vs suite-final delta honestly explains the single prepatch
  failure. `state/notes/FIX-M2-BANDLEAK-002.md` carries the frozen decisions
  and the RUN 1/RUN 2 history.
- ROADMAP insert surgical (required_for_desktop_1_0: false + matching
  `execution_scope.optional_tasks` entry); KANBAN.md done row accurate.
- `python3 tools/validate_handoff.py --require-explicit-ledger-records` re-run
  in a detached worktree at `3f5df063`: **PASSED** (exit 0; WARNs are the
  pre-existing optional-task set).
- `claimed_orphan` UNEDITED claim verified mechanically (`fn claimed_orphan`
  does not appear in the code diff).
- No doc update owed: repo greps found no live doc asserting the retired
  "words never ride listening" contract (ADR-0016 is an audio-provenance ADR
  with its amendment header; docs/04's listening rules describe pack spec,
  still true).
- fmt/clippy accepted from committed lane logs (not re-run by this review).
- HYGIENE NOTE (inherited, non-blocking): `8bcb9b9d` was takeover-committed
  with only two targeted tests; a full lib suite at that moment would still
  have been green (day 20785 parity) — but the class shows takeovers should
  run the touched package's full suite, not a pair of targeted tests.

## VERDICT

SPEC: PASS WITH DEFECTS (DEFECT-1 MAJOR, test-robustness class, reproduced on
main). STANDARDS: PASS. Engine behavior itself: no defect found — the rung is
genuinely earnable (independently re-derived). Board outcome: card's shipped
work stands; DEFECT-1 needs the proposed FIX card before the suite can be
called day-clean.
