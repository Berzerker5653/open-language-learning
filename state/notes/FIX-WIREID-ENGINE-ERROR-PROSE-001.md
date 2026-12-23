# FIX-WIREID-ENGINE-ERROR-PROSE-001 — id-bearing engine messages reach learner failure copy

Banked candidate OBS-3 from the APPROVED review REVIEW-UX-WIREID-PACK-BANNERS-001
(board `t_707173ed`, closed 2026-12-23, `state/evidence/REVIEW-UX-WIREID-PACK-BANNERS-001/`).
Board `t_ed201403`.

## Premise (measured at base `b4eda18d` — the card body was the hypothesis)

The reviewer's census re-derived independently at this base with a repo-wide scan
of `not installed` error-string literals across all crates: **exactly 6 sites**,
none added, none moved — the banked list is complete:

| # | site | fn | message today | learner-facing? |
|---|------|----|---------------|-----------------|
| 1 | `apps/desktop/src-tauri/src/lib.rs:486` | `progression_items` | `format!("pack {pack_id} not installed")` | **yes** — `?`-propagates through `build_plan` (1368) into the plan commands (`current_plan` 2132 etc.) → home/hub failure copy |
| 2 | `apps/desktop/src-tauri/src/lib.rs:908` | `add_new_item_candidates` | `format!("pack {pack_id} not installed")` | **yes** — same path; unreachable before site 1 fires (progression_items runs first), same defect class |
| 3 | `apps/desktop/src-tauri/src/lib.rs:1681` | `build_plan_view` | `format!("pack {pack_id} not installed")` | **no** — the `Result` is consumed by a `let Ok(…) else { continue }`; the string NEVER surfaces anywhere (dead copy) |
| 4 | `apps/desktop/src-tauri/src/explain_pack.rs:81` | `explain_pack_content_at` | `format!("pack {pack_id} is not installed")` | **no** — the ONLY frontend caller (`apps/desktop/src/app/explain-wiring.ts` `runPackExplain`) swallows every rejection into the AI-path fallthrough; the string never renders |
| 5 | `apps/desktop/src-tauri/src/scenarios.rs:224` | `runtime_for` | `format!("pack {pack_id} not installed")` | **yes** — `scenario_list`/`scenario_start`/`scenario_attempt` (8402-8431) propagate to the hub/scenario surfaces |
| 6 | `apps/desktop/src-tauri/src/scenarios.rs:774` | `list_at` | `format!("pack {pack_id} not installed")` | **yes** — same command list |

Frontend half of the premise also re-measured: `apps/desktop/src/app/primitives.ts`
maps ONLY exact tokens (`PACK_ABSENCE_TOKENS = ["no active language pack"]`) and
strips `ENGINE_COMMAND_NOISE` (`^[a-z][a-z0-9]*(-[a-z0-9]+)+ failed: `). A message
with the id embedded matches neither → reaches learner failure copy verbatim.
The whole-test-tree sweep for pins on the OLD id-bearing strings (`pack <id> not
installed` / `pack <id> is not installed` across `apps/desktop/src/**` incl.
journeys, and `apps/desktop/src-tauri/src/**/*.rs`): ZERO pins — every existing
pin uses the bare canonical token (`error-message.test.ts:62`, `App.test.tsx:110`,
`speech-readiness.test.tsx:19/35`, `journeys/harness.tsx` ×4, `path-view.test.tsx:699/703`).

## Strategy decision — (a), converge onto the existing canonical token

`apps/desktop/src-tauri/src/ctx.rs` (REFACTOR-RUST-INFRA-001 S5) already defines
**the** id-free token for this exact condition: `pub const PACK_NOT_INSTALLED:
&str = "pack not installed"`, documented as a byte-identical pin the TS side
branches on, and already used at 40+ preamble sites (`ok_or(PACK_NOT_INSTALLED)`),
including `scenarios.rs:1219`. The 6 census sites are stragglers predating that
convergence.

Chosen strategy: **replace all 6 id-bearing `format!` messages with the canonical
`ctx::PACK_NOT_INSTALLED` token** (engine-side fix only).

Why (a) over (b): the raw id adds nothing for the learner (site 1/2/5/6 copy is
identical for every pack; the id was never mapped to a display name and the
packs are opaque reverse-DNS ids like `org.openlanguage.ja-jp.reference`). It
matches the engine's existing doctrine (ctx.rs preamble owns this error) and
makes the frontend's already-pinned token handling actually see these messages.
A frontend id-shaped-rewrite rule (b) would re-teach in TS a pattern the Rust
side already fixed at the source and would sit next to, not instead of, the
canonical token.

Sites 3/4 are classified developer-only by the census but are converted anyway:
same defect class in the same file as sites that do surface, zero cost, and it
keeps the "engine never embeds a wire id in a `not installed` message" invariant
scannable by one grep. Their classification is banked in `gates.log`.

**Frontend untouched**: `primitives.ts` is NOT modified. The exact-token mapper
and the FIX-ERROR-TEXT-HOME-002 F-1 strip order are pinned invariants; this
card adds no mapper behavior, so no vitest pins change (verified by the sweep
above + the untouched vitest gate). `errorMessage(…, "context")` now yields
context-prefixed copy like `"Could not record the section review: pack not
installed"` — copy already pinned that exact shape (`path-view.test.tsx:703`).

## Implementation contract

- lib.rs 486, 908, 1681: `.ok_or_else(|| format!(…))` → `.ok_or(PACK_NOT_INSTALLED)`
  (lib.rs already imports it, line 15).
- explain_pack.rs 81: `Err(format!(…))` → `Err(PACK_NOT_INSTALLED.to_string())`
  + `use crate::ctx::PACK_NOT_INSTALLED;`.
- scenarios.rs 224, 774: → `.ok_or(PACK_NOT_INSTALLED)?` (already imported, line 12).
- New Rust pins (module-path filter `not_installed_without_the_pack_id`):
  - lib.rs tests: `plan_surface_reports_pack_not_installed_without_the_pack_id`
    — profile + `set_active_pack` to a sentinel id with no packs dir →
    `build_plan` Err == canonical token AND `!err.contains(sentinel-id)`.
  - explain_pack.rs tests: `pack_explain_reports_pack_not_installed_without_the_pack_id`.
  - scenarios.rs tests: `scenario_surfaces_report_pack_not_installed_without_the_pack_id`
    — `runtime_for` (site 5) and `list_at` (site 6) both.
  These fail (compile-clean, assertion-red) at the id-bearing strings: red-proof
  banked in gates.log.

## LANE gates (full un-piped logs → `state/evidence/FIX-WIREID-ENGINE-ERROR-PROSE-001/`)

`cargo fmt --all --check` · `cargo test -p lts-desktop not_installed_without_the_pack_id`
(verify run names include the three new tests) · `cargo clippy -p lts-desktop
--all-targets -- -D warnings` · `npx tsc --noEmit` · `npx vitest run` (desktop) ·
`python3 tools/audit_learner_copy.py` · `python3 tools/validate_handoff.py
--require-explicit-ledger-records`.

## Ledger

ROADMAP entry (M8, P3, required_for_desktop_1_0 false, paired into
`execution_scope.optional_tasks`) + task-state record + KANBAN row + this note,
ALL in the card-first ceremony commit, BEFORE the first code commit.
