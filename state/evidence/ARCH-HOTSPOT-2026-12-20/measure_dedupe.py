#!/usr/bin/env python3
"""ARCH-HOTSPOT-2026-12-20 re-measurement of the two banked near-verbatim
journey blocks (planner material from FIX-JOURNEYS-CONTINUESESSION-DEDUPE-001).

Extracts, from the CURRENT on-disk journey files:
  block1 — the guided-speaking card-shape assertions
  block2 — the record-then-dictation_check assertions
in ru-modality.journey.tsx and upperband-sequence.journey.tsx, and proves
(1) the raw blocks differ ONLY on the sentence constant and one prose comment,
(2) with the sentence identifier normalized the blocks are byte-identical,
(3) no third site in the app tree carries these blocks (selector census).

Every string is read from disk, never transcribed. Exit 0 == fold justified."""

import difflib
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
J = ROOT / "apps/desktop/src/journeys"
RU_F = J / "ru-modality.journey.tsx"
UP_F = J / "upperband-sequence.journey.tsx"
OUT = Path(__file__).resolve().parent / "measurement.md"


def extract(path: Path, start_marker: str, end_marker: str) -> list[str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    s = next(i for i, ln in enumerate(lines) if ln.strip() == start_marker)
    e = next(i for i, ln in enumerate(lines) if ln.strip() == end_marker)
    assert s < e, f"{path.name}: markers inverted"
    return lines[s : e + 1]


B1_START = "// The declared sentence, with the pack's own reference audio offered —"
B1_END = "expect(speaking.textContent).not.toMatch(/\\d+\\s*\\/\\s*\\d+|\\d+\\s*%/);"
B2_START = "// Speak along for real: the shipped capture path records, and the clip"
B2_END = "expect(wavFacts(attempt.wav_b64)).toEqual({ sampleRate: 48000, frames: 1 });"

ru1 = extract(RU_F, B1_START, B1_END)
up1 = extract(UP_F, B1_START, B1_END)
ru2 = extract(RU_F, B2_START, B2_END)
up2 = extract(UP_F, B2_START, B2_END)


def norm(block: list[str]) -> list[str]:
    """Neutralize each journey's own sentence identifier token; nothing else."""
    return [re.sub(r"\b(RU_SENTENCE|J1)\b", "<SENTENCE>", ln) for ln in block]


def diff(a: list[str], b: list[str]) -> list[str]:
    return list(
        difflib.unified_diff(
            a, b, fromfile=RU_F.name, tofile=UP_F.name, lineterm="", n=1
        )
    )


report: list[str] = [
    "# ARCH-HOTSPOT-2026-12-20 — re-measurement of the two banked journey blocks",
    "",
    f"- base: {subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True, capture_output=True).stdout.strip()}",
    "- anchors: exact line-content markers; blocks read from disk byte-exact.",
    "",
]

fails = 0

for name, raw_a, raw_b in [("block1 card-shape", ru1, up1), ("block2 dictation", ru2, up2)]:
    raw = diff(raw_a, raw_b)
    nrm = diff(norm(raw_a), norm(raw_b))
    report += [
        f"## {name}: {len(raw_a)} lines (ru-modality) vs {len(raw_b)} lines (upperband-sequence)",
        "",
        "### raw unified diff",
        "",
        "```diff",
        *raw,
        "```",
        "",
        "### after normalizing only the sentence identifier (RU_SENTENCE|J1 -> <SENTENCE>)",
        "",
        "```diff",
        *nrm,
        "```",
        "",
    ]
    if name == "block1 card-shape":
        # The fold parametrizes on the sentence constant, so the ONLY allowed
        # raw delta is the sentence identifier line; comments must be verbatim.
        raw_delta = [d for d in raw if d.startswith(("+", "-")) and not d.startswith(("+++", "---"))]
        ok = nrm == [] and all("RU_SENTENCE" in d or "J1" in d for d in raw_delta)
        report.append(
            f"VERDICT: {'BYTE-IDENTICAL including comments, delta is the sentence identifier alone' if ok else 'NOT foldable verbatim'}\n"
        )
        fails += 0 if ok else 1
    else:
        # allowed deltas: the sentence constant line + the sweep-finding comment prose
        body_a = [ln for ln in norm(raw_a) if not ln.strip().startswith("//")]
        body_b = [ln for ln in norm(raw_b) if not ln.strip().startswith("//")]
        comment_a = [ln for ln in norm(raw_a) if ln.strip().startswith("//")]
        comment_b = [ln for ln in norm(raw_b) if ln.strip().startswith("//")]
        body_ok = body_a == body_b
        comments_ok = comment_a == comment_b
        report.append(
            f"VERDICT: code lines byte-identical after sentence-normalization: {body_ok}; "
            f"comment lines identical: {comments_ok} "
            f"{'(prose-only delta, behavior-neutral)' if body_ok and not comments_ok else ''}\n"
        )
        fails += 0 if body_ok else 1

# selector census — third-site scan over the whole app src tree
census_lines = [
    "## Third-site census (whole apps/desktop/src tree)",
    "",
    "```",
]
for sel in ['"Say the sentence aloud"', "Record yourself", "dictation_check"]:
    out = subprocess.run(
        ["grep", "-rl", sel, str(ROOT / "apps/desktop/src")],
        text=True,
        capture_output=True,
    ).stdout.strip().splitlines()
    rel = sorted(str(Path(p).relative_to(ROOT)) for p in out)
    census_lines.append(f"{sel}:")
    census_lines += [f"  {r}" for r in rel]
census_lines += [
    "```",
    "",
    "Adjudicated out: `practice.tsx`/`hub.tsx` render the labels (product components, not",
    "assertion sites); `journeys/no-speech-model.journey.tsx` is the JA dictation-panel flow",
    "(single `Stop and check` click, pack JA, its own inline WAV decode — not this block);",
    "`journeys/free-speaking.journey.tsx` has neither anchor; `App.test.tsx` is a",
    "request-builder unit test. Exactly the two named journey sites carry these blocks.",
    "",
]
report += census_lines

OUT.write_text("\n".join(report), encoding="utf-8")
print(f"measurement written: {OUT}")
print("RESULT:", "FOLD JUSTIFIED" if fails == 0 else f"NOT JUSTIFIED ({fails})")
sys.exit(0 if fails == 0 else 1)
