# CONTENT-SUPPLY-JA-001 — JA frontier supply batch (A2 sentences urgent) + ladder decision stamp

Opened by POOL-DEPTH-AUDIT-001 (board t_fb4928e1), 2026-11-30. Read first:
`docs/design/SUPPLY-CADENCE-2026-11.md` +
`state/evidence/POOL-DEPTH-AUDIT-001/ja-throttle-root-cause.md`.

## Why
JA is the pack already throttling: nonreview supply fell to 8,6,6,6,6 on
sim days 266-270 and textnew troughs hit 0/0/1/1 (band 2-3) — the root
cause is the serial same-band hard-prereq ladder (A2 is a strict 10-goal
chain) exhausting the eligible slice (engine probe: exactly 6 items at
day-270 state). Frontier A2 sentence pool = 5 rows.

## Scope
1. **Owner decision stamp (blocking sub-step):** the memo proposes softening
   or fanning out the serial same-band goal prerequisites in
   `languages/ja-JP/curriculum/goals.yaml` (pack-side, validator-safe, no
   engine change). This is a pedagogy-order decision the card MUST NOT
   self-certify: if no owner grant exists in this card's comments, do the
   row authoring (below) and block ONLY the ladder edit with
   `--kind needs_input`.
2. **Row authoring:** ~250 new JA rows (≥100 sentences A2-first, ~150
   lexicon), claimed by A2/B1 unit activities, jmdict-verified readings,
   audio baked on the standard bake lane + ASR gate. Same conventions as
   the FIX-M8/M9-JA lanes.

## Acceptance
- ≥100 new ja.sent.* rows + ~150 ja.lex.* rows, schema-valid, claimed in
  unlocked-able units, audio baked + ASR-gated.
- langpack build + a desktop pack-install test green (allowed_vocab rule);
  qa gates green.
- Frontier A1+A2 unintroduced pool ≥ 550 rows after the batch (re-run the
  census program, log the number).
- Ladder sub-step: either shipped as an owner-granted goals.yaml edit with
  the grant quoted in card comments, or honestly blocked needs_input.
- No publish/tag.

## RUN 2 STATUS (2026-11-30, board t_3d973de3) — rows shipped, audio in flight

Data lane committed: `a36acd44` (pack data 0.4.13). 240 ja.lex.supply.a2-<band>
rows + 185 ja.sent.a2sup.<band>.NN rows, every form+reading pair jmdict-3.6.2
verified (32 unverifiable candidates dropped, 143 pack dups —
`state/evidence/CONTENT-SUPPLY-JA-001/verify-report.json`). Claimed by the ten
frontier units (808/810/812/814/816/818 A2 scenario units + 170/180/190/203;
sentences in content_refs AND allowed_vocab, lexicon in allowed_vocab).
Green gates on the tree WITHOUT audio: `cargo test -p lts-langpack` (all
targets incl. japanese_seed_is_install_eligible), `tools/audit_learner_copy.py`
(0 findings), `tools/qa_stories.py` (20 stories 0 FAIL).

AUDIO BAKE IS RUNNING DETACHED on the omarchy bake box — systemd unit
`lts-supja-bake`, workdir `/home/aih/LTS/supja` (pack copy synced from
`a36acd44`, media excluded; ids = `ids.txt`, 425), driver
`scripts/bake-repair-loop.sh <pack> japanese ids.txt 8` with
`WHISPER=$HOME/whisper.cpp/build/bin/whisper-cli
ASR_MODEL=$HOME/models/ggml-large-v3-turbo.bin`, logs `repair-rN.log`,
`qa-rN.{jsonl,log}`, convergence marker `~/LTS/supja/CHAIN.done`,
`loop.log` carries `LOOP-EXIT-<code>`. Bake-repair-loop CONSUMES ids.txt
(use the controller copy `~/.hermes/cache/scratch/ja-batch-ids.txt` to
select manifest rows). Throughput ~5 clips/min single lane — ETA ~1.5-2 h.
NOTE: this pack copy started from an EMPTY media manifest; its
`media/manifest.jsonl` therefore contains ONLY the 425 new rows after the
run (verified before merge — if other rows appear, filter by batch ids).

### MERGE RECIPE (run 3 — finish here; do NOT re-bake, do NOT re-author)
1. Gate check: `ssh omarchy "bash -lc 'test -e ~/LTS/supja/CHAIN.done && tail -3 ~/LTS/supja/loop.log; for i in 1 2 3 4 5 6 7 8; do [ -f ~/LTS/supja/qa-r$i.jsonl ] && tail -1 ~/LTS/supja/qa-r$i.jsonl | head -c 200; done'"`.
   If the loop exhausted 8 rounds with failures left, run one more round or
   treat the residuals per lts-pack-audio-qa (single-mora lex clips are the
   known failure class; a still-failing row ships text-only ONLY with a
   gates.log entry naming the id — never a manifest row without audio).
2. Copy back: rsync `omarchy:/home/aih/LTS/supja/languages/ja-JP/media/`
   (wavs + manifest.jsonl) into `languages/ja-JP/media/` WITHOUT deleting
   existing files; verify every batch id from `ja-batch-ids.txt` has both a
   wav and a manifest row whose sha256 matches the on-disk wav (python pass).
3. ASR-gate on the repo copy per the card contract:
   `.venv/bin/python scripts/qa-asr.py --pack languages/ja-JP --model
   ~/.cache/lts-bench/ggml-large-v3-turbo.bin --whisper
   state/evidence/PACK-AUDIO-VERIFICATION-001/whisper-gate.sh --lang ja
   --workers 8 --ids ~/.hermes/cache/scratch/ja-batch-ids.txt --out
   state/evidence/CONTENT-SUPPLY-JA-001/asr-final.jsonl` (lang MUST be `ja`).
   Aggregate by parsing the jsonl (`verdict()`/status rows, `.get("ratio")`);
   target: 100% ok or residuals named+justified in gates.log.
4. `cargo test -p lts-desktop --lib installing_a_pack_warms` (the
   allowed_vocab + media-completeness install gate) — must be green.
5. Census: `bash -lc 'cd /home/hunter/game-dev/LTS && .venv/bin/python
   /home/hunter/.hermes/cache/scratch/pool_census.py'` — record the JA
   A1/A2 pool line; acceptance needs frontier A1+A2 unintroduced >= 550.
   Run AFTER the media commit lands (rows are already counted by 1-4).
6. Commit exactly `languages/ja-JP/media/manifest.jsonl` as
   `feat(ja-media,CONTENT-SUPPLY-JA-001): 425 supply-clip rows baked +
   ASR-gated (pack 0.4.13)` — media rows ride separately from the data
   commit. Wavs are gitignored.
7. Write `state/evidence/CONTENT-SUPPLY-JA-001/gates.log` (gate table per
   FIX-M7 precedent) + flip task-state CONTENT-SUPPLY-JA-001 to `blocked`
   with blocker text "rows shipped + gated; ladder softening pending owner
   grant (card t_3d973de3 comments)" and evidence paths (verify-report.json
   + asr-final.jsonl + gates.log + this note). Ledger commit separate.
8. Card end-state: `hermes kanban --board lts comment t_3d973de3 "rows
   shipped <media-sha> + <ledger-sha>; gates green"` then
   `hermes kanban --board lts block t_3d973de3 "row lane DONE (gates green);
   ladder softening awaits owner grant in this card's comments" --kind
   needs_input`. The ladder sub-step is NOT self-certifiable; the card
   stays needs_input-blocked until the owner grants or waives it.

## RUN 4 STATUS (2026-11-30) — repairs shipped, audio repair lane in flight

DONE this run (do NOT redo):
- Copy-back + sha verify: 425/425 batch wavs+manifest rows verified against
  omarchy bake (script: state/evidence/CONTENT-SUPPLY-JA-001/merge_helper.py
  step-4 logic; PITFALL hit: rsync of the bake media dir CLOBBERS the repo
  manifest with the bake's 425-row copy — merge = HEAD manifest + batch rows).
- Full repo-side ASR pass on all 425 ids: 350 ok / 75 MISMATCH
  (state/evidence/CONTENT-SUPPLY-JA-001/asr-final.jsonl; the bake loop had
  graded with the `japanese` lang-code bug so its green exit was fake).
- RUN-2 DATA DEFECTS FIXED, commit f488752e:
  (a) 11 lexicon rows with dakuten-corrupted readings (U+309C, e.g. butter
      reading "ba-ta-maru") replaced with jmdict-3.6.2 attested katakana
      forms + hepburn corrected; 5 further hepburn digit-suffix rows from
      the dead run-3 tree verified + shipped; media manifest text/notes
      cleaned for the same ids.
  (b) a36acd44 shipped content_refs WITHOUT the matching
      generation_contract.allowed_vocab entries (185 a2sup sentence ids
      across the 10 units) — install-path validator rule (RU-SENTENCE-CLAIM-
      001); langpack suite caught it. NEVER revert dirty unit files without
      checking them against this list (the dead run-3 tree held this fix as
      "duplicates").
- Gates green at f488752e tree: cargo test -p lts-langpack (all targets,
  incl. japanese_seed_is_install_eligible), cargo test -p lts-desktop --lib
  installing_a_pack_warms, audit_learner_copy 0 findings, qa_stories 20/20.
- Census (live profile prof-eb071f16, days ~270): JA A2 pool 484
  (lex 274, sent 190, gram 5, unit 113) vs 397 pre-batch (+87); A1 23.
  A1+A2 total ~507 — BELOW the literal 550 acceptance number; the sim
  profile introduced A1 rows between audit and now (A1 102->23), so the
  delta is what the batch contributed (+87/+20). Honest number goes in
  gates.log; do not massage it.

IN FLIGHT (wake-cron will fire the card):
- Audio repair: systemd unit `lts-supja-bestof3` on omarchy, workdir
  /home/aih/LTS/supja, bake-bestof K=8 on the 75 failing ids
  (repair-ids.txt), output bestof-r3.jsonl (settled-row counter = progress;
  ~1.5 min/id worst case). The dead unit lts-supja-bestof2 died on a
  RELATIVE --whisper path — bake-bestof spawns whisper-gate.sh directly;
  ALWAYS pass the absolute path.
- The card is currently needs_input-blocked (ladder, attempt 2). DO NOT
  re-block (block-loop -> triage trap; see skill). The wake-cron
  `lts-supja-merge` unblocks + lets the next run do the merge.

RUN 5 = finish here:
1. Wait check: `ssh omarchy "systemctl --user is-active lts-supja-bestof3"`
   must NOT be active; `wc -l ~/LTS/supja/bestof-r3.jsonl` should be ~75.
2. Run `python3 state/evidence/CONTENT-SUPPLY-JA-001/merge_helper.py`
   (idempotent: fetches verdicts, copies winner wavs, swaps manifest rows,
   DELETES rows for ids exhausted at K, verifies wavs+sha).
3. Re-gate the repaired ids:
   `.venv/bin/python scripts/qa-asr.py --pack languages/ja-JP --model
   ~/.cache/lts-bench/ggml-large-v3-turbo.bin --whisper
   state/evidence/PACK-AUDIO-VERIFICATION-001/whisper-gate.sh --lang ja
   --workers 8 --ids ~/.hermes/cache/scratch/passed-ids.txt --out
   state/evidence/CONTENT-SUPPLY-JA-001/asr-repair.jsonl` (summary can
   crash KeyError ratio — aggregate the jsonl with .get()).
4. Census re-run (scratch pool_census.py) -> copy the census json numbers
   into state/evidence/CONTENT-SUPPLY-JA-001/ (audit dir is not this card's).
5. Commit ONLY languages/ja-JP/media/manifest.jsonl:
   `feat(ja-media,CONTENT-SUPPLY-JA-001): 425 supply-clip rows baked + ASR-gated (pack 0.4.13)`
6. gates.log (FIX-M7 table): pre-audio gates at f488752e, copy-back 425/425,
   ASR pass1 350/425, repair verdicts, residual exhausted ids named as
   text-only ships, census line, honest A1+A2 vs 550 note.
7. task-state: keep status blocked (ladder owner grant), refresh blocker
   text + evidence paths; ledger commit separate. validate_handoff green.
8. Card: comment the shas + gate table summary, then `block --kind
   needs_input` for the LADDER ONLY (this is the card's intended final
   state; run-2's block is still live so this run may just comment + let
   the planner/owner route it — prefer the explicit re-block only after
   checking `kanban show` status is NOT already blocked).

## RUN 6 STATUS (2026-11-30) — ROW+AUDIO LANES CLOSED; ladder-only block remains

DONE (do NOT redo):
- Applied run-5 finals: working-tree manifest already carried the 418 shipped
  rows (350 pass-1 + 68 repair/alt-spk finals), sha-swept 418/418 vs wavs.
- Dropped the 7 authoritative-ASR-exhausted ids (chien rusu tsugou bo-ru garou
  zutsuu rihabiri): 7 lexicon rows + 7 allowed_vocab refs (units 180/812/814/
  816/818; no content_refs existed for them) -> commit 5a30e2a3.
- Removed 72 orphan wavs from media/ (the 7 exhausted finals + 65 leaked
  __tN take files from the repair transfer) — these tripped the warning-clean
  scaffold validator (japanese_draft_seed_validates_as_scaffold, media_unlisted).
- All lane gates green at the committed tree (see gates.log table).
- Census post-merge: JA A1 102 + A2 582 = 684 >= 550 (ACCEPTANCE MET). The 7
  dropped ids sat in UNREACHABLE (allowed_vocab-only), so the headline number
  is unchanged from run-5's snapshot; UNREACHABLE lex 360 -> 353 confirms the drop.
- Commits: data 5a30e2a3, media 17ef6ee4 (message says 418, not the recipe's
  425 — honest count post-drops), evidence 58c630af, ledger <this commit>.
- task-state: status blocked (ladder only), attempts 3, evidence paths refreshed.

REMAINING = LADDER ONLY (owner gate, NOT self-certifiable):
- Needs an owner grant quoted in card t_3d973de3 comments softening the serial
  same-band hard prereqs in languages/ja-JP/curriculum/goals.yaml; on grant:
  edit goals.yaml fan-out, re-run langpack suite + desktop install test, ship
  as data commit + ledger, then complete the card. Until then the card sits
  needs_input-blocked — that is its intended final state.
- Related follow-up (owner-gated, separate card t_42794c24): JA-REPUBLISH-013
  republish so published archives carry the repaired media manifest.

## RUN 7 (2026-12-01) — LADDER SHIPPED, CARD CLOSED

Owner grant landed in card comments 2026-12-01 ("Yes, soften it"). Executed
the grant-scoped edit: 51 same-band goal->goal hard prereqs flipped to
helpful in languages/ja-JP/curriculum/goals.yaml (A1 5 / A2 9 / B1 13 /
B2 24, all recall-meaning). Cross-band band-gates and the 3 pinned
comprehension-listening anchors untouched; content-target prereqs untouched.
All lane gates green at the flipped tree (full langpack suite, full desktop
--lib 272/272, qa_stories, audit_learner_copy) — table in
state/evidence/CONTENT-SUPPLY-JA-001/gates.log RUN 7 section. Card closed:
both sub-steps of the frozen contract are now shipped (rows+audio: 5a30e2a3
/ 17ef6ee4; ladder: the goals.yaml data commit named in the ledger record).
