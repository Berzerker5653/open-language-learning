# FIX-RU-VOCAB-COVERAGE-001 — write-up

Card: learner sentences use surfaces no lexicon row teaches (782 types at HEAD;
+1 from FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001 — устал). Board t_ac13f253.

## Outcome

`устал` is taught: new dictionary-cited verb row `ru.lex.wellbeing.ustat`
(languages/ru-ru/lexicon/wellbeing.jsonl, status draft) + drill clip +
manifest/words rows. `languages/ru-RU/sentences/entries.jsonl` untouched — the
sentence's clip `ru.sent.a2.u178.wav` and cloze target `потому` are unchanged,
**measured audio impact of that clip: zero**. The pack-wide gap is classified
with banked counts, and three follow-up cards carry the content work.

## Shas (main)

- `73f62917` ledger open (ROADMAP card + optional_tasks pairing + task-state + contract)
- `faac4b10` chore(ru-stress): repair pre-existing RED at HEAD (details below)
- `312b1356` content + evidence (this card's lane commit)
- `BATTERY_COMMIT` ledger close (task-state done + this file + KANBAN.md done row)

## 1. устал adjudication (add, not re-word)

Chose "add the verb row": it teaches a high-frequency A2 lexeme, keeps the
sentence's cloze target `потому`, and requires zero change to the banked clip
(sha 67995e52…, ASR-gated). Authority: pinned Zalizniak-2010 checkout `c39322c`
(reference-only per languages/ru-RU/sources.jsonl; dictionary line banked at
`zalizniak-line-ustat.txt`, copied from the parent card's verbatim excerpt).
Reading `уста́ть` stress placement is SUPPORTED by the vendored table
(`scripts/data/ru-stress-paradigm.json.gz`: устать→[[4]]). The verb's past forms
are the gate's documented UNVERIFIED class — the row cites the entry's stress
class (15a) in notes, never invents per-form stress. Paradigm appended by
`scripts/derive-ru-forms.py --write` (dictionary-attested parses only; `--check`
green). The row legitimately carries the gerund `устав` alongside the noun row
`ru.lex.critical3.ustav`'s `устав` — different lexemes, both now correctly
taught; no re-widening of any row (LEXEME_SCOPE respected — verb is
deliberately unkeyed).

## 2. Media (drill-word fast lane)

`media/ru.lex.wellbeing.ustat.wav` — piper `ru_RU-ruslan-medium` fed the marked
reading (piper's phonemizer obeys pack stress marks), silence-trimmed by
`scripts/trim-silence-wavs.py` (lead/tail 0 ms), sha256 `a5ecd8b6…`
(20524 B, 22050 Hz mono, 0.464 s). `.wav` bytes never enter history by design
(.gitignore); the manifest row carries hash + synthesizer identity. Production
gate on the REAL file: `scripts/qa-asr.py --model ggml-large-v3-turbo.bin
--whisper ~/.cache/lts-bench/whisper.cpp/build/bin/whisper-cli --lang ru` →
**PASS, ratio 1.0, heard "Устать."** (`ustat-asr-gate.jsonl`). Words-timing row
mirrors the `ustalost` drill-word precedent. No pack version bump.

## 3. Census: the parent's 782 was inflated by a tokenizer artifact

`vocab_coverage_census.py` (parent's, corrected): its WORD regex matched
**before** U+0301 stripping, splitting stress-marked tokens
(`апте́ка → апте + ка`). 436 of the apparent 782 untaught types were such
fragments. Measured (HEAD → after this lane):

| tokenization | types | untaught types | untaught tokens |
|---|---|---|---|
| parent (compat) | 2443 | 783 → **782** | 1697 → 1696 |
| corrected | 2222 | 359 → **358** | 969 → **968** |

The −1 is exactly `устал`. `census-baseline-head.json` / `census-after.json`.

## 4. Classification (classifier: primary-form lexeme basis + POS guard)

`vocab_coverage_classify.py` classifies the 358 residual untaught types. The
taught-lexeme basis = normal_form of each row's PRIMARY surface filtered to the
row's declared POS via `POS_CLASS_COMPAT` imported from derive-ru-forms.py —
without the POS guard the noun row `ustav` leaks its homograph gerund `устав`
and wrongly credits the verb `устать` (the exact ушиб class that
FIX-RU-SUP4-BRUISE-FORMS-001 guards). DictionaryAnalyzer-only parses;
predictive-only: 0 tokens.

| class | types | tokens | follow-up |
|---|---|---|---|
| form-of-taught-lemma | 6 | 6 | t_6109697b FIX-RU-LEX-FORMS-GAP-CLOSE-001 |
| function-word | 33 | 543 | t_9f375d13 FIX-RU-FUNCTION-WORD-COVERAGE-001 |
| untaught-lexeme | 319 | 419 | t_60469cdb FIX-RU-CORE-LEXEME-SUPPLY-001 |
| artifact | 0 | 0 | — |

Per-class JSONL under this directory. Key finding for the next planner pass:
**function words are 56% of all untaught tokens** — policy decision, not
per-word content. The 6 form-gaps escape `derive-ru-forms --check` green, i.e.
the generator itself never proposes them — that card must explain why first.

## 5. Pre-existing RED found at HEAD and repaired (`faac4b10`)

Baseline battery: 9/10 green; `scripts/test_check_ru_stress_paradigm.py` RED at
HEAD (green at e4ad30b1 in the parent's run). Blame `6d4b4e99`
(FIX-RU-CANARY-P34-PHRASE-005): its verified.jsonl retraction row placed the
acute **after the consonant б** (`хлеб́а`) — mechanically licensing placement 4
(a consonant!) instead of the хле́ба/3 its own text and measurements state — and
the test's AUDITED pin was never updated to the post-retraction class. Repair:
token rebuilt codepoint-exact (acute on the е; measured zero consumers — no
marked genitive of хлеб is served in pack text, the marked forms appear only in
quoted provenance notes), test row moved to a (4c) RESOLVED-dispute pin mirroring
the у́став (4b) precedent, plus regression asserts that placements 5 and the
malformed 4 never return and 3 stays licensed. Allowlist and vendored table
untouched. Test + gate exit 0.

## 6. Gates (after this lane)

After-gate battery (`after/gates.log`, run by the closing run as systemd unit
`lts-vocabcov-after`): **10/10 steps exit 0, `nonzero steps: 0`** — validate_handoff
--require-explicit-ledger-records, check-ru-stress-paradigm --check, its test,
derive-ru-forms --check, langpack validate/lint/test, qa_stories (20 stories, 0 FAIL),
audit_content_templates, audit_learner_copy. Baseline was 9/10 (`baseline/exits.tsv`,
ru_stress_tests the lone red at HEAD, repaired by `faac4b10`). Desktop dev-pack-install
leg `cargo test -p lts-desktop --lib russian_contrast` (systemd unit `lts-vocabcov-desk`,
after the media rows landed): `test result: ok. 1 passed; 0 failed; 0 ignored;
0 measured; 279 filtered out; finished in 90.06s`, exit 0
(`after/desktop-russian-contrast.log`).
All other legs identical to the green baseline. `check-ru-stress-paradigm --check`
0 new violations (classes SUPPORTED 5565/UNVERIFIED 622/SUSPECT 48/VERIFIED 41 at
baseline; only the new reading added), langpack validate/lint/test 0/0/0, derive
--check green, no allowlist edits, no pack version bump, no publish.
