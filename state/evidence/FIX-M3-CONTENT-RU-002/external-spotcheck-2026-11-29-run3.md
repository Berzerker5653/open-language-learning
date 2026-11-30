# FIX-M3-CONTENT-RU-002 RUN 3 — external spot-check log part 2 (M4-D-012)

Board card t_fe3fdea1, run 3 (2026-11-29, ~21:20–22:00 MST). Companion to
`external-spotcheck-2026-11-29.md` (RUN 2). Nothing here was adjudicated from
the rebuilt Zalizniak table alone; every retirement below names the external
lookup that backs it, and every NON-retirement says so too.

## Method / source reliability (measured this run, not assumed)

* **gramota.ru search pages** (`/poisk?query=<word>&mode=all`) — the working
  external source. The marked headword survives HTML stripping, but gramota
  splits the stressed syllable across inline elements (`законопро / е́ / кт`),
  so the reader must rejoin `/`-separated fragments before matching, and the
  page must be requested with a browser User-Agent.
* **Rate limiting is real and aggressive**: 8 of the first 14 programmatic
  requests came back HTTP 429 (RUN 2's failures were the same cause, not the
  words). Paced retries (curl, 8–20 s backoff) get through; results below are
  only the pages that returned HTTP 200.
* **ru.wiktionary.org is USELESS for inflected forms** (measured this run,
  RUN 2 used it only for lemmas): form pages such as `хлеба`, `сдержанный`,
  `ряды` exist but read «необходимо указать ударение» / category
  `Словоформы без ударения/ru` — no stress data. Do not spend a future run
  re-probing it for inflected forms; go to gramota (or a printed orthoepic
  dictionary) instead.

## REMOVED from the allowlist via the new verified-placement sidecar
(23 rows / 16 unique surfaces → `scripts/data/ru-stress-verified.jsonl`,
each row carries its own citation; class `VERIFIED`, never silent `SUPPORTED`)

| token | external spot-check (gramota unless noted) | why the table blamed a correct row |
|---|---|---|
| э́то | `ЭТО́/Э́ТО` headword (RUN 2) | dictionary head `это част.` is unaccented |
| лесу́ (x5 rows) | `лесу́` (RUN 2) | idiom-only citation (`и́з лесу//из ле́су`) |
| ря́ды | cites BOTH `ря́ды` and `ряды́` (RUN 2) + context check of `ru.lex.soc.ryady` ("rows", non-military) | `ряды́` military-only in the table |
| голоса́ | `голоса́` (RUN 2) | Р2 paradigm class stored, not the surface |
| времена́ | `времена́` (RUN 2) | quoted only inside the `о́ный` idiom line |
| пе́тля | `пе́тля` (+ variant `петля́`) (RUN 2) | `[//петля́]` variant head not registered; pymorphy lexeme guess `петлить` |
| подозрева́емый | `подозрева́емый` (RUN 3) | participle quoted under its own head ≠ pymorphy lemma `подозревать` |
| обвиня́емый | `обвиня́емый` (RUN 3) | same shape |
| согласно́ванный | `согласо́ванный` (RUN 3) | same shape |
| трудоустро́енный | `трудоустро́енный` (RUN 3) | same shape |
| нужда́ющийся | `нужда́ющийся` (RUN 3) | same shape |
| обеспе́ченный | `обеспе́ченный` (RUN 3) | same shape |
| централизо́ванный | `централизо́ванный` (RUN 3) | same shape |
| проду́манный | `проду́манный` (RUN 3) | same shape |
| хлеба́ (x3 rows) | marked hit `хлеба́` (RUN 3 — RUN 2's 429 retry); context `бато́н хлеба́` = GEN sg | Р2 class quotes only `хле́ба` PL |
| шире́ (x2 rows) | cites BOTH `ши́ре` and `шире́` (RUN 2) | variant norm; Zalizniak-2010 quotes one |

## ROW ERRORS CONFIRMED by external lookup (still allowlisted — bake lane owns them)

* `законопро́ект` → **`законопрое́кт`**. gramota headword `законопроЕ́КТ`,
  paradigm `законопроéкта, мн. законопроéкты`. Matches the internal
  `зако̀нопрое́кт м 1a`. (RUN 2's 429 retry, now resolved.)
* `маловеро́ятный` → **`маловероя́тный`**. gramota `маловероЯ́ТНЫЙ; кр.ф.
  маловероя́тен, … маловеро́eе` — main stress on the third syllable, the
  comparative keeps the weak form. Matches `ма̀ловероя́тный п 1*a`.
  (RUN 2's 429 retry, now resolved.)
* `са́хара` in `Я люблю́ чай без са́хара.` (cp.p16) — GEN sg context, so the
  food-sense ending-stressed `сахара́` applies; `са́хара` is GEN PL (or the
  desert). Row ERROR (context-checked this run, as the RUN 2 map required).
* `я́иц` in `Накупи́м сыра́, ма́сла и я́иц.` (cp.p39) — GEN pl of яйцо is
  `яи́ц` (already hand-checked ground truth in
  `scripts/test_check_ru_stress_paradigm.py` GROUND_TRUTH: `яиц → [[2]]`,
  "the M4-D-003 served form я́иц=[[1]] stays a violation"). Row ERROR.
* `В лесу́ тихо и зелено́.` (cp.p26) — `лесу́` retired as an artifact; the
  predicative `зелено́` is the expected short-form neuter stress but is
  **NOT yet externally confirmed** (gramota 429), so it stays allowlisted.

## DELIBERATELY NOT RETIRED THIS RUN (kept allowlisted, with the reason)

* `короче́`, `слаще́` — SOURCE DISPUTE: gramota backs the rows, Zalizniak-2010
  quotes `коро́че`/`сла́ще`. The RUN 2 handoff required a SECOND orthoepic
  source before licensing these; two candidate mirrors were unreachable this
  run (see method notes). Licensing one dictionary's norm over another's
  without that is exactly what M4-D-012 forbids → deferred to RUN 4.
  (`шире́` is different: gramota itself cites BOTH variants, so a variant
  licence is not a dispute call — that one retired.)
* `флуктуа́ция`, `зелено́`, `да́нные`, `ну́жен`, `отли́в`, `заме́р`, `по́зже`,
  `ра́ньше`, `ста́рше`, `ка́жется`, `полномóчия`, `гаранти́рованный`,
  `сде́ржанный` — likely artifacts of the same two families as the retirements
  above, but the external lookup returned 429 and no second source was
  reached. Per M4-D-012 they are NOT retired on a guess; RUN 4 retries the
  paced gramota fetches (the pace that worked: curl + browser UA + 8–20 s).
* `уста́в` (`ru.lex.critical3.ustav`, reading `уста́в`) — the lexicon entry has
  no gloss and the unit (`476-critical3-07`) carries no English hint, so the
  intended sense (у́став "charter/statute" vs the устать converb) is
  undetermined; the reading is probably a ROW ERROR → `у́став`. Needs the
  teaching-context decision, not a dictionary lookup alone.
* `марке́р` → `ма́ркер`, `постмо́дерн` → `постмодéрн`, `антиутопи́я` →
  `антиуто́пия`, `антиге́рой` → `антигеро́й`-form (media/words+labels rows) —
  adjudicated ROW ERRORS in RUN 2 (gramota/wiki citations there); the bake lane
  owns the fix, not the sidecar.

## Gate numbers after this run (measured, `scripts/test_check_ru_stress_paradigm.py`)

`tokens checked: 5243 {'SUPPORTED': 4492, 'UNVERIFIED': 625, 'SUSPECT': 45,
'VERIFIED': 23, 'VIOLATION': 58}` → `gate OK: 0 new violations (58 allowlisted)`;
unit tests OK; table invariant OK (104239 surfaces, 11 ground-truth rows exact).
Allowlist 81 → **58 rows / 33 unique tokens** (was 156 at run 1, 93 at run 2).

## APPENDED at run close — the paced gramota batch finished (all HTTP 200)

Re-running the RUN 4 retry list through the paced reader returned marked
headwords for three of the deferred tokens, and confirmed one retirement:

| word queried | gramota marked form(s) | consequence for RUN 4 |
|---|---|---|
| гарантированный | `гаранти́рованный` | row CORRECT → retire via a lemma-scoped sidecar row (`гарантировать`) |
| флуктуация | `флуктуа́ция` | row CORRECT → retire via a lemma-scoped row (`флуктуация`); the variant head `флюктуация` was never the problem |
| полномочия | `полномо́чие` **and** `полномóчия` | BOTH variants attested; the row is a licensed variant → retire as variant norm, note it |
| петля | `пе́тля` + `петля́` (+ `пе́тлям`) | re-confirms the пе́тля licence shipped this run |
| голоса / времена | `голоса́` / `времена́` | re-confirm both licences shipped this run |
| антигерой | `антигеро́й` | confirms the RUN 2 row-error call (`антиге́рой` row is wrong; the instrument form must follow `антигеро́ем`) |
| отлив / замер | `отлива́ть` / `замере́ть` | INCONCLUSIVE — the pages resolved to the VERB, not the noun the pack teaches. RUN 4 must query the noun headword (or read the noun's own dictionary page), not the infinitive. |
| сдержанный, раньше, старше, кажется, данные, нужен, устав, это, короче, слаще, шире, маркер | `NO-MARKED-FORM` | reader got no marked headword from these pages; that is a reader/target miss, **not** evidence of absence (the same reader did extract `ЭТО́`-class and `ЗАКОНОПРОЕКТ`-class headwords elsewhere). Treat as still-unverified. |

Re-audit of my own `ря́ды` licence (integrity check before RUN 4 consumes it):
the `ряды` query page marks only `ряды́`, while the `ряд` page marks
stem-stressed `ря́да`. Both observations are now recorded in the sidecar row's
`note` so a reviewer sees exactly which lookups back the licence; the
military-only reading of `ряды́` is unchanged.
