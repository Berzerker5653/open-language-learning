# JA-MEDIA-BAKE-001 — detached bake STATUS + burst rules

## STATUS (2026-12-12 22:35 MST, controller)
- The board engine was PAUSED 2026-12-03 by the owner and RESUMED 2026-12-12 evening.
- The owner-approved one-shot card `t_1e4c4ef7` (board: lts) fired 2026-12-12 00:30 MST.
  Its cron worker session ended 03:05 reporting the bake still ACTIVE; the bake itself
  survived as a detached nohup process.
- **Live chain:** `generate-pack-audio.py --pack languages/ja-JP --speaker ono_anna --jobs 6`
  PID **804735**, log `state/evidence/SLOP-REVIEW-2026-12-11/ja2-bake.log`.
- **Progress marker:** `grep -c "ok=True" state/evidence/SLOP-REVIEW-2026-12-11/ja2-bake.log`
  = **159 / 190** at 22:33 MST (2026-12-12). Box is under heavy TTS load (swap pressure);
  pace ≈ 2–3 clips/h. Do not kill it — it is genuinely producing clips (zero failures).

## RULES for every planner burst / dispatched lane
1. **DO NOT relaunch or duplicate the bake.** If PID 804735 (or any
   `generate-pack-audio` process) is alive, or the marker is < 190: report progress
   and END. Touch nothing under the dirty paths below.
2. **DO NOT touch or commit** these in-flight WIP paths (they are exactly the
   16 entries `t_1e4c4ef7` step 1 expects): `apps/desktop/src-tauri/src/explain.rs`,
   `apps/desktop/src/speech-readiness.tsx`, `apps/desktop/src/word-timing.ts`,
   `languages/ru-RU/**` (manifest.yaml, media/*, lexicon/instructions.jsonl,
   sentences/supply-2026-11-30.jsonl), `languages/ja-JP/lexicon/supply-2026-12-03-ja2.jsonl`,
   `languages/ja-JP/sentences/supply-2026-12-03-ja2.jsonl`,
   `state/evidence/{ADVERSARIAL-UX-2026-11-29,ADVERSARIAL-UX-2026-11-30,FIX-M11-CONTENT-RU-001,LEARNER-REVIEW-M12-001,SLOP-REVIEW-2026-12-11}/`,
   `state/evidence/LEARNER-REVIEW-M10-001/sim/raw-seed/`.
3. **When the bake is COMPLETE** (marker ≥ 190 and no process): run the remaining
   `t_1e4c4ef7` runbook steps IN ITS CARD BODY — manifest census (190 rows carry
   synthesis), ja manifest.yaml **0.4.17 → 0.4.18** bump, full gates green
   (`cargo test -p lts-desktop --lib`, `cargo test -p lts-storage`, typecheck+vitest,
   clippy -D warnings, fmt, audit_learner_copy, validate_handoff), then the SINGLE lane
   commit staging by directory exactly as the card lists, then complete the card.
4. **No other card dispatches while the tree holds this WIP** (single-writer rule).
   After the lane commit lands, the `next` queue in `tasks/KANBAN.md` applies.

## Owner decision outstanding (unchanged, from the 03:05 bake report)
- CI republish of the 3 ru re-take ids: the published ru archive still carries
  pre-retake bytes. Owner gate only (O-05 posture).

## UPDATE (2026-12-13 ~08:20 MST, controller — GAMING MODE)
- Owner asked for gaming setup. The detached bake (PID 804735 + 6 qwen-tts workers) was
  INTENTIONALLY TERMINATED to free RAM/zram/GPU. All completed wavs are preserved on disk;
  no manifest rows were lost (in-flight clips only).
- Resume procedure: re-run the SAME generate-pack-audio command (script skips existing wavs,
  scripts/generate-pack-audio.py line ~574). Do NOT resume while ~/gaming-active exists.
- Burst rule unchanged otherwise: census -> 0.4.17->0.4.18 bump -> full suite -> single lane commit.

## UPDATE 2 (2026-12-13 ~12:25 MST, controller — TARGETING FINDING)
- CENSUS FINDING: two supply batches are live: supply-2026-11-30 (ids `*.a2sup.*`,
  190 slots) and supply-2026-12-03-ja2 (ids `*.sup2.seasons.*`, 190 slots, untracked).
  The bake's targets() scans every sentences/+lexicon shard, so it worked the OLDER
  a2sup batch first (185/190 wavs on disk at kill), and reaches the new sup2 batch
  (0 wavs) only afterwards. Log ok=True markers are resume/skip-inflated and NOT
  progress evidence (planner 12-13 already flagged the same).
- Physical truth at 12:25: 185 a2sup wavs exist, 0 sup2 wavs. Remaining synthesis
  ~= 5 a2sup + 190 sup2. Local pace ~4-6 min/clip at jobs 4-6.
- BOSGAME offload is NOT currently provisioned: the Arch reinstall removed
  ~/pinned-models/qwen3-tts-customvoice, its venv, and the ~/LTS clone. Re-provision
  is a standing infra task (BACKLOG-001); do NOT attempt mid-lane.
- Bake RE-RELAUNCHED 12:25 as Hermes-tracked background proc (jobs 4, same command,
  --note "rerun-2"); notify_on_complete. Wake recipe unchanged: process gone + log
  stale -> census (must now show BOTH batches satisfied) -> bump -> gates -> commit.

## UPDATE 3 (2026-12-13 ~14:50 MST, controller — INCIDENT + RECOVERY + SCOPED RELAUNCH)
- INCIDENT 1 (scope): the offloaded full run targeted ALL 5,351 pack slots (~17h re-bake of
  published audio) because the repo working set intentionally holds only recent-batch wavs
  (shipped audio lives in the pack archives). Stopped. LESSON: every ja bake on this repo
  MUST pass --only scoped to the batch supply ids; never run unscoped.
- INCIDENT 2 (recovery): stopping the unit made the ssh chain exit 0, auto-running copyback,
  which pulled the 315 mis-scoped wavs into main; my mtime-window cleanup then matched ALL
  wavs (copyback had refreshed mtimes) and wiped main's 241-wav baseline.
- RECOVERY (complete, verified): baseline ids reconstructed from bake log [gen] lines
  (241 = 185 a2sup + 56 a2 core); all 241 found in the published ja 0.4.13 archive
  (GitHub release, sha256 a0f40d9a... MATCHES publish record); extracted into main media/.
  Main tree restored to 241 wavs + 5,351-row manifest. BOSGAME media re-synced to match.
- SCOPED RELAUNCH: unit lts-ja2-scoped on BOSGAME, --only x190 sup2 ids (/tmp/scoped-ids.txt,
  140 lex + 50 sent), jobs 6, journal -u lts-ja2-scoped. Chain auto-runs copyback on finish.
- LESSON 3: backup rotation SKIPS LTS ("GitHub-covered") but media wavs are gitignored —
  off-box wav backup is a real gap; propose adding media/ (or batch wavs) to backup rotation.

## UPDATE 4 (2026-12-13 ~17:05 MST, lane worker — BAKE COMPLETE, FORENSICS CLOSED)
- PHYSICAL CENSUS (main tree, script-verified): 5,540 manifest rows = 5,540 wavs, every
  pair sha256-matched; 0 drift / 0 orphan / 0 missing. sup2 batch 190/190, a2sup 185/185.
  The chained copyback DID run despite the scoped unit's exit-1.
- bangou (ja.lex.sup2.comm.bangou): KEPT. The 15:03 FAILED take was never recorded; a
  15:08:01 scoped --force re-bake produced a legitimate 1.36 s clip (row note documents
  `retry-1 runaway-length`); synthesizer identity identical to siblings; sha matches wav.
- 141 sha-changed ja rows (89 core + 52 a2sup): BOSGAME unit `lts-ja2-refix` (15:18–15:37,
  exit 0, note `refix-141 post-audit wave 2026-12-13`). Artifact-verified: all sha-match
  on disk, zero synthesizer-identity drift vs HEAD. No board comment names the actor —
  flagged honestly in the lane record.
- Versions already bumped in the tree: ja 0.4.18, ru 0.5.7. Gates + single lane commit
  proceed per card body; full forensics in state/evidence/SLOP-REVIEW-2026-12-11/ja2-lane-record.md.
- STATUS BLOCK CLEARED: no bake is running and none must be relaunched; the tree is in the
  pre-commit lane state.
