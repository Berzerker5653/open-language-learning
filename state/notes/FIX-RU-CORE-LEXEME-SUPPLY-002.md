# FIX-RU-CORE-LEXEME-SUPPLY-002 — frequency-ranked open-class core-lexeme supply, batch 2 (contract)

Origin: board `t_5ca1a564`, child of FIX-RU-CORE-LEXEME-SUPPLY-001 (board
`t_60469cdb`, batch 1 shipped 19 dictionary-cited lexemes 2026-12-16) and of the
мочь adjudication lane FIX-RU-LEX-MOCH-001 (board `t_f0bb070e`, shipped
`ru.lex.sup5.moch`). The RU rolling-supply cadence target (frontier >= 900) was
REACHED by CONTENT-SUPPLY-RU-005 (frontier 970); this card runs on the standing
supply target: the untaught open-class lexeme census.

## Measured base (banked `state/evidence/FIX-RU-CORE-LEXEME-SUPPLY-002/census-before.json`)

Re-measured at this tree with the permanent two-lane census
(`tools/vocab_coverage_census.py`, the FIX-RU-FUNCTION-WORD-COVERAGE-001 tooling):
open_class lane **293 types / 344 tokens** (untaught-lexeme class 292/343, artifact
1/1, form-of-taught-lemma 0/0; closed_class 33/583 out of coverage scope) —
identical to the FIX-RU-LEX-MOCH-001 close record. 244 distinct untaught lemmas.

## Doctrine study FIRST (card requirement)

- **мочь (board t_f0bb070e / `state/notes/FIX-RU-LEX-MOCH-001.md`)**: when the
  headword's pymorphy top parse belongs to a WRONG POS class (verb infinitive
  tie-broken to the noun homograph), the derive POS guard refuses the row BY DESIGN;
  the shipped doctrine is (b) surface-keyed — key the row by a dictionary member
  whose own top parse is right (the `ru.lex.sci.smog` смогу... смог precedent),
  NEVER hand-write forms, NEVER a POS pin in the generator.
- **est-split (t_24739c80, `ru.lex.food.est` keyed by есть)**: same doctrine on the
  есть verb/particle split — the row is keyed by the surface whose top parse is the
  taught reading.
- Consequence for row PICKING: a candidate whose infinitive/headword is a
  cross-POS dictionary tie is a trap -> either key by an unambiguous surface or
  SKIP with a dated note. Within-class ties and wrong-class-minor parses are fine.

## Candidate measurement (pymorphy3 in the repo .venv, stress vs vendored
`scripts/data/ru-stress-paradigm.json.gz` positions + placement_heads, dictionary
lines vs pinned gramdict/zalizniak-2010 checkout c39322c freshly re-cloned to
scratch reference-only — the 12-16 scratch copy had aged out; line numbers banked
`state/evidence/FIX-RU-CORE-LEXEME-SUPPLY-002/zal-lines-ru7.json`)

Blocked/deferred RE-CONFIRMED (batch-1 ledger, unchanged — skipped with dated note):
- тот (10 tok) — no table placement; жизнь (5) — placement attested only under the
  foreign head смерть (VIOLATION class); рейс (4) — no table placement;
  прийтись (5, surface пришлось) — defective/impersonal, dedicated-card treatment
  per batch-1 (stays deferred; мочь-style adjudication would need its own budget).
- NEW blocks measured this run: **метр** (2) and **недорого** (2) — headwords absent
  from `positions` (no table placement -> BLOCKED per the ustat template, never invent).
- **показывать** (2) — stress placement [4] also attested under the foreign head
  `нос`; lemma IS in placement_heads so the gate is SUPPORTED, but the dictionary
  head family (пока́зывать vs pos-нос collision in the table build) deserves its own
  adjudication; SKIPPED with this dated note, next candidates taken instead.

## BATCH 2 — 14 rows, frequency-ranked (3 learner tokens each; shard `supply-2026-12-23-ru7.jsonl`, ids `ru.lex.sup7.*`)

| lemma | tok | POS | reading (table placement) | Zalizniak line (c39322c) | slug |
|---|---|---|---|---|---|
| молча | 3 | adverb | молча́ [2] | Нарицательные/А.txt:11416 | molcha |
| оба | 3 | numeral | о́ба [1] | Нарицательные/А.txt:49 | oba |
| появиться | 3 | verb | появи́ться [5] | Глаголы/Я.txt:4488 | poyavitsa |
| приехать | 3 | verb | прие́хать [4] | Глаголы/Ь.txt:10152 | priezzhat |
| третий | 3 | adjective | тре́тий [3] | Нарицательные/Й.txt:5441 | tretiy |
| занять | 3 | verb | заня́ть [4] | Глаголы/Ь.txt:18999 (`1-2/заня́ть св 14b/c`) | znyat |
| тихий | 3 | adjective | ти́хий [2] | Нарицательные/Й.txt:5455 | tihiy |
| трое | 3 | numeral | тро́е [3] | Нарицательные/Е.txt:4059 | troe |
| диван | 3 | noun | дива́н [4] | Нарицательные/Н.txt:24 (`1-3/дива́н м 1a`) | divan |
| молчать | 3 | verb | молча́ть [5] | Глаголы/Ь.txt:10727 | molchat |
| поднять | 3 | verb | подня́ть [5] | Глаголы/Ь.txt:19040 | podnyat |
| подписать | 3 | verb | подписа́ть [7] | Глаголы/Ь.txt:9497 | podpisat |
| положить | 3 | verb | положи́ть [6] | Глаголы/Ь.txt:13164 | polozhit |
| посмотреть | 3 | verb | посмотри́ть [8] | Глаголы/Ь.txt:11915 | posmotret |

Trap audit per the doctrine above (measured, not assumed):
- ALL fourteen keys are the headword itself: every headword's pymorphy top parse is
  in the row's intended POS class (INFN for verbs, NOUN, ADJF for adjectives/ordinal,
  NUMR for numerals, ADVB for the adverb) — no мочь/есть-class cross-POS tie needs a
  surface re-key; none is an aspect-pair contamination risk (each perfective above is
  a separate pymorphy lexeme from its im-perfective partner; the derive lexeme walk
  keys by lexeme, the мочь/smog proof shape).
- **молча** is the one measured within-POS-family tie (ADVB@0.500 / GRND@0.500 — the
  adverb head vs the gerund of молчать). pymorphy's deterministic first parse is the
  ADVB head (measured in the repo venv, banked in gates.log), so the adverb row's POS
  guard passes on the measured top parse; stress single placement [2], ph key heads
  = [молча] (SUPPORTED class). Both молча and молчать ship as separate dictionary
  heads; the census attributes each by its own lemma.
- Ordinal третий -> adjective per batch-1 POS convention (ordinals top-parse
  ADJF,Anum; LEXEME_scope adjective paradigm-safe). оба/трое -> numeral per the same
  convention section (both were in batch-1's banked "rolls into batch 2+" list).

## Per-row pipeline (ustat template, `git show 312b1356` + MOCH shape)

status draft; sources = registry ids ONLY `["ru-original","zalizniak-2010"]`;
readings = [{text: <marked headword>, script: cyrillic}]; glosses en-US; primary
form = headword (is_primary); forms = primary + `scripts/derive-ru-forms.py --write`
(NEVER hand-written; then `--check` green); Zalizniak cited by LINE NUMBER in notes
(dictionary text never reproduced); drill clip = piper bestof doctrine (ruslan first,
ladder to irina on ASR MISMATCH) with production ASR gate `scripts/qa-asr.py`
(ggml-large-v3-turbo) certified on the BOSGAME ~/lts-qa lane (provisioned lane —
`scripts/provision-asr-lane-bosgame.sh --check` first; mc safety: ~/mc-occupied
absent AND zero java/minecraft processes; measured MC_FREE 2026-12-23), `trim-silence-wavs.py`,
`media/manifest.jsonl` row (synthesizer-first schema), wav disk sha == manifest sha;
`media/words.jsonl` untouched (MOCH-reviewed shape: manifest row only).

## Gates (lane tier, full un-piped logs -> `state/evidence/FIX-RU-CORE-LEXEME-SUPPLY-002/gates.log`)

Base FAIL-set banked FIRST at pure HEAD (detached worktree if the tree is dirty):
validate_handoff exit expected 0 (green since the FIX-REFACTOR close per the MOCH
battery). Battery = the MOCH 16-step RU-005 shape (validate_handoff, stress gate +
tests, derive --check, langpack lint/validate ru+ja, qa_stories, media drift census,
lts-langpack tests, cargo fmt, clippy -p lts-langpack, desktop install-path leg,
langpack build, content-template + learner-copy audits) + census after-run +
attribution (untaught-lexeme entry-set delta == exactly the shipped rows' surfaces).

## Namespace / constraints

`supply-2026-12-23-ru7.jsonl` + `ru.lex.sup7.*` (ru6/sup6 taken by
CONTENT-SUPPLY-RU-005 on 2026-12-22; collision grep clean). Wavs gitignored; the
manifest row + sha256 is the git artifact. No publish, no tag, no version bump —
rows ride the standing owner-gated republish (RU-REPUBLISH-057-001 / t_55446456).
