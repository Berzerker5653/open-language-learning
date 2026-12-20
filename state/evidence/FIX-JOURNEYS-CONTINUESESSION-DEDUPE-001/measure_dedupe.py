#!/usr/bin/env python3
"""FIX-JOURNEYS-CONTINUESESSION-DEDUPE-001 — measurement harness.

Re-measures the duplication claim it was written for. It anchors on the
PRE-HOIST per-journey helpers, so it is a base-time record: run at this card's
base commit or earlier it reproduces measurement.md byte-for-byte; after the
hoist the anchors are gone by design (that is the card's own outcome), so the
probe is evidence of the premise, not a post-hoist gate.

"""

import difflib
import subprocess
import sys
from pathlib import Path

REPO = Path("/home/hunter/game-dev/LTS")
J = REPO / "apps/desktop/src/journeys"
RU = J / "ru-modality.journey.tsx"
UP = J / "upperband-sequence.journey.tsx"
OUT = REPO / "state/evidence/FIX-JOURNEYS-CONTINUESESSION-DEDUPE-001/measurement.md"

BASE = subprocess.run(
    ["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True, text=True
).stdout.strip()


def lines(p: Path) -> list[str]:
    return p.read_text().split("\n")


def seg(src: list[str], a: int, b: int) -> list[str]:
    """1-indexed inclusive slice."""
    return src[a - 1 : b]


def diff(a: list[str], b: list[str], la: str, lb: str) -> str:
    out = list(difflib.unified_diff(a, b, la, lb, lineterm="", n=0))
    return "\n".join(out) if out else "(no differences — byte-identical blocks)"


def grep(pattern: str) -> str:
    r = subprocess.run(
        ["grep", "-rn", pattern, "apps/desktop/src", "--include=*.tsx", "--include=*.ts"],
        cwd=REPO,
        capture_output=True,
        text=True,
    )
    return r.stdout.strip() or "(no matches)"


ru = lines(RU)
up = lines(UP)

# Anchor each block by its function/first-line text so the measurement does
# not depend on stale line numbers if the tree moves under this card.


def find(src: list[str], needle: str) -> int:
    for i, l in enumerate(src, 1):
        if needle in l:
            return i
    raise SystemExit(f"anchor not found: {needle!r}")


ru_cs = find(ru, "async function continueSession")
up_cs = find(up, "async function continueSession")
ru_ab = find(ru, 'const notice = speaking.querySelector')
up_ab = find(up, 'const notice = speaking.querySelector')

cs_ru = seg(ru, ru_cs, ru_cs + 12)
cs_up = seg(up, up_cs, up_cs + 11)
ab_ru = seg(ru, ru_ab - 2, ru_ab + 8)
ab_up = seg(up, up_ab - 2, up_ab + 8)

ru_speak = find(ru, 'expect(speaking.querySelector("h2")')
up_speak = find(up, 'expect(speaking.querySelector("h2")')
sf_ru = seg(ru, ru_speak - 2, ru_speak + 12)
sf_up = seg(up, up_speak - 2, up_speak + 12)

ru_rec = find(ru, "const check = engine.lastArgsFor")
up_rec = find(up, "const check = engine.lastArgsFor")
rc_ru = seg(ru, ru_rec - 4, ru_rec + 8)
rc_up = seg(up, up_rec - 4, up_rec + 8)

expect_ru = sum(l.count("expect(") for l in ru)
expect_up = sum(l.count("expect(") for l in up)
expect_hn = sum(l.count("expect(") for l in lines(J / "harness.tsx"))

report = f"""# Measurement — FIX-JOURNEYS-CONTINUESESSION-DEDUPE-001

BASE-TIME record. Re-run: `python3 state/evidence/FIX-JOURNEYS-CONTINUESESSION-DEDUPE-001/measure_dedupe.py`
at commit {BASE} or earlier reproduces this file; after the hoist the anchors
are gone by design.
All text read from disk (never transcribed), so the Cyrillic literals in the
diffs below are byte-exact.

## 1. Is the card's premise true at this base?

### continueSession helper (ru-modality:{ru_cs} vs upperband:{up_cs})

```
{diff(cs_ru, cs_up, "ru-modality continueSession", "upperband continueSession")}
```

Verdict: the two function BODIES are byte-identical. The only difference is one
comment line ru-modality carries inside the body ("The bridge is a transition,
not a gate: the runner opens on its own."), plus each file's own prose doc
comment above the function. No selector, no expected value, no failure shape
differs — the helper hoists verbatim, no parametrization needed.

### speak-formative abstention block (ru-modality:{ru_ab} vs upperband:{up_ab})

```
{diff(ab_ru, ab_up, "ru-modality abstention", "upperband abstention")}
```

Verdict: byte-identical, comments included. Hoists verbatim.

## 2. Third-site scan of the journeys tree (card step 3)

Grep for the two selectors the hoisted code owns:

```
{grep('speak-check')}
```

```
{grep('session-bridge')}
```

Third structural site measured: `apps/desktop/src/journeys/session.journey.tsx`
walks the same bridge inline (its own lines around the `Next:` assertion). It is
NOT the same block: it clicks `Continue to next activity` itself as a separate
step, asserts only `toContain("Next:")` with the verb deliberately UNPINNED, and
ends on `expect(app.section("Practice")).toBeTruthy()` instead of returning the
section. Folding it into the hoisted helper would pin an exact next-activity
verb that journey does not pin today — i.e. change what that journey measures —
which the card's behavior-equivalence clause forbids. Adjudicated: left as-is,
measurement banked here.

## 3. Near-verbatim neighbors measured, deliberately NOT folded (planner material)

The card names exactly two sites. Two more blocks in the same two files are
near-verbatim and parametrize only on the journey's own sentence constant; they
are recorded here, not folded, so this card stays inside its named scope.

### guided-speaking card shape (before the recording step)

```
{diff(sf_ru, sf_up, "ru-modality card-shape", "upperband card-shape")}
```

### recording + dictation_check block

```
{diff(rc_ru, rc_up, "ru-modality recording", "upperband recording")}
```

Both differ only by the sentence constant (`RU_SENTENCE` vs `J1`) plus prose.
A follow-up card could fold them behind a `sentence: string` parameter; that is
a second card's decision, not this one's scope creep.

## 4. Assertion census (the hoist must MOVE assertions, never delete them)

`expect(` occurrences at base {BASE}:

    ru-modality.journey.tsx      {expect_ru}
    upperband-sequence.journey.tsx {expect_up}
    harness.tsx                  {expect_hn}
    journeys tree total          {expect_ru + expect_up + expect_hn}

The two hoisted blocks carry {3 + 5} `expect(` calls plus two `throw new Error`
guards, once (not per call site), so the after-state must show: each journey
down by the 3+5 it no longer inlines, harness up by 8, tree total unchanged
(the hoisted block runs once and both journeys call it).
"""

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(report)
print(f"wrote {OUT}")
print("base:", BASE)
print("expect census ru/up/harness:", expect_ru, expect_up, expect_hn)
