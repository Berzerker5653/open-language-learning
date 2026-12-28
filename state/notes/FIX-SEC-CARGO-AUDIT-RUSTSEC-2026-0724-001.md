# FIX-SEC-CARGO-AUDIT-RUSTSEC-2026-0724-001 — contract

Board `t_bebbfd0e`, priority 10, stocked 2026-12-28 01:15 by the
FIX-SEC-GITLEAKS-SHA256-EVIDENCE-001 run-2 lane. Closes the last red leg of the CI
`security` job; releasing this card auto-promotes `t_d66471a7` (do not close it here).

## Why this card exists

The gitleaks secret-scan red had fail-fast-shadows of steps 6–9 since the shadow began.
After the gitleaks fix (run 52261415127 @ 68d678f1) step 6 `JS dependency audit` executed
green for the first time and step 8 `Rust advisory audit` executed RED on its own defect,
keeping step 9 `SBOM` skipped. Full step table + verbatim excerpts:
`state/evidence/FIX-SEC-GITLEAKS-SHA256-EVIDENCE-001/ci-security-steps.txt`.

## Measured at open (re-derived by the worker, 2026-12-28, base c6f75f11)

- `cargo audit --no-fetch --deny warnings` exit 1 at HEAD: 1 vulnerability zbus 5.19.0
  RUSTSEC-2026-0724 (medium 5.5, DoS, published 2026-12-26, "Solution: Upgrade to
  >=6.9.0") + 1 denied warning field-offset 0.3.6 yanked. Unpiped log:
  `state/evidence/FIX-SEC-CARGO-AUDIT-RUSTSEC-2026-0724-001/audit-before.log`.
- Pre-existing claim confirmed independently: `git diff 12b72a27..HEAD -- Cargo.lock`
  contains ZERO lines (whole diff empty) touching zbus or field-offset.
- Chains (`cargo tree --workspace -i`, banked tree-census-before.log):
  field-offset 0.3.6 <- gtk 0.18.2 <- muda/tao/tauri/tauri-runtime(-wry)/webkit2gtk/wry
  <- lts-desktop; zbus 5.19.0 <- tauri-plugin-single-instance 2.5.2 <- lts-desktop.
  Both Linux-only per the `.cargo/audit.toml` header doctrine (cross-target resolution
  measured 2026-10-17, SEC-001 posture doc).
- Sparse index (index.crates.io, measured 2026-12-28):
  field-offset 0.3.2–0.3.7 YANKED, 0.3.8 CLEAN -> semver-compatible bump candidate.
  zbus 5.19.1 exists and is clean; zbus 6.9.0 clean.
  tauri-plugin-single-instance: latest stable 2.5.5 AND 3.0.0-alpha.3 still pin
  zbus `^5.9` (cfg linux) -> zbus >= 6.9 NOT reachable through the plugin chain today.

## The backport discovery (contract option 1, measured)

zbus 5.19.1 (tag `zbus-5.19.1`, published 2026-12-28T01:00:06Z — AFTER zbus 6.9.0
2026-12-26T03:16Z) DOES contain the RUSTSEC-2026-0724 fix. Upstream release notes for
the tag state verbatim, under "🔒️ Security": "Ignore header fields with unknown codes,
as the D-Bus specification requires, rather than reject the message and stop reading
from the connection (RUSTSEC-2026-0724). … Code 0, which isn't a valid one, is still an
error. #2264" plus the unknown-message-flags fix. gh api
repos/z-galaxy/zbus/releases/tags/zbus-5.19.1.

BUT the live RustSec advisory-db (github.com/RustSec/advisory-db main,
crates/zbus/RUSTSEC-2026-0724.md, fetched 2026-12-28) still carries
`patched = [">= 6.9.0"]` ONLY — the advisory has exactly one upstream commit
(a2b2d223, 2026-12-27T00:01:30Z, the original assignment) and has NOT been amended for
the backport. cargo-audit matches `affected = all \ patched`, so a 5.19.1 install is
expected to KEEP firing the advisory until RustSec adds 5.19.1 to `patched`. The
empirical local run (CI shape, live fetch) is the arbiter and is banked in this card's
evidence dir (`audit-after-fetch.log`).

## Contract (A1–A6, verbatim priority order from the card body)

1. A1 re-derivation: DONE (audit-before.log, lock census, tree census).
2. A2 field-offset: bump to the newest clean compatible release, yank flags read off the
   sparse index; lock delta proven exactly that crate (+ disclosed transitive shuffle).
3. A3 zbus, priority order: (1) 5.19.1 backport check — CONFIRMED as fix content; bump
   is card-authorized ("cargo update -p zbus --precise 5.19.1") but "prove the advisory
   stops firing" is gated on the advisory-db patched set (see discovery above).
   (2) plugin release with zbus >= 6.9 — re-measured 2026-12-28, dead (still ^5.9).
   (3) if no agent-safe mechanism turns the gate green: BLOCK with `--kind needs_input`,
   present options + reachability evidence; adding an ignore entry for a real
   medium-severity vulnerability with a patched line available is NOT agent-self-certifiable.
4. A4 post-lock gates: `cargo audit --deny warnings` real exit banked unpiped;
   `cargo check -p lts-desktop --lib`; fmt/clippy honestly noted as untouched by a
   lock-only change.
5. A5 CI proof (only on full green): security step table at the close sha — Secret scan,
   JS dependency audit, Rust advisory audit success AND SBOM executed with a conclusion.
   If SBOM then fails on its own: file a sibling card + dependency-block, never reorder.
6. A6 ledger: this ceremony, validate_handoff --require-explicit-ledger-records exit 0,
   KANBAN row, one SIM entry in ~/.hermes/sim/lts.md (tooling/security posture).

## Reachability assessment (for the needs_input brief)

RUSTSEC-2026-0724 is a local-attack-surface DoS (CVSS AV:L/PR:L): a message with an
unknown header field code makes affected zbus stop reading from the connection. Our only
zbus consumer is tauri-plugin-single-instance 2.5.2 on Linux, the D-Bus session-bus
single-instance handshake (registered at apps/desktop/src-tauri/src/lib.rs; plugin
src/platform_impl/linux.rs uses zbus::blocking::Connection / WellKnownName / #[interface]).
Any peer that can send the app a session-bus message (i.e. any app the user runs in the
same session) could cut that handshake off — impact bounded to single-instance focus/
launch semantics, not the learning data path. The 5.19.1 bump removes the flaw from the
shipped binary regardless of how the ignore decision lands.

## Deviations disclosed

- Card-first ceremony ran after the planner-stocked board card (normal), and the
  task-state record opens at status `ready` (card-body instruction) rather than
  `in_progress` while active_task is null.
- Contract option (1)'s predicted end-state ("bump 5.19.1 -> advisory stops firing")
  does NOT hold mechanically while the advisory-db patched set lags the backport; the
  bump still ships the real fix. Handled per A3(3): block needs_input rather than
  self-certify the ignore. The clean green path is upstream (RustSec amends `patched`,
  or the plugin moves to zbus 6) — both owner-visible options in the block.

## OWNER DECISION OPTIONS (block 2026-12-28, run 1)

State on the table: the shipped code now contains the upstream RUSTSEC-2026-0724
backport (zbus 5.19.1, lock commit 6db3d617, compile-checked); the security job stays
red ONLY because RustSec's `patched` set still says `>= 6.9.0` while the backport is
5.x. Reachability of the flaw in this app (pre-bump): Linux session-bus only, via the
tauri-plugin-single-instance handshake — a local peer can cut the single-instance
focus path off (DoS of the handshake), no data-path or remote exposure.

- Option R1 (recommended, reversible): add `.cargo/audit.toml` ignore
  RUSTSEC-2026-0724 with the dated doctrine comment — "installed 5.19.1 is the
  upstream backport of this very advisory (release notes cite the id, fix #2264);
  ignore records the advisory-db patched-set lag, NOT accepted vulnerable code;
  removable when RustSec lists 5.19.1 or the plugin moves to zbus >= 6". One worker
  pass lands it + proves the CI step table green (SBOM executes) + closes this and
  `t_d66471a7`. The doctrine's self-cert bar (accepting real exposure) is not being
  crossed, but it is an ignore entry, so it ships only on owner go.
- Option R2: do nothing locally; ask/PR upstream RustSec to add `= 5.19.1` to the
  advisory's patched set (external contact — owner gate; I can draft the patch text
  on request). CI stays red until that merges.
- Option R3: wait for tauri-plugin-single-instance to move to zbus >= 6 (re-measure
  cadence already in audit.toml doctrine). CI stays red meanwhile; also clears three
  older ignores (0370/0371/0372) as a bonus.

## RESUME POINT (any follow-up run)

1. Read this section + `state/evidence/FIX-SEC-CARGO-AUDIT-RUSTSEC-2026-0724-001/gates.log`.
2. On owner go for R1: patch `.cargo/audit.toml` (append one commented id inside the
   existing `ignore = [` list, doctrine format of neighbours), run
   `cargo audit --deny warnings` (expect exit 0, then prove the id load-bearing with
   a scratch-copy drop test), commit `fix(sec): record the RUSTSEC-2026-0724 backport
   ignore ...`, push.
3. CI step-table proof at the close sha per card A5 (gh api jobs step table; require
   Secret scan / JS dependency audit / Rust advisory audit success + SBOM executed),
   bank under this evidence dir, then close THIS card and walk the RESUME POINT of
   `state/evidence/FIX-SEC-GITLEAKS-SHA256-EVIDENCE-001/gates.log` to close `t_d66471a7`.
4. Ledger for the close: task-state this-card done (evidence paths exist), KANBAN row
   CLOSED, SIM entry, validator exit 0.
