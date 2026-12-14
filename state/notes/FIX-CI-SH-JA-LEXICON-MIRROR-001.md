# FIX-CI-SH-JA-LEXICON-MIRROR-001 — mirror the two ja-lexicon gate steps into scripts/ci.sh

## Origin
Discovered and measured by FIX-JA-LEXICON-V1-CI-RED-001 (board t_60c9a32f,
closed 2026-12-14): its gates.log section 5 item 1 + section 7 record that
`.github/workflows/ci.yml` runs `python scripts/check_ja_lexicon.py` and the
`test_ja_lexicon_check.py` discover step (schemas job, green since run
49307758291), but `scripts/ci.sh` — the local mirror of the python gate leg —
had NEVER mirrored them (`grep -n "check_ja_lexicon\|test_ja_lexicon_check"
scripts/ci.sh` → no match, re-measured at parent close 2026-12-14). The local
runner silently skipped the ja-lexicon gate even though CI ran it green.

Precedent for the exact shape: FIX-QA-STORIES-CI-WIRING-001 (f419bc7a) added
one discover line for test_qa_stories.py to ci.sh mirroring the sibling
script-test invocations.

## Scope (small, one file)
`scripts/ci.sh` only — two invocations mirroring the ci.yml schemas-job steps,
placed immediately before the `test_qa_stories.py` line (the same relative
position the ja-lexicon steps occupy in ci.yml):
- `.venv/bin/python scripts/check_ja_lexicon.py`
- `.venv/bin/python -m unittest discover -s scripts -p 'test_ja_lexicon_check.py'`

Out of scope: the ci.yml step order/content, the gate script itself, the pin
file, pack data.

## Acceptance (board card t_bab3cbca)
1. scripts/ci.sh carries the two invocations, nothing else changes.
2. `bash -n` clean, and one local `bash scripts/ci.sh` run shows the two
   ja-lexicon steps executing green; excerpt banked in
   `state/evidence/FIX-CI-SH-JA-LEXICON-MIRROR-001/gates.log`.
3. `validate_handoff --require-explicit-ledger-records` green; ledger close
   (task-state + ROADMAP record + KANBAN row); no publish, no tag, no version
   bump. SIM hook: harness/tooling change → one `~/.hermes/sim/lts.md` entry.

## Context pointers
- ci.yml schemas job: the two steps sit between `test_new_pack.py` and
  `test_qa_stories.py` (`.github/workflows/ci.yml` ~398-401 at card time).
- ci.sh schemas section: `.venv/bin/python` invocations, repo venv installed
  from `tools/requirements.txt` at the section head.
- The gate exits 0 with 4 allow-listed V2 romaji rows (0 hard) at HEAD; the
  pin suite is 13 tests after the parent's V1 narrowing (c95375bc).

## RUN 1 HANDOFF — 2026-12-14 (board t_bab3cbca run 1): PARTIAL, blocked on dependency
Code shipped: **8578a3ea** (ci.sh +5/-0, bash -n clean, both gates green
directly). Acceptance leg 2's full ci.sh run is BLOCKED by a pre-existing red
before the schemas section: `lint languages/ru-RU` exits 1 on 128
`lexicon_stress_missing` warnings, all in
`languages/ru-RU/lexicon/supply-2026-12-03.jsonl` (CONTENT-SUPPLY-RU-002
batch, f25f659f). Reproduced identical at pure HEAD 6492e94a in a clean
worktree — not this lane. CI never reaches lint (rust-conformance dies earlier
at the archive-drift media-restore checksum step), local cards run targeted
legs — the red sat unnoticed ~11 days. Filed as **t_fed2ce66**
(FIX-RU-LINT-STRESS-MARKS-001); this card is linked as its child and blocks
with kind=dependency, so it auto-resumes when t_fed2ce66 completes.

### Resume recipe (numbered; the frozen contract)
1. Verify main carries 8578a3ea (ci.sh) and the t_fed2ce66 stress-mark fix;
   `cargo run -q -p lts-langpack-cli -- lint languages/ru-RU` exits 0.
2. Re-run the FULL `bash scripts/ci.sh` (background, log to scratch); expect
   `CI OK` exit 0. If a DIFFERENT pre-existing red blocks instead, file it as
   its own card (t_fed2ce66 acceptance-2 pattern), block again (dependency),
   and leave the recipe here — never fix out-of-scope, never reorder sections
   or relax a gate to manufacture evidence.
3. Extract the schemas-section excerpt showing BOTH ja-lexicon steps
   executing green; APPEND it as section 7 of
   `state/evidence/FIX-CI-SH-JA-LEXICON-MIRROR-001/gates.log` (never rewrite
   earlier sections).
4. Ledger close: ROADMAP record (+ `execution_scope.optional_tasks` entry),
   task-state entry (done), KANBAN row, this file's Close section — then
   `validate_handoff --require-explicit-ledger-records` green.
5. Evidence-append commit + ledger-close commit; `kanban_complete` with the
   shas. SIM entry already appended at run 1 (append-only; add a close
   confirmation entry only if the close adds a new observed fact).

## Ledger record note
This card existed on the board from the parent's close (t_60c9a32f created it
via kanban_create); the repo ledger record (ROADMAP + task-state + KANBAN row)
is deferred to the close at resume, matching the board-only follow-up shape of
the parent's sibling card t_41101980.
## Close (run 2, 2026-12-14, board t_bab3cbca) — DONE

The dependency cleared: FIX-RU-LINT-STRESS-MARKS-001 (t_fed2ce66) landed the 128
stress marks at source (code 21d21350) and FIX-SEC-AUDIT-SERDE-001 (t_32232701)
re-pinned the serde crates (d6d6a291, e2ecb78f), so for the first time the local
mirror could reach the end of its own battery.

Acceptance, all three legs measured:

1. `scripts/ci.sh` carries the two invocations and nothing else — shipped at
   8578a3ea (ci.sh +5/-0), re-confirmed an ancestor of the close HEAD and
   re-read at the tree (lines 129-130, immediately before `test_qa_stories.py`
   at line 132).
2. `bash -n scripts/ci.sh` clean; one full local `bash scripts/ci.sh` run at a
   clean tree (HEAD 1f251d1f, 0 dirty paths) reached `CI OK` / `CI_SH_EXIT=0`.
   Both ja-lexicon steps executed green inside it — the gate's own signature
   print (`4 verb-rule violation(s) (4 allow-listed, 0 hard)`, log line 4132)
   followed by its pin suite `Ran 15 tests / OK` (line 4141), sandwiched
   uniquely between test_voice_guard (12) and test_qa_stories (5). Full
   attribution method and the verbatim excerpt: section 7b of the card
   `gates.log`; the whole battery log is banked beside it as `ci-sh-run.log`.
3. `validate_handoff.py --require-explicit-ledger-records` green at the close
   tree; ledger closed here (ROADMAP record + `execution_scope.optional_tasks`
   entry, task-state done, KANBAN row, this Close section). No publish, no tag,
   no version bump, nothing pushed by this lane.

Doctrine kept: no gate, schema, pin file or pack data touched; no section
reordered to manufacture the excerpt — the blocker was waited out through its
own card exactly as the run-1 handoff specified.

Status at this commit: legs 1-3 are met and closed. One honesty note for the
reviewer: `scripts/ci.sh` does not echo its command lines, so section 7b
identifies the two steps by three facts that hold at once in the same run
(the gate's own signature print, its unique position in the section, and
unittest `Ran` counts measured live against the discover patterns - 15 and 5
each occur exactly once) plus `set -euo pipefail` and the run reaching `CI OK`.
That is inferential rather than a command trace. A `bash -x` battery run would
be the command-name-level upgrade; it is not needed for acceptance and was not
spent this run - any card wanting it should re-run the battery under `bash -x`
and append the excerpt as section 8.
