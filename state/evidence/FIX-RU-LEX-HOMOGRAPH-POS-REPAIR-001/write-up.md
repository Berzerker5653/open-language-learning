# FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001 — five ru homograph rows: POS/reading/paradigm adjudication

Board `t_670a6543` (parent `t_3fec2078` FIX-RU-SUP4-BRUISE-FORMS-001). Landed by
TAKEOVER-FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001 (board `t_f409386c`) — the card runs
died twice at the 80/80 iteration cap with the lane finished-but-uncommitted;
the takeover verified, gated and landed it (see `run2-takeover-gates.log`).

## The defect class

`derive-ru-forms.py` (pre-guard) appended the paradigm of the **top** dictionary
parse of the primary surface. On homographs pymorphy3 tops-parses a different
lexeme than the row teaches, so five rows ended up with a POS label, a reading
and a `forms[]` list that contradicted each other — the learner card promised
one word and the forms taught a homograph's paradigm:

| row | taught lexeme (decided) | label was | what forms[] actually held |
|---|---|---|---|
| `ru.lex.synthesis4.zamer` | noun `замер` (measurement) | verb | noun paradigm + `замереть` verb paradigm; reading `замере́` = not a nominative surface of anything (`NOT_IN_TABLE`) |
| `ru.lex.shopping.dorogoy` | adjective `дорогой` (expensive) | adjective | noun `дорога` instrumental paradigm (pymorphy3 top-parses the surface as noun instr. 0.407 > adjective 0.185) |
| `ru.lex.critical3.ustav` | noun `устав` (charter) | adverb | noun paradigm mixed with `устать`'s participle/past; reading `у́став` contradicted the pinned dictionary |
| `ru.lex.sci.otliv` | noun `отлив` (low tide) | adverb | `отлить`'s whole verb paradigm; noun paradigm absent |
| `ru.lex.study2.petlya` | noun `петля` (loop) | adverb | `петлять`'s whole verb paradigm; noun paradigm absent |

Per-surface removal evidence: `repair-report.json` (every deleted surface was
proven foreign-POS before deletion). The `derive-ru-forms.py` POS guard
(`pos-mismatch:<CLASS>`, shipped by the parent) keeps the wrong paradigm from
coming back; refusals now cover exactly 7 rows (`guard-refusals-run2.json`,
re-enumerated by the takeover run — `zamer` joined the guarded set by design).

## Adjudication doctrine (per row, dictionary-cited)

- Taught lexeme chosen from the row's own gloss + its curriculum unit's field
  (e.g. `ustav` sits in 476-critical3-07's noun field next to `polnomochie`,
  `mandat`, `reglament`) + the pack's own sentences (`ru.sent.b2.u522`
  'Это замер.').
- Readings re-derived from the vendored Zalizniak-2010 table at pinned checkout
  `c39322c` (`zalizniak-source-excerpt.txt` keeps the verbatim dictionary lines;
  transliterated filenames decode as Načatel'nye = Нарицательные, R/V/Ja/J =
  Р/В/Я/Й, Glagoly = Глаголы). `ustav` old reading `у́став` additionally carried
  a sidecar licence whose gramota quote was not a coherent paradigm — retired,
  see below.
- `forms[]` = dictionary-attested lexeme paradigm only (predictive parses
  refused). `dorogoy` keeps the full adjective paradigm incl. short forms and
  comparative (`дороже/подороже`); `petlya` keeps the ё-variants (`петлёй`).
- All five rows stay `status: draft`; all carry the adjudication note with
  pinned-checkout coordinates.

## Audio (measured per row)

- **Forms/POS-label only** (`dorogoy`, `otliv`, `petlya`): primary surface and
  reading byte-identical ⇒ zero audio impact — wavs re-hashed by the takeover
  run and byte-identical to the HEAD manifest rows (disk==HEAD sha, all three).
- **Reading changed** (`zamer`, `ustav`): re-baked qwen3-tts, `--force --only`,
  best-of-K ladder, production ASR gate.
  - `zamer`: ono_anna pass@8 ("Замер." ratio 1.0, 1.04 s), wav `0a5e2de3…`.
  - `ustav`: ono_anna ladder exhausted (7 gate rejects, archived under
    `takes-abandoned/` with per-take re-score reasons); re-rolled on **serena**
    pass@5 ("Устаив." ratio 0.91, 0.88 s), wav `0f4bba92…`. kokoro-ru-v2 rung
    was MEASURED (BOSGAME): G2P certifies the dictionary stress (`ustˈɑf`) but
    the take is 1.75 s > the 1.45 s two-vowel duration cap (`kokoro-ru-v2-gate.json`).
  - Manifest rows re-pinned (sha/bytes/seconds/text=reading/generated) and the
    word-timing sidecar rows re-timed from the NEW wavs (see gates.log §words).
  - **`ustav` is queued for the ru native-audition canary** (stress-critical;
    whisper is stress-blind, machine gate passed but native ears are the
    authority). `synthesizer.voice` on the manifest row was corrected to
    `serena` (the measured renderer; bake-bestof wrote the note but not the field).

## Stress sidecar maintenance

`scripts/data/ru-stress-verified.jsonl` 57→58 rows (`sidecar_update.py --apply`):
- RETIRED the `у́став` (lemma `*`) licence — quote incoherent, contradicted by
  the pinned headword `уста́в м 1a`; retirement asserted the token unserved
  pack-wide (live glob, proof `[]` in `sidecar-dryrun.json`); the row is
  preserved verbatim in `retired-sidecar-row.json`.
- ADDED two lemma-scoped licences (`заме́р`/`замер`, `уста́в`/`устав`) citing
  both the noun head and the verb head the gate mechanically derives — the
  narrowest possible scope; the real allowlist stays empty.
- `scripts/test_check_ru_stress_paradigm.py` dispute registry: the `у́став`
  SOURCE-DISPUTE entry recorded "owner/native pick pending"; this card resolved
  it on pinned-dictionary evidence, so the entry was replaced by an explicit
  resolution pin (explain ⇒ honest TABLE_CONTRADICTS, retired licence must
  not resurrect). No other assertion touched.

## Coverage (no repair regression)

`vocab_coverage_census.py`: 782 untaught learner-surface types already at base.
This card newly strands exactly ONE surface — `устал` in `ru.sent.a2.u178` — a
FOREIGN-lexeme eviction (the old verb-pollution, not this row's noun paradigm),
owned by follow-up `FIX-RU-VOCAB-COVERAGE-001` (board `t_ac13f253`).

## Sweep counters (re-banked by the takeover run, `sweep-run2.json/.txt`)

On the landed tree (this lane + sibling lanes PRTF-scope `423014cc` and
сломать-row `ff6fd2c5` between the dead run and the takeover):
`rows_with_pos_impossible_surface` **0**, `other_pos_foreign_surfaces` **0**,
`impossible_surface_count` **0**, `rows_total` 4652. Every delta attributable:
479 = 137 (this lane's 5 rows) + 342 (PRTF lane's 391 removals − 49 tolerated
GRND) + 0; 24 rows = 5 (here) + 19 (PRTF lane); `A_top_parse_pos_mismatch` 6 =
the 5 pre-existing plus `zamer`, which joined the class **by design** (its POS
is now the noun, so the guard refuses the verb top parse instead of
re-contaminating the row).

## Republish / fleet flags (owner-gated follow-ups)

- `zamer`/`ustav` wav bytes changed on disk; the published pack archive still
  carries the OLD clips — CI audio-restore against published archives joins
  the pending set of owner-gated `RU-REPUBLISH-057-001` (board `t_55446456`)
  (the сломать row already put it in that state). No pack version bump here.
- `ustav` in the ru native-audition queue (see Audio).
- `ustav`/`zamer` word-timing sidecar rows are re-timed to the NEW clips; the
  WORD-TIMING-001 lane must not re-merge stale rows from its sidecars for
  these two ids.
