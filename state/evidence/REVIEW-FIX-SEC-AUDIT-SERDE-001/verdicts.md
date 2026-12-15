# VERDICTS — REVIEW-FIX-SEC-AUDIT-SERDE-001

Two-axis (Pocock) review of lane `FIX-SEC-AUDIT-SERDE-001` (board `t_32232701`, closed 2026-12-14).
Reviewer: `hermes-default` (ai-assisted), 2026-12-14, board card `t_79449da6`.
Repo `/home/hunter/game-dev/LTS` @ `1825b5ae`. Contract: `state/notes/REVIEW-FIX-SEC-AUDIT-SERDE-001.md`.
Commits under review: code `d6d6a291` (crate re-pin) + `e2ecb78f` (allow-list prune),
evidence `f139ccab`, ledger close `1f7a9db2` (plus the card-open ledger `5bebc0be` cited in the
lane's push-provenance correction).

## OUTCOME: approved-with-notes

No defects. Five non-blocking observations (OBS-1..5 below). No follow-up FIX cards required.

---

## AXIS A — SPEC: PASS

Touched-path sets were taken from `git show --stat` / `git show <sha> -- <path>`, never from the
commit messages.

| commit | measured touched paths | verdict |
|---|---|---|
| `d6d6a291` | `Cargo.lock` only — 1 file, 10(+/−). Full diff = exactly five crate entries, version+checksum lines each: pin-project-lite 0.2.17→0.2.19, serde 1.0.229→1.0.230, serde_core 1.0.229→1.0.230, serde_derive 1.0.229→1.0.230, serde_json 1.0.151→1.0.157. `git show d6d6a291 -- Cargo.toml apps/desktop/src-tauri/Cargo.toml` is empty → zero requirement changes, zero source files. | matches the lane claim exactly |
| `e2ecb78f` | 14 files: `.cargo/audit.toml` + 13 lane evidence logs (`allowlist-*.log`, `audit-before/after.log`, 8× `audit-drop-*.log`, `audit-unignored-all.log`). The audit.toml diff is ONE hunk (`@@ -145,23 +145,20 @@`) at the tail of the `ignore` array: deletes the RUSTSEC-2026-0381 rationale block + its id line (19 lines) and replaces it with the dated `PRUNED 2026-12-14` comment (16 lines) whose body preserves the same reasoning + the measured proof. The other 7 ids and their comments are byte-unchanged, order unchanged. | exactly one id pruned + dated rationale; no reorder, no relaxation, no id added |
| `f139ccab` | `ci-sh-run.log` + `gates.log` only — evidence, no code. | scope-clean |
| `1f7a9db2` | `state/task-state.json` + `tasks/KANBAN.md` only — ledger. | scope-clean |

- Acceptance vs card body: re-pin clears the 3 serde_json vulnerabilities + 4 yanked warnings by
  lock movement only (confirmed independently below); zero allow-list additions; before/after
  banked verbatim; lane gates + full `scripts/ci.sh` battery to `CI OK` logged; validate_handoff
  green. Out-of-scope guard held: `.github/workflows/ci.yml`, `scripts/ci.sh`, `Cargo.toml`
  requirements, versions/tags — all untouched (path sets above).
- Nothing missing, nothing extra. The bundling of the 13 proof logs into the prune commit is
  within the lane's evidence convention (they are the change's measured rationale).

## AXIS B — STANDARDS: PASS

**Evidence honesty — spot-check (8 numbers quoted in `gates.log` §5/§6 + task-state note, all
traced to `state/evidence/FIX-SEC-AUDIT-SERDE-001/ci-sh-run.log`, 4925 lines):**

| claim | banked datum | result |
|---|---|---|
| `CI OK` + `CI_EXIT=0` | lines 4924–4925 | ✓ |
| 69 test binaries, 654 passed / 0 failed / 3 ignored | 69 `^test result: ok` lines; awk sum of all `test result:` lines = passed 654, failed 0, ignored 3 | ✓ |
| zero `test result: FAILED` | grep count 0 | ✓ |
| clippy `Finished dev profile in 1m 10s` | line 143 | ✓ |
| zero log lines matching `^warning`/`^error` | `grep -cE` count 0 | ✓ |
| vitest `Test Files 87 passed (87)` | line 4309 | ✓ |
| `Ran 37 tests in 512.530s` (largest python suite) | line 4407 | ✓ |
| security stage `572 crate dependencies`; gitleaks `1597 commits scanned`; validate_handoff `14477 data files` | lines 4913 / 4921 / 4404 | ✓ |

`audit-before.log` matches §1 exactly (3× serde_json 1.0.151 vulns + 4 yanked crates; `error: 3
vulnerabilities found!` + `error: 4 denied warnings found!`). `audit-after.log` is exactly the four
informational header lines described. The 8 `audit-drop-*.log` files are internally consistent with
the `allowlist-hygiene.log` verdict table (7 logs carry exactly the one firing `ID:` line;
the 0381 log is header-only with zero findings).

**Push provenance — re-derived with `git merge-base --is-ancestor <sha> origin/main` (this session):**
`d6d6a291`, `e2ecb78f`, `5bebc0be`, `f139ccab`, `1f7a9db2` → **all five ON origin/main**.
The lane's §6 "no push — branch ahead pending owner go" was FALSE as branch-state at write time and
its dated CORRECTION block is accurate as of its own writing (the four pre-close commits were
carried by the 11:48:43 sibling push `54685220`; only `1f7a9db2` was local then). Since the
correction was written, a later push carried the close commit too — so the correction's
"at the time of writing" scope qualifier is exactly the right hedge, and the immutable-log +
dated-append remedy follows the repo rule (no amend, no history rewrite). `origin/main..HEAD` is
currently 5 commits (all belonging to other, later lanes) and `HEAD..origin/main` is 0.

**Ledger hygiene:** task-state DONE note and the KANBAN.md row match the measured diff, the banked
numbers above, and the evidence path list (all 8 cited paths exist). The task-state note's
"no push" wording matches the lane's own action (`git push` never run by the lane) — the same
distinction the gates.log CORRECTION draws.

## INDEPENDENT PROBES (reviewer-run; transcripts banked in `verify.log`)

All in scratch worktrees (`git worktree add --detach`); the live `.cargo/audit.toml` in the shared
tree was never touched. Result formed before opening the lane's per-id logs for comparison.

1. **Per-id drop matrix, HEAD (`1825b5ae`), 7 remaining ids.** Delete exactly one ignore line →
   `cargo audit --no-fetch --deny warnings`, unfiltered exit code:

   | dropped id | exit | firing ids |
   |---|---|---|
   | RUSTSEC-2024-0370 | 1 | RUSTSEC-2024-0370 |
   | RUSTSEC-2024-0449 | 1 | RUSTSEC-2024-0449 |
   | RUSTSEC-2026-0371 | 1 | RUSTSEC-2026-0371 |
   | RUSTSEC-2026-0370 | 1 | RUSTSEC-2026-0370 |
   | RUSTSEC-2026-0372 | 1 | RUSTSEC-2026-0372 |
   | RUSTSEC-2024-0429 | 1 | RUSTSEC-2024-0429 |
   | RUSTSEC-2026-0543 | 1 | RUSTSEC-2026-0543 |

   **Every remaining allow-list id is load-bearing — the gate is armed.** This independently
   confirms the lane's central correction: the card body's premise that the October ids "no longer
   resolve" was false; pruning them would have silently disarmed the security gate.
2. **Full allow-list OFF at HEAD:** exit 1, exactly 7 crate hits — the same 7 ids,
   **0 yanked, 0 vulnerabilities** ("error: 7 denied warnings found!"). The re-pin cleared the
   yanked/vuln findings by lock movement, independent of any allow-list content.
3. **Dead-id re-derivation.** Worktree at `e2ecb78f^` (= `d6d6a291`; 8-id file with
   `"RUSTSEC-2026-0381"` present, post-re-pin lock): `cargo audit --no-fetch --deny warnings`
   → **exit 0, zero crate hits**. The 8th ignore suppressed nothing → correctly pruned. Upstream
   basis confirmed: `~/.cargo/advisory-db/crates/webpki-roots/RUSTSEC-2026-0381.md` line 17
   `unaffected = ["= 0.26.11"]`.
4. **Green at HEAD:** `cargo audit --deny warnings` exit 0, zero error/warning lines,
   572 crate dependencies scanned (first attempt exited 0 but logged a transient crates.io
   timeout on the yanked-crate network check; rerun clean — see verify.log note).
5. **Pin confirmation:** `cargo tree --workspace -i serde_json` → `serde_json v1.0.157` direct into
   `lts-langpack` (the untrusted pack-JSONL reader path); `Cargo.lock` at HEAD carries
   serde_json 1.0.157, serde/serde_core/serde_derive 1.0.230, pin-project-lite 0.2.19.
6. **Zero-behavior-delta, scoped re-run:** `cargo test -p lts-langpack` in the worktree (shared
   `CARGO_TARGET_DIR`): exit 0 (PIPESTATUS) — 22 test binaries, 162 passed, 0 failed, 1 ignored.
   Reviewer did NOT re-run the full workspace suite; the lane's 654/0/3 full-suite claim is
   traceable to the banked `ci-sh-run.log` (row 2 of the spot-check table) and is consistent with
   this scoped run. What the reviewer ran is stated in full in `verify.log`.

## OBS-n (non-blocking observations, not defects)

- **OBS-1 — card-open ledger commit trails the code commits.** `5bebc0be` (notes contract + ROADMAP
  record + task-state in_progress, 11:37:17) landed after code commits `d6d6a291` (11:02:45) and
  `e2ecb78f` (11:33:03). The board card and its frozen contract did precede the work, so the
  substantive card-first rule held, but the repo-side ledger record should ideally be the first
  commit of a lane. No action needed; noted for lane hygiene.
- **OBS-2 — the §6 push claim was wrong and handled correctly.** The lane caught its own false
  "branch ahead pending owner go" statement, appended a dated CORRECTION with per-sha ancestry
  evidence, and left the original wording visible (immutable-log rule). This is the modeled
  behavior for this repo; this reviewer re-derived all five cited shas independently (above).
- **OBS-3 — lane `audit-drop-*.log` files carry audit output but not their exit codes**; the exit
  codes live in the `allowlist-hygiene.log` verdict table. That split is acceptable (the table is
  the record and matches this reviewer's directly-measured codes 8/8), but banking the rc next to
  each raw output would make the per-id logs self-evidencing.
- **OBS-4 — `audit.toml` header still says "Measured 2026-10-17 ... six warnings".** Deliberate:
  the lane's notes record it as a historical measurement, and the current count (7 ids) is
  directly readable from the array. Fine as-is.
- **OBS-5 — advisory-db drift between lane run and review:** lane logs show "Loaded 1645 security
  advisories", this review's runs loaded 1650 (db grew during the day). No verdict depends on the
  absolute count; both scans cover the same 572 lockfile deps.

## Defect list

None. (If any had been found they would be enumerated here for follow-up FIX cards; the reviewer
fixed no code and weakened/reordered/relaxed nothing — every probe above ran against the tree as
committed.)
