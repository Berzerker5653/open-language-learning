# FIX-M3-CONTENT-RU-001 — fix wrong RU lexical stress baked into lexicon readings and audio

Blocker-class content defect from LEARNER-REVIEW-M3-001 (defect-ledger.md
M3-D-002, board t_0e8e3c29). Fresh-context reviewer lanes found four wrong
stresses SERVED to learners in month 3; source verification shows the wrong
marks live in the LEXICON/SENTENCE rows themselves, and the TTS audio was
baked from the same wrong strings (M1 D-008 recurrence class: stress fixes
ride the re-bake list, not just the text swap).

## Served surfaces + pinned sources (verified 2026-11-29)

- `Пода́рок для Ма́рии` → `Пода́рок для Мари́и` — `languages/ru-RU/stories/podarok-dlya-mamy.yaml` title (stress on а; standard Мари́и keeps stress on и through the paradigm).
- `доро́гой` (gloss "expensive") → `дорого́й` — `languages/ru-RU/lexicon/shopping.jsonl` `ru.lex.shopping.dorogoy` readings; the media/manifest row fed `доро́гой` to piper, so the WAV teaches the wrong stress; `media/words.jsonl` too. ( доро́гой is the instrumental of the noun дорога — a valid string with the wrong reading for this lexeme; mechanical lexicon gates miss it.)
- `пи́сать` → `писа́ть` — readings in `lexicon/pastevents.jsonl` `ru.lex.pastevents.pisat` and `lexicon/routines.jsonl` `ru.lex.routines.pisat`; the SAME wrong mark rides `lexicon/messages2.jsonl` as `напи́сать` (must be написа́ть).
- `Наку́пим сыра́, ма́сла и я́иц.` → `Накупи́м …` — `languages/ru-RU/sentences/content-parity-2026-10-12.jsonl` `ru.sent.cp.p39` text; the qwen3-tts manifest row fed the same wrong string (audio rides); `media/labels.jsonl` token too.

## Scope

1. Enumerate the full corpus, not just the four served surfaces: sweep every
   `readings[].text` and sentence `text` with stress marks against the
   Zalizniak-derived paradigm tables (pymorphy3 + gramdict checkout posture
   used by scripts/derive-ru-forms.py) and flag any reading whose stress
   contradicts its lexeme's paradigm (dictionary-valid STRING with wrong
   reading is exactly what passes today's gates).
2. Fix the rows (text + readings + labels/words sidecars).
3. Re-bake every affected audio row per the lts-pack-audio-qa per-batch
   posture; record the re-bake list and cap failures honestly.
4. If the sweep finds the class is wide, add or extend a mechanical
   reading-vs-paradigm stress check (a real gate, not an ad-hoc script) so
   the class cannot re-enter.

## Acceptance

- All four pinned rows green after the fix (served-text re-grep: the wrong
  marks are GONE from `languages/ru-RU/`).
- The full-corpus sweep runs with its findings archived under
  state/evidence/FIX-M3-CONTENT-RU-001/ (zero additional offenders OR a
  follow-up ledger row for each).
- Affected wavs re-baked + manifest rows updated atomically (M2-D-011
  posture: audio and manifest land in the same commit; a desktop test that
  installs the dev pack must pass).
- `qa_stories.py` + langpack suite + `python3 tools/validate_handoff.py
  --require-explicit-ledger-records` green; gates.log under the evidence dir.

## Status (run 2, 2026-11-29) — SHIPPED

No bake chain is running; do not start one (re-bake list = the 5 manifest
rows, all applied and ASR-green 5/5 — see gates.log).

Run 1 (board attempt) landed the stress gate (d6cd165c:
scripts/check-ru-stress-paradigm.py + scripts/data/ru-stress-allowlist.jsonl
parking 156 pre-existing candidates + CI wiring) and left the row fixes +
audio re-bake finished but uncommitted. Run 2 takeover-closed: row-by-row
diff verification, controller re-ran every gate with nonzero counts (run 1's
cargo logs filtered 0 tests — kept as historical records, not evidence),
desktop RU install test 4/4, committed atomically with the manifest rows.

Sweep result (full corpus, 5243 tokens): the 4 pinned classes fixed; 156
pre-existing candidate violations allowlisted + 40 SUSPECT / 625 UNVERIFIED
reported honestly (verb-personal/proper forms; never silently passed).
Follow-up: FIX-M3-CONTENT-RU-002 (fix the allowlist rows, re-bake affected
audio, shrink allowlist; owner-gated pack republish — published archives
now predate the repaired manifest hashes and CI audio-restore will fail
until republish; see lts-pack-audio-qa pack-release-publication reference).
