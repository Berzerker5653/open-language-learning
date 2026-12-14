#!/usr/bin/env python3
"""FIX-JA-LEXICON-V1-CI-RED-001 verification harness (evidence producer).

Three measurements, all on real data, no repo files mutated:

A) Historical replay: run the OLD rule (HEAD version of the script) and the NEW
   working-tree rule against the 2026-10-05 corrupted pack tree (commit 188d89c5,
   the commit that carries the ai-screening fix_reading corruption). If the
   narrowing disarmed the gate, the new rule would miss those rows.

B) Today's tree: old-rule set vs new-rule set; the delta must be exactly the 67
   flagged rows (and nothing else), i.e. the narrowing changed no other verdict.

C) Mutation test on a copy of today's pack: the corruption class injected into
   real supply rows must still red the gate.
"""
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path("/home/hunter/game-dev/LTS")
SCRATCH = Path("/home/hunter/.hermes/cache/scratch/jalex")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def load_head_version(out_path):
    out_path.write_bytes(subprocess.run(
        ["git", "-C", str(REPO), "show", "HEAD:scripts/check_ja_lexicon.py"],
        capture_output=True).stdout)
    return load(out_path, "old_gate")


old = load_head_version(SCRATCH / "old_gate.py")
new = load(REPO / "scripts/check_ja_lexicon.py", "new_gate")

print("== A) historical replay: corrupted tree at 188d89c5 ==")
hist = SCRATCH / "hist-188d89c5"
if not hist.exists():
    subprocess.run(["git", "-C", str(REPO), "worktree", "add", "--detach",
                    str(hist), "188d89c5"], check=True, capture_output=True)
hist_pack = hist / "languages/ja-JP"
oh, oa, _ = old.check(hist_pack)
nh, na, _ = new.check(hist_pack)
print(f"  pack rows: {sum(1 for _ in new.iter_rows(hist_pack))}")
print(f"  OLD rule: {len(oa)} violation(s), {len(oh)} hard")
print(f"  NEW rule: {len(na)} violation(s), {len(nh)} hard")
oset = {v.split()[0] for v in oh}
nset = {v.split()[0] for v in nh}
print(f"  old-hard set == new-hard set: {oset == nset} (old {len(oset)}, new {len(nset)})")
print(f"  rows the NEW rule MISSES that the OLD caught: {sorted(oset - nset)}")
print("  sample corrupted rows still caught by the NEW rule:")
for v in nh[:5]:
    print("   ", v)

print("\n== B) today's tree: old vs new verdict delta ==")
pack = REPO / "languages/ja-JP"
oh2, oa2, od = old.check(pack)
nh2, na2, nd = new.check(pack)
oset2 = {v.split()[0] for v in oh2}
nset2 = {v.split()[0] for v in nh2}
print(f"  OLD: {len(oa2)} violation(s) ({len(oh2)} hard)  NEW: {len(na2)} violation(s) ({len(nh2)} hard)")
print(f"  NEW no longer flags ({len(oset2 - nset2)}): supply-ja2 "
      f"{sum(1 for i in (oset2 - nset2) if '.sup2.' in i or '.supply.' in i)},"
      f" other {sorted(i for i in (oset2 - nset2) if '.sup2.' not in i and '.supply.' not in i)}")
print(f"  NEW newly flags ({len(nset2 - oset2)}): {sorted(nset2 - oset2)}")
print(f"  report-only loanword drift identical: {od == nd} ({len(nd)} fields)")

print("\n== C) mutation test on a copy of today's pack ==")
mp = SCRATCH / "mutated-pack"
if mp.exists():
    shutil.rmtree(mp)
(mp / "lexicon").mkdir(parents=True)
for f in (pack / "lexicon").glob("*.jsonl"):
    shutil.copy(f, mp / "lexicon" / f.name)


def mutate(target_id, fn):
    for f in (mp / "lexicon").glob("*.jsonl"):
        lines = f.read_text(encoding="utf-8").splitlines()
        hit = False
        for i, raw in enumerate(lines):
            if not raw.strip():
                continue
            r = json.loads(raw)
            if r.get("id") == target_id:
                fn(r)
                lines[i] = json.dumps(r, ensure_ascii=False)
                hit = True
        if hit:
            f.write_text("\n".join(lines) + "\n", encoding="utf-8")
            return f.name
    raise SystemExit(f"row not found: {target_id}")


cases = {
    "C1 drifted kana reading (real row, kanji surface kept)": (
        "ja.lex.sup2.relationships.yurusu",
        lambda r: r["readings"].__setitem__(0, {"text": "ゆるざく", "script": "hiragana"})),
    "C2 drifted kana FORM away from the reading (same class, other side)": (
        "ja.lex.sup2.comm.hayameru",
        lambda r: r["forms"].__setitem__(1, {"text": "はやる", "script": "hiragana",
                                             "is_primary": False})),
    "C3 D-009 exact word swap (かえります→かえりざく on the real kaerimasu row)": (
        "ja.lex.verbs.kaerimasu",
        lambda r: [r["forms"].__setitem__(0, {"text": "かえります", "script": "hiragana",
                                              "is_primary": True}),
                   r["readings"].__setitem__(0, {"text": "かえりざく", "script": "hiragana"})]),
    "C4 kana surface removed from a supply verb row": (
        "ja.lex.sup2.parcel.shuuka",
        lambda r: r.__setitem__("forms", [f for f in r["forms"] if f.get("script") != "hiragana"])),
}
for label, (rid, fn) in cases.items():
    if mp.exists():
        shutil.rmtree(mp)
    (mp / "lexicon").mkdir(parents=True)
    for f in (pack / "lexicon").glob("*.jsonl"):
        shutil.copy(f, mp / "lexicon" / f.name)
    where = mutate(rid, fn)
    h, _, _ = new.check(mp)
    hit = [v for v in h if v.split()[0] == rid]
    print(f"  {label}\n    file={where} -> hard={len(h)}, this row reported: {bool(hit)}")
    if hit:
        print(f"    {hit[0][:150]}")
    assert hit, f"mutation not caught: {label}"

print("\nALL MUTATIONS CAUGHT")
