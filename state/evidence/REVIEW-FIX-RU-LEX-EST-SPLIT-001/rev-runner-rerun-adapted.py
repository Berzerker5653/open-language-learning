# Derive-holdout enforcement proof for FIX-RU-LEX-EST-SPLIT-001
import json, subprocess, hashlib, os, shutil, glob

REPO = "/home/hunter/.hermes/cache/scratch/wt-est-runner"
SCR = "/home/hunter/.hermes/cache/scratch/rev-runner-scratch"
PY = os.path.join(REPO, ".venv", "bin", "python")
PY = PY.replace("/.venv/", "/.venv-py312/")  # battery venv
FAM = "languages/ru-RU/lexicon/family.jsonl"
FAM_ABS = os.path.join(REPO, FAM)
LOG = []

def log(s=""):
    print(s)
    LOG.append(str(s))

def run(script, cwd):
    p = subprocess.run([PY, script, "--check"], cwd=cwd,
                       capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr

def row_lines(path):
    return [l for l in open(path, encoding="utf-8").read().splitlines(True)
            if l.strip()]

def find(lines, rid):
    for i, l in enumerate(lines):
        if l.strip() and json.loads(l)["id"] == rid:
            return i
    raise KeyError(rid)

log("FIX-RU-LEX-EST-SPLIT-001 derive-holdout enforcement proofs")
log("date: " + subprocess.run(["date", "+%F %T %Z"], capture_output=True,
                              text=True).stdout.strip())
log("new derive sha256: " + hashlib.sha256(
    open(os.path.join(REPO, "scripts/derive-ru-forms.py"), "rb").read()
).hexdigest()[:16])
log("holdouts sha256: " + hashlib.sha256(
    open(os.path.join(REPO, "scripts/data/derive-ru-forms-holdouts.jsonl"),
         "rb").read()).hexdigest()[:16])
log("")

sha_new = hashlib.sha256(open(FAM_ABS, "rb").read()).hexdigest()

# [A] green check on the final (shrunk) tree
rc, out, err = run("scripts/derive-ru-forms.py", REPO)
log(f"[A] new derive --check on final shrunk tree: exit={rc} (expect 0)")
assert rc == 0, out + err
log("    stats: " + json.dumps(json.loads(out)["skipped"].get(
    "no-new-forms", 0)) + " no-new-forms rows; drift set empty")

# [B] pin proof: undo the split in place -> new derive must go RED
head_blob = subprocess.run(["git", "-C", REPO, "show", f"80b617dd:{FAM}"],
                           capture_output=True, text=True).stdout
old_line = next(l + "\n" for l in head_blob.splitlines()
                if l.strip() and json.loads(l)["id"] == "ru.lex.family.est")
lines = open(FAM_ABS, encoding="utf-8").read().splitlines(True)
idx = find(lines, "ru.lex.family.est")
saved = lines[idx]
lines[idx] = old_line
open(FAM_ABS, "w", encoding="utf-8").writelines(lines)
rc, out, err = run("scripts/derive-ru-forms.py", REPO)
viol = [l for l in err.splitlines() if "HOLDOUT VIOLATION" in l]
log(f"[B] split UNDONE (HEAD's 58-form row restored) --check: exit={rc} "
    f"(expect 1), HOLDOUT VIOLATION lines={len(viol)}")
for v in viol[:2]:
    log("    " + v.strip()[:180])
assert rc == 1 and viol
lines[idx] = saved
open(FAM_ABS, "w", encoding="utf-8").writelines(lines)
assert hashlib.sha256(open(FAM_ABS, "rb").read()).hexdigest() == sha_new
rc, out, err = run("scripts/derive-ru-forms.py", REPO)
log(f"[C] restoration byte-exact (sha {sha_new[:16]}) and --check green again: "
    f"exit={rc}")
assert rc == 0

# [D] non-holdout bit-identity: OLD generator (HEAD, no enforcement) --write on
# a scratch copy of the final lexicon may diverge ONLY on family.jsonl, and the
# delta must be exactly the 57 held surfaces re-imported.
shutil.rmtree(SCR, ignore_errors=True)
os.makedirs(os.path.join(SCR, "scripts"))
os.makedirs(os.path.join(SCR, "languages", "ru-RU", "lexicon"))
old_src = subprocess.run(["git", "-C", REPO, "show", "80b617dd:scripts/derive-ru-forms.py"],
                         capture_output=True, text=True).stdout
open(os.path.join(SCR, "scripts", "derive-ru-forms.py"), "w").write(old_src)
for src in glob.glob(os.path.join(REPO, "languages", "ru-RU", "lexicon", "*.jsonl")):
    shutil.copy2(src, os.path.join(SCR, "languages", "ru-RU", "lexicon"))
p = subprocess.run([PY, "scripts/derive-ru-forms.py", "--write"], cwd=SCR,
                   capture_output=True, text=True)
assert p.returncode == 0, p.stderr[-400:]
diff_shards = []
for f in sorted(glob.glob(os.path.join(SCR, "languages", "ru-RU", "lexicon", "*.jsonl"))):
    name = os.path.basename(f)
    a = open(f, encoding="utf-8").read()
    b = open(os.path.join(REPO, "languages", "ru-RU", "lexicon", name),
             encoding="utf-8").read()
    if a != b:
        diff_shards.append(name)
log(f"[D] OLD generator --write on final tree copy: shards changed = {diff_shards} (expect ['family.jsonl'] only)")
assert diff_shards == ["family.jsonl"], diff_shards
old_row = json.loads(next(l for l in open(os.path.join(SCR, "languages", "ru-RU", "lexicon", "family.jsonl"), encoding="utf-8")
                          if l.strip() and json.loads(l)["id"] == "ru.lex.family.est"))
tree_row = json.loads(open(FAM_ABS, encoding="utf-8").read().split("\n")[find(row_lines(FAM_ABS), "ru.lex.family.est")])
held = set(json.loads(open(os.path.join(REPO, "scripts/data/derive-ru-forms-holdouts.jsonl")).readline())["held"])
old_surfs = {f["text"] for f in old_row["forms"]}
tree_surfs = {f["text"] for f in tree_row["forms"]}
delta = old_surfs - tree_surfs
log(f"    old-gen adds {len(delta)} surfaces on family.est; delta == held set: {delta == held & old_surfs} (held∩old = {len(held & old_surfs)})")
assert delta == held
log("    (i.e. the ONLY thing the unenforced generator re-imports is exactly the holdout's 57 surfaces)")

# [E] NEW generator --write on a fresh copy of the final tree changes NOTHING:
# the holdout data makes the split a fixed point, so --write can never
# resurrect withheld content.
SCR2 = SCR + "-new"
shutil.rmtree(SCR2, ignore_errors=True)
os.makedirs(os.path.join(SCR2, "scripts", "data"))
os.makedirs(os.path.join(SCR2, "languages", "ru-RU", "lexicon"))
shutil.copy2(os.path.join(REPO, "scripts", "derive-ru-forms.py"),
             os.path.join(SCR2, "scripts", "derive-ru-forms.py"))
shutil.copy2(os.path.join(REPO, "scripts", "data", "derive-ru-forms-holdouts.jsonl"),
             os.path.join(SCR2, "scripts", "data", "derive-ru-forms-holdouts.jsonl"))
for src in glob.glob(os.path.join(REPO, "languages", "ru-RU", "lexicon", "*.jsonl")):
    shutil.copy2(src, os.path.join(SCR2, "languages", "ru-RU", "lexicon"))
p = subprocess.run([PY, "scripts/derive-ru-forms.py", "--write"], cwd=SCR2,
                   capture_output=True, text=True)
assert p.returncode == 0, p.stderr[-400:]
changed2 = []
for f in sorted(glob.glob(os.path.join(SCR2, "languages", "ru-RU", "lexicon", "*.jsonl"))):
    name = os.path.basename(f)
    if open(f, encoding="utf-8").read() != open(
            os.path.join(REPO, "languages", "ru-RU", "lexicon", name),
            encoding="utf-8").read():
        changed2.append(name)
log(f"[E] NEW generator --write on final tree copy: shards changed = {changed2} (expect [])")
assert changed2 == []
log(f"    stats touched={json.loads(p.stdout)['touched']} added_forms={json.loads(p.stdout)['added_forms']} (expect 0/0)")

# [F] report mode stays ungated: read-only mode still exits 0 on the shrunk tree
p = subprocess.run([PY, "scripts/derive-ru-forms.py", "--report-lexeme-siblings"],
                   cwd=REPO, capture_output=True, text=True)
log(f"[F] --report-lexeme-siblings on final tree: exit={p.returncode} (expect 0, read-only mode never gated on holdouts)")
assert p.returncode == 0

with open("/home/hunter/.hermes/cache/scratch/rev-runner-rerun.log", "w") as f:
    f.write("\n".join(LOG) + "\n")
print("ALL PROOFS PASS")
