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

## RUN 2 (2026-12-16, board t_60469cdb): batch 1 SHIPPED (19 lexemes) + card close

Run 1 died at the 80/80 iteration cap with the lane fully landed but uncommitted
(ledger-open 185cf51e committed; shard + manifest/words + evidence were WIP).
Run 2 verified run 1's work end-to-end, re-batteried at the final tree, and
closed the card. The table above planned 20 lemmas; 19 shipped, мочь deferred
(below) — the remaining-count ledger supersedes the table's token arithmetic
with the measured census numbers.

### What run 2 verified (takeover discipline; NO-REVERIFY where provable)

- **Lane integrity** (`lane-integrity.txt`): 19/19 shard rows parse with all
  required fields, status draft, sources registry-ids; 19/19 manifest rows'
  sha256+bytes match the wav ON DISK (wavs gitignored — the row is the artifact);
  19/19 words.jsonl timing rows present; zero orphan sup5 wavs; zero unplanned
  ids.
- **Battery**: run 1's 10-step battery (16:14–16:15) ran AFTER the final content
  edits (manifest/words mtime 16:11:42, shard 15:58:15) — mtime-proven coverage.
  Run 2 re-ran the full battery at the final tree anyway, per the
  FIX-RU-LEX-FORMS-GAP-CLOSE-001 run-2 precedent: banked as
  `run2-gates.log`/`run2-exits.tsv` from a SCRATCH output dir — run 1's
  `gates.log` was never truncated (gate-battery.sh opens with `: > gates.log`);
  an addendum section was appended to it instead.
- **validate_handoff exit 1 = PRE-EXISTING at HEAD b96dafdc** (proven in a
  detached worktree at pure HEAD, same FAIL): sibling
  FIX-M1-CANARY-P34-P36-001 (closed at HEAD by its own lane) carries a ROADMAP
  dependency on FIX-M1-CONTENT-RU-001, which is blocked. Not this lane's record;
  flagged on the canary board card. The other 9 battery steps exit 0.
- **espeak default-stress probe** (`espeak-stress-probe.txt` + `espeak_probe.py`):
  the piper stress certification whisper cannot give (whisper is stress-blind).
  All 20 headwords' espeak-ng ru DEFAULT stress == the vendored-table placement
  (incl. moch, probed for the follow-up lane). The single MISMATCH (predlozhit)
  is a probe artifact: espeak renders the stressed и as IPA 'y'
  (`prʲidɭʌʒˈytʲ`) — the stressed syllable is the table's position 8.
- **lezhat clip**: ASR gate ok ratio 0.8, heard «держать» — whisper лʲ/дʲ
  confusion on a soft-lateral initial. espeak G2P shows the soft лʲ present
  (`ɭʲiʒˈɑtʲ`) and the table-correct stress; the row already carries the
  unmarked-feed deviation record. Shipped as a gate-passing draft (draft rows
  remain human-review-pending by doctrine).

### мочь — BLOCKED (root cause measured, never invented)

pymorphy3 2.0.6 top-parses the headword as the NOUN homograph (lexeme
мочам/мочи/мочью — the noun мочь «power»); derive-ru-forms' POS guard therefore
refuses the verb paradigm (`pos-mismatch:NOUN`) — by design, the
FIX-RU-SUP4-BRUISE-FORMS-001 contamination class. Hand-writing the verb forms
(mogu/mozhesh/…) would credit surfaces the generator refuses and break
`derive --check` (drift). A follow-up lane must adjudicate: verb-keyed
derivation vs a surface-keyed row (the ru.lex.sci.smog precedent — verify its
shape before reuse). The learner surfaces мог x3 / может x1 stay in the
remaining-count ledger (269/312 post-batch).

### Census (measured; both banked)

- pre: `state/evidence/FIX-RU-FUNCTION-WORD-COVERAGE-001/census-head.json` —
  open_class 319 types / 419 tokens.
- post: `census-post-batch1.json` — open_class 269 types / 312 tokens.
- DROP: 50 types / 107 tokens — exactly the batch-1 family (family totals
  52→2 types / 111→4 tokens, the residue being мочь's deferred 2/4). EVERY
  learner surface of all 19 taught lemmas is now taught; ZERO non-batch-1 lemma
  changed between the two censuses (clean attribution, scripted diff).
- remaining-count ledger: `remaining-count-ledger-batch1.json` (per-lemma,
  generated by `ledger_analysis.py`, banked alongside).

### Batch 2+ guidance

Remaining open_class = 269 types / 312 tokens, ranked in census-post-batch1.json.
Blocked/deferred so far: тот (no table placement), жизнь (placement attested only
under foreign head смерть), рейс (no placement), прийтись (impersonal, dedicated
row), мочь (derive POS-guard homograph refusal). Namespace: ru5/sup5 taken by
this lane; the next supply lane takes the next free namespace (CONTENT-SUPPLY-RU-005
due ~2026-12-29).
