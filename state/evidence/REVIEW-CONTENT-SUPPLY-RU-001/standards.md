# REVIEW-CONTENT-SUPPLY-RU-001 — axis (b) STANDARDS

Repo conventions: `AGENTS.md` + `CODING_STANDARDS.md` checklist (section B judgement calls;
section A machine gates named, not re-litigated). All measurements by the reviewer on the
merged tree at `0626fbea`.

**Verdict: STANDARDS — PASS with one minor documentation defect (S-D1, non-blocking).**

## Conventions verified PASS

| Area | Evidence (measured) |
|---|---|
| Commit/ledger hygiene | Two lane code commits (`c806b37f` data, `edb6f9e0` audio) + separate ledger close commit `15ef3f82` (task-state + KANBAN only). Ledger close row in `tasks/KANBAN.md` is accurate on all load-bearing numbers (259 shipped, otel drop reason, 555 ≥ 550, gates list, no publish/tag). |
| Evidence real + numbers true | `state/evidence/CONTENT-SUPPLY-RU-001/` holds 9 files; every recorded number reproduced by independent re-measure: media sha sweep 259/259, census 555, on-disk supply wavs 259 = manifest supply rows 259, otel absent everywhere tracked. |
| Media gitignore invariant | `git ls-files languages/ru-RU/media | grep wav` → 0. `git check-ignore` on a shipped supply wav → IGNORED. The manifest is the git artifact; wavs stay out of git. No cap-rejected/exhausted wav left on disk (`otel` wav absent; on-disk set == listed set exactly). |
| Provenance/synthesizer fields | All 259 supply media rows carry `id/file/sha256/bytes/sample_rate/channels/seconds/text/generated/provenance/synthesizer`; synthesizer is a full record (runtime, model, voice, and for qwen3 `model_sha256`). `provenance: model-output` on all. All 259 content rows carry `generation` fields. Matches CODING_STANDARDS §B "language claims carry provenance" at the media level. |
| Id charset | All 259 content ids + 259 media ids match `[a-z0-9._-]+` (the data lane's id-romanization repair fixed the earlier Cyrillic-tail violations — correct response to the `crates/domain/src/ids.rs` gate). |
| Stress/linguistic hygiene | 139/139 new lex readings carry stress marks; 110/120 new sentences annotate stress (checked against corpus convention: 903/945 pre-existing sentences carry zero marks, so the new rows are *more* annotated than the pack norm — not a defect). qa_stories 20/20 + langpack lint green per gates.log. |
| Gate integrity | Gate scripts untouched by both lanes (`git show --name-status`: no scripts/ or tools/qa* edits). The qa-asr.py KeyError 'ratio' quirk was recorded in the gate log, not patched around — correct per rule J8 (never weaken a gate). |
| Drop handling | `ru.lex.supply.travel.otel` drop follows the recorded JA-001 run-6 precedent, with the precedent cited in the commit message, evidence, and ledger. |
| No unauthorized publish | No tag, no release, no version bump in either reviewed commit (the 0.5.5→0.5.6 bump in the range belongs to `7d599bf3`, RU-ASR-REPAIR-002). Rows correctly ride the owner-gated RU-REPUBLISH-055-001 window. |

## Defect S-D1 (minor, documentation accuracy — non-blocking)

**Audio-engine breakdown counts in the commit message and task-state note do not match the
shipped artifacts.** Measured (from `media/manifest.jsonl` synthesizer fields): 120 qwen3
(ono_anna) sentence clips + 139 piper lex clips (ruslan 119, irina 18, denis 1, dmitri 1)
= 259. The `edb6f9e0` commit message says "119 qwen3 ono_anna sentences ... 140 piper-ladder
lex clips" (both components wrong; 119 is the piper-ruslan count, 140 the pre-drop lex count),
and the `state/task-state.json` note repeats "119 ... 139" which sums to 258 ≠ 259.
The shipped total 259 and every gate number are correct; no product or gate impact.
CODING_STANDARDS §B: "New docs claims are measured from artifacts, never copied from older
prose" / commit messages must assert only what ran. Immutable history → remediation is a
forward correction (task-state note + evidence addendum), not a rewrite.
Follow-up card created (see verdict.md).

## Observations (no action required)

- `c806b37f` (lane feat commit) also set `active_task` in task-state; the close remained a
  separate ledger commit. Acceptable lane-claim pattern, noted for consistency only.
- `tools/pool_census.py` now lives in-tree (data lane) as the reproducible census instrument;
  the close contract accepted it and gates.log proves byte-identical output vs the frozen audit.
- Dirty working-tree files (UX-adversarial scripts, LEARNER-REVIEW-M10-001 note) belong to
  sibling WIP; untouched by this review.
