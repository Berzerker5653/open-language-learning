# FIX-SEC-AUDIT-SERDE-001

Board: `t_32232701` (lts board). Filed by FIX-RU-LINT-STRESS-MARKS-001
(board `t_fed2ce66`) run 2, 2026-12-14, when that card's first full local
`bash scripts/ci.sh` in ~11 days finally reached the FINAL stage and died there.
This card is the board parent of `t_bab3cbca` (FIX-CI-SH-JA-LEXICON-MIRROR-001)
whose own `CI OK` acceptance leg waits on this one, so closing it auto-resumes
that card.

## Scope

`cargo audit --deny warnings` — the local mirror of the GitHub `security` job
(`scripts/ci.sh` security stage, `.github/workflows/ci.yml`) — exited 1 at HEAD
`9ea70474` (re-measured fresh here, identical to the parent's banked run in
`state/evidence/FIX-RU-LINT-STRESS-MARKS-001/ci-sh-run.log` from line 1801):

- 3 VULNERABILITIES, all `serde_json` 1.0.151, advisories published 2026-12-06:
  `RUSTSEC-2026-0649` (Deserializing RawValue from Map skips JSON validation,
  fix >= 1.0.157), `RUSTSEC-2026-0650` (Parsing Value from untrusted input can
  overflow the stack, fix >= 1.0.157), `RUSTSEC-2026-0659` (Deserialization of
  `bool` in a map key can produce a non-UTF-8 error message, fix >= 1.0.156).
  serde_json is a direct hot dependency and the reader for pack JSONL, so
  untrusted third-party pack bytes flow through exactly this code.
- 4 DENIED WARNINGS (yanked, not vulnerable): `serde` 1.0.229,
  `serde_core` 1.0.229, `serde_derive` 1.0.229, `pin-project-lite` 0.2.17.

Out of scope: `ci.yml`, `scripts/ci.sh`, the archive-drift republish
(owner-gated, REL-001 lane), the pnpm audit leg (green). No publish, no tag, no
version bump, no push without owner go.

## Acceptance (frozen, from the card body)

1. `cargo audit --deny warnings` exits 0 from the repo root with the flagged
   crates re-pinned; no allow-list additions without per-id measured rationale.
   Before/after recorded verbatim in `gates.log`.
2. LANE gates green after the lockfile change: `cargo fmt --all --check`,
   `cargo clippy --workspace --all-targets --no-default-features -- -D warnings`,
   `cargo test --workspace --no-default-features` (failure SETS compared to the
   pre-bump baseline if anything reds). API drift fixed in the same commit.
3. Full local `bash scripts/ci.sh` reaches `CI OK`, or names the next distinct
   blocker as its own card — never fix out of scope, never relax a gate.
4. `validate_handoff --require-explicit-ledger-records` green; ledger closed
   (task-state + ROADMAP record + KANBAN row + notes contract).

## Decisions taken on this card (with the measurement behind each)

- **Re-pin, not allow-list.** All four findings cleared by moving the lock, zero
  ids added to `.cargo/audit.toml`. Every target version was confirmed against
  the sparse index (`index.crates.io`) rather than assumed: serde_json 1.0.157
  exists and is not yanked; serde/serde_core/serde_derive 1.0.229 are YANKED and
  1.0.230 is the first clean release; pin-project-lite 0.2.17 AND 0.2.18 are both
  YANKED and 0.2.19 is the first clean release in that line.
- **Cargo.lock only, no `Cargo.toml` edit.** The workspace declares caret
  requirements (`serde = "1.0.229"`, `serde_json = "1.0.151"`) that already
  permit the patched releases, and cargo-audit scans `Cargo.lock`, so a
  requirement bump would change no resolved byte while touching a shared hot
  file. Recorded deliberately rather than left as an omission.
- **The card's allow-list premise was wrong, and the correction is the point.**
  The body claimed the six October ids "did not appear at all in this scan - the
  graph no longer resolves them". Measured false: `cargo tree --workspace -i`
  still resolves proc-macro-error 1.0.4, unsafe-libyaml 0.2.11, zbus_names 4.3.4,
  zvariant 5.15.0, zvariant_derive 5.15.0 and glib 0.18.5, and dropping each
  ignore line one at a time flips `cargo audit --no-fetch --deny warnings` to
  exit 1 with that advisory firing. cargo-audit simply never prints ignored
  advisories, and this version prints no "allowed warnings" summary either, so
  absence from the output proves nothing. Verdict: **7 of 8 entries are
  load-bearing and stay**; only `RUSTSEC-2026-0381` (webpki-roots 0.26.11) is
  dead, because upstream adopted this file's own November rationale and the
  advisory now ships `unaffected = ["= 0.26.11"]`. That one id was pruned, with
  the reasoning preserved as a dated comment in the file, never silently deleted.
  No gate was reordered or relaxed; nothing was added.
- **chrono nuance kept.** `cargo tree --workspace -i chrono` prints "nothing to
  print" (not graph-reachable) yet `RUSTSEC-2026-0543` still fires, because
  cargo-audit scans lockfile entries and chrono 0.4.45 lingers there as an
  optional candidate of serde_with. The entry's existing rationale is therefore
  correct and it stays ignored.

## Status block (read me first if you are a sibling burst)

No long-running unit is active on this card after close. During the run, the
full `bash scripts/ci.sh` battery executed as systemd user unit
`lts-sec-audit-cish` (script
`/home/hunter/.hermes/cache/scratch/lts-sec-audit-cish.sh`), logging to
`state/evidence/FIX-SEC-AUDIT-SERDE-001/ci-sh-run.log`. If you find that unit
still active, do NOT start a second battery — read the log and report.

## Evidence

`state/evidence/FIX-SEC-AUDIT-SERDE-001/`: `audit-before.log`, `audit-after.log`,
`allowlist-graph-reachability.log`, `allowlist-hygiene.log` (per-id drop matrix +
verdict table), `audit-unignored-all.log` (allow-list fully off),
`audit-drop-<ID>.log` (8 per-id runs), `ci-sh-run.log` (full battery),
`gates.log` (the controller narrative with every number).

## Deferred / follow-ups (not done here, on purpose)

- The published-archive media drift (every audio-consuming CI job) is unchanged
  and remains owner-gated in the REL-001 lane.
- The allow-list's own header still says "Measured 2026-10-17 ... six warnings";
  that is a historical record of a past measurement, not a stale claim, so it was
  left untouched. The current-state count lives in this card's evidence.
