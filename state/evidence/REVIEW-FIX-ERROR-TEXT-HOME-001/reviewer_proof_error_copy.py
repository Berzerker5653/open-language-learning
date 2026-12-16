#!/usr/bin/env python3
"""REVIEW-FIX-ERROR-TEXT-HOME-001 independent proof: learner-copy byte-identity.

Different algorithm than the lane's (the lane proved with a manual pass + a keep-list
checker). Here: parse the code diff into (removed-run, added-run) hunk pairs, collapse
whitespace, rewrite every error-render expression into one canonical placeholder, and
require the two sides to be string-equal. Any residue is a copy change that must be
explained by a documented behaviour delta.
"""
import re
import subprocess

REPO = "/home/hunter/game-dev/LTS"
LANE = "da72d903"
PH = "\u27e6E\u27e7"


def normalize(text: str) -> str:
    t = re.sub(r"\s+", " ", text).strip()
    rules = [
        # pre-lane manual normalizations
        (r"e instanceof Error \? e\.message : String\(e\)", PH),
        (r"errorMessage\(e, \"([^\"]+)\"\)", r"\1: " + PH),
        (r"errorMessage\(e\)", PH),
        (r"String\(e\)", PH),
    ]
    for pat, rep in rules:
        t = re.sub(pat, rep, t)
    t = t.replace("`", "")
    t = re.sub(r"\$\{([^{}]*)\}", r"\1", t)  # unwrap remaining template holes
    t = re.sub(r"\s+", " ", t)
    return t.strip()


def parse(diff_text):
    """Yield (file, removed_run, added_run) for each contiguous -/+ pair."""
    cur_file = None
    pend_r, pend_a = [], []
    out = []

    def flush():
        nonlocal pend_r, pend_a
        r = [l for l in pend_r if not l.strip().startswith("import ")]
        a = [l for l in pend_a if not l.strip().startswith("import ")]
        if r or a:
            out.append((cur_file, r, a))
        pend_r, pend_a = [], []

    for line in diff_text.splitlines():
        if line.startswith("+++ b/"):
            flush()
            cur_file = line[6:]
        elif line.startswith("@@") or line.startswith("diff --git"):
            flush()
        elif line.startswith("--- "):
            continue
        elif line.startswith("-"):
            if pend_a:
                flush()
            pend_r.append(line[1:])
        elif line.startswith("+"):
            pend_a.append(line[1:])
    flush()
    return out


def main():
    diff = subprocess.run(
        ["git", "show", "--unified=0", LANE, "--", "apps/desktop"],
        cwd=REPO, capture_output=True, text=True, check=True).stdout
    pairs = parse(diff)
    same, diff_out, skipped = [], [], []
    for path, r, a in pairs:
        if not r and not a:
            continue
        only_import = all(l.strip().startswith("import ") for l in r + a)
        if only_import:
            skipped.append((path, "import-only hunk"))
            continue
        nr, na = normalize(" ".join(r)), normalize(" ".join(a))
        # an added line that only wraps the same text is already handled by
        # whitespace collapse; a pure addition (no removal) is a new render expr
        if r and a and nr == na:
            same.append(path)
        else:
            diff_out.append((path, " ".join(r), " ".join(a), nr, na))

    print(f"hunk pairs parsed: {len(pairs)}")
    print(f"copy-identical after render-expression rewrite: {len(same)}")
    print(f"import-only hunks skipped: {len(skipped)}")
    print(f"RESIDUE needing explanation: {len(diff_out)}")
    for path, old, new, nr, na in diff_out:
        print("\n---", path)
        print("  OLD:", old[:300])
        print("  NEW:", new[:300])
        print("  NORM-OLD:", nr[:300])
        print("  NORM-NEW:", na[:300])


if __name__ == "__main__":
    main()
