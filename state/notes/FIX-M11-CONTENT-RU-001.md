# FIX-M11-CONTENT-RU-001 — contract + plan (board t_e05278ca)

Fix the 3 served RU rows M11-D-021..023 from LEARNER-REVIEW-M11-001 at pack
source. Local-only: no publish, no tag. Keep clear of the ja a2-supply /
FIX-M9-CONTENT-JA-001 dirty-tree lane (never stage: languages/ja-JP/*,
scripts/qa-asr.py, scripts/test_qa_asr.py, tasks/ROADMAP.yaml hunks of others,
lexicon/supply-2026-12-03-ja2.jsonl, sentences/supply-2026-12-03-ja2.jsonl,
scripts/ux-*, state/evidence/FIX-M9-CONTENT-JA-001/, ADVERSARIAL-UX dirs).

## Rows + dispositions

1. **M11-D-021** `ru.lex.instructions.akkuratno` — reading `а́ккуратно` →
   `аккура́тно`. Evidence (m11_lookup stress mode, repo venv):
   `table_placements_for_base("аккуратно") = []` (base not in table) but the
   paradigm head IS in the table: `аккура́тный` → base `аккуратный`
   `table_placements_for_base = [[6]]`, in_heads=true; the adverb surface
   `аккура́тно` claims the same placement [6]; the served `а́ккуратно` claims
   [1] — unsupported. Dictionary norm аккура́тно (Zalizniak class of аккура́тный;
   ru.wiktionary по-слогам ак|ку|ра́т|но).
   Files: lexicon/instructions.jsonl reading + notes; re-bake wav (ono_anna);
   manifest row (text/sha/bytes/seconds + notes); words.jsonl karaoke row
   re-timed 1:1 (s=0, e=clip seconds).

2. **M11-D-022** `ru.lex.routines.vykhodnye` — served word stress. The lexicon
   reading was already fixed to `выходны́е` by f25f659f (CONTENT-SUPPLY-RU-002,
   15:18 today, AFTER the M11 walks) — display text OK. INTEGRITY FINDING:
   f25f659f rewrote the media/manifest.jsonl text+notes rows to `выходны́е`
   WITHOUT re-baking (wav sha a6569d2f… unchanged, generated 2026-10-12): the
   audio still speaks `вы́хо́дные`-class stress and the manifest provenance is
   now false. Fix = honest re-bake from the corrected reading + real
   sha/bytes/seconds + note; words.jsonl w `выхо́дные` → `выходны́е` re-timed.
   Evidence: `выходно́й` → base `выходной` table `[[7]]` in_heads=true; plural
   surface `выходны́е` claims [7] (matches); served `выхо́дные` claims [4].
   Internal proof: ru.lex.pastevents.vyhodnye serves `выходны́е` correctly.

3. **M11-D-023** `ru.sent.sup.services.06` — broken sentence.
   `Посылку пришли курьером, упако́вка была́ целая.` →
   `Посылку привезли́ курьером, упако́вка была́ целая.` (adjudicator-suggested
   привезли; perfective пришли cannot govern the accusative object). Gloss →
   "The parcel was delivered by courier, the packaging was intact."
   Evidence: `привезти́` → base `привезти` table `[[8]]` in_heads=true (past
   plural привезли́ carries the same stem stress).
   Files: sentences/supply-2026-11-30.jsonl row; re-bake wav; manifest row.
   units 131 references ids only (verified); no karaoke row for this id.

## Stacked verification (lts-pack-audio-qa + stress-and-canary)
- m11_lookup stress-mode citations above (vendored Zalizniak-2010 table).
- ASR round-trip gate on the 3 re-baked ids (phoneme identity only — whisper is
  stress-blind; feed stress-marked text, engine honours marks).
- Native canary queue: add the 3 clips to the next canary round list
  (non-blocking, reversible default); dictionary cross-check is the layer that
  audited the text itself.
- check-ru-stress-paradigm --check green (baseline at HEAD 38ff5b14: 0 new
  violations) + unittest.
- qa_stories.py, langpack validate/lint/test, cargo test -p lts-desktop --lib
  russian (dev-pack install validation of allowed_vocab/claims).
- media sha sweep (all manifest rows sha==disk) + zero stray wavs.
- Pack version bump ru-RU 0.5.6 → 0.5.7 repo-side (precedent RU-ASR-REPAIR-002
  7d599bf3; supply lane f25f659f did NOT bump — 0.5.7 also carries its rows
  until republish; publishing stays owner-gated).

## Commit plan
1. docs(cards): ROADMAP + task-state(ready) + this notes file.
2. fix(pack/ru): the 3 rows + media manifest rows atomic (M2-D-011/M3 pattern)
   + 0.5.6→0.5.7 bump.
3. evidence(FIX-M11-CONTENT-RU-001): fix-records.md, gates.log, asr jsonl,
   bake log, stress citations.
4. ledger(FIX-M11-CONTENT-RU-001): task-state done + validate_handoff green.
Push after (standing rule). Never git add -A; stage lane paths only, verify
blob-level staged set vs HEAD before committing.

## Resume recipe (if this run dies)
Board attempt 1 died at 80/80 with NO commits on main (verified: no RU-lane
commits after ca85e4dc, tree RU-clean). This notes file is the frozen plan.
Next worker: execute commit plan above from the current HEAD; the 3 target
files/lines are named by grep in "Rows" section; gates are named by command.
Do NOT re-bake more than --force --only for the 3 ids; dry-run first.
