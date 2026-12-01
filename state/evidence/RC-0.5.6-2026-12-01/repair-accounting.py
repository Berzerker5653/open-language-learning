#!/usr/bin/env python3
"""Repair pass for RC-0.5.6-2026-12-01 accounting + repaired-row spot check.

The battery run's member-accounting and ee01f4b5 spot-check blocks failed with
FileNotFoundError because the baseline file in RC-0.5.4-2026-11-29 is named
members-ru-RU.txt (the 0.5.5-era naming), not members-ru.txt. The build, gates,
inspect, install round-trip and install-gate proof were all green; this re-runs
only the two blocks that touch the baseline file, against the SAME built
archive, members list and installed store. Writes:
  diff-054-to-0.5.6-ru-RU.txt (+ .changes.txt), repaired-rows-spotcheck.txt
"""
import hashlib, json, subprocess, sys, pathlib

MAIN = "/home/hunter/game-dev/LTS"
E = MAIN + "/state/evidence/RC-0.5.6-2026-12-01"
P = MAIN + "/state/evidence/RC-0.5.4-2026-11-29"
WT = "/home/hunter/.hermes/cache/scratch/lts-pub-ru056/work"
D = WT + "/dist/rc-ru056"
store = pathlib.Path(open(D + "/latest-ru.store").read().strip())
memb_new = E + "/members-ru.txt"
memb_old = P + "/members-ru-RU.txt"

# ---- member accounting (comm logic mirrored from build-rc-ru-0.5.6.sh) ----
def comm(f1, f2, mode):
    return subprocess.run(["comm", mode, f1, f2], capture_output=True, text=True,
                          env={"LC_ALL": "C"}).stdout

def paths(f):
    out = []
    for l in open(f):
        parts = l.split(" ", 2)
        if len(parts) == 3:
            out.append(parts[2].rstrip("\n"))
    return sorted(out)

def lines_by_path(f):
    d = {}
    for l in open(f):
        parts = l.split(" ", 2)
        if len(parts) == 3:
            d[parts[2].rstrip("\n")] = l.rstrip("\n")
    return d

new_lines = open(memb_new).read().splitlines()
old_lines = open(memb_old).read().splitlines()
identical = sum(1 for l in new_lines if l in set(old_lines))
added = [l for l in new_lines if l not in set(old_lines)]
removed = [l for l in old_lines if l not in set(new_lines)]
dn, do = lines_by_path(memb_new), lines_by_path(memb_old)
changed_paths = [p for p in sorted(set(dn) & set(do)) if dn[p] != do[p]]

# attribute changed paths to commits between the 0.5.4 tag and HEAD
attrib = {}
for pth in changed_paths:
    rel = pth.split("/", 1)[1] if pth.startswith(("languages/", "docs/")) else pth
    attrib.setdefault(rel, set())

def gitlog(revrange, path):
    r = subprocess.run(["git", "-C", MAIN, "log", "--format=%h", revrange, "--", path],
                       capture_output=True, text=True).stdout.split()
    return r

# group by top-level area for attribution buckets
buckets = {}
for pth in changed_paths:
    key = pth.split("/")[0] if "/" in pth else pth
    if key == "media":
        key = "media/" + pth.split("/")[2] if pth.count("/") >= 2 and pth.split("/")[1] == "media" else key
    buckets.setdefault(key, []).append(pth)

with open(E + "/diff-054-to-0.5.6-ru-RU.txt", "w") as out:
    out.write("--- ru-RU: PUBLISHED 0.5.4 (KEEP as rollback) -> CANDIDATE 0.5.6 (bytes + 12-hex hash + path) ---\n")
    out.write(f"published 0.5.4 members = {len(old_lines)}   candidate 0.5.6 members = {len(new_lines)}\n")
    out.write(f"identical (size+hash)   = {identical}\n")
    out.write("added in 0.5.6:\n")
    out.write("\n".join(added) + ("\n" if added else ""))
    out.write("removed in 0.5.6:\n")
    out.write("\n".join(removed) + ("\n" if removed else ""))
    out.write("changed-bytes (present on both sides, different size/hash):\n")
    for p in changed_paths:
        out.write(f"CHANGED {p}\n    0.5.6: {dn[p]}\n    0.5.4: {do[p]}\n")
    out.write(f"\nchanged_paths={len(changed_paths)} added={len(added)} removed={len(removed)} identical={identical}\n")
with open(E + "/diff-054-to-0.5.6-ru-RU.changes.txt", "w") as out:
    for p in changed_paths:
        out.write(f"CHANGED {p}\n    0.5.6: {dn[p]}\n    0.5.4: {do[p]}\n")

print(f"ACCOUNTING identical={identical} added={len(added)} removed={len(removed)} changed={len(changed_paths)}")
# quick buckets for the report
media_changed = [p for p in changed_paths if "/media/" in p and p.endswith(".wav")]
media_added = [p for p in added if "/media/" in p and p.endswith(".wav")]
print(f"media_wav changed={len(media_changed)} added={len(media_added)}")
other_changed = [p for p in changed_paths if not (p.endswith('.wav') and '/media/' in p)]
other_added = [p for p in added if not (p.endswith('.wav') and '/media/' in p)]
other_removed = [p for p in removed if not (p.endswith('.wav') and '/media/' in p)]
print("other_changed=", other_changed[:40])
print("other_added=", other_added[:40])
print("other_removed=", other_removed[:40])

# ---- ee01f4b5 repaired-row spot check against the installed store ----
ids = ["ru.sent.cp.p18", "ru.sent.cp.p20", "ru.sent.cp.p21"]
want = {}
man = pathlib.Path(MAIN + "/languages/ru-RU/media/manifest.jsonl")
for line in man.read_text(encoding="utf-8").splitlines():
    line = line.strip()
    if not line:
        continue
    r = json.loads(line)
    if r["id"] in ids:
        want[r["id"]] = (r["sha256"], r["bytes"])

def member_hash(members_file, rid):
    for l in open(members_file, encoding="utf-8"):
        if l.rstrip().endswith(f" media/{rid}.wav"):
            return l.split()[1]
    return None

wavs = {p.name: p for p in store.rglob("media/*.wav")}
diff_quiet = subprocess.run(
    ["git", "-C", MAIN, "diff", "--quiet", "ee01f4b5", "HEAD", "--", "languages/ru-RU/media/manifest.jsonl"],
    capture_output=True)
ok = True
lines = []
lines.append("-- ee01f4b5 repaired-row spot check (installed 0.5.6 archive vs HEAD manifest rows) --")
lines.append("manifest-unchanged-since-ee01f4b5: VERIFIED" if diff_quiet.returncode == 0
             else "manifest-unchanged-since-ee01f4b5: FAILED (manifest drifted after the fix commit)")
for rid in ids:
    sha_want, bytes_want = want[rid]
    p = wavs[f"{rid}.wav"]
    got = hashlib.sha256(p.read_bytes()).hexdigest(); size = p.stat().st_size
    old12 = member_hash(memb_old, rid)
    drift = "CHANGED vs published" if old12 != sha_want[:12] else "SAME as published (BAD: fix missing!)"
    if got != sha_want or size != bytes_want:
        ok = False; verdict = "MISMATCH"
    else:
        verdict = "OK"
    lines.append(f"{rid}: installed sha {got[:16]}… size {size} -> {verdict}; {drift} (0.5.4 members hash {old12})")
lines.append("REPAIRED_ROWS_SPOTCHECK " + ("VERIFIED" if ok else "FAIL"))
lines.append("")
lines.append("(repair pass: this file is the corrected re-run of the spot-check block whose first")
lines.append(" attempt died on the baseline filename members-ru.txt vs members-ru-RU.txt; the")
lines.append(" archive/store are the same artifacts gated green in SUMMARY.txt)")
(E + "/repaired-rows-spotcheck.txt")
open(E + "/repaired-rows-spotcheck.txt", "w").write("\n".join(lines) + "\n")
print(lines[-5])
