#!/usr/bin/env python3
"""REVIEW-FIX-JOURNEYS-CONTINUESESSION-DEDUPE-001 negative-control probes.

Run ONLY in the scratch worktree at b5d8b660. Mutations chosen to be DIFFERENT
pins than the lane's probes (lane flipped 'aligner-unavailable' and the bridge
verb template; this reviewer flips the mastery-FOOTNOTE pin, the Lesson-card
absence pin, and each journey's own call-site verb)."""
import subprocess
import sys

WT = "/home/hunter/.hermes/cache/scratch/lts-review-t36f74a3b/wt-tip"
AD = WT + "/apps/desktop"
J = "src/journeys/"
FILES = [J + "ru-modality.journey.tsx", J + "upperband-sequence.journey.tsx"]
PROBES = [
    ("M1-footnote-pin-flip", "harness.tsx",
     '"Speaking practice is formative: it is not scored, and it never counts toward mastery.",',
     '"MUTANT-FOOTNOTE-NEVER-APPEARS",', "BOTH",
     "both journeys execute the shared footnote pin"),
    ("M2-lesson-absence-pin-flip", "harness.tsx",
     'expect(document.querySelector(\'[aria-label="Lesson"]\')).toBeNull();',
     'expect(document.querySelector(\'[aria-label="Lesson"]\')).not.toBeNull();', "BOTH",
     "both journeys execute the shared post-bridge Lesson absence pin"),
    ("M3-ru-call-site-verb", "ru-modality.journey.tsx",
     'continueSession(app, "Write it")',
     'continueSession(app, "MUTANT-VERB")', "RU_ONLY",
     "the helper pins the per-journey verb handed in by the call site (ru side)"),
    ("M4-upperband-call-site-verb", "upperband-sequence.journey.tsx",
     'continueSession(app, "Listen")',
     'continueSession(app, "MUTANT-VERB")', "UP_ONLY",
     "the helper pins the per-journey verb handed in by the call site (upperband side)"),
]

def read(p):
    return open(p, encoding="utf-8").read()

def run(label):
    r = subprocess.run(
        ["npx", "vitest", "run"] + FILES, cwd=AD, capture_output=True, text=True, timeout=240,
    )
    log = f"/home/hunter/.hermes/cache/scratch/lts-review-t36f74a3b/gates/{label}-vitest.log"
    open(log, "w", encoding="utf-8").write(r.stdout + r.stderr)
    out = r.stdout + r.stderr
    files = [l.split("❯")[-1].split("(")[0].strip() for l in out.splitlines() if "❯" in l and "src/journeys" in l]
    summary = [l.strip() for l in out.splitlines() if l.strip().startswith(("Test Files", "Tests "))]
    errors = sorted({l.split("Error: ")[0][:120] for l in out.splitlines() if "AssertionError" in l})[:2]
    return r.returncode, summary, errors, out

bad = 0
for label, fname, old, new, expect, why in PROBES:
    path = f"{AD}/src/journeys/{fname}"
    txt = read(path)
    if txt.count(old) != 1:
        print(f"[FAIL] {label}: mutation anchor count {txt.count(old)} != 1")
        bad += 1
        continue
    open(path, "w", encoding="utf-8").write(txt.replace(old, new))
    rc, summary, errors, out = run(label)
    subprocess.run(["git", "checkout", "--", "src/journeys/" + fname], cwd=AD, check=True)
    def file_state(name):
        for l in out.splitlines():
            if name in l and ("test" in l) and ("✓" in l or "❯" in l):
                return "failed" if "failed" in l else "passed"
        return "unknown"
    ru_st, up_st = file_state("ru-modality.journey.tsx"), file_state("upperband-sequence.journey.tsx")
    if expect == "BOTH":
        ok = rc != 0 and ru_st == "failed" and up_st == "failed"
    elif expect == "RU_ONLY":
        ok = rc != 0 and ru_st == "failed" and up_st == "passed"
    else:
        ok = rc != 0 and up_st == "failed" and ru_st == "passed"
    print(f"[{'PASS' if ok else 'FAIL'}] {label}: rc={rc} ru={ru_st} up={up_st} | {why}")
    print("    ", " / ".join(summary))
    for e in errors:
        print("     AssertionError:", e)
    if not ok:
        bad += 1

print("MUTATION RESULT:", "ALL EXPECTED REDS CONFIRMED" if bad == 0 else f"{bad} PROBLEM(S)")
sys.exit(0 if bad == 0 else 1)
