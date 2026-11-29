# PROGRESS-DEPTH-001 — measurement summary (day-1 Progress, 390x844)

One harness, two runs, both committed beside this file:
`scripts/progress-depth-capture.mjs` (serve real engine, headless Chrome,
raw CDP, mobile:true 390x844, fresh profile on the RU reference pack).

| surface                    | before/ (pre-card dist) | after/ (card dist) | ratio |
|----------------------------|------------------------:|-------------------:|------:|
| Progress body innerText    |                  28,190 |              1,557 | 5.5%  |
| Goal-map section innerText |                  27,015 |                380 | 1.4%  |

Target was "under one third of current": **met by ~18x** (1,557 < 9,396).

- before/: CAPTURE RED on TILES — the two writing meters rendered flush,
  flattened text "0 writing attempts this week0 unique dictionary words"
  (the APP-REVIEW-2026-11-29 F4 unverified-flush claim, now verified).
- after/: CAPTURE GREEN — every band collapsed to a one-line header
  (fresh day-1 learner has no started goals in any band; goalsShown=0,
  goalsInMarkup 6/9/10/13/22 — K-47 "a pack can never hide a goal"
  survives: `<details>` keeps every goal one tap away), collapsed header
  boxes 44px (one line + padding), separator element present, no flush.
- Screenshots: progress-first-fold.png / progress-full.png /
  fw-meters-tiles.png on both runs.
- NO-VISION POSTURE: the local engine runs without image input, so the
  PNGs are objective layout evidence (bounding boxes + checkVisibility
  probes in result.json), not sighted-readable to the agent; the
  structural/copy claims are pinned by the DOM measurements. A sighted
  pass remains on REL-001, as every other capture card records.
