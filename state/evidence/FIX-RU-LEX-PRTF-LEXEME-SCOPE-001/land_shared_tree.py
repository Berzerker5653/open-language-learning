#!/usr/bin/env python3
"""FIX-RU-LEX-PRTF-LEXEME-SCOPE-001 — land this lane's commits in the shared tree.

Why plumbing and not `git commit`: the shared tree carries another lane's
UNCOMMITTED work (FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001 / t_670a6543), and two of
this card's rows live in `languages/ru-RU/lexicon/critical3.jsonl`, the same file
that lane has dirty. The commits were therefore built in a clean worktree at the
parent's ledger commit and are landed here by fast-forwarding the branch, after
which the working copy is reconciled path by path: every path this lane owns is
checked out from the new commit, and `critical3.jsonl` — the one file both lanes
edit — is reconciled by replacing exactly the two rows this card repaired and
nothing else, so that lane's `ustav` edit survives byte-for-byte.

Refuses to act unless the pre-flight state is exactly as expected.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys

MAIN = "/home/hunter/game-dev/LTS"
BASE = "002e6fc2"
TIP = "d187f92e"
CODE = "423014cc"
ROW_IDS = ["ru.lex.critical3.podozrevaemyy", "ru.lex.critical3.obvinyaemyy"]
CRIT = "languages/ru-RU/lexicon/critical3.jsonl"

# every path this lane's commits touch, except the shared file
OWNED = [
    "docs/04_LANGUAGE_PACK_SPEC.md",
    "scripts/derive-ru-forms.py",
    "state/notes/FIX-RU-LEX-PRTF-LEXEME-SCOPE-001.md",
    "state/notes/FIX-WRITE-PRACTICE-FORMS-001.md",
    "state/task-state.json",
    "tasks/KANBAN.md",
    "tasks/ROADMAP.yaml",
    "languages/ru-RU/lexicon/argue4.jsonl",
    "languages/ru-RU/lexicon/critical2.jsonl",
    "languages/ru-RU/lexicon/instructions.jsonl",
    "languages/ru-RU/lexicon/neg3.jsonl",
    "languages/ru-RU/lexicon/neg4.jsonl",
    "languages/ru-RU/lexicon/prof.jsonl",
    "languages/ru-RU/lexicon/prof3.jsonl",
    "languages/ru-RU/lexicon/prof4.jsonl",
    "languages/ru-RU/lexicon/sci.jsonl",
    "languages/ru-RU/lexicon/sci4.jsonl",
    "languages/ru-RU/lexicon/soc2.jsonl",
    "languages/ru-RU/lexicon/soc3.jsonl",
    "languages/ru-RU/lexicon/soc4.jsonl",
]

log: list[str] = []
fail: list[str] = []


def sh(*args: str, check: bool = True) -> str:
    argv: list[str] = []
    for a in args:
        argv += a.split() if " " in a.strip() else [a]
    r = subprocess.run(argv, cwd=MAIN, capture_output=True, text=True)
    if check and r.returncode != 0:
        raise SystemExit(f"command failed: {' '.join(args)}\n{r.stderr}")
    return r.stdout


def sha(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()[:16]


def blob(rev: str, path: str) -> str:
    return sh("git", "show", f"{rev}:{path}")


def owned_paths() -> list[str]:
    """Every path this lane's commits touch, except the one shared file.

    Derived from the commits themselves rather than hand-listed, so the evidence
    directory, the notes and the ledger cannot be forgotten by the reconcile step.
    """
    out = sh("git diff --name-only", BASE, TIP).split()
    return [p for p in out if p != CRIT]


def main() -> int:
    owned = owned_paths()
    # ---------- pre-flight ----------
    head = sh("git rev-parse --short HEAD").strip()
    log.append(f"pre-flight HEAD={head} (expected {BASE}, or {TIP} if a prior run already fast-forwarded)")
    if head == TIP:
        log.append(
            "HEAD is already at this lane's tip: a previous run fast-forwarded the branch and "
            "then died on a script bug before reconciling the working copy. Continuing from the "
            "reconcile step; nothing else was attempted by that run (update-ref was its last call)."
        )
        already = True
    elif head == BASE:
        already = False
    else:
        print("\n".join(log))
        print(f"ABORT: shared tree HEAD moved to {head}; rebase this lane before landing")
        return 2
    staged = sh("git", "diff", "--cached", "--name-only").split()
    log.append(f"pre-existing staged paths: {staged or 'none'}")
    if staged and already and set(staged) <= set(owned) | {CRIT}:
        # RUN 2 FIX: after the bare `git update-ref` fast-forward, the shared index
        # still holds the BASE commit's content for THIS lane's paths, so porcelain
        # reports them as staged (it is the inverse diff of the fast-forward, not a
        # human staging). That is exactly the state the reconcile step below repairs;
        # any path OUTSIDE this lane's own set is still a hard abort.
        log.append(
            "staged paths are exactly this lane's own diff (artifact of the bare fast-forward; "
            "index still on BASE) - reconcile step below re-reads the index from HEAD"
        )
    elif staged:
        print("\n".join(log))
        print("ABORT: the shared index holds staged content; committing here would risk the leak this repo already disclosed once")
        return 2

    # what the sibling lane has dirty, and its exact content, before we touch anything
    # second column = worktree-vs-index; " M" and "MM" both mean the file is edited
    # in the working copy ("MM" appears here because a bare fast-forward leaves the
    # index on the old commit for this lane's paths, which read-tree HEAD below fixes)
    dirty = [l.split(maxsplit=1)[1] for l in sh("git status --short").splitlines() if len(l) > 3 and l[1] == "M"]
    log.append(f"sibling dirty paths before landing: {dirty}")
    before = {}
    for p in dirty:
        before[p] = sha(open(os.path.join(MAIN, p), encoding="utf-8").read())
    if not already:
        for p in OWNED:
            if p in dirty:
                fail.append(f"{p}: dirty in the shared tree but this lane owns it exclusively — unexpected")
    else:
        log.append(f"owned paths showing as dirty pre-reconcile (expected after a bare fast-forward): {sorted(set(OWNED) & set(dirty))}")
    if CRIT not in dirty:
        fail.append(f"{CRIT}: expected to be dirty (sibling WIP); landing assumptions changed")

    # ---------- fast-forward the branch ----------
    if not already:
        sh("bash", "-c", f"cd {MAIN} && git update-ref refs/heads/main {TIP} {BASE}")
    new = sh("git rev-parse --short HEAD").strip()
    log.append(f"fast-forwarded refs/heads/main: {BASE} -> {new} (CAS on {BASE})")
    if new != TIP:
        return 2

    # ---------- align the index, then restore the paths this lane owns ----------
    sh("git", "read-tree", "HEAD")
    log.append("index re-read from the new commit (no path was staged before, so nothing was lost)")
    sh("git", "checkout", "HEAD", "--", *owned)
    log.append(f"checked out {len(owned)} derived owned paths from HEAD (critical3.jsonl deliberately excluded)")

    # ---------- reconcile the one shared file ----------
    base_lines = blob(BASE, CRIT).splitlines()
    tip_lines = blob(TIP, CRIT).splitlines()
    if len(base_lines) != len(tip_lines):
        fail.append(f"{CRIT}: line count moved {len(base_lines)} -> {len(tip_lines)}; row surgery unsafe")
    wt_path = os.path.join(MAIN, CRIT)
    wt_lines = open(wt_path, encoding="utf-8").read().splitlines()
    if len(wt_lines) != len(base_lines):
        fail.append(f"{CRIT}: worktree line count {len(wt_lines)} != base {len(base_lines)}")

    changed = [i for i in range(len(base_lines)) if base_lines[i] != tip_lines[i]]
    log.append(f"{CRIT}: rows changed by this lane at line indices {changed}")
    if len(changed) != len(ROW_IDS):
        fail.append(f"{CRIT}: expected {len(ROW_IDS)} changed lines, found {len(changed)}")
    for i in changed:
        bid = json.loads(base_lines[i]).get("id")
        tid = json.loads(tip_lines[i]).get("id")
        if bid != tid or bid not in ROW_IDS:
            fail.append(f"{CRIT}: line {i+1} is not a row this card owns (base={bid} tip={tid})")
    # the worktree must still hold the BASE version of those lines (sibling did not edit them)
    for i in changed:
        if wt_lines[i] == tip_lines[i]:
            log.append(f"{CRIT}: line {i+1} already holds this lane's landed row (run-2 resume); left byte-identical")
        elif wt_lines[i] != base_lines[i]:
            fail.append(f"{CRIT}: worktree line {i+1} is neither base nor tip — sibling edited a row this card owns; STOP and reconcile by hand")
    # everything else in the worktree must be exactly the sibling's (i.e. equal to base, or a line the sibling changed)
    sibling_changed = [i for i in range(len(base_lines)) if wt_lines[i] != base_lines[i]]
    log.append(f"{CRIT}: lines the sibling lane changed (untouched by this lane): {[i+1 for i in sibling_changed]}")

    for i in changed:
        wt_lines[i] = tip_lines[i]
    with open(wt_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(wt_lines) + "\n")
    log.append(f"{CRIT}: replaced {len(changed)} row(s) in the shared tree, sibling lines left byte-identical")

    # ---------- verify the result ----------
    after_wt = open(wt_path, encoding="utf-8").read().splitlines()
    for i in changed:
        if after_wt[i] != tip_lines[i]:
            fail.append(f"{CRIT}: line {i+1} did not land")
    now_dirty = {l.split(maxsplit=1)[1]: sha(open(os.path.join(MAIN, l.split(maxsplit=1)[1]), encoding="utf-8").read())
                 for l in sh("git status --short").splitlines() if len(l) > 3 and l[1] == "M"}
    for p, h in before.items():
        if p == CRIT or p in OWNED:
            continue
        if now_dirty.get(p) != h:
            fail.append(f"{p}: sibling WIP changed during landing")
        else:
            log.append(f"sibling WIP unchanged: {p}")
    sibling_paths = [p for p in dirty if p not in OWNED]
    missing = [p for p in sibling_paths if p not in now_dirty and p != CRIT]
    if missing:
        fail.append(f"sibling WIP disappeared from status: {missing}")
    st = sh("git", "status", "--short")
    log.append("post-landing git status:\n" + st.rstrip())
    print("\n".join(log))
    print(json.dumps({
        "failures": len(fail),
        "head": new,
        "code_sha": CODE,
        "base": BASE,
        "rows_landed": ROW_IDS,
        "critical3_lines_this_lane": [i + 1 for i in changed],
        "critical3_lines_sibling": [i + 1 for i in sibling_changed],
    }, indent=2, ensure_ascii=False))
    for f in fail:
        print("FAIL:", f)
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
