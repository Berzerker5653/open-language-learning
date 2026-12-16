# FIX-RU-VOCAB-COVERAGE-001 — worker contract

Board card `t_ac13f253` (parent `t_670a6543` → landed by takeover `t_f409386c`, code `e4ad30b1`).

## Question the card asks
The homograph repair made exactly one learner-facing surface untaught (`устал` in `ru.sent.a2.u178`), and the same census exposed a large pre-existing gap: 782 untaught token types / 1698 tokens in learner sentence text. Scope: adjudicate the one new surface, classify the whole gap, open per-class follow-ups.

## DECISION (made by the opening run, 2026-12-16): add the verb row, do not re-word
`устал` / lemma `устать` is taught by a new legitimate verb row, NOT by re-wording `ru.sent.a2.u178`.
Rationale (card text: "adding the verb teaches a high-frequency lexeme"; re-wording was the cheap
fallback only):
- Dictionary line already pinned in the parent evidence: `Глаголы/Ь.txt:10050  уста́ть св нп 15a ◑III`
  (Zalizniak-2010, gramdict/zalizniak-2010 checkout `c39322c`). Past-form stress per class 15a:
  `устáл` (masc), `устала́` (fem) — same pattern as `встать` (also 15a). Card body states устáл.
- The vendored stress table (`scripts/data/ru-stress-paradigm.json.gz`) attests `устать -> [[4]]`
  under head `устать` (verified 2026-12-16 by direct table lookup), and `уставать -> [[6]]`,
  `усталый -> [[4]]` are separate heads — the row's reading `уста́ть` is SUPPORTED, no allowlist touch.
- The cloze target is `потому`, but the sentence audio EXISTS (manifest row `ru.sent.a2.u178`,
  qwen3-tts ono_anna). Re-wording would ride a sentence re-bake + ASR re-gate anyway, while
  LOSING a high-frequency A2 lexeme — strictly worse than the fast drill-clip lane.

## Row contract (mirrors `ru.lex.wellbeing.otdyhat` exactly)
- id `ru.lex.wellbeing.ustat` (no collision — grepped 2026-12-16), shard `languages/ru-RU/lexicon/wellbeing.jsonl`
- `status: draft`, `part_of_speech: "verb"` (verb rows carry NO `gender` field — otdyhat precedent)
- forms: primary `устать` + paradigm appended by `scripts/derive-ru-forms.py --write`
  (dictionary-attested lexeme `устать` PERF only; the row MUST pass `derive-ru-forms.py --check`
  afterwards — the forms list must be exactly what the generator produces)
- readings: `уста́ть` cyrillic. Build the acute-marked token PROGRAMMATICALLY from
  `state/evidence/FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001/zalizniak-source-excerpt.txt` (the verbatim
  dictionary line) — never retype the acute (transport-corruption class).
- glosses: en-US "to get tired, be tired"
- sources: `["ru-original", "zalizniak-2010"]` (registry ids from languages/ru-RU/sources.jsonl)
- notes: describe the verification OUTCOME + class + checkout (do NOT quote the dictionary line into
  pack content — sources.jsonl zalizniak-2010 record: only verification outcomes go into pack notes;
  the verbatim line lives in this card's evidence dir) + past-stress adjudication устáл/устала́ per
  class 15a, corroborated by the `встать` 15a sibling.

## Media contract (new lexicon row with media → manifest row + words.jsonl row)
- clip `media/ru.lex.wellbeing.ustat.wav`, drill-word lane: `scripts/piper-bestof.py` ladder
  (single-attested-stress word — feed the UNMARKED form per the skill probe rule; stress certified
  by espeak IPA output + the stress table, whisper is stress-blind), in-line duration cap, then
  re-gate with production `scripts/qa-asr.py --ids`.
- manifest row: synthesize the row shape from `ru.lex.wellbeing.ustalost`'s existing manifest row
  (text convention for lex rows, notes provenance).
- words.jsonl row `{id, words:[{w,s,e}]}` consistent with the manifest text token
  (mirror an existing lex row, e.g. `ru.lex.argue.advokat`).
- FLAG for ledger: one more manifest id the published archive lacks → joins owner-gated
  `RU-REPUBLISH-057-001` (board `t_55446456`); comment on that card at lane close.
- Sibling caution: WORD-TIMING-001 sidecar lane is live on this tree (dirty evidence files) — my
  ids are NEW, main-wins merge applies; do not touch its files.

## Census + classification
Reuse `state/evidence/FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001/vocab_coverage_census.py` (copied into
this card's evidence dir) with a measured correction: its `WORD` regex tokenizes BEFORE stripping
U+301, so stressed tokens split (`апте́ка` → `апте`+`ка`) — visible in the parent's own `sample`
list (`апте`, `аэровокза`, `бадминто`, `б`). Run BOTH tokenizations (as-parent vs acute-stripped
first) and reconcile; classify the corrected untaught set with pymorphy3 (repo venv) into:
- `form-of-taught-lemma` (parse lemma is taught by some row but the surface is absent from forms[])
- `untaught-lexeme` (parses, lemma taught nowhere)
- `function-word` (closed-class parses: PR/PREP CONJ PRCL INTJ ...)
- `artifact` (no dictionary parse)
Per-class counts + full lists banked under `state/evidence/FIX-RU-VOCAB-COVERAGE-001/`.
Then board follow-up cards per class that needs content work. Note the existing sibling follow-up
`FIX-RU-LEX-SHORT-PARTICIPLE-COVERAGE-001` (board `t_16c6bb8a`) already owns the short-participle
stranded surfaces (sloman/slomana) — do not duplicate it; reference it.

## Gates (lane tier, from parent's gate-battery.sh)
`.venv-py312/bin/python` for python legs:
validate_handoff --require-explicit-ledger-records, check-ru-stress-paradigm --check + its test,
derive-ru-forms --check, `cargo run -q -p lts-langpack-cli -- validate|lint|test languages/ru-RU`,
qa_stories, audit_content_templates, audit_learner_copy. Run BEFORE (baseline) and AFTER (green) the
content change; log to `state/evidence/FIX-RU-VOCAB-COVERAGE-001/gates.log` + `exits.tsv`.
Desktop dev-pack-install leg (pack build): `cargo test -p lts-desktop --lib russian_contrast` — the
new lexicon row changes the pack, so run it after the media rows land.

## Resume recipe (if this run dies)
1. `git log --oneline -5 && git status --short` (siblings: ux-live-walk.py + WORD-TIMING-001
   evidence are foreign WIP — leave them).
2. If row committed but clip missing: bake per Media contract, then manifest+words rows, then battery.
3. If everything committed but ledger missing: KANBAN done-row + task-state flip + board complete.
4. Battery baseline log lives at `state/evidence/FIX-RU-VOCAB-COVERAGE-001/baseline-gates.log`.
