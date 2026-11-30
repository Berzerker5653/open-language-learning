# FIX-M3-CONTENT-RU-002 — work the RU stress allowlist (156 parked candidates) + owner-gated republish

Follow-up to FIX-M3-CONTENT-RU-001 (SHIPPED 2026-11-29). The full-corpus
reading-vs-paradigm stress sweep (scripts/check-ru-stress-paradigm.py, gate
commit d6cd165c) found 156 PRE-EXISTING candidate violations parked in
scripts/data/ru-stress-allowlist.jsonl. The gate hard-fails on anything NEW;
these are a to-fix queue, NOT exemptions by design — fix a row, delete its
entry, the entry set only shrinks.

## Scope

1. Work the allowlist (batchable across runs; commit partial progress with a
   remaining-count line in this file): for each `file:line id | "token ..."`
   entry, verify against Zalizniak 6th ed. (gramdict/zalizniak-2010 checkout
   c39322c posture — see scripts/derive-ru-forms.py). Many entries are the
   dictionary-head-vs-inflected-form artifact class (e.g. "го́нки attested
   under ['гонки']") — triage FIRST whether the token is actually wrong-stress
   (fix row + re-bake) or the sweep's lexeme-mapping is too strict (fix the
   mapping in the gate, with a test, and delete the entry). Distinguish the
   classes before touching any row.
2. For every row fixed: update readings/text/sidecars (labels/words) and
   re-bake affected audio per lts-pack-audio-qa; manifest rows updated
   ATOMICALLY in the same commit (M2-D-011 posture).
3. Keep UNVERIFIED (625) and SUSPECT (40) counts visible in the run output;
   do not silently promote them.

## Owner gate (hard stop without explicit approval)

Published pack archives (catalog/packs.json pinned releases) predate the
repaired manifest hashes: since FIX-M3-CONTENT-RU-001 the CI
`Restore reference-pack audio (published archives)` jobs will fail on push,
and `scripts/fetch-pack-audio.sh --pack-dir languages/ru-RU` fails against
the live archive. Republishing updated archives is an owner-gated publish —
surface it as one yes/no, never self-serve. Acceptance for the republish leg:
`scripts/fetch-pack-audio.sh --pack-dir languages/ru-RU` green against the
new archive (see lts-pack-audio-qa pack-release-publication reference).

## Acceptance

- allowlist entry count strictly reduced with each fix, every removal naming
  its verification source in the commit message;
- no NEW hard violations (stress gate --check stays green);
- desktop dev-pack install test green whenever audio/manifest rows change;
- gates.log under state/evidence/FIX-M3-CONTENT-RU-002/;
- if republish was NOT approved this run, the CI-drift state is reported
  honestly in the completion summary, not hidden.

## Run log

### Run 2 — 2026-11-29 (board t_fe3fdea1) — THREE GATE DEFECTS FIXED, allowlist 93 → 81 rows (78 unique)
- **Defect A (RUN 2 headline): pre-stress GRAVE skewed every dictionary
  placement.** Zalizniak marks pre-tonic syllables with a combining grave
  (`э̀косисте́ма`, `за̀пча́сть`, `ро̀бототе́хника` — thousands of heads), and
  `split_accent` subtracted only preceding ACUTES from the character index,
  so every head with a grave registered its forms one position to the right.
  This is the root cause of the "impossible table placement (запчасть)"
  anomaly run 1 hit. The pack rows carry single acute, so the skewed table
  blamed CORRECT rows. Fixed: the offset subtracts all preceding combining
  marks; unit tests pin grave/acute parity. This alone retired the
  экосистема/запчасть/автобиография/налогообложение/нонконформист/
  робототехника class as gate artifacts (законопроект STAYS — the fixed
  table shows Zalizniak stresses it законопрое́кт, the row says -про́ект).
- **Defect B: range-numbered homograph heads `1-2/па́па`, `1-3/по́лка`**
  (~560 dictionary lines) missed the `(?:\d+/\d*/?)?` numbering regex →
  head=None → those heads owned none of their own surfaces → correct
  readings were blamed for placements quoted only by neighbours (same shape
  as run 1's `1/сло́во` bug). Regex now `(?:\d+(?:-\d+)?/)?`; unit-tested.
  Retired па́па, по́лка, у́зел, найти́ (all dictionary-correct).
- **Defect C: `lexeme_variants` gated the lemma on pymorphy TOP parse.**
  `пеня` top-parses as the пенить gerund → POS≠NOUN → the plural-tantum
  bridge пе́ни<->пеня was refused (dictionary `1-2/пе́ни мн. _от_ ж` — штраф).
  Now any NOUN/ADJF parse of the lemma qualifies; the head loop still
  refuses the доро́гой/устав/сдержанный classes (guardrail asserts kept).
- Table rebuilt from the pinned checkout c39322c (104239 surfaces,
  105401 heads); format bumped ru-stress-paradigm-v1b. Re-emit diff:
  12 unique keys retired, ZERO new violations. Every retired token is
  dictionary-attested at the row's placement; external spot-checks
  (gramota.ru, M4-D-012) logged in state/evidence/FIX-M3-CONTENT-RU-002/
  external-spotcheck-2026-11-29.md.
- **RUN 3 REMAINING MAP (69 unique tokens / 81 rows).** Adjudication so far
  (row=pack stress; Z=Zalizniak placement after the fixes; G=gramota):
  * GENUINE ROW ERRORS (fix text+reading, re-align cloze, re-bake audio):
    При́вет→приве́т, Се́годня→сего́дня, У́рок→уро́к, Ябло́ко→я́блоко,
    го́рячий→горя́чий, мо́локо→молоко́, мо́лочный→моло́чный, Вечеро́м→ве́чером,
    хо́лодное→холо́дное, са́хара→саха́ра(gen, check context!), постмо́дерн→постмодéрн(Z),
    маловеро́ятный→маловероя́тный(Z), антиутопи́я→антиуто́пия(Z),
    законопро́ект→законопрое́кт(Z), марке́р→ма́ркер(G! — media/words+
    synthesis4), антиге́рой→антигеро́ем?(Z grep needed), уста́в
    (critical3:39 context=tired → у́став?), я́иц→яи́ц(gen pl, Z `яи́ц`).
    These are media/words.jsonl+labels.jsonl+sentences rows — bake lane.
  * GATE ARTIFACTS, row CORRECT (need the verified-placement mechanism,
    see below, NOT row edits): э́то(G), ну́жен, найду́-class done via B;
    Р2/paradigm plurals+gen: хлеба́?, лесу́(G лесу́), ря́ды(G ря́ды/ряды́
    context), голоса́(G), времена́(G), блины́ retired; variant-heads in
    [//..] not registered as heads: флуктуа́ция; пе́тля(G пе́тля+петля́).
  * COMPARATIVE DISPUTE class: короче́ (G=короче́ vs Z=коро́че!), слаще́
    (G=слаще́ vs Z=сла́ще), шире́ (G both, Z=ши́ре). Modern norm follows G
    (Avanesov/Russian orthoepic dict); Zalizniak-2010 headword differs.
    These must NOT be row-fixed off Zalizniak alone — needs the external
    dictionary sidecar mechanism to accept G-cited placements.
- **PROPOSED MECHANISM (run 3, card-sanctioned "grow the gate"):** a small
  curated sidecar scripts/data/ru-stress-verified.jsonl — one row per
  {token, placement, lemma, source, url, checked_at}; check_token/
  check_reading consult it after the table and report VERIFIED-BY-SIDECAR
  (distinct class, never silent). Each row carries the M4-D-012 external
  citation, so allowlist entries retire with provenance instead of table
  surgery. Seed it with the G-supported class above.
- NO audio re-bakes yet. NO row text changes yet. Gate --check green.
- Republish owner gate: UNCHANGED posture — no repo media rows touched;
  published ru archives still predate the repaired manifest (CI audio
  restore fails on push until owner approves republish; reported honestly,
  not hidden).

### Run 3 — 2026-11-29 (board t_fe3fdea1) — VERIFIED-PLACEMENT SIDECAR, allowlist 81→58

- **Mechanism shipped** (card-sanctioned "grow the gate"):
  `scripts/data/ru-stress-verified.jsonl` — one curated row per adjudicated
  surface `{token, lemma, source, url, checked_at, note}`.
  `load_verified()`/`verified_hit()` key it by the SAME metric as the table
  (`split_accent`), so no hand-computed placement index can enter the file.
  The gate consults it only on the two paths that used to go VIOLATION
  (unattested placement in `check_token`; wrong-head attribution in
  `check_reading`) and reports a **fourth class `VERIFIED`** — never folded
  into `SUPPORTED`, never silent. A row with an explicit `lemma` licenses
  ONLY that taught lexeme in the reading path (a wrong-lexeme reading of the
  same surface still goes VIOLATION, and the row can never fire in the token
  path where the lexeme is unknown); `"lemma": "*"` licenses the surface
  anywhere. Load FAILs on a row missing `source`/`url`/`checked_at` — an
  uncited licence cannot be committed (M4-D-012 enforced in code, unit-tested).
- Allowlist **81 → 58 rows / 33 unique tokens** (was 156 → 93 → 81 in runs
  1–2). 23 rows retired under 16 licences, each with its external citation;
  ZERO new violations; UNVERIFIED 625 / SUSPECT 45 unchanged and still visible.
  Evidence: state/evidence/FIX-M3-CONTENT-RU-002/
  external-spotcheck-2026-11-29-run3.md + gates.log RUN 3 block.
- **Source-reliability findings (save a future run the dead end):** gramota
  paced fetches (curl + browser UA + 8–20 s backoff) are the working external
  source; its marked headword needs the `законопро / е́ / кт` fragment-join
  before matching. **ru.wiktionary.org has NO stress for inflected forms**
  («необходимо указать ударение» / cat `Словоформы без ударения/ru`) — it is
  lemma-only; do not spend a run probing it for.participle/Case forms.
- **RUN 2's three 429 retries RESOLVED:** `хлеба́` = row CORRECT (gramota
  marked hit + GEN-sg context `бато́н хлеба́`) → retired; `законопрое́кт` and
  `маловероя́тный` = **ROW ERRORS confirmed by gramota paradigms**, still
  allowlisted because the bake lane owns row+audio changes.
- **NOT retired on a guess (RUN 4 list).**
  1. Paced-gramota retries (expected artifacts of the two families already
     licensed — participle-head-vs-pymorphy-lemma and paradigm/predicative):
     `флуктуа́ция` (lemma `флуктуация`), `гаранти́рованный` (`гарантировать`),
     `сде́ржанный` (`сдержать`), `зелено́`*, `да́нные` (`дать`), `ну́жен`
     (`нужный`), `отли́в` (`отлить`), `заме́р` (`замереть`), `по́зже`
     (`поздний`), `ра́ньше` (`ранний`), `ста́рше` (`старший`), `ка́жется`
     (`казаться`), `полномóчия` (`полномочие`).  (*`зелено́` is a
     content-parity SENTENCE token → needs a `"lemma": "*"` row, not a
     lemma-scoped one.)
  2. **SOURCE DISPUTES held back on purpose:** `короче́`, `слаще́` — gramota
     backs the rows, Zalizniak-2010 quotes `коро́че`/`сла́ще`. The RUN 2
     handoff demanded a SECOND orthoepic source before licensing one norm
     over the other; two mirrors were unreachable this run. Licensing off one
     dictionary is exactly what M4-D-012 forbids → still allowlisted.
     (`шире́` retired: gramota itself cites BOTH variants — a variant licence,
     not a dispute call.)
  3. **`уста́в` needs a teaching-context decision, not a dictionary**: the
     entry `ru.lex.critical3.ustav` has no gloss and unit 476-critical3-07
     gives no hint, so charter (у́став) vs the устать converb is undetermined.
     Probably a ROW ERROR → `у́став`, but confirm the intended sense first.
- **RUN 4 ORDER OF WORK** (unchanged shape, minus what this run consumed):
  (a) the paced-gramota retry list above → sidecar rows; (b) resolve the two
  comparative disputes with a second orthoepic authority; (c) the ROW+bake
  lane for the confirmed row errors — При́вет→приве́т, Се́годня→сего́дня,
  У́рок→уро́к, Ябло́ко→я́блоко, го́рячий→горя́чий, мо́локо→молоко́,
  мо́лочный→моло́чный, Вечеро́м→ве́чером, хо́лодное→холо́дное, са́хара→сахара́
  (GEN-sg context now confirmed), постмо́дерн→постмодéрн,
  маловеро́ятный→маловероя́тный (gramota-confirmed), антиутопи́я→антиуто́пия,
  законопро́ект→законопрое́кт (gramota-confirmed), марке́р→ма́ркер,
  антиге́рой→антигеро́й-form, `уста́в`→(after (3)), `я́иц`→`яи́ц` — sweep
  sentences/entries.jsonl + content-parity-*/journeys-*.jsonl + media
  words/labels, re-align cloze_targets verbatim, re-bake with manifest
  atomicity (M2-D-011) + ASR + hash verify + desktop dev-pack install test
  (allowed_vocab rule); (d) task-state stays open until the allowlist is 0.
- No pack rows, media, or audio were touched in run 3 → no bake, no dev-pack
  install test needed, republish posture unchanged (unchanged from run 2).

### Run 4 — 2026-11-30 (board t_fe3fdea1) — LEDGER LANE, adjudication complete

- Allowlist **58 → 49 rows / 33 → 24 unique tokens** (156 → 93 → 81 → 58 → 49
  across runs 1–4). 9 rows retired under 9 new sidecar licences (флуктуа́ция,
  гаранти́рованный, сде́ржанный, да́нные, ну́жен, отли́в, ра́ньше, ста́рше,
  ка́жется), each gramota-cited, most two-source. ZERO new violations;
  VERIFIED 23 → 32. Evidence: external-spotcheck-2026-11-30-run4.md + gates.log.
- **The короче/слаще SOURCE DISPUTE IS RESOLVED as ROW ERRORS**: ru.wiktionary
  (MediaWiki API, `action=raw`/`action=parse&prop=wikitext` — stress marks
  live in `основа=`/`степень=`/`transcription-ru`; the API is reachable even
  when plain HTML fetches 429) marks `ко-ро́-че`/`transcription-ru|коро́че` and
  `степень=[[слаще|сла́ще]]`. 2 sources vs gramota → fix rows to
  `коро́че`/`сла́ще` in the bake lane.
- **NEW row errors found this run:** `зелено́`→`зе́лено` (gramota orthoepic
  AND orthographic both FRONT); `уста́в`→noun `у́став` (gloss says charter,
  forms are the устать participle — replace forms+noun paradigm); `замер`
  **homograph**: gramota marks the NOUN `замере́`, ru.wiktionary the VERB
  `за́мер` — row conflates both; the bake lane must pick ONE sense and re-bake
  either way.
- **cp.p37 drift found:** sentences shard already says `горя́чий/молоко́`
  (earlier repair) but labels/words/manifest/audio still say
  `го́рячий/мо́локо/хо́лодное` — audio contradicts served text today.
- Paced-fetch recipe that got 0×429: curl+Chrome UA, 12 s between words,
  20 s backoff on short pages, retry ≤3; scan marked forms with a
  combining-mark-aware index map (scratch/gramota_run4_fetch.py +
  gramota_scan.py pattern).
- **RUN 5 ORDER OF WORK = the ROW+BAKE LANE ONLY** (adjudication is done;
  every remaining allowlisted token is a CONFIRMED row error or sense-mix,
  nothing left to look up):
  1. Sentence text+reading+cloze fixes (sweep sentences/content-parity-*.jsonl
     + media labels.jsonl/words.jsonl + manifest re-key): При́вет→приве́т,
     Се́годня→сего́дня, У́рок→уро́к, Ябло́ко→я́блоко, Вечеро́м→ве́чером,
     са́хара→сахара́, я́иц→яи́ц, зелено́→зе́лено, короче́→коро́че (lex row),
     слаще́→сла́ще (lex row). cp.p37 text already carries горя́чий/молоко́ —
     only labels/words/audio need it (хо́лодное→холо́дное too).
  2. Lexicon-row fixes (re-read audio words): законопро́ект→законопрое́кт,
     маловеро́ятный→маловероя́тный, марке́р→ма́ркер, антиутопи́я→антиуто́пия,
     постмо́дерн→постмодéрн, антиге́рой→антигеро́ем, уста́в→у́став (noun
     paradigm), замер sense pick.
  3. M7 addendum-3 tokens (controller-adjudicated, same bake lane):
     гость/го́стья, пи́ем→пьём, и́наче dual-accent recast, еще́→е́щё,
     за́висит→зависи́т, по́может/поме́шает→помо́жет/помеша́ет.
  4. Re-bake every touched wav (lts-pack-audio-qa bake lane, manifest
     atomicity M2-D-011, ASR + hash verify), desktop dev-pack install test
     (allowed_vocab rule), drop retired tokens from the allowlist in the SAME
     lane commit, task-state stays open until allowlist=0.
  5. NOTE for the orchestrator: RU-REPUBLISH-055-001 RC archives were built
     @ a2e7bca8 — if the row+bake lane lands AFTER the owner grants O-05, the
     RC must be rebuilt before publish (one deterministic step), so it is
     strictly cheaper to land the bake lane BEFORE the publish window clears.

### Run 5 — 2026-11-30 (board t_fe3fdea1) — ROW+BAKE LANE, allowlist 49 → 0

Row+bake lane executed per the RUN 5 ORDER OF WORK above (attempt 4 of
t_fe3fdea1 died at the 80-iteration cap right after the bake finished;
attempt 5 closed verification + commits).

- **Rows fixed at pack source** (10 sentence rows in
  `sentences/content-parity-2026-10-12.jsonl` incl. cloze re-align verbatim,
  15 lexicon rows across comparisons/critical3/cult/future/pastevents/
  shopping/soc/soc4/synthesis4, sidecar `media/words.jsonl`+`labels.jsonl`,
  two scenario yaml files, cp.p11 У́рок→Уро́к token-only drift). Full table
  with before→after + citations: `state/evidence/FIX-M3-CONTENT-RU-002/fix-records-run5.md`.
  10 lex rows gained `script:"cyrillic"` on the marked reading so the bake
  lane feeds MARKED text (they had been fed unmarked).
- **25 wavs re-baked** on the pack narrator (qwen3-tts ono_anna) via
  `generate-pack-audio.py --force --only` (`bake-run5.log`, 25/25 ok).
- **ASR gate**: 10/25 pass first pass; 15 failures triaged by class —
  4 garbles + 11 duration-suspect (no false-verdict class found; every
  failure was genuine audio). The 15 went through the
  `bake-bestof.py --k 8` ladder (results `bestof-run5.jsonl`) before
  final re-gate.
- **Hash verification**: all 25 re-baked wavs sha256+bytes-verified against
  their manifest rows (0 mismatch), synthesizer tally = qwen3-tts/ono_anna
  on all 25.
- **Gate battery green**: `scripts/test_check_ru_stress_paradigm.py` direct
  run → unit tests OK / table invariant OK (104239 surfaces, 11 ground-truth
  rows) / `check-ru-stress-paradigm.py --check` →
  `tokens 5249 {SUPPORTED 4537 UNVERIFIED 626 SUSPECT 45 VERIFIED 41}`,
  **0 violations, 0 allowlisted** — the allowlist file is EMPTY
  (pre-run copy preserved at
  `state/evidence/FIX-M3-CONTENT-RU-002/ru-stress-allowlist.pre-run5.jsonl`).
- **Sidecar licences added** (rows CORRECT, no audio change): по́зже and
  полномо́чия — see fix-records.
- Program ledger: 156 → 93 → 81 → 58 → 49 → **0**.
- **Not in this lane's tree** (M7 addendum-3 sweep findings): го́стья is a
  legitimate separate row (`ru.lex.socialplans.gostya`, gloss "hostess (f)")
  — the M7-D-003 defect was the *guest* row surfacing that surface; no such
  row exists in the lexicon now. и́наче no longer appears anywhere under
  `languages/ru-RU/`. If the learner ledger still shows them served, that is
  a pack-version exposure (0.5.5 predates these fixes), not a repo defect.
- **Republish posture**: this lane changes pack rows AND media hashes →
  the RU-REPUBLISH-055-001 RC built @ a2e7bca8 is now stale and MUST be
  rebuilt before any O-05 publish (one deterministic step, RC recipe in
  lts-pack-audio-qa references/pack-release-publication.md). Until a
  republish lands, published archives still predate the repaired manifest
  hashes (CI `Restore reference-pack audio` drift unchanged from
  FIX-M3-CONTENT-RU-001 posture).

### Run 1 — 2026-11-29 (board t_2c9f51a4) — GATE LANE, partial progress
- **Gate repaired (commit d6bb9f66), 3 defects, each unit-tested in
  scripts/test_check_ru_stress_paradigm.py:**
  1. stress placement keyed the raw combining-acute index, skewing every
     accent after the first in dual-stress dictionary headwords
     (`то́тча́с`, `йо́гу́рт`) — single stresses those heads license could
     never match; now vowel-index-in-stripped-base + 1, and dual-acute
     tokens expand to single placements (Zalizniak's either-stress note).
  2. numbered homograph heads (`1/сло́во с 1c`) failed TOK.match at the
     digit → head=None, so their forms registered under NO head and tokens
     got blamed for placements quoted by unrelated entries
     (`сло́во -> ['полк','разложить']`). Side effect: caught one wrong
     stress the old gate never saw (`па́па`, everyday.jsonl:6).
  3. lexeme mapping: NOUN/ADJF inflection pairs (гонки<->гонка,
     прения<->прение, родословная<->родословный) now accepted via
     lexeme_variants; PRTF/GRND/ADJS bridges REFUSED so the wrong-lexeme
     classes the gate exists for (дорога->дорого́й, устав->устать,
     сдержанный->сдержать) stay violations.
- Table rebuilt from the pinned checkout (gramdict/zalizniak-2010 c39322c
  at ~/.hermes/cache/scratch/zalizniak-2010 — 104239 surfaces, 109866 lines).
- **Allowlist: 156 → 93** (63 entries removed, every removal justified by
  dictionary-attested placement under the taught lexeme's own inflection
  class; 1 new entry added: па́па). 60 unique tokens remain.
- Remaining triage notes for run 2: the bulk are genuine row fixes
  (При́вет x4+caps, Се́годня, У́рок, Ябло́ко, го́рячий, мо́локо, мо́лочный,
  са́хара, йо…/запча́сть, я́иц, мо- class compound nouns
  автобиогра́фия/законопро́ект/налогообложе́ние/нонконформи́ст/робототе́хника/
  экосисте́ма, антиге́рой/антиутопи́я/постмо́дерн, гаранти́рованный/
  обеспе́ченный/согласо́ванный/централизо́ванный/трудоустро́енный/нужда́ющийся/
  проду́манный, обвиня́емый/подозрева́емый); each needs row+sidecar
  (media/words.jsonl, labels.jsonl)+audio re-bake per lts-pack-audio-qa,
  manifest atomic (M2-D-011) + desktop dev-pack install test.
  Do dictionary-context triage FIRST for flagged-but-correct-looking
  tokens: э́то, по́зже, ста́рше, короче́/шире́/слаще́ (comparatives),
  хлеба́ (gen sg IS хлеба́), лесу́ (и́з лесу phrase stress), ря́ды
  (ряды́ = military only), зелено́, ка́жется, ну́жен, найти́, блины́,
  времена́, голоса́, у́зел, пе́тля, отли́в, заме́р, ра́ньше, флуктуа́ция,
  по́лка, уполномо́чия/полномóчия class (полномóчия), марке́р, йогурт class done.
- **NO audio re-bakes were run in run 1.** No bake units in flight.
- Republish owner gate: NOT requested (no row fixes yet; surfacing at the
  end of the run — the allowlist-shrink commit changes no media rows, so
  CI audio-restore drift state is unchanged from FIX-M3-CONTENT-RU-001:
  published archives still predate the repaired manifest and the CI
  `Restore reference-pack audio (published archives)` job fails on push
  until the owner approves a republish).
