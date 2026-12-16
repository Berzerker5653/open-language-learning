#!/usr/bin/env python3
"""FIX-TOUCH-HOVER-LATCH-001 acceptance greps (program review 2026-12-15 §6).

Two machine gates over packages/ui/src/styles.css:
  1. zero :hover occurrences OUTSIDE an @media (hover: hover) guard —
     computed on a copy with /* ... */ comments stripped, so prose in
     annotations cannot false-green or false-red the count.
  2. zero hardcoded-hex strokes inside data:image/svg URIs (%23 = url-encoded
     '#'), which is the shape the two converted chevrons used to take.

Exit 0 = both gates green. Keep beside gates.log so the claim stays
re-runnable after this session.
"""
import re
import sys

css = open("packages/ui/src/styles.css", encoding="utf-8").read()
stripped = re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group(0)), css, flags=re.S)
lines = stripped.split("\n")

# locate every @media (hover: hover) block span (brace matching)
guarded = [False] * len(lines)
for i, ln in enumerate(lines):
    if re.match(r"\s*@media\s*\(\s*hover:\s*hover\s*\)\s*\{", ln):
        depth, j = 0, i
        while j < len(lines):
            depth += lines[j].count("{") - lines[j].count("}")
            for k in range(i, j + 1):
                guarded[k] = True
            if depth <= 0:
                break
            j += 1

unguarded = [
    (n + 1, ln.strip())
    for n, ln in enumerate(lines)
    if ":hover" in ln and not guarded[n] and not ln.strip().startswith("@media")
]
hexuri = [
    (n + 1, ln.strip()[:100])
    for n, ln in enumerate(lines)
    if "data:image/svg" in ln and "%23" in ln
]

for n, t in unguarded:
    print(f"UNGUARDED :hover  {n}: {t}")
for n, t in hexuri:
    print(f"HEX-STROKE data-URI  {n}: {t}")
print(f"unguarded :hover lines: {len(unguarded)}")
print(f"hex-stroke data-URI lines: {len(hexuri)}")
sys.exit(0 if not unguarded and not hexuri else 1)
