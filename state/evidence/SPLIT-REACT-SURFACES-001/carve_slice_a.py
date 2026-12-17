#!/usr/bin/env python3
"""SPLIT-REACT-SURFACES-001 slice 001A carve: home.tsx -> path-view.tsx + goal-map.tsx.

Pure move per state/notes/SPLIT-REACT-SURFACES-001.md phase 1. The script
extracts the measured carve ranges from the BASE home.tsx (git show <sha>) —
never hand-transcribed — and writes the three files. Boundary assertions fail
loudly if the tree drifted from the measured base.

Usage: python3 carve_slice_a.py [base_sha]   (default 8e0f4201)
Run from anywhere; paths resolve from this file's repo location.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))  # state/evidence/<CARD>/ -> repo root
SRC = os.path.join(REPO, "apps", "desktop", "src")

base_sha = sys.argv[1] if len(sys.argv) > 1 else "8e0f4201"
base = subprocess.run(
    ["git", "show", f"{base_sha}:apps/desktop/src/home.tsx"],
    capture_output=True, text=True, cwd=REPO, check=True,
).stdout
lines = base.split("\n")

# --- boundary assertions (measured at base; 1-indexed line numbers) ---
def L(n):  # 1-indexed content line
    return lines[n - 1]

assert L(1).startswith("/**"), "doc comment start"
assert L(9) == "", "line 9 blank"
assert 'from "react"' in L(10), "line 10 react import"
assert "PackText" in L(11), "line 11 PackText import"
assert "DimProgress" in L(12), "line 12 DimProgress import"
assert "EmptyState" in L(13), "line 13 EmptyState import"
assert L(14) == "export interface PlannedItem {", "line 14 core start"
assert L(810) == "}", "line 810 ProgressView close"
assert L(811) == "", "line 812 predecessor blank"
assert L(812) == "export interface GoalDimension {", "line 812 goal cluster start"
assert L(924) == "}", "line 924 bandHeader close"
assert L(925) == "", "line 925 blank"
assert L(926) == "/**", "line 926 UnitPathNode doc"
assert L(1860) == "}", "line 1860 PathView close"
assert L(1861) == "", "line 1861 blank"
assert L(1862) == "/**", "line 1862 GoalMap doc"
assert L(1867) == "export function GoalMap({ goals }: { goals: GoalCard[] }) {", "line 1867 GoalMap"
assert L(2026) == "}", "line 2026 GoalBandList close (EOF)"
assert lines[2026] == "", "trailing newline"


def seg(a, b):  # 1-indexed inclusive -> text without trailing newline
    return "\n".join(lines[a - 1 : b])


# --- goal-map.tsx: 812-924 + 1862-2026, two module-boundary export keywords ---
goal_body = seg(812, 924) + "\n\n" + seg(1862, 2026)
old_state = "\nconst STATE_LABELS: Record<string, string> = {"
new_state = "\nexport const STATE_LABELS: Record<string, string> = {"
assert goal_body.count(old_state) == 1, "STATE_LABELS declaration unique"
goal_body = goal_body.replace(old_state, new_state)
old_band = "\nconst BAND_HEADERS: Record<"
new_band = "\nexport const BAND_HEADERS: Record<"
assert goal_body.count(old_band) == 1, "BAND_HEADERS declaration unique"
goal_body = goal_body.replace(old_band, new_band)

goal_header = (
    "/**\n"
    " * The pack's goal map (K-40/K-47 family): goal/band/dimension wire types,\n"
    " * the band header glossary and the GoalMap view. Carved out of home.tsx by\n"
    " * SPLIT-REACT-SURFACES-001 phase 1 (review §5): zero behavior change — same\n"
    " * code, same semantics, relocated; home.tsx re-exports every previously\n"
    " * exported symbol. modalityLabel is imported from ./home — a hoisted\n"
    " * function declaration, so the home/goal-map cycle is evaluation-safe.\n"
    " */\n"
    'import { DimProgress } from "./dim-progress";\n'
    'import { modalityLabel } from "./home";\n'
    "\n"
)
goal_map_text = goal_header + goal_body + "\n"

# --- path-view.tsx: 926-1860 contiguous ---
path_header = (
    "/**\n"
    " * The Today tab's unit path (PATH-VIEW-001 family): node wire type, section\n"
    " * grouping, geometry, glyphs and the PathView component. Carved out of\n"
    " * home.tsx by SPLIT-REACT-SURFACES-001 phase 1 (review §5): zero behavior\n"
    " * change — same code, same semantics, relocated; home.tsx re-exports every\n"
    " * previously exported symbol (the app/primitives compatibility pattern).\n"
    " */\n"
    'import { useEffect, useRef, useState, type CSSProperties } from "react";\n'
    'import { BAND_HEADERS, bandHeader } from "./goal-map";\n'
    "\n"
)
path_view_text = path_header + seg(926, 1860) + "\n"

# --- home.tsx: doc 1-8 + edited imports + re-exports + core 14-810 ---
home_head = (
    seg(1, 8)
    + "\n"
    + "\n"
    + 'import { PackText } from "@openlang/ui";\n'
    + 'import { EmptyState } from "./empty-state";\n'
    + 'import { bandHeader, STATE_LABELS, type GoalCard } from "./goal-map";\n'
    + "import {\n"
    + "  offerLabel,\n"
    + "  PathView,\n"
    + "  type CapstoneResult,\n"
    + "  type NextOffer,\n"
    + "  type UnitPathNode,\n"
    + '} from "./path-view";\n'
    + "\n"
    + "/**\n"
    + " * SPLIT-REACT-SURFACES-001 phase 1 (review §5): the path-view and\n"
    + " * goal-map concepts moved to ./path-view and ./goal-map; these\n"
    + " * re-exports keep every existing `./home` import site unchanged (the\n"
    + " * app/primitives compatibility pattern — the moved bodies are\n"
    + " * byte-identical; proof runner in state/evidence/SPLIT-REACT-SURFACES-001/).\n"
    + " */\n"
    + 'export { bandHeader, GoalMap } from "./goal-map";\n'
    + 'export type { GoalCard, GoalDimension, GoalPrereq } from "./goal-map";\n'
    + "export {\n"
    + "  PATH_FUTURE_WINDOW,\n"
    + "  PATH_KIND_NAMES,\n"
    + "  PATH_ROW_PITCH_PX,\n"
    + "  PATH_SWAY_AMP_PX,\n"
    + "  PathView,\n"
    + "  offerLabel,\n"
    + "  pathNodeState,\n"
    + "  pathSections,\n"
    + "  pathSway,\n"
    + "  pathTailCutoff,\n"
    + "  pathTypedLetterGlyph,\n"
    + '} from "./path-view";\n'
    + 'export type { CapstoneResult, NextOffer, UnitPathNode } from "./path-view";\n'
    + "\n"
)
home_text = home_head + seg(14, 810) + "\n"

for name, text in (
    ("goal-map.tsx", goal_map_text),
    ("path-view.tsx", path_view_text),
    ("home.tsx", home_text),
):
    out = os.path.join(SRC, name)
    with open(out, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"wrote {name}: {text.count(chr(10))} lines (base home.tsx: {len(lines) - 1})")

print("carve done — run gates per state/notes/SPLIT-REACT-SURFACES-001.md")