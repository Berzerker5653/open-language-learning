# FIX-RU-STRESS-STOIT-COST-001 — findings, dispositions, clip ledger

Follow-up to AUDIT-RU-STRESS-TABLE-001 (board t_cc30c6e3). Base `1184b0e8`.
Source for every change: ru.wiktionary `стоить` present paradigm
сто́ю, сто́и́м, сто́ишь, сто́ите, **сто́ит**, сто́ят —
https://ru.wiktionary.org/wiki/стоить accessed 2026-12-14 (page contains no
form стои́т). Standing стои́т [4] belongs to стоя́ть and is correct there —
every fix below is **lexeme-scoped to the cost verb**.

## 1. Text-side fixes (5 rows, 4 files — all id-keyed)

| row (id) | file | before → after |
|---|---|---|
| `ru.lex.shopping.stoit` | `lexicon/shopping.jsonl:42` | reading `стои́т` → `сто́ит` + provenance note |
| `ru.sent.cp.p34` | `sentences/content-parity-2026-10-12.jsonl:34` | text `Ско́лько стои́т бато́н хлеба́?` → `Ско́лько сто́ит бато́н хлеба́?`, `cloze_targets` follows, provenance note added |
| `ru.sent.cp.p34` | `media/labels.jsonl:925` | token `стои́т` → `сто́ит` (schema is `{id,tokens}` — no note slot; provenance lives here) |
| `ru.lex.shopping.stoit` | `media/words.jsonl:2577` | timing token `стои́т` → `сто́ит` |
| `ru.sent.cp.p34` | `media/words.jsonl:4698` | timing token `стои́т` → `сто́ит` |

Untouched by design (measured, id-keyed, not assumed):
- `ru.sent.cp.p14` "Сто́л стои́т в классной ко́мнате." + its three mirrors
  (`labels.jsonl:905`, `words.jsonl:4679`, `manifest.jsonl:5293`) — STAND verb.
- `хлеба́` in p34 (corroborated: sidecar `ru-stress-verified.jsonl:15` +
  ru.wiktionary хлеб 1c(1) paradigm prints `хлеба́`).
- p11/p37 provenance-note quotations of the 2026-11-21 fix (historical quotes
  per FIX-M11-RU-ZERO-SURFACE-001 precedent).

**Card-vs-measurement:** the card said `media/words.jsonl:2577` "is the p14
STAND row, leave it" — measurement shows 2577 is the **`ru.lex.shopping.stoit`
cost mirror** (the p14 mirror is 4679). Fixed 2577, left 4679. All edits keyed
by row `id` for this reason.

## 2. Gate mechanism surfaced (recorded in gates.log leg 0b)

The WRONG reading `стои́т` sat in the gate's UNVERIFIED class (verb personal
form + placement mismatch), while the CORRECT norm `сто́ит` matches the table's
only output placement [[3]] (a `свеча` string-index print) and therefore trips
the wrong-taught-head VIOLATION rule (`check_reading`). Reconciliation used the
repo's own curated mechanism: one lemma-scoped VERIFIED row appended to
`scripts/data/ru-stress-verified.jsonl` (ru.wiktionary citation, URL,
checked_at 2026-12-14). Live-asserted: the row licenses taught lemma `стоить`
only — `verified_hit(lemma=стоять)`=False and token-path (lemma=None)=False,
so standing `стои́т` stays unlicensable from this source and the VIOLATION
class keeps its teeth. The paradigm table
`scripts/data/ru-stress-paradigm.json.gz` was NOT touched (card + audit rule).

## 3. Clip ledger (bake-bound surfaces)

- **`ru.lex.shopping.stoit`** (`media/manifest.jsonl:2674`, was piper irina,
  audio spoke the wrong `стои́т`): RE-BAKED in this card under lane rules.
  `generate-pack-audio.py --force --only` (feed=reading `сто́ит`, dry-run
  verified) → first take duration-suspect 2.16 s → `bake-bestof.py --k 8`:
  take 1 duration-suspect 2.64 s, take 2 duration-suspect 10.88 s,
  **take 3 pass ratio 1.0 heard "Стоит." 0.96 s** — applied by the lane tool,
  manifest row rewritten by the tool (never hand-edited), manifest↔disk
  sha256/bytes verified. `cargo test -p lts-desktop --lib russian` 4/0
  (K-65 text↔audio consistency gate green).
  **Native canary pending** (whisper is stress-blind; machine gate proves
  phonemes, the dictionary cross-check proved the text — see
  lts-pack-audio-qa references/stress-and-canary.md): queue row
  `canary-queue.json` next to this file.
- **`ru.sent.cp.p34`** (`media/manifest.jsonl:5313`): NOT touched. Measured
  drift discovery: the 2026-11-27 re-bake was fed a DIFFERENT marking —
  manifest text `Ско́лько сто́ит батон хле́ба?`. Its verb stress `сто́ит` is
  already correct, but the clip speaks `хле́ба` against the corroborated
  supply `хлеба́` — a pre-existing audio/text drift that survived because the
  ASR fold is stress-blind. Sentence rows are not exact-equality validated
  (proven: the mismatch existed pre-card with tests green). Disposition:
  follow-up audio-lane card (re-bake p34 to current supply text + canary
  audition of both стои́т-class clips in one native round).

## 4. Escalations (owner-pick items — escalated, not auto-fixed)

**A. `ru.lex.critical3.ustav` reading `у́став` — SOURCE DISPUTE, NOT TOUCHED.**
Both readings and their sources:
- Served `у́став`: licensed by the repo's sidecar
  `scripts/data/ru-stress-verified.jsonl:30` — gramota.ru noun paradigm
  "и.п. у́став, р.п. уста́ва" (checked 2026-11-30; RUN-5 row-fix licence).
- `уста́в`: ru.wiktionary `{{сущ-ru|уста́в|м 1a}}` marks `у́став` as a REGIONAL
  variant, and the vendored table prints [[4]] (= уста́в), agreeing with
  ru.wiktionary.
Native/owner decision required before any change (media mirror
`words.jsonl:459` follows the text). Safe default until then: keep the served
`у́став` (gramota-licensed, reversible, no action needed to keep it).

**B. M12-D-002 / M12-D-003 — re-adjudicated in `defect-ledger.md` (disposition
cells rewritten with citations; table shape preserved):**
- **M12-D-002 `хлеба́ → хле́ба`: WITHDRAWN.** The claim's `[[3]]` evidence is a
  string-index quote of `кроха` (AUDIT-RU-STRESS-TABLE-001), the repo's own
  cited sidecar row 15 (gramota, 2026-11-29) says the served stress is CORRECT,
  and ru.wiktionary хлеб 1c(1) prints `хлеба́`. Applying it would have
  corrupted corroborated content — the exact harm this card family exists to stop.
- **M12-D-003 `шире́ → ши́ре`: DOWNGRADED to variant dispute, owner/native
  pick.** Gramota (sidecar row 16) cites BOTH ши́ре and шире́; served `шире́`
  is a licensed variant. Do-not-auto-fix recorded in the ledger cell.

## 5. Republish posture

The new `ru.lex.shopping.stoit.wav` bytes exist only in the working set
(wavs gitignored; single off-box copy = published archives). ru HEAD 0.5.7 is
already unpublished (catalog pins 0.5.6; CI audio-restore red at HEAD for BOTH
packs — ja 0.4.18 vs 0.4.13 — pre-dating this card), so the clip rides the
pending owner-gated 0.5.7 publish wave (O-05 / REL-001 row). No new CI red is
introduced by this card; the publish build from HEAD will carry the fixed wav.

## 6. Non-blocking note for M13 (per card)

M13 pass-2 rubric + `m13_lookup.py stress` must cite the `--explain` print AND
a dictionary quote; a raw placement number is not a citable correction. This
card demonstrates why in the reverse direction: a raw print nearly flagged the
CORRECT stress as a defect (gates.log leg 0b).
