#!/usr/bin/env python3
"""FIX-M10-RU-ADDENDUM4-RESIDUE-001 — class-C1 per-row adjudication probe.

Method (frozen in state/notes/FIX-M10-RU-ADDENDUM4-RESIDUE-001.md):
  every Cyrillic search string is built in code from \\uXXXX escapes (transport
  normalization silently drops combining marks — repo pitfall); live occurrences
  are grepped under languages/ (skipping .git/target/node_modules/dist/media);
  membership is tested against scripts/data/ru-stress-verified.jsonl (and the
  allowlist). Zero-live rows get git-pickaxe attribution.
"""
import json, os, subprocess, sys

REPO = "/home/hunter/game-dev/LTS"
os.chdir(REPO)

# ---- forms built ONLY from escapes -------------------------------------
FORMS = [
    # planner-probed 12
    ("Добр́о",     "\u0414\u043e\u0431\u0440\u0301\u043e"),
    ("тяжелее́",  "\u0442\u044f\u0436\u0435\u043b\u0435\u0435\u0301"),
    ("обе́д",       "\u043e\u0431\u0435\u0301\u0434"),
    ("плате́ж",     "\u043f\u043b\u0430\u0442\u0435\u0301\u0436"),
    ("счет́",       "\u0441\u0447\u0435\u0442\u0301"),
    ("врачи́ха",  "\u0432\u0440\u0430\u0447\u0438\u0301\u0445\u0430"),
    ("вы́берите",  "\u0432\u044b\u0301\u0431\u0435\u0440\u0438\u0442\u0435"),
    ("побед́а",     "\u043f\u043e\u0431\u0435\u0434\u0301\u0430"),
    ("аќция",       "\u0430\u043a\u0301\u0446\u0438\u044f"),
    ("крова́ть",  "\u043a\u0440\u043e\u0432\u0430\u0301\u0442\u044c"),
    ("де́длайн",   "\u0434\u0435\u0301\u0434\u043b\u0430\u0439\u043d"),
    ("со́звон",     "\u0441\u043e\u0301\u0437\u0432\u043e\u043d"),
    # the 5 the planner named but never probed
    ("трина́дцать", "\u0442\u0440\u0438\u043d\u0430\u0301\u0434\u0446\u0430\u0442\u044c"),
    ("Хоро́шее",      "\u0425\u043e\u0440\u043e\u0301\u0448\u0435\u0435"),
    ("прие́мная",  "\u043f\u0440\u0438\u0435\u0301\u043c\u043d\u0430\u044f"),
    ("непри́вычно", "\u043d\u0435\u043f\u0440\u0438\u0301\u0432\u044b\u0447\u043d\u043e"),
    ("при́вычно",   "\u043f\u0440\u0438\u0301\u0432\u044b\u0447\u043d\u043e"),
    # the 2 eshcho double-stress surfaces (M10-D-040 defect bytes:
    # e+U+0301 with the precomposed yo character = two stresses)
    ("е́щё",       "\u0435\u0301\u0449\u0451"),
    ("Е́щё",       "\u0415\u0301\u0449\u0451"),
    # defensive variant: e+U+0301 before plain о (no yo) — probe to be sure
    ("е́що(variant)", "\u0435\u0301\u0449\u043e"),
]

SKIP_DIRS = {".git", "target", "node_modules", "dist", "media", ".venv"}

def live_hits(s):
    hits = []
    for root, dirs, files in os.walk("languages"):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for fn in files:
            p = os.path.join(root, fn)
            try:
                with open(p, encoding="utf-8") as fh:
                    for i, line in enumerate(fh, 1):
                        if s in line:
                            hits.append((p, i))
            except (UnicodeDecodeError, OSError):
                pass
    return hits

# ---- sidecar + allowlist ------------------------------------------------
sidecar = set()
with open("scripts/data/ru-stress-verified.jsonl", encoding="utf-8") as fh:
    for line in fh:
        line = line.strip()
        if not line:
            continue
        rec = json.loads(line)
        # tolerate schema variants: collect any string field that could carry the surface
        for v in rec.values():
            if isinstance(v, str):
                sidecar.add(v)
allow = []
for cand in ("scripts/data/ru-stress-allow.jsonl", "scripts/data/ru-stress-allowlist.jsonl"):
    if os.path.exists(cand):
        with open(cand, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    allow.append(line)

def sidecar_member(s):
    # exact-surface membership: the sidecar 'surface'-like field equal to the marked form
    return s in sidecar

# ---- pickaxe attribution -------------------------------------------------
def attribution(s, path="languages"):
    """newest commits that changed occurrence count of s under path"""
    out = subprocess.run(
        ["git", "log", "--format=%H\x1f%ad\x1f%s", "--date=short", "-S", s, "--", path],
        capture_output=True, text=True).stdout.strip()
    rows = []
    for line in out.splitlines():
        h, d, subj = line.split("\x1f", 2)
        # direction: count occurrences introduced(+) or removed(-) by this commit
        diff = subprocess.run(["git", "show", "--format=", "--unified=0", h, "--", path],
                              capture_output=True, text=True).stdout
        added = sum(l[1:].count(s) for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++"))
        removed = sum(l[1:].count(s) for l in diff.splitlines() if l.startswith("-") and not l.startswith("---"))
        rows.append({"commit": h[:8], "date": d, "subject": subj,
                     "occurrences_added": added, "occurrences_removed": removed})
    return rows

HEAD = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
result = {"head": HEAD, "sidecar_file": "scripts/data/ru-stress-verified.jsonl",
          "sidecar_record_count": len([l for l in open("scripts/data/ru-stress-verified.jsonl", encoding="utf-8") if l.strip()]),
          "allowlist_entries": len(allow), "rows": []}

for label, s in FORMS:
    hits = live_hits(s)
    row = {
        "marked_form": label,
        "codepoints": " ".join(f"U+{ord(c):04X}" for c in s),
        "live_count": len(hits),
        "live_locations": [f"{p}:{i}" for p, i in hits],
        "in_sidecar": sidecar_member(s),
    }
    if not hits:
        row["attribution"] = attribution(s)
    result["rows"].append(row)
    print(json.dumps(row, ensure_ascii=False), flush=True)

out_json = os.path.join("state/evidence/FIX-M10-RU-ADDENDUM4-RESIDUE-001", "c1-adjudication.json")
os.makedirs(os.path.dirname(out_json), exist_ok=True)
with open(out_json, "w", encoding="utf-8") as fh:
    json.dump(result, fh, ensure_ascii=False, indent=2)
print("\nwrote", out_json)
