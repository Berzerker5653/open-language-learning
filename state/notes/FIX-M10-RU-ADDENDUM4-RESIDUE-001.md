# FIX-M10-RU-ADDENDUM4-RESIDUE-001 - month-10 addendum-4 residue at HEAD

## Why this card exists (planner measurement at b36f4889, 2026-12-15)
The month-10 class-C1 lane FIX-M10-CONTENT-RU-002 (board t_23acbf84, created 2026-12-03, circuit-broke 80/80 x2, never completed, NO task-state record, scratch workspace) claimed 13+ addendum-4 stressed surfaces live in served bytes and absent from scripts/data/ru-stress-verified.jsonl. That premise is now MEASURED MOSTLY REFUTED - later lanes (FIX-RU-LINT-STRESS-MARKS-001 128-reading sweep, the M11/M12 fix lanes, the verified-sidecar program) resolved most of it. Do NOT redo landed work; attribute per row from git log.

Probe method you MUST repeat at your base (the card premise is a hypothesis): build every Cyrillic search string in code from \uXXXX escapes (transport normalization silently drops combining marks - repo pitfall), grep languages/ excluding .git/target/node_modules/dist/media, then test membership in scripts/data/ru-stress-verified.jsonl.

Planner probe table (12 of the claimed forms; exact marked forms embedded here from escapes, so they survive transport):
- 'Добр́о' -> live occurrences at b36f4889: 0; in ru-stress-verified.jsonl: False
- 'тяжелее́' -> live occurrences at b36f4889: 0; in ru-stress-verified.jsonl: True
- 'обе́д' -> live occurrences at b36f4889: 3; in ru-stress-verified.jsonl: True
- 'плате́ж' -> live occurrences at b36f4889: 1; in ru-stress-verified.jsonl: True
- 'счет́' -> live occurrences at b36f4889: 0; in ru-stress-verified.jsonl: False
- 'врачи́ха' -> live occurrences at b36f4889: 1; in ru-stress-verified.jsonl: True
- 'вы́берите' -> live occurrences at b36f4889: 1; in ru-stress-verified.jsonl: True
- 'побед́а' -> live occurrences at b36f4889: 0; in ru-stress-verified.jsonl: False
- 'аќция' -> live occurrences at b36f4889: 0; in ru-stress-verified.jsonl: False
- 'крова́ть' -> live occurrences at b36f4889: 1; in ru-stress-verified.jsonl: True
- 'де́длайн' -> live occurrences at b36f4889: 0; in ru-stress-verified.jsonl: True
- 'со́звон' -> live occurrences at b36f4889: 0; in ru-stress-verified.jsonl: True

Resolution split: 7 forms zero-live (fixed-or-removed by a lane - attribute the commit), 5 forms live AND sidecar-verified (resolved by adjudication). NOT YET PROBED (worker must probe with the escape method): трина́дцать, Хорошее утро (as Хоро́шее), прие́мная, непри́вычно, при́вычно.

## The measured residue (the actual work)
M10-D-040 double-stress is still live in exactly TWO lexicon reading surfaces (forms fields are clean ещё already; the READING text carries e+U+0301 before the yo character = two stresses on the wrong vowel):
- ru.lex.pastevents.eshche - languages/ru-RU/lexicon/pastevents.jsonl line 33
- ru.lex.shopping.eshchyo - languages/ru-RU/lexicon/shopping.jsonl line 7
Fix = reading text to the dictionary norm with stress only on the yo character (ещё). Verify how the ru stress lint treats the precomposed yo character so lint languages/ru-RU stays 0 errors AND 0 warnings, and cite that rule test in gates.log. The forms fields are already clean - do NOT touch them. K-65: media/manifest.jsonl text fields move WITH the readings. Then per lts-pack-audio-qa: re-bake + ASR ONLY the clips these readings own on the BOSGAME CPU-only qwen-TTS lane (never claim 5090 baking); disk wav shas for untouched clips must be proven unchanged.

## Duties
1. Re-measure the whole C1 list (12 probed bases + 5 unprobed + the 2 eshcho rows) at your base; bank the per-row adjudication (marked form, live count + file:line or zero-live, sidecar/allow state, attribution commit if already fixed) in state/evidence/FIX-M10-RU-ADDENDUM4-RESIDUE-001/c1-adjudication.json + .md.
2. Any still-live unfixed C1 surface NOT in the planner table above gets the same dictionary-cited fix + logging. If the double-stress rows turn out already fixed at your base, ship the adjudication + closure only and say so plainly - no invented work.
3. Gates (lane tier): lint languages/ru-RU 0/0 (errors AND warnings); the ru stress battery with 0 new violations (explain any SUSPECT delta); python morphology gates under ~/game-dev/LTS/.venv/bin/python (system python reds with ModuleNotFoundError - env artifact); cargo test -p lts-langpack; the desktop dev-pack install test for russian; qa_stories ru; media manifest invariance (row count == disk wavs, sha == manifest, text == pack text); validate_handoff --require-explicit-ledger-records.
4. Ledger: task-state flip for THIS card (evidence paths must exist by the exact names), KANBAN.md next-order row closed, and a kanban_comment on t_23acbf84 with the adjudication summary so the planner can close the dead board card administratively. Do NOT create a task-state record for FIX-M10-CONTENT-RU-002 retroactively.
5. No publish, no tag, no version bump - new bytes ride the owner-gated ru republish (REL-001 row).

## Ordering
Dispatch AFTER TAKEOVER-CONTENT-SUPPLY-RU-003 commits: this lane touches languages/ru-RU/lexicon/shopping.jsonl and media/manifest.jsonl, which sit inside that lane's currently-uncommitted worktree set (board race rule: never touch another card's WIP).

## Budget
45-min single run. If the bake chain outlives the budget, bank adjudication + text fix, record the numbered bake resume recipe here, block transient.
