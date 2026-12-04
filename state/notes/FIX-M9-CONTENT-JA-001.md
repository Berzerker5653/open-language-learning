# FIX-M9-CONTENT-JA-001 — fix lane for the month-9 JA ledger rows (queue gap)

## Why this card exists
LEARNER-REVIEW-M11-001 proved the queue gap: rows M9-D-003..018 of
`state/evidence/LEARNER-REVIEW-M9-001/defect-ledger.md` (JA lexicon/entries rows)
were live in BOTH published ja 0.4.13 and HEAD — no fix lane was ever created
for them (M10's close created lanes only for its own M10 rows). This card is
that missing lane, executed per the FIX-M10-CONTENT-JA-001 precedent
(code e9d1cb49, evidence e1ce8cd0, ledger e21ed39b).

## Scope
JA rows M9-D-003..018 ONLY. M9-D-001/002 are RU stress rows (the RU lane owns
them). M9-D-015 is a class (sentence-final 。 missing in the `reading` field of
7 basic-sentence rows in sentences/entries.jsonl): fix the 7 rows; record the
generator guard as a follow-up note — no generator rewrite in this budget.

## Frozen contract
1. Adjudicate every row against jmdict (cache tmp/jmdict/jmdict-eng-3.6.2.json,
   M8 rubric FP discipline, quote-verbatim programmatic check) — the M9 ledger
   adjudications are the baseline; where the lane adjudication conflicts with
   the row's own gloss/unit coherence, record the reasoned pick.
2. Patch by json round-trip over ALL shards; re-align cloze_targets verbatim.
3. Re-bake media for every audio-bearing row whose served kana surface changed
   (narrator ono_anna) + ASR gate (lts-pack-audio-qa recipe); re-time
   words.jsonl karaoke rows for re-baked ids (M10 proportional-scale method).
4. Pack version bump (reposide); NO publish, NO tag (owner-gated republish
   rides the next release action).
5. Gates: cargo fmt --all --check; cargo test -p lts-langpack;
   cargo test -p lts-desktop --lib installing_a_pack_warms (unit content_ref /
   generation_contract.allowed_vocab consistency rides the install path);
   verification grep over served surfaces; tools/validate_handoff.py
   --require-explicit-ledger-records PASS.
6. Ids stay [a-z0-9._-] and STABLE (unit claims pin ids, not surfaces).
7. Close: fix-records.md + gates.log under
   state/evidence/FIX-M9-CONTENT-JA-001/, task-state flip, ledger commit.

## Row → pack-row map (surveyed 2026-12-03, board t_ee70a86a)
| ledger | pack row | fix |
|---|---|---|
| 003 | ja.lex.formal.guchou | くちょう + 口調 (greeting words gloss is unsourced → retarget) |
| 004 | ja.sent.keep-receipt | text+reading れいしゅうしょ→りょうしゅうしょ +領収書; cloze |
| 005 | ja.lex.formal.gankou | gloss "year-end": 年賀状 ねんがじょう (season-letter unit; かんこう/観光 = the raw kana's only reading but breaks the gloss — reasoned pick, see fix-records) |
| 006 | ja.sent.invitation-formal | text 年次→新年, reading あけまして (collocation) |
| 007 | ja.sent.send-letter | ゆびんきょく→ゆうびんきょく (text+reading+cloze) |
| 008 | ja.sent.legal-correspondence | text あんしょ→提案, reading ていあん |
| 009 | ja.lex.formal2.houmonsho | しつもんじょう + 質問状 (ledger pick; 案内状 rejected: lane prefers 見舞い状-adjacent and unit already has みまいじょう — see fix-records) |
| 010 | ja.sent.diplomatic-style | 質問状 surface (second occurrence) |
| 011 | ja.lex.admin.inkan-shou | reading→いんかんしょうめいしょ + 印鑑証明書 (reviews.jsonl P3 corroborates) |
| 012 | ja.lex.formal2.gankajou | reading→がんしょ + 願書 (gloss re-target, see fix-records) |
| 013 | ja.lex.formal2.chuuomimai | reading→しょちゅうおみまい + 暑中お見舞い |
| 014 | ja.sent.correspondence-portfolio | text+reading+cloze しょうかいじょ→しょうかいじょう (lexicon shoukaijo already correct; audio already speaks しょうかいじょう → no re-bake) |
| 015 | ja.sent.book-expensive/umbrella-big/rice-delicious/there-is-bag/eat-breakfast/wake-up/sleep-night | add 。 to `reading` field only |
| 016 | ja.lex.admin.jushou-todoke | reading→てんきょとどけ (text 転居届 already correct) |
| 017 | ja.sent.address-registration | text+reading→てんきょとどけ |
| 018 | ja.sent.public-debate | ぶんこう→ぶんけん + 文献 (both sentence + lexicon politics2.bunkou) |

## Follow-up guard (M9-D-015 class)
Generator/authoring screen: sentence rows where `text` ends 。 but `reading`
lacks it (serving prefers reading). Recorded as board follow-up card
t_c13ae182 (FIX-M9D015-READING-PUNCT-GUARD-001, idempotency key
lts-FIX-M9D015-READING-PUNCT-GUARD-001, 2026-12-03) — mechanical screen over
the ja shards + row fixes; generator rewrite explicitly out of that card's
scope too. No ROADMAP card for the follow-up: it carries no task-state record
until the planner/owner scopes it (validator rule: task-state keys need cards,
board-only follow-ups are allowed).


## Landing (attempt 2, 2026-12-04)
- All 16 rows dispositioned per table above; fix records:
  state/evidence/FIX-M9-CONTENT-JA-001/fix-records.md (jmdict-cited).
- Audio: 22 ids re-baked (narrator ono_anna, best-of-K), 1 id (correspondence-portfolio)
  audio already spoke the fixed surface -> no re-bake. Karaoke words.jsonl re-timed
  (proportional-scale method, M10 precedent).
- ASR gate: 23/23 ok (asr-final.jsonl 21 + asr-regate.jsonl 2 after the
  scripts/qa-asr.py ja_time_fold fix — じゅうじ おきます folded じゅうじ→10時 and
  vetoed an otherwise-perfect clip; gate fix pinned by test_qa_asr.py
  test_ja_time_fold_abstains_on_time_word_before_punctuation, 8 tests OK).
  Rows banked in evidence dir; all wav mtimes precede row mtimes (rows valid
  against current bytes).
- Gates: see state/evidence/FIX-M9-CONTENT-JA-001/gates.log.
- Pack version 0.4.16 -> 0.4.17 (reposide manifest.yaml). NO publish, NO tag.
- Contamination note: shared worktree carries supply-lane WIP
  (untracked supply-2026-12-03-ja2.jsonl + unit sup2 claims + RU edits);
  cargo validator fails on those sup2 items missing media rows, so cargo
  gates were run in a clean detached worktree at HEAD with ONLY this lane's
  diff applied (M11-review precedent).
