# FIX-DRILL-TEST-DATEFLAKES-001 — five lexicon-drill tests are wall-clock dependent

Board: `t_87081473`. Opened from `REVIEW-FIX-M2-BANDLEAK-002` DEFECT-1 (MAJOR),
frozen contract in `state/evidence/REVIEW-FIX-M2-BANDLEAK-002/verdicts.md`.

## The defect (measured, not theorised)

`8bcb9b9d` (FIX-M2-SUPPLY-RU-001 engine lane) made the word-drill prompt
**direction** key on the UTC day — `lex_drill_reverse(content_id, drill_day())`
— and `4a9ae24e` (FIX-M2-BANDLEAK-002) extended the same day key to the
comprehension-listening choice set. Five `lts-desktop` lib tests kept reading a
forward-only invariant (gloss among the choices, furigana served) with no
`DrillDayGuard`, so they are red on every UTC day whose parity is reverse for
the fixture word:

| test | day-blind pin |
| --- | --- |
| `running_the_authored_stages_makes_independent_reachable` | choice `hello` (lib.rs:13586) |
| `new_profile_gets_first_lessons_and_runner_records_evidence` | choice `hello` + `surface == こんにちは` (19557/19558/19561) |
| `listening_runner_hides_transcript_and_schedules_listening_row` | choice `hello` (20473) |
| `recorded_attempts_keep_retry_practice_and_genuine_variation_apart` | choice `hello` (22627) |
| `reader_fades_scaffolds_and_reveals_record_support` | `furigana == わたし` — `reader_display` is only consulted on the word-shown direction (22765) |

Reproduced by the review at `4a9ae24e`: 262 passed / 5 FAILED on reverse-parity
UTC day 20786, 267/0 on forward-parity 20785. Re-reproduced by this card at
`455ea8c7` on 2026-11-29 (UTC day 20786): the five fail, 264 filtered out
(`state/evidence/FIX-DRILL-TEST-DATEFLAKES-001/baseline-reverse-day.log`).

## Frozen decisions (do not re-litigate)

1. **The engine is right; the tests are wrong.** The rotation semantics
   (`lex_drill_reverse`, day-keyed, two honest prompt families) were
   reviewed-and-passed by `REVIEW-FIX-M2-BANDLEAK-002`. This card changes no
   production behaviour — `apps/desktop/src-tauri/src/lib.rs` **test module**
   only.
2. The day-aware contract a test must pin instead of a literal:
   - `recall-meaning` forward (`!lex_drill_reverse`) → prompt = entry surface,
     answer = gloss, and only this direction renders the READ-001 reader
     (furigana/romaji/`faded_by_mastery`);
   - `recall-meaning` reverse → prompt = gloss, answer = surface, reader
     scaffolds are `None` because no word form is shown;
   - `comprehension-listening` word path → transcript hidden in BOTH directions
     (`surface`/`reading` `None`); forward answer = gloss, reverse answer =
     surface. Sentence listening (`listening_sentence_task_build`) does **not**
     rotate and stays as is.
3. Scope is the five named tests plus the shared test helpers they need. The
   orthography runner (`orth_task_build`, `orth_drill_recognize`) already has
   its own guard/tolerant pins (FIX-LETTER-DRILLS-001) and the kanji runner does
   not rotate — both swept, nothing else in the class.

## Fix shape

Shared `#[cfg(test)]` helpers next to `DrillDayGuard`'s use site:

- `lex_forward_day(content_id)` / `lex_reverse_day(content_id)` — locate a
  deterministic forward and reverse day for one content id (same
  scan-a-window style as `word_drills_span_two_prompt_families...`).
- Four of the five tests are parity-agnostic once the answer is picked
  day-aware, so their whole body runs **twice**, once per pinned day, each
  iteration with a fresh temp dir/profile so mastery state cannot leak between
  parities.
- `reader_fades_scaffolds_and_reveals_record_support` is *not* parity-agnostic
  (its subject is the reader, which exists only in the word-shown direction):
  its scaffold legs stay pinned to a forward day, and it gains an explicit
  reverse-day leg pinning the honest reverse contract (gloss prompt, no
  furigana/romaji because no word is shown, answer = the word form, graded
  correct).

## Acceptance + evidence

1. The five tests exercise **both** parities in one run (guard-pinned days, not
   wall clock) — `five-tests-both-parities.log`.
2. Mutation check: with `lex_drill_reverse`'s parity inverted in a **throwaway,
   never-committed** worktree, the five tests must still pass (a day-blind
   literal would fail). This is the both-parities proof that does not require
   waiting for UTC midnight — `mutation-flip-parity.log`.
3. `cargo test -p lts-desktop --lib` fully green at the commit, UTC day recorded
   in `gates.log`. The second consecutive-UTC-day run: see the deferred line in
   `gates.log`.

## Resume recipe (if this run dies)

1. `git log --oneline -5 && git status --short` — if `feat/fix(desktop)` commit
   naming this card exists, the code is landed; continue with gates/ledger only.
2. Gates (lane tier): `cargo fmt --all --check`;
   `cargo test -p lts-desktop --lib -- new_profile_gets_first_lessons running_the_authored_stages listening_runner_hides_transcript reader_fades_scaffolds recorded_attempts_keep_retry`;
   `cargo test -p lts-desktop --lib` (full); scoped
   `cargo clippy -p lts-desktop --all-targets -- -D warnings` on the touched
   package only.
3. Ledger: flip this card to `done` in `state/task-state.json` (evidence =
   notes + `gates.log` + the two logs above), move the `tasks/KANBAN.md` row,
   run `python3 tools/validate_handoff.py --require-explicit-ledger-records`,
   then a separate `ledger(FIX-DRILL-TEST-DATEFLAKES-001): done …` commit.
4. Pure product-code card (tests under `apps/`): **no** `~/.hermes/sim/lts.md`
   entry.
