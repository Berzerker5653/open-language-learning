# FIX-RU-CORE-LEXEME-SUPPLY-001 — frequency-ranked open-class core-lexeme supply (contract)

Origin: board child `t_60469cdb` of FIX-RU-VOCAB-COVERAGE-001 (`t_ac13f253`).
Working gap: the **open_class** lane of the permanent two-lane census
(`tools/vocab_coverage_census.py`, committed output
`state/evidence/FIX-RU-FUNCTION-WORD-COVERAGE-001/census-head.json`):
**319 untaught learner types / 419 tokens** whose lemmas no lexicon row teaches.
This is the supply pipeline's working gap; the closed_class lane (33/543) is
ruled out of scope by FIX-RU-FUNCTION-WORD-COVERAGE-001 (documented exclusion).

Worker protocol (standard): gaming guard -> read notes/acceptance -> LANE-tier
gates -> heartbeat ~10 min -> ledger commit -> kanban_complete with gates+sha.
Never `git add -A`; stage only own paths (`git commit --only`/explicit add).
Shared tree: FIRST action `git log --oneline -5 && git status --short`; sibling
WIP (ux-live-walk.py, WORD-TIMING-001, ADVERSARIAL-UX-2026-12-15) is left alone.

## Scope rules (decided upstream — do not re-decide)

- Lexeme scope follows `LEXEME_SCOPE` in `scripts/derive-ru-forms.py`:
  adjective rows credit ADJF/ADJS/COMP/PRTF only (never source-verb finite
  forms; FIX-RU-LEX-PRTF-LEXEME-SCOPE-001). `pronoun`/`numeral` are unkeyed in
  LEXEME_SCOPE -> whole-lexeme derivation; POS_CLASS_COMPAT gates the top parse.
- Function words (closed class) belong to FIX-RU-FUNCTION-WORD-COVERAGE-001 —
  never supplied here.
- Batches are ~10–20 lexemes per shard, **highest-frequency first**, each shard
  in its own lane commit. Do NOT one-shot all 319.

## Per-lexeme recipe (the ustat template, `git show 312b1356`)

1. **Stress** — taken from the vendored table
   `scripts/data/ru-stress-paradigm.json.gz` `positions[headword]` (placement =
   1-based char index of the accented letter in the accent-stripped NFC base).
   If the headword has NO table placement, the lexeme is **BLOCKED** for the
   batch — record and skip, never invent. Pre-check every candidate reading
   against the gate's own `check_reading` logic (a placement attested only under
   a foreign dictionary head is a VIOLATION, e.g. жизнь).
2. **Dictionary line** — located in the pinned Zalizniak checkout
   (`/home/hunter/.hermes/cache/scratch/zal/zalizniak-2010`, commit c39322c,
   reference-only per `languages/ru-RU/sources.jsonl`). Cite the **line number**
   (`<dir>/<file>:<line>`) in the row's `notes`; NEVER reproduce dictionary text
   in pack content. Bank verbatim excerpts under the evidence dir.
3. **Row** — `status: draft`, `sources: ["ru-original", "zalizniak-2010"]`
   (registry ids only), `readings: [{text: <marked headword>, script: cyrillic}]`,
   `part_of_speech` per the pack conventions below, `glosses: {"en-US": [...]}`.
4. **Paradigm** — `scripts/derive-ru-forms.py --write` (dictionary-attested
   parses only), then `--check` green.
5. **Drill clip** (drill-word fast lane) — piper `ru_RU-ruslan-medium` fed the
   marked reading, `scripts/trim-silence-wavs.py`, `media/manifest.jsonl` row
   (synthesizer-first schema: runtime/model/voice only) + `media/words.jsonl`
   timing row; production ASR gate `scripts/qa-asr.py --model
   ~/.cache/lts-bench/ggml-large-v3-turbo.bin --whisper
   ~/.cache/lts-bench/whisper.cpp/build/bin/whisper-cli --lang ru`; then
   `check-ru-stress-paradigm.py --check` and the langpack validate/lint/test.
6. **Census** — re-run `tools/vocab_coverage_census.py` before and after; bank
   both; the measured open-class drop goes in the remaining-count ledger.

## POS conventions (verified against the pack + derive-ru-forms.py)

- verbs -> `verb`; nouns -> `noun`; adjectives/ordinals -> `adjective`
  (ordinals top-parse ADJF,Anum; LEXEME_SCOPE adjective is paradigm-safe);
  adverbs -> `adverb`; pronoun-determiners (каждый/который/другой) -> `pronoun`
  (POS_CLASS_COMPAT pronoun = {NPRO, ADJF}, accepts the ADJF top parse);
  numerals (оба/трое) -> `numeral`.

## Namespace

Shard `languages/ru-RU/lexicon/supply-2026-12-16-ru5.jsonl`, ids
`ru.lex.sup5.<slug>`. NOTE for the cadence lane: this fix lane took the
`ru5`/`sup5` namespace on 2026-12-16; CONTENT-SUPPLY-RU-005 (due ~2026-12-29)
should use the next free namespace. Wavs stay gitignored
(`languages/*/media/*.wav`); the manifest row + sha256 is the git artifact and
the new rows ride the owner-gated republish (RU-REPUBLISH-057-001 / t_55446456)
— no version bump, no publish by this card.

## Batch 1 (20 lemmas, all pre-verified SUPPORTED + dictionary-cited)

| lemma | tokens | POS | reading (table placement) | Zalizniak line |
|---|---|---|---|---|
| очень | 14 | adverb | о́чень [1] | Нарицательные/Ь.txt:1607 |
| каждый | 10 | pronoun | ка́ждый [2] | Нарицательные/Й.txt:10215 |
| который | 7 | pronoun | кото́рый [4] | Нарицательные/Й.txt:22056 |
| пройти | 7 | verb | пройти́ [6] | Глаголы/И.txt:60 |
| однажды | 6 | adverb | одна́жды [4] | Нарицательные/Ы.txt:36 |
| теперь | 6 | adverb | тепе́рь [4] | Нарицательные/Ь.txt:1834 |
| стоять | 6 | verb | стоя́ть [4] | Глаголы/Ь.txt:19245 |
| второй | 5 | adjective | второ́й [5] | Нарицательные/Й.txt:7840 |
| принести | 5 | verb | принести́ [8] | Глаголы/И.txt:183 |
| начаться | 5 | verb | нача́ться [4] | Глаголы/Я.txt:3801 |
| сидеть | 5 | verb | сиде́ть [4] | Глаголы/Ь.txt:11307 |
| предложить | 4 | verb | предложи́ть [8] | Глаголы/Ь.txt:13152 |
| мочь | 4 | verb | мо́чь [2] | Глаголы/Ь.txt:19586 (headword unaccented; stress table-attested under own head) |
| первый | 4 | adjective | пе́рвый [2] | Нарицательные/Й.txt:10182 |
| громкий | 4 | adjective | гро́мкий [3] | Нарицательные/Й.txt:524 |
| лежать | 4 | verb | лежа́ть [4] | Глаголы/Ь.txt:7509 |
| другой | 4 | pronoun | друго́й [5] | Нарицательные/Й.txt:7058 |
| долгий | 4 | adjective | до́лгий [2] | Нарицательные/Й.txt:219 |
| настоящий | 4 | adjective | настоя́щий [6] | Нарицательные/Й.txt:6431 |
| много | 3 | adverb | мно́го [3] | Нарицательные/О.txt:1258 |

## Blocked / deferred (recorded in the remaining-count ledger, never invented)

- **тот** (10 tokens) — BLOCKED: headword in table `heads` but NO stress
  placement (`positions[тот]` absent; dictionary line Нарицательные/Т.txt:1916
  unaccented). Monosyllabic; no table stress to take.
- **жизнь** (5) — BLOCKED: table placement [2] (жи́знь, correct) is attested
  ONLY under the foreign head `смерть`, so the gate files it VIOLATION for
  taught lexeme `жизнь`; dictionary headword unaccented (Ь.txt:1620). Needs a
  verified-sidecar row or table adjudication in a follow-up lane.
- **рейс** (3) — BLOCKED: no table placement (dictionary line С.txt:282
  unaccented).
- **прийтись** (5, surface пришлось) — DEFERRED: mechanically supplyable
  (table [6] SUPPORTED, line Глаголы/Ь.txt:7) but defective/impersonal
  (learner surface пришлось); paradigm + drill-clip deserve a careful dedicated
  row in batch 2.

Remaining lemmas (другой-family, ordinals beyond batch 1, много/молча/оба/трое,
etc.) roll into batch 2+ per the frequency ranking in census-head.json.
