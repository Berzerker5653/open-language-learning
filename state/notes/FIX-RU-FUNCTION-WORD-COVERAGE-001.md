# FIX-RU-FUNCTION-WORD-COVERAGE-001 — policy decision record: closed-class tokens are grammar glue, out of lexicon-coverage scope

Board `t_9f375d13` (parent `t_ac13f253` FIX-RU-VOCAB-COVERAGE-001).
The parent census measured 33 closed-class types = 543 of 968 untaught learner
tokens (56%) in `languages/ru-RU/sentences/*.jsonl`: на x100, в x95, и x87,
не x46, у x35, … Nothing in the repo teaches them. This card decides the
teach-vs-exclude policy and records it here, per the card's "the decision must
be recorded, not defaulted" rule.

## Decision (pinned 2026-12-16)

Closed-class tokens in learner text — the function-word class exactly as the
parent classifier defines it (a DictionaryAnalyzer-attested top parse whose POS
is in `CLOSED = {PR, PREP, CONJ, PRCL, INTJ, ZNCN}` and whose lemma no lexicon
row teaches; 33 types / 543 tokens at the parent census) — are **out of
lexicon-coverage doctrine scope**. They are grammar glue, not vocabulary:

1. They are NOT taught as lexicon rows. No function-word lexicon shard is
   authored; glue stays taught through exposure in every learner sentence and
   through `languages/ru-RU/grammar/concepts.jsonl` constructions.
2. They are NOT folded into "taught" either. The census reports them in a
   separate closed-class lane; coverage metrics count the open-class lane only.
3. The permanent home of the lane split is `tools/vocab_coverage_census.py`
   (promoted from the parent's evidence scripts), and the doctrine bullet in
   `docs/04_LANGUAGE_PACK_SPEC.md` (Lexicon section) points at this note.

## Why not option A (author a function-word lexicon shard) — measured

(a) **The media invariant makes audio-less rows impossible without a gate
change.** `crates/langpack/src/audit.rs` `audit_media()` counts EVERY lexicon
entry as audio-addressable (K-90/ADR-0024: runtime synthesis was deleted, so a
missing manifest row is permanent silence — `media_asset_missing` ERROR in
built/partially-built or install-mode media directories). Measured at this
card's base: 4652/4652 lexicon ids carry a `media/manifest.jsonl` row; zero
rows exist without audio. Option A therefore required either baking 33 drill
clips through the full pipeline (piper + ASR gate + manifest + words.jsonl
timing) for words whose flashcard value is the question, or adding a validator
exemption that marks a whole row class audio-less — a named gate weakening plus
a schema marker, for a metrics problem.

(b) **No consistent dictionary basis exists for these words.** The pinned
Zalizniak-2010 checkout cited by `languages/ru-RU/sources.jsonl`
(`zalizniak-2010`, content_hash over `dictionary/Нарицательные` +
`dictionary/Глаголы`) is a nouns+verbs dictionary. Measured against the
vendored stress table (`scripts/data/ru-stress-paradigm.json.gz`,
`positions`): 23 of the 33 words appear, 10 do not (в, у, а, с, но, бы, для,
же, вдоль, над). The 23 attested positions are trivial clitic facts — a single
vowel position each (и [[1]], на [[2]], про [[3]], зато [[4]], равно [[5]]) —
no paradigm, no alternating stress, nothing a drill could teach. The card's own
authoring rule ("NO invented stress — unstressed clitics get no acute") would
leave every row with no teachable stress content and 10 rows with no
dictionary line at all.

(c) **The repo already pins the opposite doctrine for content supply.**
`tools/vocab-budget-check.py`: "Grammar glue (function words) and the core
high-frequency verb/adjective set are whitelisted below and are NOT counted
against the budget; every counted new lemma must get a pack lexicon entry so
the reader word-card can gloss it." Function words are explicitly not
vocabulary for budget purposes; only counted open-class words need rows.
Extending the exclusion to the coverage census is consistency with existing
policy, not a new exception.

(d) **Pedagogy.** Closed-class items are acquired through massive exposure and
grammar instruction, not SRS flashcards. Prepositions/conjunctions/particles do
not inflect, carry no drillable stress, and appear in every sentence the learner
already meets; the app's grammar-concepts layer is where their constructions are
taught. A flashcard for "и" or "в" teaches nothing a drill can reinforce.

(e) **Metric integrity.** 543/968 = 56% of the parent census's "untaught
tokens" were glue. Counting them as vocabulary gaps makes the headline number
meaningless and creates a perverse incentive — authoring rows for "и" to turn a
metric green. The real open-class supply gap (319 types / 419 tokens at the
parent census; forms-gap 6/6 closed by FIX-RU-LEX-FORMS-GAP-CLOSE-001) stays
visible in its own lane, owned by board `t_60469cdb`.

(f) **The JA precedent is a lookup-defect lane, not a coverage lane.**
JA-FUNCTION-WORD-LOOKUP-001 added particle lexicon entries to fix an ACTIVE
lookup defect (は resolved to the tooth noun, に to the number "two") —
homophone hijack, where an open-class entry actively mis-glosses a closed-class
span. No RU equivalent has been measured: an uncovered RU function word simply
does not resolve in tap-lookup, whose documented posture is "lookup is an aid,
never a guarantee", and the closed-class tie-break in lib.rs only arbitrates
between entries that already match. If a future card measures homophone hijack
for a specific RU function word, that word gets a lookup-lane fix (JA
precedent) — not a mass-row authoring campaign.

## Membership rules and edge cases

- The class is defined by the parent classifier's attested rule
  (`state/evidence/FIX-RU-VOCAB-COVERAGE-001/vocab_coverage_classify.py`),
  which the permanent tool preserves verbatim: dictionary-attested parse only
  (predictive parses are artifacts), top parse POS in CLOSED, lemma taught by
  no row. Pronouns are glue here too — the vocab-budget-check FUNC whitelist
  already whitelists я/ты/он/… — and if a row ever teaches a pronoun lemma its
  surfaces leave the untaught set regardless of lane.
- Attested-rule artifacts stay in the lane: так, видно, куда, равно are
  in-context CONJ parses of typologically open-class adverbs. They remain
  closed-class by the same rule (their learner-text sense is conjunctive glue);
  the lane is a reporting split, not a verdict on the words. If a row teaches
  the adverb lemma, the surfaces leave the untaught set and the lane shrinks —
  the census is surface-driven, so content work always wins over doctrine.
- Allomorphs are distinct census surfaces (в/во, о/об): the lane reports
  surfaces; a row-shard would have had to model lexemes — one more reason the
  exclusion needed no new content modeling.

## Constraints honored

- **Zero lexicon rows edited by this card.** The sibling constraint "t_9f375d13
  must NOT relabel chto back to conjunction — the conjunction sense is untaught
  by design" (FIX-RU-LEX-FORMS-GAP-CLOSE-001) is honored by construction.
- Nothing is silently folded into "taught": the closed-class lane keeps
  counting and reporting these tokens forever; the exclusion is documented and
  loud, not silent.
- No pack version bump, no publish, no media/manifest change (the card adds no
  rows, so the republish flag list is untouched).

## What would reopen this decision

- An owner curriculum decision to teach glue as vocabulary → option A becomes
  its own card WITH the validator-exemption design named (a gate change must be
  named by the card that makes it).
- A measured RU lookup defect (a function word hijacked by an open-class
  homophone) → per-word lookup-lane card, JA precedent.
- Any doctrine change updates this note, the docs/04 bullet, and the tool
  docstring together — they are one policy in three places.

## Implementation (this card)

- `tools/vocab_coverage_census.py` — the permanent two-lane census +
  classifier, promoted from the parent's evidence scripts
  (`vocab_coverage_census.py` + `vocab_coverage_classify.py`, same pinned
  authorities: pymorphy3 2.0.6 + pymorphy3-dicts-ru, DictionaryAnalyzer-only
  parses, `POS_CLASS_COMPAT` from `scripts/derive-ru-forms.py`). Not CI-wired:
  it is a measurement aid (posture of `tools/measure_language_coverage.py`);
  gating CI on open-class coverage would be red at the current 300+ untaught
  lexemes — the supply pipeline owns that gap, not CI.
- `docs/04_LANGUAGE_PACK_SPEC.md` Lexicon section — the doctrine bullet.
- Evidence: `state/evidence/FIX-RU-FUNCTION-WORD-COVERAGE-001/` (census output
  at HEAD, classification, 10-step ru lane battery, write-up).