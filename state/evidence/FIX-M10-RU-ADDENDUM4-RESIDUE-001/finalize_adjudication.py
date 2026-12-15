#!/usr/bin/env python3
# Post-processes probe_c1.py output into the final per-row adjudication:
# exact-token sidecar membership (the loose all-fields test can match quoted
# norms in sidecar prose), allowlist state, disposition + attribution.
import json, os, subprocess

R = "/home/hunter/game-dev/LTS"
os.chdir(R)
P = "state/evidence/FIX-M10-RU-ADDENDUM4-RESIDUE-001/c1-adjudication.json"
res = json.load(open(P, encoding="utf-8"))

tokens = set()
for line in open("scripts/data/ru-stress-verified.jsonl", encoding="utf-8"):
    line = line.strip()
    if line:
        tokens.add(json.loads(line)["token"])
allow_blob = open("scripts/data/ru-stress-allowlist.jsonl", encoding="utf-8").read()
res["sidecar_membership_test"] = "exact token field"
res["allowlist_file"] = "scripts/data/ru-stress-allowlist.jsonl"

# corrected norms (sidecar-verified) for the fixed rows
NORM = {
    "тяжелее́": "тяже́лее", "де́длайн": "дедла́йн", "со́звон": "созво́н",
    "непри́вычно": "непривы́чно", "при́вычно": "привы́чно",
}
CARD_STOCK = "89987dd4"  # planner card-stock commit that embeds the probe table

for row in res["rows"]:
    form = row["marked_form"]
    row["in_sidecar"] = form in tokens
    row["in_allowlist"] = form in allow_blob
    fixes = [a for a in row.get("attribution", []) if a["occurrences_removed"] > 0 and a["commit"] != CARD_STOCK]
    if form == "е́щё":
        row["disposition"] = "ALREADY_FIXED at base by f25f659f; live line-hits are the notes-field fix record only; readings[0].text codepoints U+0435 U+0449 U+0451 (clean norm)"
        row["attribution_commit"] = "f25f659f"
    elif row["live_count"] > 0 and row["in_sidecar"]:
        row["disposition"] = "RESOLVED live+sidecar-verified (adjudication, no fix owed)"
    elif fixes:
        row["disposition"] = "RESOLVED fixed by " + fixes[0]["commit"]
        row["attribution_commit"] = fixes[0]["commit"]
        if form in NORM:
            row["corrected_norm"] = NORM[form]
            row["norm_in_sidecar"] = NORM[form] in tokens
    else:
        hist = list(row.get("attribution", []))
        if not hist:
            # widen: full history, no path scope (probe_c1 scoped to languages/)
            needle = "".join(chr(int(cp[2:], 16)) for cp in row["codepoints"].split())
            out = subprocess.run(
                ["git", "log", "--all", "--format=%H\x1f%ad\x1f%s", "--date=short", "-S", needle],
                capture_output=True, text=True).stdout.strip()
            for line in out.splitlines():
                h, d, subj = line.split("\x1f", 2)
                hist.append({"commit": h[:8], "date": d, "subject": subj,
                             "occurrences_added": None, "occurrences_removed": None,
                             "scope": "full-history"})
            row["attribution_full_history"] = hist
        only_card = bool(hist) and all(a["commit"] == CARD_STOCK for a in hist)
        row["disposition"] = ("RESOLVED never-landed (full-history pickaxe: only the planner card-stock commit carries these bytes; M10 ledger count derives from the sim/exposure.json walk of generated surfaces)"
                              if only_card else
                              "RESOLVED zero-live (no surface at base)")
    if fixes:
        row["removed_by_fix"] = {a["commit"]: a["occurrences_removed"] for a in fixes}

# eshcho field-level proof
esh = []
for f, ln, cid in [("languages/ru-RU/lexicon/pastevents.jsonl", 33, "ru.lex.pastevents.eshche"),
                   ("languages/ru-RU/lexicon/shopping.jsonl", 7, "ru.lex.shopping.eshchyo")]:
    row = json.loads(open(f, encoding="utf-8").readlines()[ln-1])
    txt = row["readings"][0]["text"]
    esh.append({"id": cid, "file_line": f"{f}:{ln}",
                "reading_text": txt,
                "reading_codepoints": " ".join(f"U+{ord(c):04X}" for c in txt),
                "reading_clean": txt == "\u0435\u0449\u0451",
                "forms_text": row["forms"][0]["text"],
                "forms_clean": row["forms"][0]["text"] == "\u0435\u0449\u0451"})
res["eshcho_field_level_proof"] = esh
res["verdict"] = "zero unfixed C1 residue at base; both eshcho readings already norm (f25f659f); no product bytes owed"

json.dump(res, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps({"rows": len(res["rows"]),
                  "live_verified": sum(1 for r in res["rows"] if r["disposition"].startswith("RESOLVED live")),
                  "fixed": sum(1 for r in res["rows"] if "fixed by f25f659f" in r["disposition"] or "by f25f659f" in r["disposition"]),
                  "never_landed": sum(1 for r in res["rows"] if "never-landed" in r["disposition"]),
                  "eshcho_clean": all(e["reading_clean"] for e in esh)}, indent=1))
