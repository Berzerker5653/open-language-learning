# FIX-M11-RU-ZERO-SURFACE-001 — contract + measured state

Board: `t_c1070a80` (lts). Follow-up mandated by the `LEARNER-REVIEW-M12-001` takeover
close (`t_7aaaea39`, headline 3 of `state/evidence/LEARNER-REVIEW-M12-001/experience-review.md`,
`sim/zero-surface-head-m12.json`, evidence `c413311e` / ledger `351bc72c`). Supersedes the
two mis-created siblings `t_86c62ddf` (unresolved workspace) and `t_4d1aa48c` (void
placeholder) — planner disposes.

## Why this card exists

`FIX-M11-CONTENT-RU-001` (CLOSED 2026-12-13, rows on main via `ff18cc08`) is NOT at zero
live surfaces: two RU defect byte strings survived at HEAD —

- `M11-D-021` (the `а́ + ккуратно` surface, pre-fix stress placement 1; U+0301 after the
  first Cyrillic а): 2 HEAD hits — `lexicon/instructions.jsonl` + `media/manifest.jsonl`.
- `M11-D-022` (the `выхо + U+0301 + дные` surface, pre-fix plural stress; U+0301 after о):
  1 HEAD hit — `media/manifest.jsonl`.

## Measured reality at HEAD (this lane, 2026-12-14, full languages/ru-RU sweep)

Sweep covered EVERY file in the pack tree: all JSONL parsed line-by-line (escaped forms
cannot hide), yaml/md/txt/csv raw, and raw-byte scan of all `*.wav`. NFC and NFD forms;
for both strings NFC == NFD.

**Every surviving hit is provenance-note text, not learner-facing content:**

- `lexicon/instructions.jsonl` line 33, id `ru.lex.instructions.akkuratno`: the
  FIX-M11-CONTENT-RU-001 annotation itself quoted the pre-fix string ("stress fixed
  <pre-fix> -> акку́тно"). `forms[0].text` = аккуратно (unmarked), `readings[0].text` =
  the corrected placement-6 marked form — BOTH ALREADY CORRECT since `ff18cc08`.
- `media/manifest.jsonl` line 1197, id `ru.lex.instructions.akkuratno`: `text` = corrected
  marked form; sha256 `27fcb974…` = the 2026-12-03 re-baked clip (fix-records match).
  The quote sits in the row's `notes` provenance text.
- `media/manifest.jsonl` line 2376, id `ru.lex.routines.vykhodnye`: `text` = выходны́е
  (correct); sha256 `206b2cd9…` = the honest re-bake replacing the false-provenance
  `a6569d2f…` clip. The quote sits in `notes`.

No re-bake is needed for any of it: the audio bytes are the corrected re-takes and the
manifest `text` fields are the corrected readings. The residue is (a) one annotation byte
string in a text file, fixable now, and (b) two manifest-row `notes` quotations — the
manifest is the sha-verifiable audio index and this card's contract forbids rewriting its
rows; rewriting note text there would still be repo-vs-published-archive byte drift until
the owner-gated republish ships current bytes (published RU = 0.5.6, sha256 `73da897b…`).

## Scope (frozen)

1. FIX NOW: retire the literal pre-fix `M11-D-021` byte string from the
   `lexicon/instructions.jsonl` annotation while preserving its provenance meaning — the
   pre-fix string stays banked human-readable in
   `state/evidence/FIX-M11-CONTENT-RU-001/fix-records.md` and is described, not quoted,
   in the pack file. No other field of the row changes (forms/readings already correct —
   there is no dependent field to re-align; measured, see gates).
2. DO NOT rewrite `media/manifest.jsonl` rows. Record the residue — clip ids
   `ru.lex.instructions.akkuratno` + `ru.lex.routines.vykhodnye`, line numbers, sha
   anchors — in `gates.log` as the republish-window handoff (REL-001). After the
   republish the published bytes match HEAD; if the republish lane also wants the two
   note quotations gone from the published manifest, that is a notes-only byte edit at
   that time (no re-bake, audio unaffected) — out of this card's authority.

## Acceptance → where proven

- `lexicon/instructions.jsonl` occurrence count 0 for both strings → gates.log leg 5/6 +
  the whole-tree re-sweep in the re-scan json (`sim/zero-surface-rescan.json`).
- Pack validator battery green, FULL output in `state/evidence/FIX-M11-RU-ZERO-SURFACE-001/gates.log`
  (never tail-truncated). NOTE recorded there: the acceptance named
  `scripts/check-pack-data.py`, which DOES NOT EXIST in this repo (measured); the battery
  actually run is the precedent battery from `FIX-M11-CONTENT-RU-001/gates.log` legs 1–4.
- Zero-surface re-scan: sha-verify published archives first, detached `git worktree add
  --detach HEAD`, scan, `git worktree remove --force` after → gates.log leg 6.
- Manifest residue counted, attributed, handed to the republish lane with clip ids →
  gates.log leg 7 + KANBAN.md REL-001 row + this note.

## Pitfalls recorded during this lane

- Literal Cyrillic stress-marked strings TYPED INTO tool-call code are not byte-safe
  (transport normalization ate combining marks; asserts failed on identical-looking
  strings). Build every match/replace string from explicit `\uXXXX` escapes when it can
  contain U+0301/U+0300, and assert counts before replacing.
