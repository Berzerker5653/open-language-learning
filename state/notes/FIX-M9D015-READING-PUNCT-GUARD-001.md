# FIX-M9D015-READING-PUNCT-GUARD-001 — generator guard: reading lacks sentence-final punctuation

Board card t_c13ae182 (lts-FIX-M9D015-READING-PUNCT-GUARD-001). Follow-up guard
recorded by FIX-M9-CONTENT-JA-001 (board t_ee70a86a; see that notes file's
"Follow-up guard" section). Board-only follow-up: no ROADMAP/task-state record
per the parent's explicit decision (validator rule: task-state keys need cards).

## Class
ja sentence rows (generator/authoring produced) where `text` ends with
sentence-final punctuation (。！？) but `reading` lacks it. Serving prefers
`reading`, so the learner is shown an unpunctuated surface (M9-D-015 fixed 7
basic-sentence rows at row level only).

## Scope
1. Mechanical screen in the supply/audit battery, house style of
   scripts/check_ja_lexicon.py: `scripts/check-ja-reading-punct.py`.
2. Audit the existing ja shards; fix flagged rows at source.
3. NO generator rewrite (needs a separate design note).

## Measurements (2026-12-03, HEAD 2e3b3053)
- Flagged at HEAD: 54 rows, ALL in languages/ja-JP/sentences/entries.jsonl.
  All other ja sentence shards 0 flags; the sibling lane's untracked
  supply-2026-12-03-ja2.jsonl is clean.
- All 54 carry model-output audio whose media/manifest.jsonl recorded `text`
  equals the UNpunctuated reading.

## Why the fix requires re-bakes (K-65 invariant)
crates/langpack/src/audit.rs `media_text_not_declared_reading`: every
model-output media row's recorded `text` must EXACTLY equal a declared reading.
Adding 。 to a row's `reading` therefore makes its existing audio row fail the
pack audit. Precedent (FIX-M9-CONTENT-JA-001, 7 rows): the seven M9-015 rows
now have media rows fed WITH 。 — the bake-lane fix shape is:
1. patch `reading` (append text's end-punctuation, whitespace-normalized);
2. re-bake those ids on the pack narrator ono_anna with
   scripts/generate-pack-audio.py --tts qwen3 --speaker ono_anna --language
   japanese --force --only <ids> (feeding is the reading field verbatim);
3. media/manifest.jsonl rows rewrite in place (generate-pack-audio carries
   over all other rows); sha/bytes/seconds update.
- karaoke sidecar (media/words.jsonl) surfaces do NOT change: the M9-015
  precedent (ja.sent.sleep-night row = 'よる、ねます', no 。) shows re-timing
  is not done for a punctuation-only audio change; defer unless a gate demands.
- Owner audio-QA policy: ja audio accepted on trust (no ASR round required for
  ja); bake still mandatory for the invariant.

## Frozen contract (this card)
1. Screen exit 1 on violations, JSONL flags out, --fix writes nothing (signals
   only; fixes are adjudicated and applied by the lane).
2. Row fixes by json round-trip; only the `reading` field touched; ids stable.
3. Re-bakes on ono_anna (qwen3-tts), manifest rows in place.
4. Pack version bump (reposide) lands with the final lane commit — MUST bump
   from whatever HEAD carries at landing time (a sibling lane has 0.4.15 ->
   0.4.16 pending in the shared tree; do NOT sweep their files).
5. Gates: python3 -m unittest scripts/test_check_ja_reading_punct.py;
   cargo fmt --all --check; cargo test -p lts-langpack; tools/validate_handoff.py.
6. NEVER git add -A; the shared tree carries a sibling lane's WIP
   (supply-2026-12-03-ja2 batch): lexicon/*, units/*, manifest.yaml,
   media/*, scripts/qa-asr.py, scripts/test_qa_asr.py, tasks/ROADMAP.yaml,
   state/task-state.json + 2 untracked supply jsonls + ux scripts — ALL
   off-limits; stage only this card's explicit paths.
7. Close: screen output + fix records + gates.log under
   state/evidence/FIX-M9D015-READING-PUNCT-GUARD-001/, ledger commit, board
   complete.

## Resume recipe
LANDED — recipe executed in full by run 2 (2026-12-03 evening). Outcome:

- Content commit `01705624` — screen scripts/check-ja-reading-punct.py +
  unittest ratchet + entries.jsonl (61 reading-only hunks) +
  media/manifest.jsonl (61 re-baked rows) + media/words.jsonl (58
  proportionally re-timed rows) via index grafts (blobs recorded in
  gates.log). Evidence commit follows this one.
- All gates green at HEAD+staged in the gate worktree: screen 61->0,
  unittest 6/6, cargo fmt --check, cargo test -p lts-langpack exit 0,
  validate_handoff PASS (see state/evidence/FIX-M9D015-READING-PUNCT-GUARD-001/gates.log).
- Gates.log carries the 16-row media contamination analysis: sibling-lane
  tree-local re-bakes (wav bytes match the sibling's uncommitted manifest
  rows; all 16 HEAD rows match the published 0.4.13 archive) — NOT this
  commit's doing; CI unaffected. Sibling lane must land its manifest rows
  with its wavs.
- Board card t_c13ae182 closed with these shas. Sibling card t_ee70a86a
  left blocked per contract. Pack version 0.4.16 bump left with the
  sibling lane (manifest.yaml untouched here).
