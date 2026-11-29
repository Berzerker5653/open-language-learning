# REVIEW-RU-DELIVERY-REPAIR-001 — AXIS (b) STANDARDS (2026-11-29)

Standards sources: AGENTS.md (security boundaries, research discipline,
testing minimum, git hygiene), CODING_STANDARDS.md posture, the lane-commit
conventions in the shared-dir protocol, validate_handoff rules.

**Verdict: CHANGES REQUESTED — 1 defect (D1, non-blocking for the shipped
audio, blocking for the final licensing decision). Everything else exemplary.**

## Conformant (measured)

- **Commit/ledger hygiene.** Code and ledger are separate commits with the
  sanctioned label shapes (`fix(audio,RU-DELIVERY-REPAIR-001)` /
  `ledger(RU-DELIVERY-REPAIR-001)`). Only lane-owned paths staged. The commit
  message's factual claims were each re-measured by this review and every one
  is true — including the awkward ones it volunteers (2 cargo `--lib` flakes
  named with their abstain class and the idle re-run, and the KNOWN COST for
  CI audio-restore). Commit messages assert only verifications that ran.
- **Ledger records.** task-state entries for RU-DELIVERY-REPAIR-001 (done,
  attempts 1, ISO date) and RU-REPUBLISH-054-001 (ready, dependency wired)
  exist; all 8 cited `evidence` paths exist by exact name (verified with ls).
  ROADMAP cards carry the `optional_tasks` pairing; KANBAN.md has the done-row.
  `python3 tools/validate_handoff.py --require-explicit-ledger-records`
  re-run at HEAD by this review: **PASSED** (10333 data files; 3 WARNs are
  pre-existing optional tasks, unrelated).
- **Test-with-change rule.** The gate change ships with
  `DurationTierBudgetTest` (5 focused tests incl. the negative controls
  multi-word/ja-unchanged that prevent the hardening from over-squeezing);
  CI-routed at `ci.yml:389`; green at HEAD (8/8 this session).
- **Gate integrity.** The gate was STRENGTHENED, and the change is NAMED in
  the code comment + commit + gates.log per the GATE INTEGRITY rule; the
  pre-existing ja fix keeps its D-011 provenance comment. No test or cap was
  weakened anywhere in the diff.
- **Audio provenance at the row level.** Every applied manifest row carries
  `provenance: model-output`, the full `synthesizer {runtime,model,voice}`
  block (silero rows additionally `model_sha256 04cc9b1d…` — model bytes
  pinned), the "was qwen3 ono_anna X.XXs" chain-of-custody note, and
  disk-truth sha256 (25-row random spot-check byte-exact). Voice-consistency
  boundary honored: word clips only, sentence/story rows untouched (proven
  by the diff's touched-id set).
- **Publish separation.** No release/tag/upload in the lane; the publish went
  through its own owner-gated card (grant recorded in board comment +
  gates.log), per AGENTS human-gate rule.

## D1 (defect) — new third-party voice runtimes entered the product with no license record

The lane introduces two new audio runtimes into pack content generation and
into the public tree:

- piper voices `ru_RU-ruslan-medium` / `ru_RU-irina-medium` /
  `ru_RU-denis-medium` (292 clips + 291 candidate wavs),
- `silero-tts` `v5_6_ru` voice `baya` (8 clips, shipped in published 0.5.4,
  + 16 candidate wavs).

Attribution convention exists and was followed for the previous bake engine —
`THIRD-PARTY-NOTICES.md` and `third-party/notices/NOTICE.md` both carry the
Qwen3-TTS Apache-2.0 entry — but **neither file mentions piper or silero**
(grep count 0 in both). `languages/ru-RU/licenses.jsonl` is a single
pack-original CC0 line, covering none of the model-derived media. AGENTS.md
requires: "record source URL/title/license/access date in pack provenance" and
"never commit ... third-party data lacking redistribution approval". Silero
TTS models in particular are known for a non-commercial-leaning license and
piper voice licenses vary per voice/dataset — this review deliberately does
NOT assert either license (unverified recall is exactly what the standard
fights); the FIX card must look each one up from primary sources.

Risk framing: the 8 silero clips are already inside the owner-gated published
0.5.4 archive, and the repo is public with the final licensing decision pending
owner per AGENTS. D1 therefore blocks nothing that shipped, but it must clear
before the licensing decision, and if any voice license turns out to forbid
the use, the pack (not the lane) absorbs the consequence.

**FIX follow-up (created on the board): `FIX-RU-VOICE-LICENSE-001`** — look
up + record piper (ruslan/irina/denis-medium) and silero v5_6_ru licenses from
primary sources in `THIRD-PARTY-NOTICES.md` + `third-party/notices/NOTICE.md`
(same section shape as the Qwen entry) and in `languages/ru-RU/licenses.jsonl`
(model-derived media scope); flag any non-redistributable finding for the
owner licensing gate as a card, never as a silent audio change. Optional
in-card cleanup: delete the 8 byte-identical duplicate wavs in
`state/evidence/RU-DELIVERY-REPAIR-001/cand-silero/` (`X.wav` == `X-baya.wav`,
md5-verified) — pure redundancy, reports unaffected.

## Notes (non-defects)

- **N1** Candidate-wav commitment is per repo precedent (650 evidence wavs
  pre-existing) — see SPEC N2; the duplicate pairs ride along in the FIX card.
- **N2** `task-state` summary says "full --lib 269/269"; gates.log's precise
  record is 267 + 2 sidecar-timeout flakes, green on idle re-run (= 269 total
  test slots). The two agree; the log is the record and it is honest.
