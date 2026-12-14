# FIX-M9-JA-ZERO-SURFACE-001 — fix-records

Card: FIX-M9-JA-ZERO-SURFACE-001 · board `t_f7c72060` (idempotency key
`lts-FIX-M9-JA-ZERO-SURFACE-001`) · lane date 2026-12-14 · HEAD at lane start:
`ce69e21a` (main).

## Defect

Month-12 headline R-21 (queue-gap fix verification) came back **PARTIAL**:
M9-D-008's string `いあんしょ` is still served at HEAD although
FIX-M9-CONTENT-JA-001 (`22949668`) landed. The month-9 lane fixed the
**sentence** side only (`あんしょ を だしました。` → `ていあん を だしました。`,
row 008 of its fix-records) and missed the **lexeme** side: the phantom
draft lexeme `ja.lex.formal2.iansho` (surface `いあんしょ`, gloss
"condolence letter", `sources: jf-standard, ai-drafted-extension`, no
dictionary source) plus its two media rows, claimed by unit
`623-diplomatic-style`.

## Decision: RETIRE the phantom row (contract option 2)

Re-point unit `623-diplomatic-style`'s `iansho` slot to the existing attested
series lexeme **`ja.lex.formal2.mimaijo`** (見舞い状 みまいじょう "get-well
letter"). No new lexeme is added; no id is re-keyed; no audio is re-baked.

### Citations (fresh quote-verbatim lookups run in this lane, 2026-12-14)

Source: jmdict-eng 3.6.2 (`dictDate 2026-11-02`), cached dump
`tmp/jmdict/jmdict-eng-3.6.2.json` (219,009 entries; gitignored local cache,
same file the M9 lane cited). Access date 2026-12-14.

- `いあんしょ`: **0 exact headword entries**. Nearest substring neighbours:
  冷暗所 `れいあんしょ` "cool, dark place", 提案書 `ていあんしょ` "(written)
  proposal", 平安将棋 `へいあんしょうぎ` "Heian shogi". None carries a
  condolence-letter sense — the lexeme surface is a phantom (ai-drafted
  extension of 暗所 `あんしょ` "dark place", the M9-D-008 string).
- The only attested "letter of condolence" headword is 悔やみ状
  `くやみじょう` "letter of condolence, condolence message". **Rejected as a
  re-target**: that gloss sits in exactly the domain the month-12 review
  flagged as overlapping `ja.lex.formal2.mimaijo` (jmdict's own 見舞い状 gloss
  is "get-well card, **sympathy letter**"), so re-targeting there would
  re-introduce the duplicate-gloss problem this card exists to remove.
- Re-point target 見舞い状 `みまいじょう`: **1 exact entry**, gloss "get-well
  card, sympathy letter" — the only letter-series lexeme carrying a
  sympathy/condolence nuance, hence the most honest attested successor for
  the retired slot. Already in the pack: lexeme row `draft`, media words row
  (line 3001 pre-edit), manifest row (line 1661 pre-edit), wav on disk with
  manifest sha == disk sha (verified this lane). Cross-unit claims are
  established practice (150 ja lexemes are claimed by more than one unit;
  e.g. 紹介状/見舞い状/返書/質問状 are claimed by unit 622 alongside 623's
  series members).

### Why retire over re-target (contract option 1)

1. The only attested condolence-letter term lands in the flagged mimaijo
   overlap domain (above) — option 1 has no clean candidate.
2. Any re-target of `iansho` to a different word re-keys the id (pack
   convention: id slug romanizes the word) and the audio file name follows
   the id → a BOSGAME re-bake for one phantom draft row. Disproportionate.
3. Retirement removes an unattested ai-drafted surface at zero learner cost:
   the unit keeps a sympathy-letter lexeme in its allowed_vocab and all four
   lexeme-bearing activities, now backed by attested audio that already
   exists.

### Boundaries honoured

- No new lexeme added; nothing gloss-duplicating shoukaijo/mimaijo/gankajou/
  chuuomimai/ansho was introduced.
- `status: draft` preserved everywhere — `mimaijo`'s row was not touched, so
  no trust was promoted; the retired row is deleted, not re-keyed.
- No pack version bump (stays `0.4.18`), no publish (owner gate REL-001).
  **Republish note:** the published 0.4.18 archive still carries the
  `iansho` manifest row + wav until the pending republish lane lands; CI
  restores media by manifest rows (`scripts/fetch-pack-audio.sh`), so the
  retired clip is not restored into CI checkouts after this commit. New
  bytes ride the pending republish.

## Surfaces before → after

| surface | before | after |
|---|---|---|
| `languages/ja-JP/lexicon/formal2.jsonl` | line 10: `ja.lex.formal2.iansho` row (50 rows) | row deleted (49 rows); all other rows byte-identical |
| `languages/ja-JP/media/words.jsonl` | line 1622: iansho word row (4553 rows) | row deleted (4552 rows) |
| `languages/ja-JP/media/manifest.jsonl` | line 1650: `media/ja.lex.formal2.iansho.wav` row, sha `22f09971…409e` (5540 rows) | row deleted (5539 rows) |
| `languages/ja-JP/media/ja.lex.formal2.iansho.wav` | present on disk, 46124 bytes, sha `22f09971…409e` | deleted (wav bytes are gitignored per ADR-0016 — never in history; disk count 5539 wavs == 5539 manifest rows, 1:1) |
| `languages/ja-JP/curriculum/units/623-diplomatic-style.yaml` | `ja.lex.formal2.iansho` in `generation_contract.allowed_vocab` + content_refs of 4 activities (encounter-read, listen-and-choose, match, recall-choice) | all 5 references → `ja.lex.formal2.mimaijo`; no other line touched |

## Unit-wiring diff (623-diplomatic-style.yaml)

```diff
 generation_contract:
   allowed_vocab:
-  - ja.lex.formal2.iansho
+  - ja.lex.formal2.mimaijo
   - ja.lex.formal2.gankajou
   ...
```
(identical one-token swap at each of the 4 `content_refs` lists; the 2 cloze
activities reference sentences only and were not touched)

Post-edit local checks (this lane): unit yaml parses; every `content_ref` is
inside `allowed_vocab` ∪ `allowed_grammar` (K-21, zero outside-contract
refs); every ref resolves to a pack-defined id (zero unresolvable);
`languages/` tree-wide grep for `iansho` / `いあんしょ` → ZERO hits.

## Non-learner-facing provenance mentions (listed, justified, left untouched)

Historical review/generation records, not served surfaces — per the
FIX-M11-RU-ZERO-SURFACE-001 precedent these keep their references unchanged:
`docs/review/worklists/ja-JP-2026-10-05.jsonl`,
`docs/review/ai-screening-2026-10-05/**`,
`docs/review/screening-packet-2026-10-05/batches/batch-0062-ja-JP-lex-61.json`,
`experiments/llm-pack-authoring/b58.py` (the one-shot 2026-10-05 batch-58
script that generated the row), `state/evidence/LEARNER-REVIEW-M9-001/**` and
`LEARNER-REVIEW-M12-001/**` (immutable review history), `.sim-data/**`
(gitignored sim cache).

## R-21 correction (month-12 headline no longer PARTIAL)

The stale "R-21 PARTIAL" assertion is corrected here and in the live ledger:
with this card's commit, `いあんしょ` is at ZERO learner-facing surfaces
(verified by the detached-worktree scan in `zero-surface.json`), and unit
623 stays fully satisfiable. M12's evidence files keep their historical text
(immutable records); the correction pointer is appended to the M12
task-state note and this card's ledger rows. M9-D-008 is closed on **all**
served surfaces: sentence side by FIX-M9-CONTENT-JA-001 (22949668), lexeme
side by this card.

## Gates

All six legs green — full verbatim outputs in `gates.log` (same dir):
fmt `--all --check` rc=0; `qa_stories.py --pack languages/ja-JP` rc=0
(3 stories, 0 FAIL — the first battery invocation `--pack ja-JP` was vacuous
because `--pack` is a PATH, recorded honestly in gates.log); full manifest sha
verification 5539 rows / 0 bad (iansho row + wav absent, disk wavs == rows);
`cargo test -p lts-langpack` rc=0; `cargo test -p lts-desktop
bundled_japanese_pack_installs_and_records` rc=0 (1 passed, 115.06s — the
production dev-pack install path incl. the unit-claim/allowed_vocab (K-21)
validator); `cargo clippy -p lts-langpack --all-targets -- -D warnings` rc=0.
Zero-surface acceptance: `zero-surface.json` (detached-worktree scan at the
fix commit, PASS true) produced by `zero-surface-scan.py` (same dir).