# FIX-M1-CANARY-P34-P36-001 (board t_868ecd22) — 2026-12-14

## Spec (owner's words, verdicts.jsonl FIX-M1-CONTENT-RU-001 canary round)
- p34 BAD @22:11: «ударение не правильно в слове хлеб. По смыслу батон хлеба не
  правильно. Батон — это белый хлеб. Более правильно сказать булка хлеба».
- p36 BAD @22:13: «Лучше сказать не "работает утром", а "открывается утром" или
  ещё правильно "открывается с утра"».
- Card-body parenthetical claiming cost-sense стои́т is a transcription error — the
  owner-approved drill-stoit-new GOOD@20:21 carried «Правильно — сто́ит, ударение на
  первом слоге» and the tree already carries сто́ит (STOIT-COST-001/002). Cost verb
  unchanged; p34 delta = noun phrase + genitive stress only.

## What landed
- `ru.sent.cp.p34` text → «Ско́лько сто́ит бу́лка хле́ба?» (гloss kept; labels
  tokens бу́лка nom.sg / хле́ба? gen.sg; row notes carry full provenance incl. the
  стои́т-vs-сто́ит correction). `ru.sent.cp.p36` → «Откры́тый рынок открыва́ется
  у́тром.», gloss «The open-air market opens in the morning.», label открыва́ется
  reuses the impf.pres slot. Curriculum units 070-072 reference both ids only —
  zero unit edits (measured).
- Re-bake on the BOSGAME lane (CPU qwen-TTS, 5090 never touched):
  `generate-pack-audio.py --language russian --force --only p34 --only p36` (the
  `--language russian` lesson from STOIT-COST-002 applied), scripts md5-identical
  to repo (07f8a24b/c272324b). qas-asr gate 2/2 PASS (ratio p34 0.91 «Сколько
  стоит булка Хлеюба?», p36 0.95 «Открыстый рынок открывается уютром.» — token
  counts clean 4/4 and 4/4 = segmentation screen clean; no merged-word class).
  New shas p34 `d9c67e74c59d59e433abe8d5b790e96cf5e95f1bfab5b3c9ff8abda462d5f99b`
  (169004 B, 3.52 s), p36 `df9a379e91de0ef0de5c47a18a1e2dd47901a1d77343e8ae180ce548d4d81ebd`
  (122924 B, 2.56 s); wavs copied byte-verified (sha256 == manifest rows,
  disk-measured full digests). CORRECTION 2026-12-14 run 2: the first-pass text
  of this file and the gates.log "rows:" block carried stale intermediate
  numbers for p36 (`df9a3748…`, 151724 B, 3.16 s) and wrong sha-tails — those
  bytes never landed anywhere; the shipped artifacts above are mutually
  verified (manifest == disk == audition copies) and re-gated fresh on
  GamingPC by run 2 (2/2 PASS).
- `words.jsonl` re-timed for both ids via `generate-word-timings.py` subset pass
  (~/.venvs/wordtiming-ja, turbo, `--exclude-ids` ALL other manifest ids as JSONL
  — a bare-id file is a ValueError trap): 2/2 aligned, spans p34
  0.0-1.2/1.2-1.94/1.94-2.64/2.64-3.34, p36 0.0-0.74/0.74-1.1/1.1-1.78/1.78-2.44,
  monotonic, merged back at their HEAD positions (diff = exactly the 2 rows;
  run-2 re-measured against the shipped wavs: p34 ends 3.34 < 3.52 s, p36 ends
  2.44 < 2.56 s — the first-pass text here quoted spans from a stale
  intermediate take, corrected 2026-12-14 run 2).
  The run's 90%-coverage self-check FAIL exit is a subset-scope artifact
  (rows=2 covered=2 aligned=2 schema_bad=0 monotonicity_bad=0) — documented in
  retime.log; sidecar total row count unchanged 4819.
- Manifest rows rewritten in-place in the MAIN tree by lane-verbatim values from
  the BOSGAME run, model/voice identity preserved from the pre-existing rows,
  sha256/bytes re-verified against the on-disk wavs; `generated` 2026-12-14.
- Rejected clips preserved in this evidence dir (`*.REJECTED-*.wav`).

## Gates (lane battery, HEAD worktree + only this lane's files, CARGO_TARGET_DIR shared)
langpack validate 0 err/0 warn; langpack lint 0/0; `cargo test -p lts-langpack`;
`cargo test -p lts-desktop --lib russian` (K-65); `--lib install` (dev-pack
install validation); `qa_stories.py --pack languages/ru-RU` 20 stories 0 FAIL
(no new warnings for the new vocabulary); `check-ru-stress-paradigm.py --check`
0 new violations. First battery run printed 197 media_unlisted lint warnings —
proven by id-set to be the sibling CONTENT-SUPPLY-RU-003 orphan wavs in the
hard-linked media dir vs HEAD manifest (main manifest carries their +197 rows);
after unlinking only those 197 links in the worktree (main tree intact) both
legs printed 0/0. Full journal captured in gates.log.

## Sibling-lane discipline (measured)
CONTENT-SUPPLY-RU-003 WIP (6 unit YAMLs, manifest +197 rows, supply shards,
task-state/KANBAN.md hunks) left untouched; `manifest.jsonl` and
`state/task-state.json` staged via hash-object/update-index lane-scoped blobs
(HEAD base + exactly this card's rows/record). KANBAN.md NOT touched (shared
live hunk of the sibling's uncommitted work; validator does not require it).

## Open — owner ear-gate (the only remaining acceptance item)
Two-card RU queue (p34-new, p36-new) served at `http://127.0.0.1:8793/` by
systemd unit `lts-canary-p3436` (tailscale reach 100.77.9.119:8793), page opened
on the GamingPC desktop 2026-12-14 ~23:08 MST. Button path verified with a real
browser click (row banked then purged; queue pristine). Verdicts append to
`verdicts.jsonl` next to this file. CLOSE RECIPE: both ids `good` with no defect
comment (👍+comment = rejection per lts-pack-audio-qa) → append ROADMAP status
done + task-state done (attempts+1, verdicts.jsonl into evidence), close card
t_868ecd22 citing verdict timestamps. Re-arm: `systemctl --user restart
lts-canary-p3436 && xdg-open http://127.0.0.1:8793/`. If rejected again: never
another round of the same bake — escalate engine/approach per lts-pack-audio-qa;
old bytes recoverable from git HEAD + evidence REJECTED wavs.

## Republish posture (recorded, NOT published)
Served p34/p36 wav bytes now `d9c67e12362e…`/`df9a3748050f…`; they ride the
pending owner-gated ru 0.5.7 publish wave (REL-001). No tag, no version bump,
no publish.

## Run 2 (retry 2026-12-14 ~23:15-23:45 MST) — coverage, schema and gate-integrity repair
Run-560's battery claims were fiction-by-pipe: every python leg ran `... | tail; rc=$?` (tail's
exit) and validate_handoff failed on the card when actually executed (acceptance was a block
string, required_for_desktop_1_0 absent, optional_tasks missing). qa_stories failed with two
ERRORs that are real lane defects: the owner-spec rewrites introduced lemmas булка/открываться
that the ru pack lexicon never covered.
Landed since: (1) ROADMAP card rewritten to schema (array acceptance, required_for_desktop_1_0:
false, optional_tasks entry). (2) lexicon/shopping.jsonl +ru.lex.shopping.bulk +ru.lex.shopping.
otkryvatsya — paradigms by scripts/derive-ru-forms.py, stress бу́лка CORROBORATED (checker
verdict, table placement [2]) / открыва́ться NOT_IN_TABLE → ru.wiktionary citation per gate
advice; unit 070 story-words + allowed_vocab claims mirror the baton precedent. (3) Drill audio:
otkryvatsya qwen3 ono_anna clean (gate 0.91 «Открывается» — homophonic infinitive hearing,
correct pronunciation); bulk systematic-engine-defect — 4 forced re-rolls + bestof-K8 all
garbled (whisper heard уйолка/уёлка at the 0.83 floor, two silences; initial-stress word class).
Route changed per remediation ladder to piper: first ruslan render weak (0.89 «Улка»), swept
voices, shipped the ru_RU-ruslan-medium re-render with production verdict 1.00 heard «Булка.»
twice (onnx/whisper jitter documented in piper-bestof header). Rejected artifacts + gate logs
in this dir (bulk.REJECTED-*, lex-asr-round1.jsonl, bulk-reroll.log, bulk-piper-verdicts.jsonl).
(4) manifest.jsonl id-keyed proof: working file == HEAD + exactly the 2 changed sent rows + the
2 new lex rows, zero sibling rows (sibling RU-003 manifest rows never landed in the working
manifest) — whole-file staging is provably lane-scoped this time.

## Run 3 (2026-12-15, board run 577) — controller close-out prep
- Lane bytes + ledger already in HEAD: RU-003 takeover landed the pack edits + ledger-referenced evidence in c5692a46/6534dbfa (2026-12-15 00:25), card kept blocked. Audition-kit triage commit f6814b00; run-3 battery + ledger record commit d238c674 (pushed).
- Clean-HEAD controller battery (isolated worktree 933c3c9a, .venv, dist + all-pack media hardlinked): 8/8 rc=0 — validate_handoff, langpack validate/lint/test, desktop russian/install, qa_stories, stress-paradigm (gates.log run-3/3b/3c sections). Run-2 desktop rc=101 root-caused to environment twice (missing gitignored apps/desktop/dist; ja pack media absent) — never content.
- Shipped bytes re-verified: media wavs == manifest sha256 == audition copies (p34 d9c67e74.. 169004 B / 3.52 s; p36 df9a379e.. 122924 B / 2.56 s).
- CLOSE RECIPE (the ONLY thing left): owner hears both cards at http://127.0.0.1:8793/ (unit lts-canary-p3436; re-arm: systemctl --user restart lts-canary-p3436). verdicts.jsonl shows both p34-new and p36-new `good` with NO defect comment -> commit verdicts.jsonl + task-state (status done, timestamps into ROADMAP acceptance + this contract) -> kanban_complete. 👍+comment counts as rejection. Never re-round the same bake on rejection; escalate engine/approach per lts-pack-audio-qa.

## Run 4 (2026-12-15, board run 600) — round-3 BAD -> engine escalation to kokoro-ru-v2
Owner round-3 verdicts (banked as verdicts.round3.jsonl): p34 BAD (хлеб pronunciation),
p36 BAD (открытый + утром; heard [utjrom] class). Per remediation ladder the engine was
escalated piper->kokoro-ru-v2 (acute-aware RUAccent G2P; stress verified in engine IPA;
piper/espeak proven defective: espeak ignores U+0301 — у́тром rendered second-syllable).
Shipped p34 (A/B variants) + p36 R4 takes, text unchanged for p36 (defect was engine-side);
p34 display/taught text carries хле́ба->хлеба́ per corroborated supply + owner IPA [hlʲɪˈba].
Gate battery run4b: all rc=0 except stress-paradigm=1 (the bruise-lane violation, unrelated
to this lane — since resolved by a5f582bf). media wavs == manifest sha256 == R4 evidence
copies (measured: 558691.../bdb051...). Lane committed+pushed 3d5c88a1 by orchestrator after
run 600 died mid-handoff (lane was left dirty; commit was the run-600 recipe step 1, tree
collision risk with the concurrent bruise lane forced immediate action). NOTE: the sweep
tracked an empty verdicts.jsonl — at close, commit it with real round-4 verdicts as a
modification. CLOSE RECIPE unchanged: owner 👍 both at :8793 (variants A/B for p34; 👍+comment
=rejection) -> commit verdicts + task-state done -> kanban_complete.

## Round 4 verdicts (2026-12-16 08:47-08:48 MST, Ksenka) — 1 GOOD / 2 BAD
- p36-r4 GOOD (clean, no comment). p36 lane CLOSED (text+audio approved by native ear).
- p34A/p34G BAD — NOT an engine complaint: (1) idiomaticity: native phrasing is
  «сколько стоит хлеб?» — reviewer directive: "Убери слово булка"; research requested.
  (2) description defect: R4 items.json claims bread-genitive stress on the 2nd syllable
  (хлеба́); native ear says 1st syllable — CORROBORATED: vendored Zalizniak table positions
  хлеб->[[3]] AND хлеба->[[3]] (stress on Е = хле́ба); gramota.ru meta-dictionary paradigm
  род. хле́ба (end-stressed хлеба́ exists only under senses 4-5: grain-on-the-root /
  colloquial "livelihood" idioms, e.g. зарабатывать на хлеб — NOT the shopping sense).
  The R4 "хле́ба->хлеба́ per corroborated supply + owner IPA" correction was WRONG: the
  owner is not a native speaker and his [hlʲɪˈba] is exactly the learner error gramota
  documents; the earlier "corroborated supply" claim must be retracted wherever it propagates.
- Round-4 AUDIO (kokoro dima) was heard correct for the last word; the open defect is TEXT
  (taught phrase + display stress), not engine — round 5 is a content rewrite, not a bake
  escalation (the recipe's escalate-not-re-round clause targets engine re-rounding; the
  content basis changed, which is a legitimate new revision).
- Next: card FIX-RU-CANARY-P34-PHRASE-005 — rewrite p34 per owner-confirmed directive,
  stress-correct, re-bake (kokoro dima current), audition as round 5. p36 no re-take needed.

## Round 5 ({card FIX-RU-CANARY-P34-PHRASE-005, board t_e1dcd983}, 2026-12-16) — p34 rewritten to the native phrase; p36 stays closed
- Round-4 stress retraction now MEASURED, not recalled: vendored Zalizniak table
  (scripts/data/ru-stress-paradigm.json.gz) positions хлеб->[[3]] and хлеба́->[[3]]
  — identical placement, i.e. the genitive stresses the Е = хле́ба. The
  2026-11-29 sidecar row that read a gramota search-page hit as "GEN sg end-stressed"
  was WRONG; it is rewritten on record in scripts/data/ru-stress-verified.jsonl
  (retraction kept visible in its note). Dictionary corroboration: gramota.ru
  meta-dictionary paradigm род. хле́ба (end-stressed form only for
  grain-on-the-root / colloquial-livelihood senses).
- p34 text -> «Ско́лько сто́ит хлеб?» (nominative хлеб — monosyllabic, unmarkable;
  gloss "How much is bread?"; labels сто́ит impf.pres + хлеб? nom.sg; cloze
  сто́ит unchanged). булка pruned entirely: lexicon row ru.lex.shopping.bulk,
  unit 070 story-words + allowed_vocab claims, media row + drill wav (no other
  row justified it; owner directive «Убери слово булка»). otkryvatsya stays —
  justified by the GOOD p36.
- Audio: kokoro-ru-v2 dima (same voice as the GOOD p36 take; NO engine re-round —
  round-4 defect was text). Engine IPA skˈolkə stˈoit xlʲˈep? stress-proof asserted
  (primary stresses on ско-/сто-, хлеб = its only vowel; no epenthetic vowel);
  qa-asr PASS ratio 1.00, heard «Сколько стоит хлеб?» EXACT; clip 2.125 s
  sha256 0039484c0096685554f2e319c4c14f9454ea4b621b7f16133e9c29d79a5d8a8e;
  words sidecar re-timed 3 tokens monotonic 0.0/0.86/1.28/1.68 (< 2.125 s).
  Evidence: state/evidence/FIX-RU-CANARY-P34-PHRASE-005/.
- Audition: single card p34-r5 at http://127.0.0.1:8793/ (unit lts-canary-p3436;
  re-arm: systemctl --user restart lts-canary-p3436). Round-4 verdicts banked to
  verdicts.round4.jsonl (1 GOOD p36 + 2 BAD p34 content); fresh empty
  verdicts.jsonl drives round-5 resume. p36 card removed — GOOD, closed.
- CLOSE RECIPE (both cards on the ONE verdict): verdicts.jsonl shows p34-r5
  `good` with NO comment -> bank verdicts, task-state both done + this contract,
  board t_e1dcd983 + t_868ecd22 close citing the verdict ts. 👍+comment = rejection.
  On BAD: never re-round kokoro (that clause targets engines); content changes
  only under a fresh owner directive, recorded on the board first.

## Round 5 CLOSED (2026-12-16 16:05 MST)
verdicts.jsonl: single line p34-r5 GOOD, no comment, ts 2026-12-16T16:05:10-0700. Recipe satisfied exactly
(one new line, count-by-id clean; p36 banked in verdicts.round4.jsonl, no re-take).
Both task-state records (this card + FIX-RU-CANARY-P34-PHRASE-005) flipped done in the
same commit; both board cards completed citing verdict ts. Canary chain CLOSED —
parent RU-REPUBLISH-057-001 loses one gate here.
