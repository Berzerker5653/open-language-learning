# Ledger close — FIX-M11-CONTENT-RU-001 (via TAKEOVER-FIX-M11-CONTENT-RU-001-A, board t_f185d44d)

Date: 2026-12-13 (MST). Closer: `default` (kanban worker, takeover run).

## What this card actually did

The three RU rows (M11-D-021 акkuravno stress / M11-D-022 vykhodnye plural stress +
false manifest provenance / M11-D-023 broken `Посылку пришли` sentence) were **already
on main** before this card started. This card added no pack bytes and no re-bakes; it
ran the card-named gates, produced the row-level zero-surface proof, and closed the
ledger.

| fact | value |
| --- | --- |
| fix lane board card | `t_e05278ca` (FIX-M11-CONTENT-RU-001) — parked by the circuit breaker after two 80/80 iteration-cap deaths (runs 491, 492) |
| takeover card | `t_f185d44d` (this run) |
| rows landed on main | `ff18cc08` (JA-MEDIA-BAKE-001 lane commit; its own message names the three FIX-M11 re-take rows and the ru 0.5.6 → 0.5.7 bump) |
| that lane's ledger commit | `82e45356` |
| gates + proof HEAD | `da8b7bcc` |
| parent disposition | `t_e05278ca` stays parked administratively — never rerun; a comment on it points here for planner disposal |

Frozen directive honoured: the planner comments on `t_e05278ca` (2026-12-13 04:40 and
16:50) required measuring the rows at HEAD before redoing anything and forbade
re-baking any id whose wav already carried the corrected sha. Measured first
(detached worktree at HEAD + disk sha256), re-applied nothing, re-baked nothing.

## Acceptance (ROADMAP FIX-M11-CONTENT-RU-001) — measured, not asserted

1. *“all three rows fixed at the pack source with vendored Zalizniak-table citations
   quoted verbatim in fix-records.md”* — **met.** `fix-records.md` carries the three
   citations copied byte-for-byte from `state/notes/FIX-M11-CONTENT-RU-001.md`
   (verified by set-diff of every block-quote line against the notes file: 0
   non-verbatim lines), plus each row's actual on-main annotation read back from data.
   Row values at HEAD `da8b7bcc`: reading `аккура́тно`, reading `выходны́е`,
   `Посылку привезли́ курьером, упако́вка была́ целая.` + corrected gloss.
2. *“the three affected clips re-baked on the pack narrator and ASR-gated; words.jsonl
   karaoke rows re-timed; the false manifest provenance note on ru.lex.routines.vykhodnye
   made true”* — **met (landed in `ff18cc08`, verified here).** Manifest shas
   `27fcb974…` / `206b2cd9…` / `906e405c…` all generated 2026-12-03 and all
   sha256-match the wavs on disk; the stale false-provenance sha `a6569d2f…` is gone
   from the vykhodnye row. ASR round-trip 3/3 ok (ratios 1.00 / 1.00 / 0.98;
   `asr-final.jsonl`, `bestof-vykhodnye.jsonl` pass@1). Karaoke rows re-timed
   (`аккура́тно` 0–1.44, `выходны́е` 0–1.12 — 1.12 is the measured speech end, the
   clip carries 0.24 s trailing silence; recorded so nobody "fixes" it wrong).
3. *“pack version bump + gates.log under state/evidence/FIX-M11-CONTENT-RU-001/;
   publishing stays owner-gated (no publish, no tag)”* — **met.** `manifest.yaml`
   version `0.5.7` at HEAD (bumped inside `ff18cc08`). `gates.log` present with real
   numbers. Nothing published, no tag, no upload, no published pack touched.

## Gates (full numbers in gates.log)

* `tools/qa_stories.py` → **20 stories, 0 FAIL** (rc 0)
* `scripts/check-ru-stress-paradigm.py --check` → **0 new violations** (5,687 tokens;
  `SUPPORTED 4977 / UNVERIFIED 623 / SUSPECT 45 / VERIFIED 42`); CI wrapper
  `test_check_ru_stress_paradigm.py` rc 0 (gate PASS, unit tests OK, table invariant
  104,239 surfaces OK)
* `cargo test -p lts-langpack` → **162 passed / 0 failed** (22 targets)
* `cargo test -p lts-desktop --lib russian` → **4 passed / 0 failed** (276 filtered);
  covers the dev-pack install path that the langpack suite does not:
  `russian_contrast_arrives_as_the_packs_own_pair` runs `archive::build(languages/ru-RU)`
  + `archive::install` → install-path validators green with the edited rows
* ru media sweep → **5,516 manifest rows = 5,516 wavs, 0 mismatch / 0 missing / 0 stray**
* defect-string sweep at HEAD over 245 `languages/**/*.jsonl` blobs, served fields only →
  `а́ккуратно` 0, `выхо́дные` 0, `Посылку пришли` 0 live surfaces (3 residual mentions,
  all inside `.notes` fix annotations; `Посылку пришли` appears nowhere at all)
* `validate_handoff.py --require-explicit-ledger-records` → rc recorded in gates.log
  (appended in this ledger commit)

## attempts bookkeeping

task-state `attempts` 1 → **3**: the two 80/80 cap deaths recorded on the board
(runs 491, 492 on `t_e05278ca`) plus this closeout run. Task-state had only counted
the first death.

## Deferred / owner-gated (NOT closed by this card)

* **Republish decision (owner).** The published ru archive still carries the
  pre-retake bytes for these three ids, so `catalog/packs.json`-pinned installs and
  the in-app update button do not yet serve the fixed audio. Republish is an owner
  decision under REL-001 — recorded on the REL-001 row of `tasks/KANBAN.md`.
* **Native canary round.** The contract's non-blocking default was to add the three
  clips to "the next canary round list", but no durable canary queue artifact exists
  in the repo (measured: `grep -rln canary` hits only this card's own files, the
  retired `state/evidence/PACK-AUDIO-VERIFICATION-001/native-review/review_server.py`
  audition tool, and unrelated data matches — vendored pip emoji names, jmdict, an
  `auxdata/lexicon/ru.jsonl` gloss). No queue to append to was found, so nothing was
  invented; the dictionary + ASR layers are the layers that audited this text/audio.
* `FIX-M11-CONTENT-JA-001` and the month-11 escalation (`ESCALATE-R15-DEPTHS-001`)
  are separate cards; nothing here touches them.
