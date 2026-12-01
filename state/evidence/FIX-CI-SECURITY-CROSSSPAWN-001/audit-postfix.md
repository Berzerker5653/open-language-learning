# FIX-CI-SECURITY-CROSSSPAWN-001 — cross-spawn advisory clearance evidence

Card: board `lts` t_45e5b3de. CI `security` job red at run 46581480320
(head f1a543b4, 2026-12-01 05:14 UTC); last green 46562718058 (0a1a8eb3,
02:39 UTC). The red is advisory-database timing, not a tree change: the
lockfile already resolved cross-spawn@7.0.6 at the last green run.

## Before (reproduced locally at cdb117e6, pnpm 12.8.1)

`pnpm audit --audit-level=high` → 1 vulnerability, severity critical:

- GHSA-ghv9-86vm-4v8m — cross-spawn: command injection on Windows when
  spawning batch files. Vulnerable >=7.0.0 <7.1.0, patched >=7.1.0.
- 13 paths, all transitive dev-only via eslint
  (e.g. `.>eslint>cross-spawn`, `.>@eslint/js>eslint>cross-spawn`,
  `.>typescript-eslint>@typescript-eslint/eslint-plugin>…>eslint>cross-spawn`).
- Resolved version in lockfile: cross-spawn@7.0.6.

## Fix

`pnpm-workspace.yaml` overrides gained `cross-spawn: "^7.1.2"` (latest 7.x;
registry dist-tags measured: 7x=7.1.2, latest=8.0.0).

Why an override, not a dependency bump: cross-spawn is not a direct
dependency — eslint 10.12.0 declares `cross-spawn ^7.0.3`, and no eslint
release yet declares >=7.1.0, so bumping direct deps cannot clear the pin.
`^7.1.2` stays inside eslint's own semver range (7.x, API-compatible).
Measured pitfall: a bare `>=7.1.0` override resolves cross-spawn@8.0.0 — a
major outside eslint's declared range; rejected.

## After (same tree, post `pnpm install`)

- `pnpm audit --audit-level=high` → "No known vulnerabilities found", exit 0.
- Lockfile: cross-spawn@7.0.6 → 7.1.2 only (diff: 9 lines; no other package
  or transitive dep changed).
- `pnpm install --frozen-lockfile` → exit 0 (CI parity step).
- Consumer smoke: `pnpm lint` runs eslint end-to-end with 7.1.2 — 3 errors
  reported, all in `scripts/ux-adversarial-audit.mjs`, an UNTRACKED WIP file
  from the ADVERSARIAL-UX lane (not in CI checkout); tracked tree lints clean.
- `pnpm typecheck` → all 7 workspace projects Done, exit 0.

## Attribution guard

The `schemas` job red (stress-paradigm, red since before 2026-11-30
624505ab) is a separate pre-existing failure and is NOT touched by this
card. Rust advisory leg (`cargo audit --deny warnings`) unaffected — no
Cargo changes.
