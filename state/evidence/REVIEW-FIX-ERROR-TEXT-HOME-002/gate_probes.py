#!/usr/bin/env python3
"""REVIEW-FIX-ERROR-TEXT-HOME-002 gate-attack harness.

Plants raw-engine-text SHAPES in a throwaway `git worktree` at HEAD (never the
live tree) and records whether the live gate
`state/evidence/FIX-ERROR-TEXT-HOME-002/keep_list_check.py` catches each.
A probe file is planted, the checker runs, the file is removed, and the
worktree is restored, so each probe's exit code is attributable.

Expected (per the gate's own charter): P1-P4 FAIL or PASS as marked.
P5-P7 are the reviewer's invented evasions — the gate's stated family
definitions do NOT cover them; their recorded results ground finding F-1.

Usage: python3 gate_probes.py [path-to-repo]   (exit 0 = harness ran;
the table, not the exit code, carries the verdict; exit 2 = setup failure)
"""

import os
import subprocess
import sys

REPO = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "/home/hunter/game-dev/LTS")
WT = os.path.join(
    os.environ.get("TMPDIR", "/home/hunter/.hermes/cache/scratch"), "review-feth2-gate-probes-wt"
)
CHECKER = "state/evidence/FIX-ERROR-TEXT-HOME-002/keep_list_check.py"

PROBES = [
    (
        "P1 prettier-WRAPPED ternary (charter: must be caught)",
        "apps/desktop/src/probe-a.tsx",
        'export function P({ setX }) {\n  return async () => {\n    try { await 0; } catch (e) {\n      setX(\n        e instanceof Error\n          ? e.message\n          : "Could not refresh the PIN.",\n      );\n    }\n  };\n}\n',
        1,
    ),
    (
        "P2 chained e.message.slice(0, 40) (charter: must be caught)",
        "apps/desktop/src/probe-b.tsx",
        'export function P({ setX }) {\n  return async () => {\n    try { await 0; } catch (e) {\n      setX(e instanceof Error ? e.message.slice(0, 40) : "Could not refresh the PIN.");\n    }\n  };\n}\n',
        1,
    ),
    (
        "P3 String(e) inside a template on its own line (charter: caught by line grep)",
        "apps/desktop/src/probe-c.tsx",
        'export function P({ setX }) {\n  return async () => {\n    try { await 0; } catch (e) {\n      setX(\n        `That PIN did not work: ${\n          String(e)\n        }`,\n      );\n    }\n  };\n}\n',
        1,
    ),
    (
        "P4 routed errorMessage(e) sanity (charter: must NOT false-positive)",
        "apps/desktop/src/probe-d.tsx",
        'import { errorMessage } from "./app/primitives";\nexport function P({ setX }) {\n  return async () => {\n    try { await 0; } catch (e) {\n      setX(e instanceof Error ? errorMessage(e) : "Could not refresh the PIN.");\n    }\n  };\n}\n',
        0,
    ),
    (
        "P5 guard-clause raw .message — NOT a ternary (reviewer evasion)",
        "apps/desktop/src/probe-e.tsx",
        'export function P({ setX }) {\n  return async () => {\n    try { await 0; } catch (e) {\n      if (e instanceof Error) {\n        setX(e.message);\n      }\n    }\n  };\n}\n',
        0,  # observed GREEN -> finding F-1 evasion class
    ),
    (
        "P6 String(err) — literal variable name `e` hardcoded (reviewer evasion)",
        "apps/desktop/src/probe-f.tsx",
        'export function P({ setX }) {\n  return async () => {\n    try { await 0; } catch (err) {\n      setX(String(err));\n    }\n  };\n}\n',
        0,  # observed GREEN -> finding F-1 evasion class
    ),
    (
        "P7 duplicate of the pinned keep line inside primitives.ts — set dedup (reviewer evasion)",
        "apps/desktop/src/app/primitives.ts",
        None,  # append mode
        0,  # observed GREEN -> finding F-1 evasion class
    ),
]

APPEND = "\nfunction secondNormalizer(e: unknown): string {\n  return e instanceof Error ? e.message : String(e);\n}\n"


def sh(cmd, cwd=None):
    r = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def main():
    sh(f"rm -rf {WT}")
    rc, out = sh(f"git -C {REPO} worktree add --detach {WT} HEAD")
    if rc != 0:
        print("SETUP FAILED: git worktree add:", out)
        return 2
    print(f"worktree: {WT} @ {sh('git rev-parse HEAD', cwd=WT)[1].strip()}")
    rows = []
    for tag, rel, content, expected in PROBES:
        target = os.path.join(WT, rel)
        if content is None:  # append probe
            open(target, "a", encoding="utf-8").write(APPEND)
        else:
            open(target, "w", encoding="utf-8").write(content)
        rc, out = sh(f"python3 {CHECKER}", cwd=WT)
        fail_line = next((l for l in out.splitlines() if l.startswith("FAIL")), "")
        rows.append((tag, rc, expected, fail_line))
        if content is None:
            sh(f"git -C {WT} checkout -- {rel}")
        else:
            sh(f"rm -f {target}")
    print(f"\n{'probe':<70} {'rc':>3}  result")
    bad = 0
    for tag, rc, expected, fl in rows:
        mark = "as-expected" if rc == expected else "UNEXPECTED"
        if rc != expected:
            bad += 1
        print(f"{tag:<70} {rc:>3}  {'gate RED' if rc else 'gate GREEN'} ({mark})" + (f" | {fl[:80]}" if fl else ""))
    rc, out = sh(f"python3 {CHECKER}", cwd=WT)
    print(f"\npost-cleanup checker rc={rc} ({out.splitlines()[-1] if out else ''})")
    dirty = sh("git status --porcelain", cwd=WT)[1].strip()
    print(f"worktree restored clean: {dirty == ''}")
    sh(f"git -C {REPO} worktree remove --force {WT}")
    sh(f"rm -rf {WT}")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
