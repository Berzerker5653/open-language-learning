# REVIEW-FIX-RU-LEX-EST-SPLIT-001 — reviewer's independent re-proof of the
# derive-holdout enforcement, DIFFERENT ALGORITHM FAMILY from the lane's
# verify_holdout_enforcement.py: instead of file-level changed-sets, this runs
# the old (pre-card) and new generators over two independent full-lexicon
# copies of the final tree and multiset-diffs EVERY line of EVERY shard, then
# red-runs the new gate on an undone split and compares the violation surface
# set parsed from stderr against the held set read from disk. No Cyrillic is
# typed anywhere: every surface comes from repo blobs or subprocess output.
import json, subprocess, hashlib, os, shutil, glob, sys, re, collections, datetime

R   = "/home/hunter/game-dev/LTS"                      # repo for git reads only
WT  = "/home/hunter/.hermes/cache/scratch/wt-est-review"  # final tree (read-only source)
PY  = os.path.join(WT, ".venv-py312", "bin", "python")
BASE_GEN_REV = "80b617dd"    # pre-card generator (proven blob-identical to f53a0903's)
TIP_REV      = "634cad75"
SCR = "/home/hunter/.hermes/cache/scratch"
LOGP = os.path.join(WT, "state/evidence/REVIEW-FIX-RU-LEX-EST-SPLIT-001/rev-prove-holdout.log")
LOG = []
def log(s=""):
    print(s, flush=True); LOG.append(str(s))
def flush():
    open(LOGP, "w").write("\n".join(LOG) + "\n")
def git(rev, path):
    return subprocess.run(["git", "-C", R, "show", f"{rev}:{path}"],
                          capture_output=True, text=True).stdout
def mk(name, gen_src, with_holdouts):
    d = os.path.join(SCR, name)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(os.path.join(d, "scripts", "data"))
    os.makedirs(os.path.join(d, "languages", "ru-RU", "lexicon"))
    open(os.path.join(d, "scripts", "derive-ru-forms.py"), "w").write(gen_src)
    if with_holdouts:
        shutil.copy2(os.path.join(WT, "scripts/data/derive-ru-forms-holdouts.jsonl"),
                     os.path.join(d, "scripts/data/derive-ru-forms-holdouts.jsonl"))
    for src in sorted(glob.glob(os.path.join(WT, "languages/ru-RU/lexicon/*.jsonl"))):
        shutil.copy2(src, os.path.join(d, "languages", "ru-RU", "lexicon"))
    return d
def run_gen(d, *args):
    p = subprocess.run([PY, "scripts/derive-ru-forms.py", *args], cwd=d,
                       capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr

log("REVIEW FIX-RU-LEX-EST-SPLIT-001: independent holdout re-proof")
log("run: " + subprocess.run(["date", "+%F %T %Z"], capture_output=True, text=True).stdout.strip())
old_gen = git(BASE_GEN_REV, "scripts/derive-ru-forms.py")
new_gen = open(os.path.join(WT, "scripts/derive-ru-forms.py")).read()
assert old_gen != new_gen
log(f"old-gen sha256[:16]={hashlib.sha256(old_gen.encode()).hexdigest()[:16]}  "
    f"new-gen sha256[:16]={hashlib.sha256(new_gen.encode()).hexdigest()[:16]}")

# sanity vs the battery: new --check green on the pristine final tree first
rc, out, err = run_gen(WT, "--check")
log(f"[R0] new derive --check at tip worktree: exit={rc} (expect 0)"); assert rc == 0
flush()

# ---- [R1] old vs new generators on independent final-lexicon copies, --write
OLD = mk("rev-old-lex", old_gen, with_holdouts=False)
NEW = mk("rev-new-lex", new_gen, with_holdouts=True)
rc_o, so, eo = run_gen(OLD, "--write")
rc_n, sn, en = run_gen(NEW, "--write")
log(f"[R1a] old-gen --write exit={rc_o} (expect 0) | new-gen --write exit={rc_n} (expect 0)")
assert rc_o == 0 and rc_n == 0, (eo[-400:], en[-400:])
flush()

def lines(p):
    return [l for l in open(p, encoding="utf-8").read().splitlines(True) if l.strip()]
shard_names = sorted(os.path.basename(f) for f in glob.glob(os.path.join(WT, "languages/ru-RU/lexicon/*.jsonl")))
diff_shards = []
for n in shard_names:
    a = collections.Counter(lines(os.path.join(OLD, "languages/ru-RU/lexicon", n)))
    b = collections.Counter(lines(os.path.join(NEW, "languages/ru-RU/lexicon", n)))
    if a != b:
        diff_shards.append(n)
log(f"[R1b] shards whose full LINE MULTISET differs old-vs-new: {diff_shards} (expect ['family.jsonl'] only)")
assert diff_shards == ["family.jsonl"], diff_shards
# per-shard line-count multiset equality for all others already implied; explicit count:
same = [n for n in shard_names if n not in diff_shards]
log(f"[R1c] byte-stable shards old-vs-new: {len(same)}/{len(shard_names)}")

def est_line(d):
    return next(json.loads(l) for l in lines(os.path.join(d, "languages/ru-RU/lexicon/family.jsonl"))
                if json.loads(l)["id"] == "ru.lex.family.est")
held = set(json.loads(open(os.path.join(WT, "scripts/data/derive-ru-forms-holdouts.jsonl")).readline())["held"])
old_surfs = {f["text"] for f in est_line(OLD)["forms"]}
new_surfs = {f["text"] for f in est_line(NEW)["forms"]}
tip_surfs = {f["text"] for f in est_line(WT)["forms"]}
log(f"[R1d] est-row surface sets: old={len(old_surfs)} new={len(new_surfs)} tip={len(tip_surfs)}")
assert new_surfs == tip_surfs, "new-gen output diverged from committed final row"
assert old_surfs - new_surfs == held, (old_surfs - new_surfs - held, held - (old_surfs - new_surfs))
assert new_surfs & held == set()
log(f"[R1e] old-gen adds exactly the {len(held)} held surfaces: PASS (delta==held set both directions)")

# new-gen on the copy == committed tree (full-shard byte identity), all shards
changed_new, changed_old = [], []
for n in shard_names:
    w = open(os.path.join(WT, "languages/ru-RU/lexicon", n), encoding="utf-8").read()
    if open(os.path.join(NEW, "languages/ru-RU/lexicon", n), encoding="utf-8").read() != w:
        changed_new.append(n)
    if open(os.path.join(OLD, "languages/ru-RU/lexicon", n), encoding="utf-8").read() != w:
        changed_old.append(n)
log(f"[R1f] new-gen --write vs committed final tree: changed shards {changed_new} (expect []) -- reviewer [E]")
log(f"[R1g] old-gen --write vs committed final tree: changed shards {changed_old} (expect ['family.jsonl'] only)")
assert changed_new == [] and changed_old == ["family.jsonl"]
flush()

# ---- [R2] red run: undone split (base 58-form row restored) + new gate --check
base_row_line = next(l for l in git(BASE_GEN_REV, "languages/ru-RU/lexicon/family.jsonl").splitlines()
                     if l.strip() and json.loads(l)["id"] == "ru.lex.family.est")
RED = mk("rev-red-lex", new_gen, with_holdouts=True)
fam = os.path.join(RED, "languages/ru-RU/lexicon/family.jsonl")
red_in = open(fam, encoding="utf-8").read()
outl = []
for l in lines(fam):
    j = json.loads(l)
    outl.append(base_row_line + "\n" if j["id"] == "ru.lex.family.est" else l)
open(fam, "w", encoding="utf-8").writelines(outl)
rc_r, out_r, err_r = run_gen(RED, "--check")
viol = [l for l in err_r.splitlines() if "HOLDOUT VIOLATION" in l]
pat = re.compile(r"HOLDOUT VIOLATION: (\S+): lists holdout surface '(.*?)' withheld by")
found = [pat.match(v) for v in viol]
assert all(found), [v for v, m in zip(viol, found) if not m]
surf_red = [m.group(2) for m in found]
ids_red = {m.group(1) for m in found}
log(f"[R2a] red --check exit={rc_r} (expect 1); violation lines={len(viol)} (expect 57)")
assert rc_r == 1 and len(viol) == 57 == len(set(surf_red))
assert set(surf_red) == held, {s for s in surf_red if s not in held} | {s for s in held if s not in surf_red}
assert ids_red == {"ru.lex.family.est"}, ids_red
log("[R2b] violation surface set == held set == verdict 57 (both directions); all on ru.lex.family.est: PASS")
flush()

# ---- [R3] red + --write: gate fails AND no resurrection beyond the row content
RED2 = mk("rev-red2-lex", new_gen, with_holdouts=True)
fam2 = os.path.join(RED2, "languages/ru-RU/lexicon/family.jsonl")
outl = []
for l in lines(fam2):
    j = json.loads(l)
    outl.append(base_row_line + "\n" if j["id"] == "ru.lex.family.est" else l)
open(fam2, "w", encoding="utf-8").writelines(outl)
red2_in = {n: open(os.path.join(RED2, "languages/ru-RU/lexicon", n), encoding="utf-8").read() for n in shard_names}
rc_w, out_w, err_w = run_gen(RED2, "--write")
viol_w = [l for l in err_w.splitlines() if "HOLDOUT VIOLATION" in l]
changed_w = [n for n in shard_names
             if open(os.path.join(RED2, "languages/ru-RU/lexicon", n), encoding="utf-8").read() != red2_in[n]]
log(f"[R3] red --write exit={rc_w} (expect 1), violations={len(viol_w)} (expect 57), shards rewritten={changed_w} (expect [])")
assert rc_w == 1 and len(viol_w) == 57 and changed_w == []

# ---- [R4] report mode ungated even on a red tree (extension of lane proof [F])
p = subprocess.run([PY, "scripts/derive-ru-forms.py", "--report-lexeme-siblings"],
                   cwd=RED, capture_output=True, text=True)
log(f"[R4] --report-lexeme-siblings on RED tree: exit={p.returncode} (expect 0, read-only mode never gated)")
assert p.returncode == 0

log("")
log("REVIEW-PROVE VERDICT: ALL INDEPENDENT HOLDOUT PROOFS PASS")
flush()
