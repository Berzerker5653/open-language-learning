# PATH + TODAY review — 2026-11-28 (owner complaint: "weird branches", "top half of Today is redundant")

Owner report: the new path "has weird branches that don't make any sense", and the top
half of Today "seems redundant now that we have this new path". Prior attempt was made
in an Inkling-model session which died at lane-infra ("clearly failed") — nothing from
it is in the tree (no branch, no commits; task-state confirms "no work lost").

Method note: this session has no vision model available (basalt-flash-next runs without
--vision), so all layout claims below are DOM-geometric (measured rects/angles), and the
screenshots are sent to the owner for the pixel-level read. Pixel claims are UNVERIFIED
by agent eyes.

## Finding 1 — the desktop app the owner runs is a STALE BUILD (primary suspect)

`target/release/lts-desktop` was built **Nov 26 20:04**; the path-visual rework
(FIX-M1-PATH-VIS-001, `d9a9ff48` "day-1 path opens AT the frontier; far-future catalog
collapses to counted band groups", + `b106252b` counted-band fix) merged **Nov 27
20:57**. So on the owner's desktop the path still renders the pre-fix shape (full band
lists, day-1 wall), while phone/web (serve dist built Nov 28 11:29) has the new
frontier behaviour. The two surfaces currently do NOT match — that alone explains
"weird branches that don't make any sense" if the desktop was the screen he judged.
Action taken: release binary rebuilt from current HEAD this session.

## Finding 2 — the live web path is geometrically a LINEAR snake, no branches

Measured at 390x844 on the owner's real profile (serve :17631):
- ring x-centers occupy exactly 3 columns: **72 / 101 / 130** (the designed ±34 sway wave, period 6: C R R C L L …);
- consecutive row pitch uniform **76px** (`PATH_ROW_PITCH_PX`), zero odd steps;
- harness gates at 390px: ring/label overlap = **0**, ring→label min clearance **3px**,
  exactly **1** "You are here" caption, drawn locks on all locked nodes, honest ring fills.
No connector points at a non-neighbour; there is no actual branch in the DOM.

## Finding 3 — what DOES read as a branch today: opening a fully-locked band

Tapping "Beginner A1" (0/91, entirely locked) mounts exactly **2 locked nodes**
(`pathTailCutoff`: frontier=-1 → window 2) whose only visible copy is
"Words / Subject pronouns and profile labels — finish "Recognize and copy every printed
Cyrillic letter…" · finish "Read and write a name…"". Two grey orphan rings + a
prerequisite sentence = reads as a broken side-branch (see
`phone-band-beginner-open.png`). This is by-design day-1 minimalism, but it is the
strongest live candidate for the complaint even on the NEW code.
Suggested card (WHAT): a locked band opens to a **lock explainer row** ("Unlocks when
Getting started is complete") instead of 2 orphan rings; or opens nothing and the
counted row names the gate. Acceptance: screenshot at 390px; zero path-node rings render
above the frontier in a band the learner cannot enter.

## Finding 4 — WORLDS meter is opaque

Today header shows "WORLDS 0 of 7 unlocked" on day 1: zero signal, undefined noun. The
bands (Getting started → Upper-intermediate) already ARE the progression meter.

## Finding 5 — top-half redundancy inventory (owner is right)

Today currently stacks FOUR representations of the same "what next" (measured innerText):
1. "Where to begin" block: helper copy + first 3 plan items ("Meet something new · а/б/п");
2. the plan itself (budget buttons, "6 activities · about 5 minutes");
3. "Or do one activity on its own:" → "New material" card (б, п) — same next units again;
4. "Next: Printed Cyrillic: Б б, П п, Д д, Г г — new material · about 3 minutes";
5. then "Your path" showing the SAME frontier as a pinned node.

Market research (owner pre-approved): Duolingo's 2022 redesign deliberately ABANDONED
its branching "tree" (learners "not always sure how to navigate") for a single path, and
consolidated practice/review INTO the path — the path is the home screen; there is no
separate plan stack above it. Sources: blog.duolingo.com/new-duolingo-home-screen-design;
Duolingo 2024 path whitepaper §1.1.1 ("shift from tree to linear path … to clarify what
to do next"); Duocon 2022 talk. Our engine already bakes reviews into the plan; the
remaining duplication is purely Today-surface chrome.

Suggested card (WHAT): Today = greeting + Start (path's own Start pill already exists)
+ Your path as the primary scroll; delete "Where to begin" copy block, the standalone
"New material" card row, and the "Next:" line; due-review ("Keep it sticking") rides the
plan card or becomes a path chip. Keep WORLDS only if it maps 1:1 to bands, else drop.
Acceptance: at 390px the first screenful contains exactly one start affordance; each
future unit name appears at most once above the path.

## Screenshots (owner's real profile unless noted)
- `phone-today-top.png` — fold 1 at 390px (redundancy stack)
- `phone-path.png` — "Your path" frontier, linear snake
- `phone-band-beginner-open.png` — the 2-orphan-ring locked band state
- `path-journey-full.png` — harness synthetic profile, full journey (geometry reference)

## Resolution (same day) — the "branches off checkmarks" were REAL
The owner's phone screenshot found a defect the ring-geometry audit missed: the
**down** connector stubs were rotated with a mirrored sign (`atan2(sway_{i+1} −
sway_i, pitch)` while CSS rotates them the opposite way), so at every sway
transition a completed node grew a dashed line leaning AWAY from its
neighbour — a V of stray branches off the checkmarks. The `up` stubs (fixed
earlier under PATH-CONNECT-PILL-001) were already correct.
Card **PATH-STUB-DIR-001**: one-line sign fix + a new harness gate
("every dashed stub points AT its neighbour ring"). Red at HEAD: all 11 down
stubs 41.77° off. Green after: 22 stubs, worst 0°. Live owner-profile check
at 390px: worst 0°. Harness phone-path-AFTER-fix.png (owner-profile) and the harness frontier shots banked.
