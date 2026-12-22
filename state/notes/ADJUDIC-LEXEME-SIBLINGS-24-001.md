# ADJUDIC-LEXEME-SIBLINGS-24-001 — lane notes (adjudication contract + verdict summary)

Board `t_33eb4bcb`. Executes the adjudication population banked by
FIX-RU-LEX-GENERATOR-LEXEME-WALK-001 (REJECTED generator widening 2026-12-16;
`state/notes/FIX-RU-LEX-GENERATOR-LEXEME-WALK-001.md` stays the decision
record for why widening is not the doctrine). Evidence:
`state/evidence/ADJUDIC-LEXEME-SIBLINGS-24-001/`.

## Batch freeze (contract step 1)

Re-ran the committed read-only reporting mode
(`.venv/bin/python scripts/derive-ru-forms.py --report-lexeme-siblings`) at
HEAD `b18eba68` →
`report-lexeme-siblings-head-b18eba68.json`. Delta vs the banked report:
**none** — same 24 rows, same 423 `v2_adds` surfaces (only `rows_total` moved
4671→4783 from RU-005 supply rows; no batch row's list changed). Frozen in
`batch-frozen.json`.

## Adjudication doctrine used per group

All surfaces are already, by construction: DictionaryAnalyzer-lexeme members
of the same `normal_form`, inside `POS_CLASS_COMPAT` and `LEXEME_SCOPE`,
register-neutral (V2 projection). What those mechanical guards cannot decide
is the only thing this card decides: **does the sibling lexeme's surface
group belong to the word this row teaches** (the consumer-credit test from
FIX-RU-LEX-PRTF-LEXEME-SCOPE-001: a learner writing the token must mean this
card). Applied standing decisions, not re-litigated: register filter
(Infr/Slng already withheld upstream), adjectival-class lexeme scope, and the
5 blob rows → auto-REJECT.

Evidence per group (members + every DictionaryAnalyzer parse tag per surface):
`group-evidence.json`; per-row/group verdicts with reasons:
`verdicts.jsonl`.

## Verdict summary: 15 rows ACCEPTED (+249 surfaces) / 9 rows REJECTED (-174)

ACCEPTED — every added surface is a form of the row's own verb/noun, verified
against its parse tags in the pinned table (pymorphy3-dicts-ru
2.4.417150.4580142, gramdict c39322c generation):

| row | + | what the sibling lexeme adds |
|---|---|---|
| everyday.stul, housing.stul | 5+5 | the ё-stem plural variant (стулья/стульев…) — second dictionary plural paradigm of the same noun |
| feelings.vyglyadet | 14 | present active participle + gerund of the same impf intr "to look/appear" |
| instructions.narezat | 26 | the perf aspect partner of the same "cut up" verb (нарежу/нарежь… + нарезанный series) |
| neg.nastavat, neg.otkazyvat, routines.uzhinat, socialplans.podtverdit, stories202611.utverzhdat | 16×5 | each verb's own present passive participle series (-ем-ый + short) |
| routines.prosypatsya | 9 | the perf aspect partner (просыплюсь series) — same verb, same "wake up" meaning (perf intr parse) |
| shopping.pokupat | 18 | покупанный passive series + покупаемте — same verb (покупать has no other homograph in the table) |
| socialplans.perenesti, timeplans.perenesti | 30+30 | -им-ый passive + переносящ- active + gerund перенося — same impf verb |
| sup3.jpast1.brush | 30 | -аем-ый passive + подметающ- + подметая — same impf verb |
| sup3.jpast2.instruct | 2 | инструктировав + инструктируемте — perf-aspect tags of the biaspectual verb (same word) |

REJECTED (80 surfaces, 4 rows):
- `pastevents.pisat` / `routines.pisat` (22+22): the sibling's present series
  писаю/писаешь/писает/писай/писающий/писая is the **meaning-level homograph
  писать² "to urinate"** — parsed VERB impf **intr**, while the taught "write"
  is tran (its own present is пишу/пишем…, already in the row's forms). The
  OpenCorpora data carries no Infr tag, which is exactly why the register
  filter could not bound this class — a reader-only decision, the `est`-class
  defect in miniature. REJECT foreign lexeme.
- `rel.pochita` (18): почитан-/почитаемте carry **only** a perf parse under
  почИтать "read (for a while)"; the row's impf почита́ть "respect" lexeme
  already holds its own passive (-ем-ый series is in the credited top lexeme,
  which is why only the perf homograph's series shows as v2). REJECT foreign
  lexeme.
- `stories202611.vyhodit` (18): выхожен-/выходимте parse **only** as
  VERB/PRTF/PRTS perf **tran** — the transitive homograph вы́́ходить "to nurse
  out / care for" ("выхоженный ребёнок"). The taught "to leave, go out" is
  intr and has no passive. REJECT foreign lexeme.

REJECTED by standing decision (94 surfaces, 5 blob rows, untouched):
future.pomeshaet 17, neg.otstoyat 14, shopping.stoit 21, soc.urezat 26,
socialplans.izmenit 16 (merged-paradigm contamination rows per the parent
card's sub-decision 4).

## Landing mechanics (accepted groups only)

Text-only `forms[]` additions on the 15 existing rows (id-keyed sweep: each
row lives in exactly one shard; every line of every touched file asserted to
round-trip byte-identically before the write). `readings`, primary surfaces,
ids, statuses and all media untouched — no audio impact, no re-bake (precedent
FIX-WRITE-PRACTICE-FORMS-001 / FIX-RU-LEX-FORMS-GAP-CLOSE-001). Dated
provenance note appended to each row's `notes` field citing the pinned table.
Deferred-with-audio list: none (no accepted surface needs a clip — forms[]
additions are text-only by contract).

## ru.lex.family.est — separate verdict (measured, not executed)

Measurement: the row (primary есть, gloss "there is; have") carries the
58-surface eat paradigm; unit 036 (`036-people-family-07.yaml`) teaches it in
the **possession pattern** (у меня + есть + nominative) — the CONTENT is the
existential, so re-glossing to "to eat" would rewrite taught content. No
existential "есть" lexeme exists in the pinned table (the row's eat paradigm
was credited by the original run through the INFN-eat top parse), and no
neutral "to eat" verb row exists anywhere in the lexicon (only
`ru.lex.food.kushat` "кушать"). Consumer-credit defect today: writing ест/ем
lights the "have" card.

**Verdict: SPLIT (option "move surfaces to a new EAT row").** The eat-paradigm
surfaces are dictionary-attested but meaning-wrong for the existential card;
keep/re-gloss both leave a false-credit or content-rewrite defect. Executing
needs a NEW lexicon row + its primary clip → follow-up FIX card. Recipe for
the follow-up:
1. new row `ru.lex.food.est` (set `food` exists — shard `food.jsonl`),
   gloss "to eat", POS verb, primary `есть`; forms = the 57 non-primary
   eat-paradigm surfaces listed in `verdicts.jsonl` (est entry);
   stress verified against the pinned table at bake time;
2. `ru.lex.family.est` keeps id/units/readings/primary `есть` and its
   possession-pattern content; its `forms[]` shrinks to the primary entry;
   its `notes` records the split;
3. media: removal from the existential row touches NO manifest/words line
   (media is keyed to primary words only — verified in
   `languages/ru-RU/media/words.jsonl`); the new EAT row needs one new clip
   (piper lex ladder per the standing voice directive) + ASR gate;
4. ship order: new row + audio in one commit, surface removal + ledger in the
   next; no version bump; re-run the ru lane battery at each commit.

## Gates

See `gates.log` / `exits.tsv` in this dir. validate_handoff's 2 FAIL lines at
the base and the tip are REFACTOR-VALIDATE-TESTS-001-lane records (reviewed
defect 3, banked in REVIEW-REFACTOR-VALIDATE-TESTS-001 evidence — FIX card
owed to that lane); proof that this card adds zero FAIL lines: same log at the
base commit `b18eba68` in `vh-base.log`.
