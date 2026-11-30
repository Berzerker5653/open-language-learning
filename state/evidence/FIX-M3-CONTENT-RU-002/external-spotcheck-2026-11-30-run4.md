# FIX-M3-CONTENT-RU-002 — RUN 4 external spot-checks (2026-11-30)

Sources: gramota.ru paced search pages (curl + browser UA + 12–20 s backoff,
zero 429s this run; marked headwords recovered by combining-mark-aware scan)
and ru.wiktionary raw wikitext via the MediaWiki API (stress marks in
`основа=`/`степень=`/`transcription-ru` fields). Per M4-D-012 every keep/remove
call below carries its citation; row-affecting calls stay in the bake queue.

## RETIRED THIS RUN (sidecar licences, rows→VERIFIED)

| token | adjudication | evidence |
|---|---|---|
| флуктуа́ция | row CORRECT | gramota marked headword `флуктуа́ция` (+variant `флюктуа́ция`) |
| гаранти́рованный | row CORRECT | gramota headword `гаранти́рованный`; finite-form page marks `гаранти́рованный` |
| сде́ржанный | row CORRECT | gramota (Zarva + ortho.) `сде́ржанный` |
| да́нные | row CORRECT (gloss = data, noun) | gramota `д а́ нные, -ых` / `Д А́ НН|ЫЕ`; pymorphy-participle artifact |
| ну́жен | row CORRECT | gramota form `ну́жен` + ru.wiktionary `ну́жен` (two sources) |
| отли́в | row CORRECT (low tide) | gramota NOUN page `отли́в м 2-е скл.` + ru.wiktionary `отли́в/отли́вы` — RUN 3's verb-page miss corrected |
| ра́ньше | row CORRECT | gramota headword `ра́ньше` |
| ста́рше | row CORRECT | gramota `ста́рший` + ru.wiktionary сравн. `ста́рше` |
| ка́жется | row CORRECT | gramota finite form `ка́жется` |

## COMPARATIVE DISPUTE RESOLVED (second orthoepic source reached)

`короче́` / `слаще́` — ru.wiktionary (independent of the vendored Zalizniak
checkout) marks BOTH: dedicated page `короче` syllabifies `ко-ро́-че` with
`transcription-ru|коро́че`; page `сладкий` carries `степень=[[слаще|сла́ще]]`
(while `посла́ще` keeps end-stress, matching the row's form list); page
`короткий` carries `степень={{особ.ф.|коро́че, покоро́че}}`. Two sources
(Zalizniak-2010 + Wiktionary) vs gramota's end-stress → **the rows are ROW
ERRORS; fix `короче́→коро́че`, `слаще́→сла́ще` in the bake lane**. NOT retired
(rows stay allowlisted until the row+audio fix lands).

## NEW ROW ERRORS CONFIRMED (bake queue)

- `зелено́` (cp.p26 predicative): gramota marks `зе́лено` in the orthoepic
  metaslovary AND `З Е́ ЛЕНО` in the orthographic dictionary — FRONT stress is
  the norm. Fix `зелено́→зе́лено` (text shard + labels/words + re-bake).
- `уста́в` (critical3.jsonl:40): teaching-sense decision resolved — the row
  gloss is `charter, statute`, so the taught lexeme is the NOUN, but the forms
  list is the устать participle paradigm and the reading `уста́в` matches
  neither. Noun is `у́став` (Zalizniak `у́став м 1a`). Fix = noun paradigm +
  reading `у́став`.
- `замер` (synthesis4.jsonl): **HOMOGRAPH FINDING** — gramota marks the NOUN
  'measurement' `замере́` (end-stressed!) while ru.wiktionary marks the VERB
  past `за́мер` (front-stressed). The current row conflates both: gloss
  'measurement', forms = замереть paradigm, reading `заме́р` matches neither
  clean class. Fix decision needed at row level: rename the row to the verb
  sense (`за́мер` + verb gloss) OR swap forms to the noun (`замере́`). Kept
  allowlisted with this note; do not retire on a lookup alone.

## MEASURED vs UNCHANGED (unchanged rows, kept allowlisted)

`законопро́ект`, `маловеро́ятный` (gramota-confirmed row errors, bake owns
audio), `марке́р→ма́ркер`, `антиге́рой→антигеро́ем-form`, `Вечеро́м/При́вет/
Се́годня/У́рок/Ябло́ко/го́рячий/мо́локо/мо́лочный/хо́лодное/са́хара/постмо́дерн/
антиутопи́я/я́иц` — all bake-queue, unchanged from RUN 3 order of work. Note
`хо́лодное`/`го́рячий`/`мо́локо` (cp.p37): the SENTENCES shard already carries
the corrected text (`горя́чий`/`молоко́`) from an earlier repair, but
labels/words/manifest/audio still say `го́рячий/мо́локо/хо́лодное` — audio
currently contradicts the served text.

## Ledger effect

Allowlist 58 → 49 rows / 33 → 24 unique tokens (start of program: 156).
Sidecar 16 → 25 licences. Gate: VERIFIED 32, SUPPORTED 4492, UNVERIFIED 625,
SUSPECT 45 — all unchanged classes, 0 new violations.
