# FIX-RU-LEX-GENERATOR-LEXEME-WALK-001 — lane notes (design decision record)

Board `t_00449661`, child of FIX-RU-LEX-FORMS-GAP-CLOSE-001 (`t_6109697b`).
Measured at HEAD `66b46d7f` (4671 lexicon rows). Evidence:
`state/evidence/FIX-RU-LEX-GENERATOR-LEXEME-WALK-001/`. Generator:
`scripts/derive-ru-forms.py`.

## The question

The parent card closed six form-gap surfaces by per-row adjudication and
measured the systematic gap underneath: derive() credits only the TOP parse's
`Parse.lexeme`, pymorphy3 lexemes are per-lexeme not per-lemma, so sibling
same-lemma lexemes carry surfaces the generator never sees. This card had to
DECIDE whether a same-lemma lexeme-walk widening can be made to stay inside
each row's own word — and implement it only if the design is unambiguous.

## Constraint set (from the card / parent census, at the parent HEAD)

- `state/evidence/FIX-RU-LEX-FORMS-GAP-CLOSE-001/under-collection-census.json`:
  90 of 4652 rows have a primary surface whose dictionary parses span more
  than one same-lemma lexeme; a blanket widening (union of lexeme over every
  same-lemma dictionary parse) would touch 52 rows / +811 surfaces, of which
  26 rows / +321 surfaces land OUTSIDE the row's own POS scope.
- Contamination proof 1: NOUN `честь` ("honor", ru.lex.future2.chest) also has
  a dictionary parse INFN,impf,tran with normal_form == "честь" whose lexeme
  carries the chtit' verb paradigm — a same-lemma walk imports a different
  word's surfaces into the noun row. (Re-measured at this HEAD: the sibling
  lexeme is 27 surfaces, 26 VERB; the existing POS_CLASS_COMPAT guard blocks
  all of them — V1 projects +0 for this row.)
- Contamination proof 2: the cost row ru.lex.shopping.stoit tops-parses
  across stoit(Impe)/stoit(tran)/stoyat' — a POS-compatible-parse walk would
  import the standing verb's paradigm into a "costs, is worth" row (the lexeme
  line FIX-RU-STRESS-STOIT-COST-001 already drew for this row).
- Doctrine constraints: dictionary-attested parses only; added POS inside
  POS_CLASS_COMPAT of the row's declared POS; --check stays drift-only-green
  compatible (no behavior change for the no-new-forms rows); the
  FIX-RU-LEX-PRTF-LEXEME-SCOPE-001 LEXEME_SCOPE decision must survive.

## Measurement correction: the census key undercounted the dangerous class

The parent census keyed lexemes by `(normal_form, POS class)`. Same-POS
paradigm fragments — aspect pairs, passive-participle series, merged blob
lexemes — share one `(normal_form, POS)` key and are INVISIBLE to that
definition. Keyed by LEXEME IDENTITY (frozenset of member surfaces) instead,
at this HEAD:

- 87 of 4671 rows are multi-lexeme (46 also census-keyed, **41 identity-only**).
- The 41 identity-only rows include BOTH contamination proofs' rows
  (`ru.lex.shopping.stoit`, `ru.lex.stories202611.pahnut`) and essentially
  every aspect-pair / reflexive-pair / participle-fragment row (otkazyvat,
  otkazat, pisat ×2, perenesti ×2, nastavat, otstoyat,razyasnit, popravit,
  prosypatsya, uzhinat, pokupat, urezat, narezat, podtverdit, izmenit,
  utverzhdat, vyhodit, vyglyadet, pomeshaet, pochita, brush, instruct, …).
- The full 41-row list is banked in the report
  (`summary.rows_multi_identity_only` + `rows[].census_nfpos_keyed_multi`).

Conversely the census's 90 included many invariable function-word rows whose
POS-class siblings are single-surface lexemes — a widening adds ZERO surfaces
for them (all project +0 under every guard stack). The dangerous class is
neither exactly the census 90 nor the identity 87; it is the rows where a
sibling lexeme actually carries uncredited surfaces: **24 rows / +423
surfaces** under the register-filtered projection (V2, below) — the real
adjudication-batch population.

## The four guard stacks, measured

The report projects the widening under four guard stacks (V1 = the card's
stated constraint set; V2 = V1 + the adjudication register filter; V3m/V3l =
V2 + member-/lexeme-level cohesion, where a member is "foreign" when its own
best dictionary parse has normal_form != the top parse's):

| stack | rows gaining | surfaces | verdict |
|---|---|---|---|
| V1 (POS_CLASS_COMPAT + LEXEME_SCOPE) | 26 | +446 | CONTAMINATED — proof 2's row imports 21 standing/blob surfaces |
| V2 (+ register filter Infr/Slng/Dist) | 24 | +423 | CONTAMINATED — blob surfaces are neutral-register, all survive |
| V3m (+ member-level cohesion) | 22 | +360 | still contaminated — see the ranking-artifact proof below |
| V3l (+ lexeme-level cohesion) | 19 | +329 | blobs blocked, but +329 unadjudicated surfaces is a content lane, not a generator rule |

(For scale: the parent HEAD's unfiltered in-scope projection was 490 =
811−321; the delta to 446 is the adjudicated forms now in `seen`, the
rabochiy/chto relabels, and the 19 supply-batch rows. HEAD-specific by
construction — every number here was re-measured at `66b46d7f`.)

### Why V1 fails: merged-blob lexemes are same-POS

pymorphy3's OpenCorpora data merges paradigms under one normal_form. Five
rows carry such blobs (report field `blob_lexemes`):

- `ru.lex.shopping.stoit` ("costs, is worth"): the stoit(tran) 42-surface
  lexeme carries the standing verb's стоя/стоят/стоящ* series. V1/V2 import
  all 21 uncredited ones — the exact import proof 2 condemns, via the
  same-POS route the census key could not see.
- `ru.lex.future.pomeshaet` ("will hinder"): 31 foreign members — the
  помешан* series (dictionary's ADJF lexeme "помешанный" = crazy outranks the
  PRTF parse of помешать).
- `ru.lex.soc.urezat` ("to cut, curtail"): 28 foreign — урезан* series
  (ADJF урезанный outranks PRTF урезать).
- `ru.lex.socialplans.izmenit` ("to change"): 30 foreign — изменяем* series
  (ADJF изменяемый outranks PRTF изменять).
- `ru.lex.neg.otstoyat` ("to firmly defend"): 1 foreign — отстоя (ranks under
  NOUN отстой, GRND parse second).

All five are VERB-row imports of same-POS foreign surfaces: POS_CLASS_COMPAT
cannot block them, and neither can the register filter.

### Why V3m fails: the dictionary's parse ranking is an artifact, not an oracle

Cohesion (member parses back to the top normal_form) blocks the blobs'
clearly-foreign members — but the verdict flips on dictionary RANKING
quirks between identical-shaped series:

- `отказываемая` → best parse nf=отказывать (PRTF) — cohesive, all 16 kept.
- `изменяемая` → best parse nf=изменяемый (ADJF,Qual outranks PRTF) —
  foreign, all 30 dropped. Same -ем- passive series, opposite verdicts.
- `стой` / `стоишь` → best parse nf=стоить — so V3m still imports SIX
  surfaces into the costs row (стоим/стоите/стоишь/стой/стойте/стою),
  including the imperative of the STANDING verb, because the dictionary ranks
  it under стоить. No human adjudicator would credit "стой" on a "costs"
  card; the mechanical rule cannot see that.

### Why no stack can finish the job: meaning-level homographs

`ru.lex.family.est` — gloss "there is; have" — carries the 58-surface EAT-verb
paradigm (ем/ест/едим/едят/ел/ев*/еден*/едящ*), credited by the original
generator run through the dictionary-attested INFN top parse. The assignment
is dictionary-attested, POS-compatible (verb row), and cohesion-clean; every
guard stack projects +0 for the row (the widening would not fix or worsen
it). Only a gloss-aware reader sees the mismatch. This is the pre-existing
instance that generalizes: the generator has no access to what a row TEACHES,
so no morphological rule can be the final word-identity arbiter. (Flagged
for the adjudication batch, not fixed by this card — the widening is +0 on
this row and fixing it is a content decision.)

## DECISION

**Option A. The widening is REJECTED; per-row adjudication stays the
doctrine.** No mechanical guard stack is unambiguous: V1/V2 import proven
cross-word surfaces (blobs are same-POS), V3m/V3l block the blobs but still
project +360/+329 unadjudicated surfaces and inherit the dictionary's ranking
artifacts, and meaning-level homographs (est) are invisible to every
morphological rule. The generator gains a READ-ONLY reporting mode instead:

    .venv/bin/python scripts/derive-ru-forms.py --report-lexeme-siblings

It flags the identity-keyed class (87 rows at this HEAD) with per-row gloss,
current derive() skip reason, top parse, sibling lexemes with full surface
lists, the four guard-stack projections, register-withheld surfaces, and
blob/foreign-member flags. It is the standing input for the next adjudication
batch and never writes: `--write`/`--check` behavior is byte-identical
(derive() untouched; the new flag is a third mutually-exclusive branch;
verified: --check exit 0, report deterministic across two runs).

### Sub-decisions

1. **Register filter (Infr/Slng/Dist): belongs in generator doctrine for any
   FUTURE widening — not wired into --write now.** Measured: V2 reproduces
   the parent card's adjudication EXACTLY — +0 on pahnut (the 13 Infr-tagged
   пахш* surfaces stay withheld) and +0 on chto (чаво/чо/чё/шо stay
   withheld). An automatic walk must not be able to re-import surfaces
   adjudication deliberately withheld; that is the filter's whole job. Since
   no widening lands, the filter ships as a documented constant
   (`REGISTER_GRMEMES`) consulted only by the reporting projections.
2. **LEXEME_SCOPE survives untouched** (FIX-RU-LEX-PRTF-LEXEME-SCOPE-001):
   no widening lands, and the reporting projections model it inside V1/V2.
   The est-class finding above reinforces the PRTF decision's rationale —
   consumer credit ("this written token IS the word this card teaches") is a
   semantic claim only adjudication can make.
3. **Census-key correction:** any future census of this class must key by
   lexeme IDENTITY, not (normal_form, POS) — the parent key structurally
   missed the 41 same-POS rows, including both contamination proofs' rows.
   The reporting mode uses identity keying.
4. **Adjudication-batch population:** the 24 V2-positive rows (+423 surfaces,
   report `rows[].v2_adds`) are the batch; the 5 blob rows must NEVER be
   blindly widened (stoit/pomeshaet/urezat/izmenit/otstoyat — their foreign
   members are listed per row); the 63 V2-zero rows need no action (invariable
   siblings or already adjudicated — pravda and chto are fully adjudicated,
   rescue_candidates = 0).
5. **est semantic mismatch → adjudication batch** (one line, above): the row
   keeps its eat-verb forms pending a content decision; this card changes no
   content.

## Constraint survival check (the card's five constraints)

| constraint | status |
|---|---|
| dictionary-attested parses only | honored — report uses DictionaryAnalyzer parses only; projections inherit the gate |
| added POS inside POS_CLASS_COMPAT | modeled in V1/V2; nothing added to content |
| register-filter decision | recorded (sub-decision 1): doctrine for future widening, constant shipped, not wired into --write |
| --check drift-only-green compatible | verified: exit 0, multi_before == multi_after (4423), zero behavior change for every row class |
| LEXEME_SCOPE survives | untouched (sub-decision 2) |

## Verification

- `scripts/derive-ru-forms.py --check` → exit 0 (touched 0, added_forms 0).
- `--report-lexeme-siblings` → exit 0; two consecutive runs byte-identical
  (determinism); summary matches the independent scratch probe
  (`probe_guarded_walk.py`, banked in the evidence dir) on every shared key.
- Contamination proofs re-measured directly (stoit blob surfaces,
  pahnut/chto register withholding, chest POS-guard block) — all reproduce
  the card's proofs at this HEAD.
- ru lane battery: see `state/evidence/FIX-RU-LEX-GENERATOR-LEXEME-WALK-001/gates.log`
  (validate_handoff's pre-existing red at HEAD is recorded there with its
  detached-worktree proof, per the FIX-RU-CORE-LEXEME-SUPPLY-001 precedent).