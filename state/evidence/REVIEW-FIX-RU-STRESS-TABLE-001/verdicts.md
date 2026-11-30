# REVIEW-FIX-RU-STRESS-TABLE-001 — two-axis review record

Reviewer: hermes-default (ai-assisted), 2026-11-29. Board t_7e6d4311.
Lane reviewed: code `65503a2e` (test(ru-stress-gate): placement-scheme invariant + ground truth) + ledger `e1b552cf` (RCA + baseline 81/0 + spot audit + task-state done), against card FIX-RU-STRESS-TABLE-001 (board t_35012b8b, contract `state/notes/FIX-RU-STRESS-TABLE-001.md`).

**Verdict: APPROVED-WITH-NOTES — both axes PASS. 0 in-lane defects. 3 follow-up FIX candidates (pre-existing / bookkeeping scope) + 1 process lesson. See `review-record.jsonl` for the machine record; `verify.log` for the independent re-measures.**

## Axis (a) SPEC — PASS

The card asked for: RCA of the scheme divergence; rebuild the vendored stress-paradigm
table so `scripts/check-ru-stress-paradigm.py --check` is usable and green (the
вода=[[4]] corruption premise); mechanical invariant test vs hand-checked ground truth;
`--check` re-run ONCE; NEW baseline recorded; spot-audit M4/M5 confirmations.

- **Nothing less.** Every acceptance item is present and verifiable: RCA (`rca.md`),
  invariant test (`table_invariant()` in `scripts/test_check_ru_stress_paradigm.py`,
  CI-wired at `.github/workflows/ci.yml:393` — pre-existing wiring, verified by
  `git log -- scripts/test_check_ru_stress_paradigm.py` that the file was born in
  `d6cd165c` and the only prior commits are the gate's own), one `--check` run
  recorded (`gates.log` §3: 5243 tokens, 4492 SUPPORTED / 625 UNVERIFIED / 45 SUSPECT /
  81 VIOLATION, 81/81 allowlisted, 0 new), spot audit with the loud FLIP
  (`spot-audit.md`: запчасть = pure gate artifact, served form norm-correct in every
  era; я́иц confirmation stands; 3 comparatives stand as source-dispute violations).
- **Nothing more.** Code commit touches exactly one file (the CI battery test). Ledger
  commit touches exactly evidence + notes + task-state. No product code, no table
  content, no workflow changes. No out-of-scope additions found.
- **The honest deviation.** The card's premise (rebuild the corrupt table) turned out
  to be already satisfied at card-open time: the table on main IS the RUN-2 rebuild
  (`d7de48f7`, ~2.5 h before the card opened), and вода=[[4]] was a scheme misread
  (char-index, not vowel-count). The worker did NOT fabricate a no-op "rebuild" commit;
  it proved provenance (byte-identical fresh `--build-table` from pinned `c39322c`) and
  shipped the permanent guard instead. This is the correct ship, not an omission.
- Premise-origin note (process, not lane defect): M5-D-006 wrote "CORRUPT" from the
  pre-`d7de48f7` table + the scheme misread; the card inherited it unchallenged.

## Axis (b) STANDARDS — PASS, with 2 notes and the follow-ups below

Independently re-verified (never trusted the lane's self-report):

1. **Battery green at the shipped commit** — detached worktree at `e1b552cf`, repo venv
   python: exit 0; tokens 5243 / 81 VIOLATION / gate OK — byte-matches `gates.log`.
2. **RCA anomaly counts independently re-derived** — ran the vowel-landing scan myself
   over all three historical tables from git: RUN-0 `d6cd165c` = **3997** (запчасть
   [[6]]=с, экосистема [[9]]=м, тотчас [[2,6]] no singletons), RUN-1 `d6bb9f66` =
   **3234**, current = **0**. Matches the RCA exactly.
3. **Determinism independently re-verified** — fresh clone at `c39322cb50aec024dd46aa182796520f77bf3dab`,
   fresh `--build-table`: semantic deep-compare against the vendored table = **True**
   (104239 surfaces / 105401 heads / 109866 lines). See DEFECT-2 on the sha method.
4. **Ledger hygiene** — separate `test(...)` code commit + `ledger(...)` commit; all
   four task-state evidence paths exist; `updated` is a bare date; status `done` legal;
   `active_task: null` with no `in_progress` task; `required_for_desktop_1_0: false`
   present; `validate_handoff.py --require-explicit-ledger-records` PASSED at
   `e1b552cf` (3373 files; only pre-existing optional-task WARNs).
5. **Test quality (strong)** — the invariant is purely mechanical (vowel-landing,
   singleton-expansion, placement_heads-subset: no linguistic judgment needed to fail a
   corrupt table); the self-teeth asserts positively prove the scanner rejects both
   historical corruption shapes; the 11 ground-truth rows carry external provenance
   (gramota metaslovar / ru.wikt IPA) independent of the source the table is built
   from; re-ran green independently.

## DEFECTS / FOLLOW-UPS (suggested FIX card titles — planner creates)

- **DEFECT-1 (licensing risk, pre-existing at vendoring time `d6cd165c`, surfaced by
  this review).** The vendored table derives from `gramdict/zalizniak-2010`, whose
  pinned README (verified at `c39322c`, §Лицензирование) states **CC BY-NC** —
  non-commercial only — and that a **commercial license is required even for
  derivatives** (pymorphy/mystem named explicitly). No license record exists anywhere
  in the repo: not `languages/ru-RU/licenses.jsonl`, not `docs/SOURCES.md`, not
  THIRD-PARTY-NOTICES; the table meta says only "licenses marked for human review".
  Repro: `grep -i zalizniak languages/ru-RU/licenses.jsonl` → no hit;
  `git -C <clone at c39322c> show HEAD:README.md` → CC BY-NC section.
  The table is build/CI tooling (not shipped in the pack or app — no
  pack/app build reference exists), which narrows exposure, but the project's release
  licensing decision must see this.
  Suggested card: **"FIX-ZALIZNIAK-LICENSE-RECORD-001 — record the CC BY-NC posture of
  the vendored Zalizniak-derived stress table (licenses.jsonl + THIRD-PARTY-NOTICES +
  commercial-license question for the owner before any commercial release)."**
- **DEFECT-2 (evidence reproducibility).** `gates.log`/`rca.md` assert the payload
  sha256 `eac18e38…` but do not record the serialization method; the natural round-trips
  give different hashes (e.g. `sha256(json.dumps(obj, ensure_ascii=False))` =
  `d4592a4a…`). The substantive claim holds (independent semantic deep-compare = True),
  but the log should name the method or cite the deep-compare.
  Suggested card: fold as a one-line evidence annotation into DEFECT-1's lane or a
  chore(evidence) mini-card **"CHORE-STRESS-TABLE-EVIDENCE-METHOD — record the payload
  hash serialization method in FIX-RU-STRESS-TABLE-001 evidence."**
- **DEFECT-3 (stale superseded claims — bookkeeping).** Three live records still assert
  the old corrupt-water=[[4]] premise with no pointer to the RCA: ROADMAP card title
  (`tasks/ROADMAP.yaml:4419`), `state/evidence/LEARNER-REVIEW-M5-001/defect-ledger.md`
  M5-D-006 disposition (untouched by `e1b552cf`), and `tasks/KANBAN.md:101`
  (learner-review-m5 row "CONFIRMED CORRUPT"). The RCA lives only in its own evidence
  dir. Repro: read any of the three; none mentions `d7de48f7` or the scheme misread.
  Suggested card: **"LEDGER-STRESS-RECORD-SYNC-001 — reconcile ROADMAP title,
  LEARNER-REVIEW-M5-001 defect-ledger M5-D-006 and KANBAN.md with the
  FIX-RU-STRESS-TABLE-001 RCA (corruption was historical; card premise was a scheme
  misread)."**
- **Process lesson (no FIX card; planner/controller)**: cards derived from learner
  reviews must re-verify the headline evidence against current HEAD before opening as
  P1 — this card's premise was ~2.5 h stale at creation (the fix `d7de48f7` had landed
  the same day). Cost: one full card cycle, absorbed honestly.
- **Hotspot**: `scripts/test_check_ru_stress_paradigm.py` is now edited by two live
  lanes (this lane `65503a2e`, FIX-M3-CONTENT-RU-002 RUN 3 `509424f2` + sibling WIP
  dirty in the tree), and the 81/0 baseline recorded here is **already superseded to
  58** on current main by the RUN-3 sidecar. Any future `--check` baseline comparison
  must read from current HEAD, not this card's record.

## SIM

Not applicable — this card changed no harness/config/skills/tooling beyond this review
record (product-repo evidence + one KANBAN.md ledger row).
