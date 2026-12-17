# findings — FIX-RU-LEX-GENERATOR-LEXEME-WALK-001

Board `t_00449661`. Design decision record:
`state/notes/FIX-RU-LEX-GENERATOR-LEXEME-WALK-001.md` (the authoritative
write-up; this file is the evidence-dir map + headline numbers).

## Decision

The same-lemma lexeme-walk widening of `scripts/derive-ru-forms.py` is
**REJECTED** — no mechanical guard stack is unambiguous. Per-row adjudication
stays the doctrine. The generator gains a READ-ONLY reporting mode,
`--report-lexeme-siblings`, as the standing input for the next adjudication
batch. `--write`/`--check` behavior is byte-identical (derive() untouched).

## Headline measurements (HEAD `66b46d7f`, 4671 rows)

- Identity-keyed multi-lexeme class: **87 rows** (46 also census-keyed,
  **41 identity-only** — the parent census's `(normal_form, POS)` key
  structurally misses same-POS paradigm fragments, including BOTH
  contamination-proof rows: `ru.lex.shopping.stoit` and
  `ru.lex.stories202611.pahnut`).
- Guard-stack projections (rows / surfaces): V1 (POS_CLASS_COMPAT +
  LEXEME_SCOPE, the card's constraint set) **26 / +446** — CONTAMINATED;
  V2 (+ register filter) **24 / +423** — CONTAMINATED (blob surfaces are
  neutral-register); V3m (+ member cohesion) **22 / +360**; V3l (+ lexeme
  cohesion) **19 / +329**.
- **5 blob rows** (merged paradigms under one normal_form, same-POS so no
  POS/register filter bounds them): stoit (стоя*/стоят into a "costs" row),
  pomeshaet (помешан* ADJF "crazy" series), urezat (урезан*), izmenit
  (изменяем*), otstoyat (отстоя → NOUN отстой).
- Dictionary ranking artifacts defeat cohesion: `отказываемая` ranks under
  PRTF отказывать (cohesive) while `изменяемая` ranks under ADJF изменяемый
  (foreign) — identical series shapes, opposite verdicts; `стой`/`стоишь`
  rank under стоить, so even V3m imports the standing imperative into the
  costs row (+6).
- Register filter reproduces the parent adjudication EXACTLY: V2 = +0 on
  pahnut (13 Infr-tagged пахш* withheld) and +0 on chto (чаво/чо/чё/шо
  withheld) → the filter belongs in generator doctrine for any future
  widening; shipped as `REGISTER_GRMEMES`, consulted only by reporting
  projections.
- Meaning-level homograph (pre-existing, flagged for adjudication, not
  fixed here): `ru.lex.family.est` — gloss "there is; have" — carries the
  58-surface EAT-verb paradigm (ем/ест/едим/ел/ев*/еден*/едящ*):
  dictionary-attested, POS-compatible, cohesion-clean.
- Adjudication-batch population: **24 V2-positive rows / +423 surfaces**;
  63 flagged rows add nothing (invariable siblings or already adjudicated —
  pravda/chto fully adjudicated; rescue_candidates = 0).

## File map

| file | what |
|---|---|
| `report-lexeme-siblings.json` | THE DELIVERABLE — committed reporting mode's output at this HEAD (deterministic: two runs byte-identical). Per-row gloss, skip reason, sibling lexemes with surfaces, V1/V2/V3m/V3l projections, register-withheld + blob flags. |
| `probe_guarded_walk.py` | the independent scratch probe used for the design measurement (different code path from the committed reporting mode; summaries agree on every shared key) |
| `probe-measurements.json` | that probe's output (includes the 41 identity-only row ids) |
| `gates.log` / `exits.tsv` | ru lane battery at this tree (validate_handoff's pre-existing red is recorded with its detached-worktree proof, per the FIX-RU-CORE-LEXEME-SUPPLY-001 precedent) |