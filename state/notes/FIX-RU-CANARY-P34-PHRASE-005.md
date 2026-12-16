# FIX-RU-CANARY-P34-PHRASE-005 (board t_e1dcd983) — 2026-12-16

Successor content-revision of FIX-M1-CANARY-P34-P36-001 (board t_868ecd22). Parent
stays open pending the SAME round-5 ear-gate (its p34 half is this card).

## Spec (round-4 verdicts 2026-12-16 08:47-08:48 MST, Ksenka; banked verdicts.round4.jsonl)
- p34A BAD: «not how a native speaker would speak… they would just say сколько
  стоит хлеб» + the page description mis-stressed the genitive (claimed хлеба́,
  ear says хле́ба); audio's last word itself was heard correct.
- p34G BAD: «Убери слово булка. Просто скажи сколько стоит хлеб?»
- p36-r4 GOOD — p36 lane closed at round 4; no re-take.

## Measured basis (this lane, primary source)
- Vendored Zalizniak table scripts/data/ru-stress-paradigm.json.gz: хлеб -> [[3]],
  хлеба́ -> [[3]] — same placement for both forms => the genitive stresses
  the Е (хле́ба). The earlier sidecar license claiming end-stress was a
  misread of a gramota search page; retracted on record (sidecar row rewritten,
  retraction text kept in its note). gramota.ru meta-dictionary paradigm
  род. хле́ба; end-stressed хлеба́ only for grain-on-the-root and
  colloquial-livelihood idioms (зарабатывать на хлеб) — not the taught sense.
- Native phrasing per the reviewer directive (owner-confirmed card contract):
  «Ско́лько сто́ит хлеб?» — no булка, bread nominative.

## Landed
- languages/ru-RU/sentences/content-parity-2026-10-12.jsonl p34: text/gloss/notes
  (full retraction provenance). cloze сто́ит verbatim-present.
- media/manifest.jsonl: p34 row = new clip (kokoro-ru-v2 dima, sha256 0039484c…,
  102044 B, 2.125 s, generated 2026-12-16, retraction recorded in row notes);
  ru.lex.shopping.bulk row REMOVED. media/ru.lex.shopping.bulk.wav deleted
  (zero wavs without manifest rows).
- media/labels.jsonl p34 tokens: сто́ит impf.pres + хлеб? nom.sg.
- media/words.jsonl p34 re-timed (generate-word-timings.py primary pass, turbo,
  --exclude-ids = every other manifest id as JSONL rows, --evidence-dir this
  card's dir so the sibling WORD-TIMING-001 files are untouched): 3 tokens
  monotonic; the run's 90%-coverage FAIL exit is the documented subset-scope
  artifact (this_run_ok=1 abstain=0; pack-wide coverage belongs to the running
  WORD-TIMING program, measured 4819/5892 sidecar coverage pre-existing).
- lexicon/shopping.jsonl: ru.lex.shopping.bulk row removed.
- curriculum/units/070-shopping-01.yaml: the 2 ru.lex.shopping.bulk claims
  removed (story-words content_ref + allowed_vocab); otkryvatsya + baton kept.
- scripts/data/ru-stress-verified.jsonl: the хлеба́ license rewritten to хле́ба
  with the retraction note + citations (M4-D-012 source/url fields preserved).
- state/evidence/FIX-RU-STRESS-STOIT-COST-002 lane's old «corroborated хлеба́»
  premise is hereby retracted; those lanes' evidence LOGS are immutable history
  and were NOT rewritten (this line is the correction pointer).
- Audition kit in the parent evidence dir (the :8793 unit's fixed item dir):
  items.json = one p34-r5 card (round-4 copy banked items.round4.json);
  clip ru.sent.cp.p34.R5-kokoro-dima.wav; verdicts round-4 banked + fresh queue.

## Gates (lane battery) — results in state/evidence/FIX-RU-CANARY-P34-PHRASE-005/gates.log
validate_handoff --require-explicit-ledger-records; langpack CLI validate/lint/test;
cargo test -p lts-langpack; cargo test -p lts-desktop --lib russian / install;
qa_stories; check-ru-stress-paradigm --check (repo .venv python per pymorphy rule).
ASR gate + IPA stress proof in asr-round5.jsonl + bake log banked here.

## Owner ear-gate (open — the card stays blocked until 👍)
Single card p34-r5 at http://127.0.0.1:8793/ (unit lts-canary-p3436; re-arm:
systemctl --user restart lts-canary-p3436). Close ONLY on `good` with no comment.

## CLOSED (2026-12-16 16:05 MST)
Round-5 verdict: p34-r5 GOOD, no comment, ts 2026-12-16T16:05:10-0700 — close recipe satisfied. Kokoro-dima
re-take approved by the native ear; no further re-bake under this card.
