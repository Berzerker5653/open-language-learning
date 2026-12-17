# FIX-CI-JS-DEPENDENCY-AUDIT-001 — notes contract

Board: lts `t_e364caa7`. Lane scope: CI-dependency hygiene ONLY — no pack
audio/manifest, no engine, no publish surfaces. Date opened: 2026-12-16 (MST).
Card-first: this ledger (ROADMAP + task-state + KANBAN + this contract) lands
BEFORE the code commit.

## Problem (measured, not recalled)

The `security` job's "JS dependency audit" step (`pnpm install
--frozen-lockfile` + `pnpm audit --audit-level=high`, .github/workflows/ci.yml
security job) fails identically on recent main — recorded PRE-EXISTING (not the
publish lane's) in state/evidence/RU-REPUBLISH-057-001/gates.log §(i) at
ab1b1c80 (run 49974377258) and 0ef1c5bc (run 49977270933). The card body's
premise was re-measured before executing it: 27 consecutive runs scanned back
to 2026-12-16 10:42 UTC — the step is red in EVERY one. Because the job is
fail-fast, the two steps behind it (Rust advisory audit, SBOM) have not
executed on main in the scanned window — a latent-red risk this card must also
close (acceptance: zero new reds).

## Advisory list (reproduced locally at c01a5595, pnpm 12.8.1 / node 26.15.0)

`pnpm audit` → 4 vulnerabilities (1 critical, 1 high, 1 moderate, 1 low);
`pnpm audit --audit-level=high` → exit 1 (the CI gate). Banked verbatim:
audit-before-local.log, ci-step-log-49977270933.txt.

| advisory | package | vulnerable | patched | resolved before | paths |
|---|---|---|---|---|---|
| GHSA-p4f5-76q4-ffq7 (critical) | vite | >=8.3.0 <8.3.7 | >=8.3.7 | 8.3.3 | 14 via vitest / @vitejs/plugin-react |
| GHSA-37g9-w4hg-h9qr (high) | ws | >=8.0.0 <8.23.0 | >=8.23.0 | 8.22.0 | 7 via happy-dom |
| GHSA-rfgr-cjwv-66j6 (moderate) | semver | >=7.0.0 <7.8.6 | >=7.8.6 | 7.8.5 | 7 via typescript-eslint |
| GHSA-3924-r96c-gp9w (low) | minimatch | >=11.0.6 <=11.0.9 | >=11.0.10 | 11.0.9 | 33 via eslint / @typescript-eslint / @eslint/config-array |

## Triage decision — all four bumpable, NO allow-list entries

Every advisory has a published patch inside the parent's declared semver range
(measured off the registry 2026-12-16), so the card's option (a) applies to all
four; option (b) (dated reviewed-justification allowlist) is not needed
anywhere. NO silent suppression, NO wholesale audit-off. House pattern:
FIX-CI-SECURITY-CROSSSPAWN-001 (override inside the parent's range + dated
comment) and the vite bump b34538c9 (same-minor patch pin).

1. **vite** — DIRECT devDep of apps/desktop (`"vite": "8.3.3"` exact pin).
   Bumped to **8.3.8** (last 8.3.x; registry measured: latest tag 8.4.4, the
   8.3.x line ends at 8.3.8 — same-minor patch line is the conservative pick,
   precedent b34538c9). Every vite consumer declares a range 8.3.8 satisfies:
   @vitejs/plugin-react@6.1.1 peer `^8.0.0`; vitest@5.0.3 peer
   `^6.4.0 || ^7.0.0 || ^8.0.0`; @vitest/mocker@5.0.3 peer
   `^6.0.0 || ^7.0.0 || ^8.0.0`. MEASURED: the direct-dep bump deduped ALL 14
   paths to a single vite@8.3.8 resolution (pnpm why vite) — no override
   needed. Side effect measured in the lockfile diff: vite 8.3.8 moves its
   rolldown chain 1.2.12 → 1.2.19 (every platform binding + a new
   wasm32-wasi fallback + @emnapi/@napi-rs/@tybys transitives) and bumps
   postcss 8.5.28→8.5.35, nanoid 3.3.19→3.3.20, source-map-js 1.2.2→1.3.0 —
   all dev-only, all inside vite's declared ranges.
2. **ws** — transitive only, sole consumer happy-dom@21.0.4 (declares
   `ws ^8.21.0`; lockfile snapshots confirm happy-dom is the ONLY package
   listing ws). Override `ws: "^8.23.3"` — stays inside happy-dom's major,
   resolves 8.23.3 (registry latest; patched >=8.23.0). pnpm 12.8.1 auto-added
   `ws@8.23.3` to `minimumReleaseAgeExclude` in pnpm-workspace.yaml (the
   package is newer than the release-age window) — pnpm's own bookkeeping,
   same shape as the pre-existing eslint@10.12.0 exclusion; recorded here,
   not hand-edited.
3. **semver** — transitive only, single consumer
   @typescript-eslint/typescript-estree@8.71.0 (declares `semver ^7.7.3`;
   lockfile snapshots confirm it is the ONLY package listing semver — all 7
   audit paths bottom out there). SCOPED override
   `"@typescript-eslint/typescript-estree>semver": "^7.8.6"` — inside the
   declared range, resolves 7.8.6 (registry latest; patched >=7.8.6). Scoped
   rather than global so a future non-eslint semver consumer is not silently
   force-bumped (the cross-spawn lane's measured pitfall: a bare `>=` can
   resolve a major outside the parent's range).
4. **minimatch** — transitive via eslint@10.12.0 / @typescript-eslint /
   @eslint/config-array (declared `^10.2.x`). The PRE-EXISTING global override
   `>=11.0.1` already forces the whole graph onto the 11.x line and CI lint
   has been green on it for weeks (measured reality — the repo's own standing
   decision). Floor raised `>=11.0.1` → `>=11.0.10` (patched >=11.0.10;
   resolves 11.0.13), same mechanism, dated review comment added in place.

## Gates (web job scope — a lockfile change touches every JS project)

The CI `web` job runs: `pnpm install --frozen-lockfile`, `pnpm fmt:check`,
`pnpm lint`, `pnpm typecheck`, `pnpm test`, `pnpm build`. All five ran
locally at the fix tree; results + exit codes in gates.log and web-*.log.

- pnpm audit → "No known vulnerabilities found", exit 0 (was exit 1, 4 vulns)
- pnpm audit --audit-level=high → exit 0 (the CI step itself; was exit 1)
- pnpm install --frozen-lockfile → exit 0 (CI parity step)
- single patched resolutions verified: vite@8.3.8, ws@8.23.3, semver@7.8.6,
  minimatch@11.0.13 (why-resolutions.log)
- latent security-job steps verified locally at the fix tree:
  `cargo audit --deny warnings` exit 0 (572 crate deps, advisory-db 1654,
  allow-list untouched); `python3 tools/sbom.py` exit 0 (789 components,
  CycloneDX 1.5)
- CI acceptance: the run at the fix commit must show the security job GREEN
  end-to-end (JS audit + the newly-executing Rust audit + SBOM + upload),
  with per-job attribution banked in gates.log; then the final-tree run
  confirms zero new reds vs the recorded pre-existing state.

## Out of scope (untouched by design)

- .cargo/audit.toml — Rust side measured clean; no id added/removed/relaxed.
- ci.yml step order / gate semantics — nothing reordered, relaxed or skipped.
- Pack audio/manifest, engine crates, publish surfaces, catalog pins.
- Direct pins of vitest / @vitejs/plugin-react / happy-dom / typescript-eslint
  / eslint / prettier / @eslint/js — not advised; minimal-diff doctrine.

## Evidence map

state/evidence/FIX-CI-JS-DEPENDENCY-AUDIT-001/:
- audit-before-local.log — failing reproduction at c01a5595 (both modes)
- ci-step-log-49977270933.txt — the security job's full step log, verbatim
- why-resolutions.log — post-fix single patched resolutions (pnpm why)
- web-fmt-check.log / web-lint.log / web-typecheck.log / web-test.log /
  web-build.log — the five web-job steps at the fix tree
- latent-steps.log — cargo audit + sbom.py local verification
- gates.log — narrative, gate table, CI run attribution