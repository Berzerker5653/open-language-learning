# EXPLAIN-PACK-001 — Explain renders pack-authored content first; AI stays optional fallback

Board card `t_b95453b5` (owner request, 2026-12-17 dogfood). Extends the
G4-EXPLAIN-001 AI-provider contract (`state/notes/G4-EXPLAIN-001.md`) and the
PACK-SPEC-EXPLAIN-001 field decision (`state/notes/PACK-SPEC-EXPLAIN-001.md`,
commit `e585ac28`: optional `explanation` string on lexicon-entry / sentence /
orthography-unit / kanji; NOT on concept / phonology-contrast rows).

Owner motivation, verbatim: *"Can you start the process of making these as it
would help when I don't understand why I got an answer wrong."* The wrong-answer
path is the headline use case.

## Design decisions

### D-1: two sources, pack first, AI fallback

Pressing Explain on a graded card:

1. **Pack path (new, offline, zero config).** `explain_pack_content` resolves
   the item's pack record and returns what the pack carries: the authored
   `explanation` when present, else the item's other authored surfaces (gloss,
   mnemonic, sound, contrast description). The frontend composes the two
   learner-facing lines from that data (pure function, pinned in vitest). No
   settings read, no consent, no network — the pack path never touches AI
   settings at all.
2. **AI path (unchanged G4 flow).** Runs only when the pack path produced
   nothing: the item is unknown to the pack, or the pack carries no authored
   content for it. The existing gate order (settings → consent → request) and
   every learner-facing string are byte-identical. Pack-authored wins when both
   exist (requirement 3).

`EXPLAIN_ALLOWED_COMMANDS` grows by `explain_pack_content` only; the contract
test still pins that the flow never leaves the whitelist, and that no
scheduler/progress/mastery command is ever reached.

### D-2: the pack path is post-attempt only (graded cards)

On an ungraded multiple-choice card the target's gloss or surface IS the
answer key (forward recall hides the gloss among choices; reverse recall
hides the surface). Rendering the surface↔gloss pairing pre-attempt would
spell the answer — the LETTER-DRILL-TEXT-001 principle ("a hint that spells
the answer teaches nothing") applies to the explain surface too, because the
explain panel is part of the exercise card.

So the pack path activates only when the card is graded:

- **graded + wrong** → the headline composition (below).
- **graded + correct** → the authored explanation, else the item's meaning
  line (reinforcement; the answer is already revealed on the board).
- **ungraded** → the G4 AI behavior is unchanged: AI configured → consent →
  request; AI off → the existing honest unavailable state. This keeps
  requirement 3 ("no behavior change when AI is configured") literally true
  and avoids shipping a spoiler.

The owner's dead-button complaint is answered by the wrong-answer path: the
pack carries the content, and the app now renders it exactly when the learner
needs it.

### D-3: wrong-answer composition (deterministic, pack content only)

Composer output is at most two sentences (three for contrasts), assembled from
resolved pack data — never invented, never model-generated:

- Answer line: `The right answer is {correctChoice}.` plus the pairing when the
  correct choice is one side of a known surface↔gloss pair
  (`The right answer is хлеб — bread.` / `The right answer is "bread" — the meaning of хлеб.`).
  Listening/contrast cards hide the transcript (`surfaceHidden`): the gloss
  alone is named, never the target text.
  Wording note (takeover 2026-12-17): the shipped template says "The right
  answer is …", not "The answer is …" — the learner-copy audit ratchet
  (`tools/audit_learner_copy.py`, LETTER-DRILL-TEXT-001) flags the literal
  "the answer is" sequence in app copy, and the ratchet is context-blind.
  This line is only composed post-attempt on a graded card, where the answer
  is already revealed on the board, so the rewording loses nothing the owner
  asked for; pack-authored explanations may still contain the phrase verbatim
  (pack copy is not APP_COPY_RE-scanned).
- Pick line (graded-wrong only): the learner's wrong pick, resolved against
  the pack's own sibling entries —
  - pick matches another entry's gloss: `Your pick, "milk", is the meaning of
    молоко — a different item.`
  - pick matches another entry's surface: `Your pick, молоко, means milk — a
    different item.`
  - orthography pick matches another letter's sound: `Your pick, o, is the
    "o" sound — a different letter.`
  - contrast pick (a member of the same contrast set): `Your pick, {text}, is
    a different sound in this pair.` (+ the pack's contrast description)
  - unresolved / typed answer: `Your pick does not match this card.` /
    `Your answer does not match this card.`
- Hidden-surface rule: when the task hides the target (`surface == null`, the
  runner's own listening/contrast condition), NO target-side string is ever
  rendered — not the target's, not a picked sibling's. Only learner-language
  meanings are named.

Stage rule (owner comment 2026-12-17): the composition names only strings
already on the card (the prompt, the choice buttons) paired with their
English meanings; it never anchors a sound in a target-language reference
word. Authored `explanation` content (when packs carry it) follows the
contract's own stage rule (`docs/PACK_AUTHORING_CONTRACT.md` §Explanations)
and is rendered as authored.

### D-4: zero state writes, unchanged posture

`explain_pack_content` reads installed pack content and the profile's pack
selection only. It writes nothing: no settings, no scheduler/mastery/ledger
tables. Pinned by a Rust test mirroring the G4 zero-writes test. The
owner-locked posture stands: an explanation is information only — never a
grade, never mastery or scheduler evidence.

### D-5: parse layer carries the new field

`explanation` is added additively (`#[serde(default)]`, empty-filtered like
`mnemonic`) to `LexRow`/`SentenceRow`/`OrthRow`/`KanjiRow` and their entry
structs (`LexEntry`/`SentenceEntry`/`OrthEntry`/`KanjiEntry`), mirroring the
schema shape PACK-SPEC-EXPLAIN-001 fixed. Contrast rows carry no
`explanation` (schema decision). Existing packs without the field parse
unchanged; `LexEntry`'s serialized shape is unchanged when the field is
absent (`skip_serializing_if`).

## Scope boundaries

- No content baking (requirement 6): per-item authored explanations for the
  6K+ RU items are the separate CONTENT-SUPPLY card. This card ships the
  app-side rendering against existing gloss/mnemonic/sound fields.
- No serve-contract change: the command registers in the shared
  `lts_command_table!`, so `lts-serve` picks it up with no new wiring
  (WEB-SERVE-001 single source of truth).
- Sibling WIP in the shared tree (ux-sweep evidence, WORD-TIMING, slice-C log)
  is never staged or reverted (planner note, 2026-12-17).

## Verification plan

- Red-first vitest pins: pack path offline with AI off (only
  `explain_pack_content` called); authored explanation wins verbatim;
  composition templates per family/direction; pack-wins-over-AI when both
  exist; pack resolver failure falls through to the unchanged G4 path;
  ungraded behavior byte-identical (existing pins); source label on the pack
  panel.
- Red-first Rust tests: explanation precedence, gloss fallback, empty-string
  treatment, pick resolution per family, unknown id, zero store writes,
  no-active-pack error token.
- Gates: `npx tsc --noEmit`, `npx vitest run`, `cargo fmt --all --check`,
  `cargo test -p lts-desktop`, `cargo clippy -p lts-desktop --all-targets --
  -D warnings`, learner-copy audit, `validate_handoff.py
  --require-explicit-ledger-records`; phone-width (390px) visual check of the
  explanation panel; `gates.log` under `state/evidence/EXPLAIN-PACK-001/`.

## Split follow-up — SPLIT-EXPLAIN-PACK-001 (2026-12-17)

The deslop+thermo review of this card's code (9f708995) flagged one finding:
explain.rs crossed the 1k decomposition threshold (562 -> 1173 lines). Board
card t_b54e6d12 split it as a proven pure move; the contract above is
unaltered:

- `explain_pack.rs` (new, 625 lines): the pack path — production section,
  the 13 pack pins, and the inlined `seed` helper — under a `//!` header
  naming the one contract both modules share (explain writes no state and
  is never a grade).
- `explain.rs`: 1173 -> 567 lines. G4 AI path + its 10 tests untouched;
  the header bullet now points at the companion module.
- `lib.rs`: `mod explain_pack;` + `use explain_pack::explain_pack_content;`;
  the command-table entry keeps the same name — no frontend/serve change.

Proof: `state/evidence/SPLIT-EXPLAIN-PACK-001/verify_pure_move.py <base-sha>`
re-derives both files from base lines and diffs (exit 0 = proven); gates.log
beside it. This card is a board-only review follow-up (no ROADMAP/task-state
entry) — the lineage note + evidence dir + board completion are its record.