# FIX-ERROR-TEXT-HOME-002 - close the 4 findings of REVIEW-FIX-ERROR-TEXT-HOME-001

Parent: FIX-ERROR-TEXT-HOME-001 (done). Findings source: `state/evidence/REVIEW-FIX-ERROR-TEXT-HOME-001/verdicts.md` (review board t_e0125d0e, code 60d00636-era lane; F-1/F-2/F-3/F-4). Reviewer proof scripts `f1_wrapper_census.py` + `f1_token_hole_trace.js` live in that evidence dir.

## Leg 1 (F-1, P1, learner-visible): translate AFTER the strip in `errorMessage`
`apps/desktop/src/app/primitives.ts` composes `explainPackAbsence(e).replace(ENGINE_COMMAND_NOISE, "")` - translation happens BEFORE the strip, so an engine-wrapped token (`story-list failed: no active language pack`) misses the token table, gets stripped, and the learner sees the raw token. 8 kebab wrappers demonstrably wrap the bare token (census in the evidence dir). Fix: strip first, then apply `explainPackAbsence` to the stripped message (or equivalent one-line reorder in the home - NO call-site churn). Pins (new `it` cases in the errorMessage test file):
- `expect(errorMessage(new Error("story-list failed: no active language pack"))).toBe(NO_ACTIVE_PACK)`
- plus the `word-card` and `story-view` wrapper shapes from the census.
Keep every existing pin green (the strip/prefix/media-chain semantics must not move).

## Leg 2 (F-2, P2): the LAN-access panel in `settings.tsx` still renders raw `e.message`
`settings.tsx:1038`, `:1048`, `:1067` set `setLanError(e instanceof Error ? e.message : ...)` / `text: e instanceof Error ? e.message : ...`, rendered at `settings.tsx:1100-1102`. Route all three through `errorMessage(e)` while KEEPING the non-`Error` fallback literals (an object throw must not print `[object Object]`). Then extend the keep-list checker: the evidence-dir `keep_list_check.py` is immutable lane evidence - create the successor at `state/evidence/FIX-ERROR-TEXT-HOME-002/keep_list_check.py` and add the `instanceof Error ? \w+.message :` family to its grep so a new raw site fails the gate, not the eye. Run the successor checker green at the commit.

## Leg 3 (F-4, P3): false comment on the home's surface
`primitives.ts:44-47` still asserts "Every route renders its failure through `String(e)`, so translating once at the IPC boundary ..." - untrue since the lane. One-line refresh: name `errorMessage` as the render path, keep the D7 rationale ("a dead end with a way out is not a dead end"), and make the successor checker's per-line label for that line correct.

## Leg 4 (F-3, docs): correct the live contract's arithmetic
`state/notes/FIX-ERROR-TEXT-HOME-001.md` "After the lane" paragraph says "89 of the 100 ... Total 90" and misclassifies the keeps. Measured truth (reviewer, verdicts F-3): **91** of 100 `String(e)` occurrences removed, 1:1 replaced (92 learner-facing sites share the home); arithmetic closes 100 - 91 + 2 new prose lines in `primitives.ts` = **11** remaining, split **7 code + 4 comment**, with `primitives.ts` contributing 4 lines (1 code at :51, 3 comment at :45/:67/:71). Correct that paragraph (dated correction). The task-state note was already reconciled by the 2026-12-16 planner pass - do not double-edit it. `gates.log` of the parent lane is immutable: leave it.

## Gates (lane tier) + budget
npx tsc --noEmit; desktop vitest targeted (errorMessage pins) + full suite as ONE checkpoint; prettier fmt:check on touched files; `python3 tools/validate_handoff.py --require-explicit-ledger-records` green; ledger close (task-state flip to done with this card's evidence paths, KANBAN next-order row). No publish, no tag, no version bump. One 45-min run; if it will not fit, bank the legs done, write the numbered resume recipe into this file, block transient.

## CLOSED 2026-12-16 (run 1, no resume needed)
All four legs shipped in one run. Code `2872cdbb`; ledger + evidence in the commit
carrying this file's change. Every acceptance item and its measured result, including
the successor checker's green run (11 family-A + 1 family-B sites) and its PROVEN-RED
failure path, is in `state/evidence/FIX-ERROR-TEXT-HOME-002/gates.log`. One deviation
worth naming for the next reader: the card's F-2 wording said to "add the
`instanceof Error ? \w+.message :` family to its grep" - the successor does that scan
with a whitespace-flattened string match instead of a grep regex, because a
line-based grep silently misses a ternary prettier wraps across lines (the checker's
own `self_check()` pins both shapes). No call-site churn beyond the three LAN sites
the card named; zero Rust; no publish, tag or version bump.
