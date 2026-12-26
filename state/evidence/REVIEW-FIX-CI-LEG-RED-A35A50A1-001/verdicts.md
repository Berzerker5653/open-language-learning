# REVIEW-FIX-CI-LEG-RED-A35A50A1-001 — verdicts (two-axis Pocock review)

Reviewed lane: FIX-CI-LEG-RED-A35A50A1-001 (board `t_12928386`, base `04884ffe`, closed 2026-12-23).
Reviewer board card `t_cab5555a`; reviewer ledger-open `77edf9d0`.
Verdict date 2026-12-25 (MST). Every claim below ties to a machine-fetched artifact in this
directory or to git output banked in the same dir — no prose sources.

## HEADLINE

**AXIS A (SPEC): PASS. AXIS B (STANDARDS): PASS. 0 blocking defects, 0 FIX cards, 5 OBS.**
The oldest standing review-debt item is DISCHARGED. Reviewer fixed nothing in the lane.

## AXIS A (SPEC)

**A-1 The falsification holds, re-derived by methods different from the lane's.**
The lane falsified its own "mainline rot" premise by LOCAL reproduction (cargo test / local
validate / byte diff). The reviewer re-derived it purely from CI structure:

1. **Step-table signature (a1-ci-step-tables.log, a1b-before.log, gh api fetched):** at run
   `51464440802` (head_sha `a35a50a1`) the rust-conformance job 159037710344 shows step 7
   "Restore reference-pack audio (published archives)" **success** and step 8 "Pack conformance"
   **failure** with `error[media_asset_missing] ... 176 audio-addressable item(s) have no media
   manifest row ... (first 8 shown)` — while `git diff 23020cef~1 a35a50a1 --
   languages/ru-RU/media/manifest.jsonl` proves those 176 rows ARE in the tracked manifest at
   that sha (a2-key-collision.log). CI read a manifest git does not contain at that commit:
   the cache, not the checkout, produced the error. All four rust-test shards fail at the
   NEXTTEST step (their restore steps green) with the same phantom in the install panics.
2. **Key-collision proof (pure git, a2-key-collision.log):** the old step cached whole
   `languages/ja-JP/media` + `languages/ru-RU/media` dirs (tracked `media/manifest.jsonl`
   included) under key `pack-media-${{ hashFiles('catalog/packs.json') }}`.
   `catalog/packs.json` is BYTE-IDENTICAL from `23020cef~1` (pre-batch) to `a35a50a1` while the
   ru manifest gained +176 rows in that window (ja unchanged — matching the ru-only phantom).
   Identical key + changed tracked payload under that path => stale service is structurally
   forced; no local test run is needed to conclude the reds were a cache lie.
3. **Post-fix honest shape (a1-ci-step-tables.log, a1d-texts.log):** at arbiter run
   `51470771990` (head_sha `d04dcadd`) every audio leg dies IN the restore step (rust-test x4
   step 8, rust-conformance step 7, desktop-smoke step 10 — step numbers from the fetched
   tables) with `fetch-pack-audio: copy: ...: the archive carries no <id>.wav matching the
   manifest row` and `176 manifest row(s) could not be restored from
   ru-ru-reference-0.5.7.lpk` — and `media_asset_missing` appears nowhere. The failure moved
   from a phantom in validate to the real root (published 0.5.7 archive predates the 12-22
   batch), exactly the recorded prediction; the residual became REPUBLISH-RU-058-001 and its
   2026-12-24 green close is the live witness.

**A-2 Cache edit scopes only gitignored wav bytes and un-poisonabilizes the tracked manifest.**
(a2b-cache-shape.log) Three cache steps old=3 new=3 — all fixed, no straggler; owners are
exactly the three consuming jobs `rust-test`, `rust-conformance`, `desktop-smoke`. Paths are
`languages/{ja-JP,ru-RU}/media/*.wav` = exactly the gitignore rule `.gitignore:26
languages/*/media/*.wav`; `git check-ignore` shows the manifest does NOT match and both
manifests are TRACKED; `git ls-files 'languages/*/media/*.wav'` = 0, so no tracked file can
ever be overwritten by the cache again. The key now hashes `catalog/packs.json` PLUS both
tracked manifests, so a cached wav set can never pair with a mismatched manifest.

**A-3 The audio-restore gate was NOT weakened.** `64890502` touches ONLY `.github/workflows/ci.yml`
(`scripts/fetch-pack-audio.sh` untouched); the gate at the shipped tree still verifies every
manifest row's presence + sha256 + byte length, aborts on malformed rows, and exits non-zero on
any mismatch (a1d-texts.log code read). Live two-sided witness: the same gate REFUSED the stale
0.5.7 archive at `d04dcadd` (honest 176-row refusal) and later ACCEPTED the corrected 0.5.8
(REPUBLISH-RU-058-001 close run `51734416058`, restore checked=6087 valid=6087 failing=0).

**A-4 The smoke re-pin is a re-pin, not a weakening.** `633a57b5` diff of `walkthrough.tsx` is
16 added / 0 deleted lines (a46-diffs.log) — zero assertion coverage removed, zero assertion
tokens in the (empty) deleted set. Both arms of the shipped abstain-first hub contract are
asserted against the engine's own truth (`const kanjiOn = await inv("kanji_available", ...)`):
offered-iff-true via the unchanged presence+drill path, and absent-otherwise via
`if (card) throw new Error("hub card Kanji offered without an explicit pack yes")` +
`smoke_ack hub-absent:Kanji` marker + skip. The superseded unconditional-drill contract is
named in the comment block (lines 37-46 of the diff).

**A-5 The pnpm move is to the advisory's patched release via the pin, not an ignore.**
GitHub Advisory DB (canonical, independent of any local audit — a5-ghsa.log): GHSA-jg5c-8mvg-5wph,
package `pnpm`, vulnerable `>= 12.0.0, < 12.10.0`, **first patched 12.10.0**, severity critical.
`6abac4f6` moves `packageManager` `pnpm@12.8.1` (inside the vulnerable range) -> `pnpm@12.30.1`
(patched), files = package.json + pnpm-lock.yaml only; CI's `JS dependency audit` step is green
at every fetched descendant run; no audit-ignore was added anywhere.

**A-6 The tao bump is lock-only.** `3b0e01a9`: name-only = `Cargo.lock` (10 insertions / 10
deletions, `tao 0.37.1 -> 0.37.3`), zero source lines. It is a post-close, in-card addition —
the close-run arbiter itself exposed RUSTSEC-2026-0717 in the security job's `Rust advisory
audit` step (a step previously silently SKIPPED behind the long-red JS audit — the fetched
51470771990 step table shows it failing, and 6abac4f6 had made JS green). CI witness for the
fix: security job fully green incl. `Rust advisory audit` at descendant runs `51475872086`
and `51734416058` (tao ancestry machine-proven).

## AXIS B (STANDARDS)

**B-1 Commit separation + epochs (b-census.log):** ceremony `1af2cfe5` 17:07:23 < code
`64890502`/`6abac4f6`/`633a57b5` 17:10:51 (one tree, three clean file sets: ci.yml |
package.json+lock | walkthrough.tsx) < evidence `27d5c4a9` 17:11:14 < close `d04dcadd`
17:12:27 < post-close `3b0e01a9`+`3c844576` 17:30:42 (lock-only | gates.log-append — the two
post-close additions are themselves cleanly separated).

**B-2 Evidence paths exist.** All six paths in the lane's task-state `evidence` list exist at
HEAD by exact name (machine-checked). **B-3 Zero foreign ledger lines** in the lane's ledger-
touching commits: every deleted line in `1af2cfe5`/`d04dcadd` is the card's own (active_task
flip, own status/notes, own KANBAN row); ROADMAP adds only the card's own ids plus the
REPUBLISH card the lane filed. **B-4 optional_tasks pairing** present for both lane cards.
**B-5 validate_handoff** `--require-explicit-ledger-records`: green at the reviewer close tree
(verify.log; PASS, WARNs all pre-existing and none naming either card).

**B-6 Battery re-run claim-for-claim, detached worktree @ shipped tip `3b0e01a9`** (FE bytes
byte-identical to `633a57b5` — drift between the two proven empty), full un-piped logs in
battery-after.log, ALL EXIT=0: `pnpm install --frozen-lockfile` (pnpm 12.30.1), `tsc --noEmit`,
full vitest **91 files / 795 tests passed** (exact match to the claim), `eslint
--max-warnings 0`, `prettier --check` (the lane's two-path claim AND the repo-wide superset),
`audit_learner_copy` **0 findings** (76 source + 1872 pack files), `pnpm audit
--audit-level=high` + bare any-severity both "No known vulnerabilities found", `cargo audit`
fresh advisory DB (1691 advisories, 572 crates) exit 0. Base identity claim independently
confirmed: full vitest at base `04884ffe` in a second detached worktree = **91 / 795**
(battery-base-vitest.log) — the base->after identity holds.

## OBS census (informational, no FIX cards)

- **OBS-1** gates.log dangling "see below": the 3c844576 append promises local `cargo audit` +
  `cargo check -p lts-desktop --all-targets` output "see below" and the file ends without them.
  The substantive claim is fully covered by the reviewer (cargo audit exit 0 at the shipped
  tree in battery-after.log; lock-only scope proven in git; CI security green at descendants).
  The reviewer deliberately did NOT re-run the tauri all-targets compile (outside lane-tier
  value for a semver-compatible lock-only bump). Future lanes: finish the append before the
  close, or write the deferral in completed tense.
- **OBS-2** the close commit `d04dcadd` precedes shipped code `3b0e01a9` + evidence
  `3c844576` (the arbiter exposed a new root after close). Honest, disclosed in the card's own
  task-state CLOSE-RUN text, and the post-close commits are cleanly separated; recorded as a
  posture deviation from "close is last", not a defect.
- **OBS-3** the lane's task-state `evidence` list mixes two evidence files with four repo paths
  (`.github/workflows/ci.yml`, `package.json`, `apps/desktop/src/app/walkthrough.tsx`,
  `Cargo.lock`). Validator-legal (paths exist) and arguably useful as changed-file pointers,
  but precedent review lanes keep evidence lists evidence-only.
- **OBS-4** the three code commits share one epoch (17:10:51); their intra-batch order is only
  recoverable from git parent topology. Same-second clusters are an accepted lane pattern;
  noted because epoch-audits on this lane rely on the ceremony<code boundary, not code-code.
- **OBS-5** (planner-side, not lane-side) this card body's "NO ROADMAP entry" clause is
  unsatisfiable with the validator (`unknown task` on a task-state id absent from ROADMAP;
  `active_task must identify an in_progress roadmap task`) and contradicts the precedent lanes
  the same clause points to. Resolved by validator+precedent; disclose in future review-card
  templates so workers stop choosing between two contradictory instructions.

## Method/limitation notes

- Reviewer worktrees: `~/.hermes/cache/scratch/rev-cileg/{wt-after@3b0e01a9, wt-base@04884ffe}`;
  the live tree was never built in.
- The reviewer's `git show` census (a46/b-census logs), `gh api` tables (a1/a1b), and GHDB
  fetch (a5) are all raw-fetched artifacts; counts in this file were grepped from the banked
  logs, not retyped from prose.
- No SIM entry: this card changed no harness/config/skills/tooling (review-only).
