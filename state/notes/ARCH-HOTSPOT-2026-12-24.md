# ARCH-HOTSPOT-2026-12-24

Architecture hygiene scan (planner step 4c). Board card `t_0c2ff9e5`, lane
`lts`, worker profile `default`. Card-first ceremony owned by the worker.

## Contract (worker-executed at base 93a4abb6)

Scan first, decide second, per the card body. All pre-decision measurements
banked in `state/evidence/ARCH-HOTSPOT-2026-12-24/` BEFORE any code edit:
`churn-scan.txt` (14-day ranking), `guard-shapes-before.txt` (via the copied
`classify_guard_shapes.py`), `dup_probe_before.txt` (the committed 2026-12-23
`dup_probe.py` re-run verbatim), `modality-census-before.txt` (occurrence
counts + file:line for the chosen fold's closure).

1. Churn re-scan: closed-ladder hot files (lib.rs 19, App.tsx 18) skipped by
   lane ownership (SPLIT-RUST-LIBRS-001 / APP-SPLIT-003), split modules and
   pack jsonl skipped per the 12-21/12-23 conventions.
2. Guard re-measure (the card's FIRST step): the 2026-12-21 classifier run
   verbatim at tip. The LEAVE-IT adjudication is NOT re-opened regardless of
   the result; the bank records drift vs the 12-21 and 12-23 banks.
3. Hotspot choice: the 2026-12-23 review's OBS-3 confirmed the three banked
   findings (WRITE_COMMANDS pair, tree-walk helper pair, goal-map import
   cycle) have NO open board cards. The cycle is the only entanglement-class
   finding, re-proven live at tip: exactly 1 mutual pair + 1 SCC
   (goal-map <-> home <-> path-view), sole reverse edge
   `goal-map.tsx:10 import { modalityLabel } from "./home"`. FIX IT (small
   diff, the card's primary option).

## Measured deviation from the banked disentangle recipe (drives the design)

The 2026-12-23 note's recipe ("move modalityLabel into goal-map.tsx")
measured WRONG at its own base in two ways, both re-verified at tip:

- `modalityLabel` is NOT consumed only by goal-map — home.tsx uses it at
  :778 and :851 (the note's census only counted IMPORTERS).
- `MODALITY_LABELS` (the table behind `modalityLabel`) SPREADS
  `RUNNABLE_MODALITIES` (home.tsx:171), an exported const with three external
  consumers (App.tsx:31/:455, app/home-wiring.ts:16/:64). Moving the closure
  INTO goal-map would force goal-map to import RUNNABLE_MODALITIES from home
  (cycle unbroken) or move an App-level verb contract into the goal-map view
  module (worse coupling, bigger semantic decision than this card).

Therefore: the closure (`RUNNABLE_MODALITIES` + `MODALITY_LABELS` +
`modalityLabel`, home.tsx 171-204) moves as a PROVEN PURE MOVE into a new
dedicated leaf module `apps/desktop/src/modality-labels.ts` (zero imports of
its own). `home.tsx` imports it internally and adds one line to its existing
compatibility re-export block, so every external `./home` import site stays
unchanged (the SPLIT-REACT-SURFACES-001 "keep every existing ./home import
site unchanged" pattern). `goal-map.tsx` imports `modalityLabel` from the
leaf module; its header comment (which documents the old cycle as
"evaluation-safe") is re-pinned to the new acyclic reality. Result: zero
mutual pairs, zero SCCs, edges home -> {modality-labels, goal-map,
path-view}, goal-map -> {modality-labels}, path-view -> goal-map.

## Execution

- Lane-tier FE gates only: tsc, vitest (apps/desktop), eslint --max-warnings 0
  + prettier --check on touched files. Base gates launched on the untouched
  tree BEFORE the first edit.
- Committed proof `verify_disentangle.py <base-sha>`: (a) the three moved
  bodies in modality-labels.ts are byte-identical to the base home.tsx blob
  (modulo nothing — same indentation, both top-level); (b) home.tsx and
  goal-map.tsx carry zero residual definition/old-import; (c) the relative
  import graph has 0 mutual pairs + 0 SCCs >= 2. Negative control: re-adding
  the old `./home` import to a scratch copy of goal-map reddens (c).
- Small-diff budget (12-23 fold is the ceiling): 2 edits + 1 new module,
  zero behavior change, zero test edits.
- The two remaining banked families stay banked (card ceiling = one fold).
- Pure product-code lane -> no sim entry.

## Close record

- Card-first `1127332f`, code `faa2950e` (3 files +60/-45, zero test edits),
  evidence + ledger close in the close commit. Base `93a4abb6`.
- All acceptance bullets executed as written; the deviation bullet (S3 of
  gates.log) is the measured infeasibility of the banked goal-map-host
  recipe. The two remaining banked families stay banked, unfixed.
- Gates: see `state/evidence/ARCH-HOTSPOT-2026-12-24/gates.log` S4-S5.

