# REVIEW-FIX-RU-LEX-MOCH-001 - two-axis review (Pocock pairing) of FIX-RU-LEX-MOCH-001

Reviewer: hermes-default (ai-assisted). Date: 2026-12-22. Board t_20869f54.
Target lane: board t_f0bb070e - ceremony 120cc338, content 75c77c5c, ledger close b44dbda8.
Reviewed tree: HEAD 5e1d6283 (lane tip 75c77c5c is an ancestor; `git merge-base --is-ancestor` verified).
Outcome: APPROVED - axis (a) SPEC PASS, axis (b) STANDARDS PASS. 0 blocking defects, 0 mandatory FIX cards, 4 OBS (2 housekeeping proposals for the planner).

Reviewer discipline: every number below is either copied from a byte-verified log or recomputed in this session. Nothing is quoted from the lane's prose.

## AXIS (a) SPEC - 5/5 acceptance checks PASS

### 1. The shipped row is genuinely doctrine-(b) shape - PASS (re-measured, not accepted)

- `git show 75c77c5c --stat` = exactly `languages/ru-RU/lexicon/supply-2026-12-16-ru5.jsonl` +1
  and `languages/ru-RU/media/manifest.jsonl` +1; `git diff --name-status 120cc338^ HEAD` lists
  no `scripts/` path at all: `scripts/derive-ru-forms.py` and
  `scripts/data/derive-ru-forms-holdouts.jsonl` are byte-untouched.
- `parse("мог")` in the repo venv (pymorphy3 2.0.6 + pymorphy3-dicts-ru, reviewer's own call):
  a SINGLE DictionaryAnalyzer parse `VERB,impf,intr masc,sing,past,indc` score 1.0,
  normal_form `мочь`. The shipped row's primary form is that surface (`is_primary: true`).
- `parse("мочь")` reproduces the banked tie exactly: three DictionaryAnalyzer parses at
  0.333333 (`NOUN,inan,femn sing,nomn` / `NOUN,inan,femn sing,accs` / `INFN,impf,intr`).
- COUNTERFACTUAL PROBE (the proof the lane did not run, and the reason doctrine (a) is genuinely
  impossible without a pin): the row was keyed by `мочь` in a copy of the row and fed to the
  UNCHANGED generator function `scripts/derive-ru-forms.py::derive()` - the generator returns
  `([], "pos-mismatch:NOUN")`. The headword-keyed verb row is refused by the POS guard exactly as
  the decision record claims.
- PARADIGM CLOSED: the same `derive()` call on the SHIPPED row returns `([], "")` - the generator
  proposes zero additional surfaces, i.e. `forms[]` (40 surfaces) is exactly the lexeme closure of
  the keyed surface. With `derive --check` exit 0 (battery, both the lane run and this re-run),
  forms[] is proven to be neither wider nor narrower than the generator's output.

### 2. Census attribution is PROVEN, not asserted - PASS (independently recomputed)

Method (reviewer's own): `tools/vocab_coverage_census.py` run twice with the repo venv -
BEFORE in a detached `git worktree add --detach` at `75c77c5c^` (resolved tree 120cc338, no moch
row; lexicon diff vs HEAD = exactly 1 inserted line; the census tool byte-identical across the two
trees by `git hash-object`), AFTER at HEAD. Outputs: `rev-census-before-recompute.json`,
`rev-census-after-recompute.json` in this directory.
- Canonicalised SHA-256 of the comparison sections (tool/pack/parent_tokenization/
  corrected_tokenization/classification):
  before: banked `ecfec224f9b97556...` == recompute `ecfec224f9b97556...` IDENTICAL
  after:  banked `cee4390cec4aac94...` == recompute `cee4390cec4aac94...` IDENTICAL
  -> the banked pair is not hand-edited; it is what the tool produces at those two trees.
- Entry-set diff of the two: removed == exactly {'мог': 3, 'может': 1}, added == none,
  count-changed == none. Closed lane untouched (33 types / 583 tokens). Open lane 295/348 ->
  293/344 = -2 types / -4 tokens, which is exactly those two entries leaving the class
  `untaught-lexeme` (294/347 -> 292/343); `artifact` 1/1 and `form-of-taught-lemma` 0/0 unchanged.
- Counting convention verified before accepting the delta: `types` = unique lower-cased,
  U+0301-stripped surfaces, `tokens` = occurrences, counted over `sentences/*.jsonl` learner text
  against the taught-surface set built from every lexicon row's `forms[]`; the cited pair comes
  from the `corrected` tokenization (the authoritative lane; the `parent` acute-split lane is
  reported alongside and drops by the same 2/4 because neither surface carries an acute);
  `open_class` = {artifact, form-of-taught-lemma, untaught-lexeme}, function words excluded.
  No double-counting (the 2x trap is a scanner counting raw line text AND re-serialised JSON; this
  tool tokenises parsed `text` fields only).
- POS/lemma of the two removed surfaces re-measured independently: top parse of both is
  lemma `мочь` POS VERB - so the attribution label `lemma=moch pos=VERB` is correct.

### 3. The one piper clip has a real ladder verdict and a consistent sha - PASS

- `asr-lane-verdicts.jsonl`: shipped take `ru.lex.sup5.moch.irina` ok ratio 1.00 (heard
  "{'Мочь.'}"), and the rejected first take MISMATCH ratio 0.73 (heard
  "{'Очень.'}") - plus the two further voices also recorded.
  `lane-ladder-report.jsonl` names the same pair with `voice`, `seconds` and `selected: true`.
- On-disk clip `languages/ru-RU/media/ru.lex.sup5.moch.wav`: sha256
  `3c127ad43e9371eba0905289512595567f5357aef348be8a998fb0e73c9b442d`, 25132 bytes - EQUALS both
  the `media/manifest.jsonl` row (sha256 + bytes) and the ladder report's `wav_sha256`. Duration
  0.569 s is inside the 1-vowel short-word tier cap (1.00 s) named in the lane record.
- The clip's `text` field is byte-identical to the lexicon row's reading ({RD}) - the pack
  convention "audio is fed the reading" holds.

### 4. Zero overlap with ru.lex.sci.smog is machine-checked - PASS (reviewer's own computation)

Set of 40 surfaces of `ru.lex.sup5.moch` INTERSECT the 28 surfaces of `ru.lex.sci.smog` = {}.
Stronger form also checked: no other lexicon row in the whole pack (4785 rows across all shards)
shares ANY surface with the new row - so no duplicate-surface contamination either.
(`{'может'} vs `{'сможет'}: distinct strings.)

### 5. Nothing out of scope rode the commits - PASS

`git diff --name-status 120cc338^ HEAD` = the 2 data lines + the lane's own
`state/evidence/FIX-RU-LEX-MOCH-001/**`, `state/notes/FIX-RU-LEX-MOCH-001.md`,
`state/task-state.json`, `tasks/KANBAN.md`, `tasks/ROADMAP.yaml`. Nothing else.
- pack version unchanged: `languages/ru-RU/manifest.yaml` version 0.5.7 at 75c77c5c and at HEAD;
  `git tag --contains 75c77c5c` = none; no publish artifact touched.
- `words.jsonl` untouched (absent from the diff; the lane's numstat record agrees).
- media manifest grew by exactly one line (6074 rows after, 6073 before - consistent with the
  hunk header and with the battery's `rows 6074`).

## AXIS (b) STANDARDS - PASS

### Repo conventions (AGENTS.md + CODING_STANDARDS.md)
- Content-as-code: the row is schema-shaped (id/status/forms/readings/glosses/sources/generation/
  notes/part_of_speech), `status: draft` with an explicit "Human review required" flag, and the
  `sources[]` entries are source-registry ids (`ru-original`, `zalizniak-2010`) - the
  jmdict-style prose-in-sources[] error class is absent, which matters because only the
  install-path tests catch that.
- Research discipline (docs/18 posture): the Zalizniak placement is cited BY LINE NUMBER ONLY
  (`Глаголы/Ь.txt:19586` for the verb entry, `Нарицательные/Ь.txt:5480` named to show the two dictionary entries are distinguished);
  no dictionary text is reproduced in the row or in the ledger prose.
- Provenance is real: `generation.{method, tool, model, date, notes}` present and dated
  2026-12-22, and the derive PROVENANCE sentence is the generator's own static text (the
  "appended 2026-11-28 by scripts/derive-ru-forms.py" phrase appears on 4112 of 4785 rows - it
  is the generator constant, not this lane's typing, so the date mismatch with generation.date is
  pre-existing pack-wide behaviour, not a lane defect).
- Privacy/offline/accessibility: not touched by this lane (pack data only).

### The Zalizniak verb line was verified against an independent banked source
The dictionary checkout is reference-only and is NOT on this box (`sources.jsonl` says
verification pointer only), so the citation was verified against the PARENT lane's banked
`state/evidence/FIX-RU-CORE-LEXEME-SUPPLY-001/zalizniak-lines-candidates.json`, which holds the
line text for both homographs: `Глаголы/Ь.txt:19586` = "2/мочь нсв нп 8c/b (-г-)"
(homograph 2, imperfective verb, intransitive, alternating -г- - exactly the taught lexeme),
while `Нарицательные/Ь.txt:5480` = "1/мочь ж ..." (homograph 1, feminine noun). The row cites the VERB line.
The stress claim was verified against the vendored table itself:
`scripts/data/ru-stress-paradigm.json.gz` gives `positions["мочь"] = [[2]]` and
`placement_heads["2"] = ["мочь"]`, matching the row note verbatim.

### Ledger hygiene
- Exactly-one-in-progress rule: at 120cc338 `in_progress = [FIX-RU-LEX-MOCH-001] == active_task`;
  at 75c77c5c unchanged; at the close commit b44dbda8 `in_progress = []` and `active_task = null`
  (the just-closed card is not left in the slot) - validator-legal at both ends, and
  `validate_handoff --require-explicit-ledger-records` is exit 0 in both the lane battery and this
  re-run.
- task-state `evidence` = 10 entries, ALL exist on disk (checked path by path); no prose strings.
- ROADMAP: `required_for_desktop_1_0: false` IS paired into `execution_scope.optional_tasks`
  (first entry) - the publication-policy-mismatch class is absent; the 4 acceptance bullets are
  plain scalars; `dependencies: [FIX-RU-CORE-LEXEME-SUPPLY-001]` resolves to a `done` card; all 3
  `read_first` paths exist.
- KANBAN.md carries one done row for the card and it is the row's only version (unchanged since
  the ceremony commit - see OBS-4).

### Commit-message honesty (every completed-tense claim maps to a banked line)
- "16/16 battery exit 0" -> `exits.tsv` 16 rows all `0`, and `gates.log` carries 16 `== STEP:`
  sections each closed by `-- exit 0:`; tail reads `nonzero steps: 0` + `MOCH-BATTERY-DONE`.
- "validate_handoff exit 0" -> step log prints `HANDOFF VALIDATION PASSED (14707 data files
  checked)`.
- "media_drift_census rows 6074 / drift 0 / missing 0 / orphans 0" -> that exact line is in
  `gates.log`, and the reviewer re-ran the same census step green at HEAD.
- "census 295/348 -> 293/344 == exactly the mocht-family entries" -> proven independently above.
- "media exactly +1 row", "no version bump, no publish", "generator + holdouts untouched" ->
  proven independently above.
- The ASR-lane pre-flight and mc-safety claim (the one operational claim a reviewer cannot
  reproduce from the repo) IS banked, with the honest WARN that `mc-guard.timer` is inactive and
  the live gate is the process check: `gates.log` lines 958-974 record 10 PASS + the pgrep result.

### Evidence immutability
Only one commit (`b44dbda8`) ever touched `state/evidence/FIX-RU-LEX-MOCH-001/`
(`git log --oneline 75c77c5c..HEAD -- <dir>` = that one close commit). The battery wrote the
16 steps into a NEW file in a NEW directory (nothing pre-existing truncated), and the lane record
is APPENDED below an explicit `MOCH-BATTERY-DONE` marker that labels the steps above as the
immutable run. This review wrote nothing into that directory.

### The non-ASCII trap - PASS (codepoint-level, never trusting the rendered view)
- Reading of the row = `043C 043E 0301 0447 044C` (мо́чь): exactly ONE combining acute U+0301,
  attached to the base vowel `043E`, at position 2 of the unmarked surface - matching the table's
  stress position 2. Primary form = `043c 043e 0433` (мог) - no stray acute, no dropped letter.
- The media row's `text` and all 4 `asr-lane-verdicts.jsonl` `text` fields are byte-identical to
  the lexicon reading.
- Cyrillic token integrity across artifacts, by codepoint equality (not visual): `Глаголы/Ь.txt:19586` appears
  byte-identical in the lexicon row notes, the notes contract and the task-state record;
  `Нарицательные/Ь.txt:5480` byte-identical in row notes and notes contract; `мочь` present in row notes / task-state /
  notes contract / ROADMAP with no variant spelling.
- Scanner over row notes (1816 chars, 70 non-ASCII), task-state notes (1232 chars, 19 non-ASCII),
  notes contract (7130 chars, 240 non-ASCII): ZERO CJK brackets U+3010/U+3011, ZERO fullwidth
  latin U+FF01-FF5E, ZERO kana, ZERO orphan U+0301 (mark not preceded by a vowel), ZERO doubled
  acutes. The transport-damage class is absent from this lane.
- `ru_stress_gate` (`scripts/check-ru-stress-paradigm.py --check`) and `ru_stress_tests` are exit 0
  in this review's own re-run at HEAD, so the machine gate agrees with the manual codepoint audit.

## REVIEWER MACHINE PASS (this session, at HEAD, full un-piped logs)

The lane's own `battery.sh` was byte-copied with ONLY the output paths repointed
(`review-battery.sh`; the 17 step/command lines diff-identical to the lane battery) and re-run at
HEAD as the reviewer's own machine pass. Raw output: `gates.log`, `exits.tsv` in this directory.

16/16 steps exit 0 at HEAD 5e1d6283 (`exits.tsv` in this directory; full un-piped output in
`gates.log`; the log tail reads `nonzero steps: 0` then `MOCH-BATTERY-DONE`).

| step | exit | command |
|---|---|---|
| validate_handoff | 0 | `.venv/bin/python tools/validate_handoff.py --require-explicit-ledger-records` |
| ru_stress_gate | 0 | `.venv/bin/python scripts/check-ru-stress-paradigm.py --check` |
| ru_stress_tests | 0 | `.venv/bin/python scripts/test_check_ru_stress_paradigm.py` |
| derive_forms_check | 0 | `.venv/bin/python scripts/derive-ru-forms.py --check` |
| langpack_lint | 0 | `cargo run -q -p lts-langpack-cli -- lint languages/ru-RU` |
| langpack_validate_ru | 0 | `cargo run -q -p lts-langpack-cli -- validate languages/ru-RU` |
| langpack_validate_ja | 0 | `cargo run -q -p lts-langpack-cli -- validate languages/ja-JP` |
| qa_stories | 0 | `.venv/bin/python tools/qa_stories.py --pack languages/ru-RU` |
| media_drift_census | 0 | `.venv/bin/python - (source in battery.sh)` |
| langpack_test | 0 | `cargo test -p lts-langpack` |
| cargo_fmt | 0 | `cargo fmt --all --check` |
| cargo_clippy | 0 | `cargo clippy -p lts-langpack --all-targets -- -D warnings` |
| desktop_install | 0 | `cargo test -p lts-desktop --lib -- installing_a_pack_warms bundled_japanese_pack_installs_and_records russian` |
| langpack_build | 0 | `cargo run -q -p lts-langpack-cli -- build languages/ru-RU --out target/langpack-moch` |
| audit_content_tpl | 0 | `.venv/bin/python tools/audit_content_templates.py languages/ja-JP languages/ru-RU` |
| audit_learner_copy | 0 | `.venv/bin/python tools/audit_learner_copy.py` |

Load-bearing lines copied from THIS run's `gates.log` (not from the lane's):
- `HANDOFF VALIDATION PASSED (14709 data files checked)` - validate_handoff exit 0 at the tip with
  `--require-explicit-ledger-records`. (The lane's run printed 14707 for the same commit; that
  counter is environment-sensitive, so only the exit code and the empty FAIL set are compared.)
- `"entries": 4785,` ... `derive_forms_check` exit 0 - the generator agrees the committed paradigm
  is its own output (this is the datum OBS-1's 4784 disagrees with).
- `rows 6074 drift 0 missing 0 orphan_wavs 0` - media_drift_census: the shipped clip's on-disk
  bytes match the manifest hash, no drift anywhere in the pack, no orphan wav.
- `test result: ok. 6 passed; 0 failed; ... 298 filtered out; finished in 147.67s` - the DESKTOP
  INSTALL-PATH leg (`installing_a_pack_warms_its_content_for_the_first_visit`,
  `bundled_japanese_pack_installs_and_records`, `russian_contrast_arrives_as_the_packs_own_pair`,
  `russian_cyrillic_practice_unlocks_the_greetings_gate`, + 2) - so the RU-SENTENCE-CLAIM-001
  doctrine IS honoured: this pack-data lane is exercised by tests that INSTALL the pack, and the
  battery contains that leg (checked explicitly per the card - no finding).
- `20 stories, 0 FAIL: []` - qa_stories (the story/stress-vs-reading gate) green on the pack.
- `ru_stress_gate` + `ru_stress_tests` exit 0 - the RU stress-mark machine gate green, which
  corroborates the manual codepoint audit below.


## OBSERVATIONS (non-blocking; no FIX card is mandatory for this lane to stay shipped)

- OBS-1 (housekeeping, propose a one-line FIX card): `state/notes/FIX-RU-LEX-MOCH-001.md` line 85
  states "derive-ru-forms.py --check GREEN (entries 4784, touched 0, drift none)". The gate's own
  JSON says `"entries": 4785` in the lane's banked log AND in this review's independent re-run
  (my lexicon row count is 4785 too). The wrong figure exists ONLY in that notes line - not in any
  commit message, task-state record or KANBAN row - so nothing shipped is wrong, but a decision
  record carrying a number the gate never printed is the class this repo treats as a fabrication
  risk. Proposed fix: APPEND a dated correction line to the notes file (evidence immutability -
  do not rewrite line 85).
- OBS-2 (convention wording): `census-attribution.json` states the numbers but not the counting
  convention inline (types/tokens definition, corrected-vs-parent tokenization, the open-class
  lane's class set). It is reconstructible from the tool docstring plus the banked pair, but the
  repo's own cross-lane lesson is to state the convention inside the attribution json itself.
- OBS-3 (verdict-file self-explanance): `asr-lane-verdicts.jsonl` records a fourth voice at
  ratio 0.83 with `status: ok` while the shipped take is the 1.00 one; the file has no
  threshold/selection field, so a reader must open `lane-ladder-report.jsonl` (`selected: true`)
  to learn which take shipped. Adding `threshold` + `selected` would make the verdict file
  stand alone.
- OBS-4 (ledger process, pre-existing pattern): the KANBAN done row was written at the CEREMONY
  commit already carrying all results (census pair, ladder verdicts, clip sha), i.e. completed-
  tense ledger prose existed on main one commit before the evidence. Every claim in it verified
  true here, so nothing lied, but the shape is a hazard: a later lane whose numbers drift would
  silently strand a false ledger row. Prefer a stub row updated at close, or copy the row in the
  close commit. (Same shape was shipped in the est-split precedent, so this is a pattern call for
  the planner, not a defect of this card.)

## DEFECTS / FIX CARDS

Blocking: none. Both axes PASS; the lane stays shipped as-is.
Proposed housekeeping card (planner decides, P3, docs/evidence only):
`FIX-RU-LEX-MOCH-NOTES-COUNT-001` - append a dated correction to
`state/notes/FIX-RU-LEX-MOCH-001.md` line 85 (4784 -> 4785 per the gate JSON in
`state/evidence/FIX-RU-LEX-MOCH-001/gates.log`), and add the `convention` bullet to future
census-attribution.json files (OBS-2). Zero product code.

## SIM

This card changed no harness/config/skills/tooling: product pack data was only READ, and the only
new files are under `state/evidence/REVIEW-FIX-RU-LEX-MOCH-001/`. Per the lane rule, no
`~/.hermes/sim/lts.md` entry is due.
