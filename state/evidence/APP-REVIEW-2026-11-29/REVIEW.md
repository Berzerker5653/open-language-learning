# Whole-app cleanup review — 2026-11-29 (no-vision session)

Method: live walk of the served app (owner profile, tailnet URL) at 390×844 —
Today, Practice, My Words, Progress, Settings full DOM inventories
(`{today,practice,my_words,progress,settings}.json` here; PIN/LAN addresses
redacted) — every finding then pinned to its code site. Pixel/contrast claims
were NOT checkable this session: every layout-quality statement below is
UNVERIFIED until a sighted pass; structural/copy claims are from innerText +
DOM + source.

## Confirmed cleanup findings (ranked)

### F1 · Today says "what's next" ~5 times — TODAY-SLIM-001 (already filed)
WORLDS 0-of-7 meter, "Where to begin" line, Meet-something-new card stack,
duration buttons + "Or do one activity on its own" list, "Keep it sticking"
review list, path header "Next up:" pill, and the path itself. Plus the
"Places you can go" section restates all 7 worlds as locked rows with
"grows with:" strings — a third worlds surface (meter + this wall + world
screen). Extend TODAY-SLIM-001 acceptance: the worlds wall on Today is part
of the collapse.

### F2 · Two different review counts on one screen — REVIEW-COUNT-CONSISTENCY-001
"Keep it sticking · **6 due** · about 3 min" (scheduler total) sits a screen
above the path header pill "Review due (**5**)" (`nextOffer.total_due`,
home.tsx:662) and node-level "Review due (2)" chips (home.tsx:1890). 6 vs 5
vs 2 on one screen reads as sloppiness and erodes trust in every number.
Card: reconcile the definitions (offer vs schedule), then either unify the
number or label each count with what it counts.

### F3 · Path band headers double-state the same fact — folded into TODAY-SLIM-001
"Beginner · A1 · **0/91 done**" immediately followed by "**+ 91 later units**
in Beginner" (path-view) — for an untouched band these are the same sentence
twice. One form should survive.

### F4 · Progress on day 1 is a 29 KB wall of "not started" — PROGRESS-DEPTH-001
Every B1/B2 capability goal renders expanded with "Reading not started ×4"
and "Grows with (0 of 3 met): …" strings. Progressive disclosure: expand the
current band only; future bands become one-line headers (the data is already
there). Also flag (UNVERIFIED, needs sighted pass): "0 writing attempts this
week0 unique dictionary words" — two stat tiles adjacent with no separator
in the flattened text; check for a missing divider/space at phone width.

### F5 · Settings pack-claims block is an always-open legal wall — SETTINGS-COLLAPSE-001
"What this pack claims (0.5.3)" + review posture + full license/provenance
prose renders inline; the same page already uses 13 collapsed `<details>`
elements for smaller copy. Collapse the claims/provenance behind
`<details>` (default closed); counts of cards/words can stay visible.

### F6 · My Words: 4-input manual add form always expanded — MYWORDS-ADD-COMPACT-001
Word / Reading / Meaning / Citation inputs + "Add to my words" sit fully
open above the empty list. Compact to a "+ Add a word" disclosure.

## Clean surfaces (no action)
- **Practice**: 9 modes, each with Formative/Graded badge + honest one-liner — coherent, no redundancy.
- **My Words copy** (self-graded, never mastery evidence) and the Form-reviews section: good.
- **Settings honesty microcopy** (mic enforced-off, per-language speech "being straight about what these choices do today", local-network caveats): this is the app at its best.
- **PACK-UPDATE-BANNER-001 verified fixed live**: Russian shows "installed (v0.5.3)"; the JA "Install v0.4.6" button lives under Community catalog where it belongs.

## Discarded with check
- "JA pack shows Install button under Installed packs" — FALSE: flattened
  innerText misled me; DOM order proves that block is the Community catalog
  section, which correctly offers install for the not-installed JA pack.
- "About this build is stale (0.4.3-alpha.1, commit b106252b)" — honest-by-design:
  it stamps the binary's build commit; the serve binary just predates today's
  commits. Noted for the release checklist (crate version bump), not a card.

## Note for the sighted re-pass
UNVERIFIED and worth eyeballing next session with vision: F4 stat-tile
separator; Today card-stack rhythm at 390px; whether the "AI-GENERATED
CONTENT · NOT HUMAN-REVIEWED" line (see card question in chat) visually
dominates the Today header at small width.
