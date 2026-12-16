// TRIPWIRE PROOF FIXTURE — NOT a harness. Vacuous-green detector test for
// scripts/capture-tripwire.sh: exits 0 having executed zero checks.
//
// Used by CHORE-CAPTURE-CI-TRIPWIRE-001 (board t_845149ce) on 2026-12-15:
// this replaced scripts/path-pin-consistency-capture.mjs INSIDE the
// tripwire's own state worktree (~/.local/state/lts-capture-tripwire/worktree,
// LTS_TRIPWIRE_SYNC=0 — never the repo checkout, and the runner now
// hard-resets that worktree on every scheduled run so a fixture cannot leak),
// and the runner's report for run 2026-12-15_190509 read:
//
//   exit `0`, checks `0` (PASS `0` / FAIL `0`), floor `10` → **FAIL(vacuous: 0 checks < floor 10)**
//   | scripts/path-pin-consistency-capture.mjs | 0 | 0 | 0 | 0 | 10 | FAIL(vacuous: 0 checks < floor 10) |
//
// i.e. a harness that "passes" while testing nothing is a RED run, not a green one.
import { mkdirSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
const OUT = resolve(process.env.OUT_DIR ?? ".");
writeFileSync(
  resolve(OUT, "result.json"),
  JSON.stringify({ viewport: "390x844", checks: [], failures: 0, error: null }, null, 2) + "\n",
);
console.log("vacuous fixture: 0 checks executed, exiting 0");
process.exit(0);
