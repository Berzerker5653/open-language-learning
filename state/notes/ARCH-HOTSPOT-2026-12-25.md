# ARCH-HOTSPOT-2026-12-25

Architecture hygiene scan (planner step 4c). Board card `t_b738b9a5`, lane
`lts`, worker profile `default`. Card-first ceremony owned by the worker;
base `cc9ae40a`.

## Contract (worker-executed at base cc9ae40a)

Scan first, decide second, per the card body. All pre-decision measurements
banked in `state/evidence/ARCH-HOTSPOT-2026-12-25/` BEFORE any code edit:
`churn-scan.txt` (14-day ranking), `guard-shapes.txt` (the committed
2026-12-21 classifier re-run verbatim), `write_commands_sites.txt` (the
chosen fold's block census + sha256 of each copy).

1. Churn re-scan: closed-ladder hot files (App.tsx 20, lib.rs 19) skipped by
   lane ownership (SPLIT-RUST-LIBRS-001 / APP-SPLIT-003), pack jsonl treated
   as data — unchanged conventions from the 12-21/12-23/12-24 passes.
2. Guard re-measure (the card's standing FIRST step): the 2026-12-21
   classifier run verbatim at tip. The LEAVE-IT adjudication is NOT
   re-opened regardless of the result; the bank records drift vs the 12-21 /
   12-23 / 12-24 banks. Expected shape: TOTAL stable, line numbers drift
   with merged lanes.
3. Hotspot choice: the card's banked candidate (the repeated nullable-invoke
   guard) was adjudicated LEAVE-IT by ARCH-HOTSPOT-2026-12-21 (t_b0dc2da2)
   and re-affirmed by the 12-23 and 12-24 drift checks — a DIFFERENT hotspot
   is required by the card. The two families banked unfixed by 12-23 and
   re-banked by 12-24 are the candidates; re-measure both live at tip:
   - (a) `WRITE_COMMANDS` const — byte-exact in
     `journeys/free-speaking.journey.tsx` + `journeys/free-writing.journey.tsx`
     only (census: 2 declaring files tree-wide).
   - (b) `childNodes` + `collectButtons` React-tree helpers — identical
     modulo indentation between `onboarding.test.tsx` and `home.test.tsx`.
4. DECISION (recorded at measurement, before any edit): fold (a) —
   `WRITE_COMMANDS`. Rationale: it is the strictly safer of the two (the
   12-23 pass ranked it first; byte-exact equality makes a verbatim-move
   proof trivial and the transform set degenerate). (b) stays banked with
   its re-measurement for a future card — one fold per card is the ceiling.

## The fold (design)

`WRITE_COMMANDS` moves VERBATIM out of both journey files into
`apps/desktop/src/journeys/harness.tsx` as `export const WRITE_COMMANDS`
(the journeys already import the harness; harness.tsx is the established
home for shared journey fixtures/helpers). Declared transform set, exhausts
the diff:

- the `const` line gains the `export ` prefix;
- the two per-file 2-line doc comments (which differ only in the named
  flow) collapse into one generalized doc comment above the export
  ("free-practice flows may not invoke ANY of them"); the per-file comments
  are declaration-site prose, not executable code, and are excluded from the
  byte-identity comparison (the block compared is
  `const WRITE_COMMANDS = [` through `];`).

Each journey keeps its existing `from "./harness"` import line with
`WRITE_COMMANDS` added to the named imports; the local const block is
removed. Zero behavior change; zero test-assertion edits; the denylist
usage sites (2 per file: `WRITE_COMMANDS.includes(c.cmd)`) are untouched.

## Proof

Committed `verify_write_commands_fold.py <base-sha>`: (a) the block in tip
harness.tsx (minus the `export ` prefix) is byte-identical to the block
extracted from `git show <base>:<journey>` for BOTH journeys; (b) zero
residual `const WRITE_COMMANDS` declarations at tip outside harness.tsx;
(c) both journeys import the symbol from `./harness` and each still carries
its 2 usage sites. Negative control: mutating one entry in a scratch copy of
the harness block reddens (a).

## Gates (LANE tier FE only — no Rust touched)

Base-tree gates launched on the untouched tree BEFORE the first edit:
`tsc --noEmit` + full desktop `vitest run` with before counts. Post-fix:
tsc 0, vitest with IDENTICAL before/after file+test counts,
`eslint --max-warnings 0` + `prettier --check` on the three touched files.
`python3 tools/validate_handoff.py --require-explicit-ledger-records` green.

## Residuals carried (filed, not acted)

- (b) `childNodes` + `collectButtons` test-helper pair, re-measured at this
  tip: `onboarding.test.tsx:62-80` (top level, 625 chars exact span) vs
  `home.test.tsx:353-371` (nested in a describe, 661 chars exact span),
  identical after per-line strip of indentation and blank lines. Fold = a
  shared test-utils module (they are not journey-only, so harness.tsx is the
  wrong home for them). Left for a future card: one fold per card.

## Close record

Card-first `6b4d8d6d` (before any code edit; pre-decision banks churn-scan /
guard-shapes / write_commands_sites committed inside it so the BEFORE-any-edit
claim is auditable in git), code `f0b4ecfe` (3 files +29/-40, zero test-assertion
edits), evidence + ledger close in this close commit. Base `cc9ae40a`.

- Guard re-measure done FIRST per card: TOTAL 29 unchanged; per-site shape
  census 24/3/1/1 identical to the 12-21/12-23 banks; whole-file sha differs
  only by line-number drift attributed to 92c40b47/18da5f2c/6d952535 (App.tsx)
  + c7387f18 (onboarding-slice). LEAVE-IT reaffirmed, not re-opened.
- Fold: the byte-exact (both copies sha256 `a7b05b1a5e65163e…`) WRITE_COMMANDS
  pair moved verbatim into `journeys/harness.tsx` as `export const`; declared
  transform set (export prefix + one generalized doc comment) exhausts the
  diff; the 4 usage sites untouched.
- Proof: `verify_write_commands_fold.py cc9ae40a` exit 0 (tip block
  byte-identical to BOTH base copies; exactly one declaration tree-wide in
  harness.tsx; both imports + 2 usage sites each) + negative control reddens.
  The proof script's first run had 2 probe-side FAILs (git grep `[` treated as
  a regex class; one-line import probe vs prettier's wrapped import) —
  probe-detection fixes only, zero product code between runs; disclosed in
  gates.log S4.
- Gates LANE tier FE: base-green before edit (tsc 0, vitest 91 files/796
  tests); post-fix tsc 0, vitest 91/796 IDENTICAL, eslint --max-warnings 0 0,
  prettier --check clean. gates.log S5.
- The `childNodes`/`collectButtons` helper pair stays banked with its
  re-measurement (exact spans in S3; the contract body's first-extraction
  figures were refined at close — recorded there, not papered over).
- Pure test-harness product-code lane: no sim entry.
