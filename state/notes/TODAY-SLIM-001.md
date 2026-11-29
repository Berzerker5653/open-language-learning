# TODAY-SLIM-001 — resume recipe (run 2 handoff, 2026-11-28 ~23:50 MST)

## State: implementation DONE, re-pins DONE except 4 journeys — tree UNCOMMITTED
`tsc --noEmit` GREEN. `npx vitest run` = 734/738, the only 4 reds are the journeys
listed under REMAINING. Nothing else is red. Do NOT re-derive scope; the WIP below
is the card (ROADMAP contract unchanged).

## What is in the working tree (lane-owned, all yours to commit)
- apps/desktop/src/home.tsx — plan-card stack, "Where to begin", per-activity list,
  Worlds meter, "Places you can go" wall all REMOVED; single `.today-status`
  line (budget seg + My Words meter + gentle day-count clause + numberless
  "Reviews waiting" chip) above the path; exit note moved BELOW the path; band
  header shows `N/M done` only when `doneCount > 0 && laterUnits === 0`
  (counted "+N later units" row alone states a tailed band); next-goal
  description now PackText-wrapped (×2) — direction contract lives there now.
- App.tsx — learning_facts fetched on profile open (Today clause rides it);
  Home props environments/worlds/firstRunSteps/onStart dropped.
- accumulation-screens.tsx, scripts/{accumulation,whatsnext}-capture.mjs —
  harnesses re-pinned (whatsnext already asserts the strip is GONE).
- Re-pinned tests: home.test.tsx (WIP), a11y.test.tsx, path-view.test.tsx
  (4 pins: 0/1-done, 0/2-done, b2-header, FIX-M1-PATH-VIS-1 arithmetic loop now
  closes via `rendered + counted == total` without a header count),
  session-chrome.test.tsx (review-price strip retired pin),
  rtl-direction.test.tsx (both pins moved to next-goal PackText),
  journeys: session, first-run, restart-resume, whatsnext, export-restore (GREEN),
  copy-polish-capture.mjs C1 retired pin.
- Gotcha learned: home.test's banned-word scrub deletes "today" then bans
  "streak"/"day" — the day-count clause span testid is `today-status-fact`
  (never put "streak" or "days" in a Home testid/class).

## REMAINING (numbered)
1. 4 red journeys — all entered single activities via the retired plan rows:
   - a11y-focus.journey.tsx:47 — needs a typed "Fill in the blank" card.
     Options: (a) session Start if katya's RU plan item[0] is the writing
     activity (check harness plan order), else (b) self-directed hub:
     Routes -> Practice -> Practice modes (src/hub.tsx HUB_MODES) — verify the
     hub's writing runner shows the same "Fill in the blank" h2 + #practice-answer,
     and note the hub path may skip the Lesson card (then the "lesson arrival"
     leg must ride a session Start instead). Grading leg ends "Back to plan" —
     in session mode the exit is the session panel, in hub mode check practice.tsx.
   - language-switch.journey.tsx:68 — Start rewire already PASSED the practice_task
     leg; now `toContain("はじめまして")` is stale: Today shows no kana anymore.
     Re-pin both switch legs to pack identity that survives: e.g.
     `today.textContent` contains the JA/RU next-goal sentence ("Next up: ...")
     and keeps the existing no-`ru\.` ids guard. Dictation legs are unchanged.
   - ru-modality.journey.tsx + upperband-sequence.journey.tsx — same shape:
     planRow()/startActivity() helpers click rows in "Meet something new"/
     "Keep it sticking". Rewrite helpers to: click app.button(Practice,"Start"),
     settle, and assert the FIRST activity's Lesson card (session opens activity 1
     with its lesson card; later activities bridge straight into the runner, so
     per-stage lesson assertions must come from the first activity's lesson card
     or the lesson card's stage links). If plan item order doesn't put unit 818
     (or the a2 unit) first, check what item[0] is and re-anchor the lesson
     assertions to it; the runner-walk legs after each lesson stay as-is.
     Verify per-journey with filtered vitest, do not blind-patch.
2. Gates: npx tsc --noEmit && npx vitest run (apps/desktop) — both green before commit.
3. Visual-inspection gate: build apps/desktop dist, serve it, CDP
   Emulation.setDeviceMetricsOverride 390x844 mobile:true, screenshot the Today
   first screen; READ it as a learner (what's at the very top, how many scrolls
   to Start, anything locked above current, exactly one start affordance).
   Commit captures + result.json under state/evidence/TODAY-SLIM-001/ (model on
   state/evidence/DISCLOSURE-RELOCATION-001/ shape; accumulation-capture.mjs /
   whatsnext-capture.mjs are already re-pinned and print audits — reuse or copy
   their serve+CDP shape). Write state/evidence/TODAY-SLIM-001/gates.log with
   the tsc/vitest numbers + this run's gate notes.
4. SIM: card touched scripts/ capture harnesses -> append ONE entry to
   ~/.hermes/sim/lts.md per skill sim-changelog (Problem/Edit/Rationale/Predicted/
   Observed/Provenance) after the harness changes actually commit.
5. Commit: code commit (`feat(today): collapse top-half into the path (TODAY-SLIM-001)`)
   staging ONLY the explicit file list above + journey files; then evidence commit
   (state/evidence/TODAY-SLIM-001/**); then ledger commit: state/task-state.json
   entry done (evidence -> gates.log path; updated = ISO date only) + tasks/KANBAN.md
   row -> done column. python3 tools/validate_handoff.py
   --require-explicit-ledger-records green before the ledger commit.
6. kanban_complete summary "<CARD>: shipped ...; gates: tsc 0, vitest 738/738,
   visual gate <state/evidence/TODAY-SLIM-001/...>; commits <code> + <ledger>".

## Gate log of run 2 (for gates.log seeding)
- tsc --noEmit: exit 0.
- vitest run (run 2 final): 734 passed / 4 failed (the 4 REMAINING journeys only).
- Run-1 WIP left the WIP complete; run 2 did the whole test-tree re-pin sweep
  (deletion rule): grep across src tests + journeys + scripts + ../../scripts.
- Never re-run: the full suite before editing journeys — filtered runs per file.
