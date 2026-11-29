# RU-DELIVERY-REPAIR-001 — repair 299 stretched-delivery word clips

## Origin (owner report 2026-11-29)
Owner (native-level listener) heard кот on the word card with an **elongated о**.
Measured: `ru.contrast.voicing.gk-1` = 1.36 s for a one-syllable word (native ~0.4 s,
pack median for 1-vowel words 0.96 s). Full pack scan (evidence
`state/evidence/RU-DELIVERY-RESCAN-2026-11-29/`, `suspects.jsonl` + `suspect-ids.txt`)
found **300 word clips** beyond tier budgets — ALL qwen3-tts/ono_anna takes:
- tier A: one-vowel words > 1.0 s — 117 clips (incl. кот)
- tier B: two-vowel words > 1.45 s — 183 clips
No v5-cap violations remain (cap 1.3+0.45×vowels is too permissive for short words —
that is the class escape). Root cause: ASR gate scores phoneme identity, not delivery
length; Qwen speakers stretch vowels; piper basically never trips.

## Kot pilot already done (template, do not redo)
`piper-bestof.py` → `pass@ru_RU-irina-medium`, candidate
`~/.hermes/cache/scratch/kot-repair/cand/ru.contrast.voicing.gk-1.wav` 0.38 s, gate-passed.
Owner audition pending in chat — if owner rejects the piper voice for word clips, STOP
and re-scope to silero/kokoro before any manifest writes.

## Contract (lane)
Input: `state/evidence/RU-DELIVERY-RESCAN-2026-11-29/suspect-ids.txt`, minus
`ru.contrast.voicing.gk-1` (apply the pilot candidate with the same atomic-row procedure).
1. `scripts/piper-bestof.py --ids <remaining-299> --out-dir <evidence>/cand --report <evidence>/piper-report.json`
   (CPU, ~1 s/clip render; expect >90% first-voice wins).
2. HARD delivery cap on candidates — reject any winner whose duration exceeds
   tier budget (1v>1.0 s, 2v>1.45 s, else 1.3+0.45×vowels) in addition to qa verdict.
3. Apply winners: DO NOT use `apply-piper-candidates.py` (hardcoded campaign dirs).
   Apply inline per skill: copy winner wav over `media/<id>.wav`; atomically rewrite the
   row (sha256/bytes/sr/seconds from disk truth, synthesizer = {runtime,model,voice} ONLY,
   top-level `notes` string "delivery repair RU-DELIVERY-REPAIR-001, was qwen3 ono_anna
   X.XXs"), preserve manifest line order.
4. Residuals (piper-exhausted ids): silero baya/xenia take + gate + hard cap; still bad →
   leave ORIGINAL clip, list in `<evidence>/residuals.jsonl` for owner audition. Never
   ship a stretched take; a correct old clip beats an unknown new one.
5. Re-gate every applied id with production `scripts/qa-asr.py --ids`; pack-build check
   `cargo test -p lts-desktop --lib russian_contrast` (then full `--lib`).
6. Gate hardening (so this class can't escape again): in `scripts/qa-asr.py` check(),
   word-only texts (single cyrillic token, no spaces) get tier budgets
   (1v: 1.0 s, 2v: 1.45 s, >=3v unchanged cap) as `duration-suspect`; add/extend a unit
   test that кот-class 1.36 s fails and 0.96 s passes.
7. Commit `fix(audio,RU-DELIVERY-REPAIR-001): ...` staging ONLY explicit paths
   (wavs are gitignored? verify — media wavs ARE tracked for lex clips; check
   `git check-ignore` before deciding), then push. **Landing manifest rows with changed
   wavs turns CI audio-restore RED vs the published 0.5.3 archive — in the SAME push
   cycle create board card `RU-REPUBLISH-054-001: freeze + publish ru 0.5.4` (owner
   gate required before publish, per AGENTS human-gate rule; reference
   references/pack-release-publication.md in its body). CI red until then is the known
   cost; record it in gates.log.**
8. Ledger: task-state + ROADMAP card + KANBAN row per validate_handoff rules.

## Never
- No atempo/tempo post-processing (banned).
- No touching sentence/story rows (voice consistency) — word clips only.
- No publish in this lane.

## Definition of done
All 300 ids either repaired+gated+applied or listed in residuals.jsonl; qa-asr tier
budget in the gate with test; pack-build green; commit(s) pushed; RU-REPUBLISH-054-001
card exists; gates.log in state/evidence/RU-DELIVERY-REPAIR-001/.
