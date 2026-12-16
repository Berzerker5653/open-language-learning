# FIX-RU-SUP4-BRUISE-FORMS-001 — ru4 bruise noun row carried the verb paradigm

Card: board `t_3fec2078` (child of `t_63425f07` / FIX-RU-STRESS-SUP4-BRUISE-001).
Date: 2026-12-16. Lane: `default`.
Files touched: `languages/ru-RU/lexicon/supply-2026-12-15-ru4.jsonl` (line 16, one line),
`scripts/derive-ru-forms.py` (POS guard). No audio, no manifest, no gate, no allowlist.

## 1. The defect (measured on HEAD, before this lane touched anything)

Row `ru.lex.sup4.wb05.bruise`, `languages/ru-RU/lexicon/supply-2026-12-15-ru4.jsonl:16`:
`part_of_speech: noun`, `glosses.en-US: ["bruise"]`, reading `уши́б` (dictionary-correct as
taught — see the parent lane's `FIX-RU-STRESS-SUP4-BRUISE-001/adjudication.md`).

`forms[]` held **46** surfaces: the primary `ушиб` plus 45 derived surfaces. The same
detector used below (dictionary-attested parses only, POS compatibility vs the declared
`part_of_speech`) measures **44** of them as impossible for a noun row — all of them
**verb-only** surfaces of the homograph infinitive (`ушиби`, `ушибив`, `ушибившая`, `ушибла`, `ушибут`, `ушиблен`, `ушибёшь`, …). The 45th non-primary surface, `ушибу`,
survives the detector because it really is a noun form too (dative singular) — it happens
to coincide with the verb's 1st-person future.

Root cause: `scripts/derive-ru-forms.py` derived from the **top** dictionary parse of the
primary surface and never looked at the row's declared POS. `pymorphy3 2.0.6` +
`pymorphy3-dicts-ru 2.4.417150.4580142` rank the surface as a three-way score tie, verb
first (`guard-proof.json`, `repair-report.json`):

| surface | tag | score | analyzer | lemma |
| --- | --- | --- | --- | --- |
| ушиб | `VERB,perf,tran masc,sing,past,indc` | 0.333333 | DictionaryAnalyzer | ушибить |
| ушиб | `NOUN,inan,masc sing,nomn` | 0.333333 | DictionaryAnalyzer | ушиб |
| ушиб | `NOUN,inan,masc sing,accs` | 0.333333 | DictionaryAnalyzer | ушиб |

Identical to the tie the parent lane measured for the stress gate's taught-lexeme
heuristic — same origin, different lever (the stress gate reads only the primary form,
which is why the parent could close without touching this row).

## 2. The repair

`repair_forms.py` (this dir; dry run first, `--apply` writes only the target line and
leaves every other line's bytes untouched) replaces the row's non-primary surfaces with
the **dictionary-attested noun lexeme paradigm** — `Parse.lexeme` of the NOUN
`sing/nomn` parse, predictive parses refused, deduplicated by the app's
`normalize_writing_token` mirror, primary first, remainder sorted by codepoint (the
generator's deterministic order). Measured result, `repair-report.json`:

`ушиб, ушиба, ушибам, ушибами, ушибах, ушибе, ушибов, ушибом, ушибу, ушибы`
— 10 surfaces (primary + 9), i.e. exactly the case set the card predicted for a
masculine 1a noun: nom/acc, gen, dat, instr, prep, plural nom/acc, plural gen,
dat, instr, prep.

- Dropped: 44 surfaces, each one asserted verb-class-only before removal (the script
  raises rather than deleting a surface that has any noun parse).
- Added: 8 (the two not already present were the primary and `ушибу`).
- Independent corroboration, no model judgment: `auxdata/lexicon/ru.jsonl:379356`
  (the Wiktionary-derived aux data the build-aux mirror consumes) lists for the same
  word exactly the noun forms `ушиба, ушибам, ушибами, ушибах, ушибе, ушибов, ушибом,
  ушибу, ушибы` — the same 9 non-primary surfaces pymorphy3 attests.
- `notes` carries the repair provenance (what was wrong, why, what replaced it, and the
  pointer to the parent's dictionary adjudication). Row stays `status: draft`.

## 3. Root-cause guard in the generator (why it cannot come back)

`scripts/derive-ru-forms.py` gains `POS_CLASS_COMPAT` + a refusal inside `derive()`: if a
row declares a POS the map knows and the top dictionary parse's POS class contradicts it,
the row is **refused** (skip reason `pos-mismatch:<CLASS>`) instead of being fed a
paradigm that cannot belong to the taught word.

Refuse, not re-derive — deliberately. Selecting the POS-compatible parse instead would
silently add new paradigms to rows nobody adjudicated (e.g. the `дорогой` adjective row),
which is pack content belonging to §5's follow-ups, not to a determinism guard.

The guard is **drift-neutral on committed content** (`guard-proof.json`):
`process(write=False)` over all 4,651 rows → `touched: 0`, drift files `[]`, so
`derive-ru-forms.py --check` (the determinism guard; not wired into CI — recorded in
`FIX-WRITE-PRACTICE-FORMS-001` notes) stays green with the repair in place.

Without the guard the next `--write` run would put the verb paradigm straight back:
the unpatched selection rule wants to re-append **44 distinct** verb surfaces
(73 lexeme parse entries) to the repaired row. Patched: `added 0`, reason
`pos-mismatch:VERB`.

Rows the guard now refuses across the whole ru lexicon — **6**, exact list in
`guard-refusals.json`/`.txt`: this row (VERB, repaired), `ru.lex.shopping.dorogoy`
(NOUN-paradigm contamination), `ru.lex.critical3.ustav` / `ru.lex.sci.otliv` /
`ru.lex.study2.petlya` (GRND top parse under an `adverb` label — all three are nouns),
`ru.lex.messages.pravda` (PRCL top parse, single-form row, nothing derived either way).

## 4. Census — the same contamination across the ru lexicon (job 2)

` sweep_pos_forms.py`, whole `languages/ru-RU/lexicon/*.jsonl`, two independent detectors:
**A** replays the generator's parse selection; **B** asks, for every stored surface,
whether *any* dictionary-attested parse is POS-compatible with the row. Detail in
`sweep-findings.json`, counters in `sweep-summary.txt`.

| measurement | before this lane (HEAD) | after |
| --- | --- | --- |
| lexicon rows / rows with >1 surface | 4,651 / 4,406 | 4,651 / 4,406 |
| A: generator top-parse POS contradicts declared POS (multi-form rows) | 5 | 5 |
| A: of those, no POS-compatible parse exists at all | 3 | 3 |
| B: rows carrying POS-impossible surfaces | 25 | 24 |
| B: impossible surfaces total | 523 | 479 |
| B: **noun rows carrying a verb paradigm** | **1** (this row) | **0** |
| B: **verb rows carrying a noun paradigm** | **1** | **1** |
| B: other declared POS carrying foreign paradigms | 23 | 23 |

The pre-repair row-level numbers are not a re-run of an older script: the same detector,
run directly against `git show HEAD:` line 16, reports `n_forms 46 / impossible 44 /
all verb-only`, and the post-repair corpus totals differ from the pre-repair ones by
exactly that row.

The 23 "other" hits split into two distinct classes:

1. **Participle-adjective rows, 19 rows** (`ru.lex.argue4.vveshennyy`,
   `ru.lex.argue4.produmannyy`, `ru.lex.critical2.sderzhannyy`,
   `ru.lex.critical3.podozrevaemyy`, `ru.lex.critical3.obvinyaemyy`,
   `ru.lex.instructions.slomannyi`, `ru.lex.neg.obyazyvayushchiy`,
   `ru.lex.neg.utochnyayushchiy`, `ru.lex.neg.obobshchayushchiy`, `ru.lex.prof.zaverennyy`,
   `ru.lex.prof.utverzhdennyy`, `ru.lex.prof.soglasovannyy`, `ru.lex.prof.trudoustroennyy`,
   `ru.lex.sci.vozobnovlyaemyy`, `ru.lex.sci.garantirovannyy`, and the remaining 4 listed in
   `sweep-findings.json`): the top parse is a genuine participle (POS-compatible), but a
   participle's `Parse.lexeme` in pymorphy spans the **whole source-verb paradigm**, so
   finite verb forms (`взвесил`, `продумает`, `сдержала`) landed in adjective rows. Not a
   tie/homograph bug — a lexeme-scope policy question: should a `part_of_speech: adjective`
   row credit finite verb forms at all? (Over-credit in the writing matcher; not
   misinformation.) Needs a policy decision plus a scoped re-derivation.
2. **Wrong POS label + wrong paradigm, 4 rows** — `ru.lex.synthesis4.zamer`
   (`verb`, gloss `measurement`, reading `замере́`, noun paradigm + `замереть` paradigm
   side by side; the reading is not even a nominative surface), `ru.lex.shopping.dorogoy`
   (`adjective` `дорогой`, forms are the noun `дорога`'s paradigm), and the three
   `adverb`-labeled nouns `устав` / `отлив` / `петля` (glosses `charter, statute` /
   `low tide` / `loop`; paradigms are noun-plus-verb). These need per-row adjudication
   (POS label, reading, paradigm), exactly like the parent lane's stress adjudication, and
   they are content changes, not guard changes.

Neither class is >1 row that this card can repair on its own authority: each hit involves
either a POS relabel or a reading question (the reading feeds audio). Follow-ups filed:
`FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001` (the 5 rows above) and
`FIX-RU-LEX-PRTF-LEXEME-SCOPE-001` (the 19 participle rows + lexeme-scope policy).

## 5. Media / audio mirrors (job 3) — measured, zero impact

- `scripts/generate-pack-audio.py` is the only audio-side consumer of `forms[]`: for a
  lexicon row it takes the **primary** surface as `written` and prefers a script-tagged
  reading as the speakable text (`speak`, `speak_from: readings(script)`). The primary
  form text and the readings are byte-identical after the repair, so the clip input is
  unchanged; no non-primary surface is ever fed to the engine.
- `languages/ru-RU/media/manifest.jsonl:5814` (the row's clip row): `text: уши́б`,
  `file: media/ru.lex.sup4.wb05.bruise.wav`, `bytes: 30764`,
  `sha256: 10865b58f20bc12edeed6ee5814ad7f7fcb66887c1cdaf95598d9b3ee338b2cb`. The
  on-disk wav hashes to the same value (`sha256sum`, 30764 bytes) — the served audio is
  already the correct clip and stays untouched. **No re-bake, no manifest edit, no ASR
  re-gate** (nothing that feeds the clip changed).
- `media/labels.jsonl` is sentence-token labels (`id: ru.sent.*`), no hit for this lexeme;
  `media/lemmas.jsonl` is a surface→lemma map with **zero** `ушиб*` entries. Neither
  mirrors lexicon `forms[]`, so there is no forms-derived surface set to re-pin.

## 6. Gates

See `gates.log` (before/after battery, `before-battery.log` / `after-battery.log`,
exit tables `before-exits.tsv` / `after-exits.tsv`, runner `gate-battery.sh`).
