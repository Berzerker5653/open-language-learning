#!/usr/bin/env python3
"""LEARNER-REVIEW-M11-001 controller verdict verifier (m10_verify pattern).

Checks, over review/chunks/index.json:
1. every chunk has a verdict file in review/verdicts/;
2. verdict item numbers == chunk item numbers (exact set per file);
3. every fix line carries >=1 quoted segment (len>=3) present VERBATIM in the
   chunk bytes (hardening rule 1 auto-FP check);
4. citation-shape flags: RU fix lines should carry a table/gramota/wiktionary
   cite; JA fix lines should carry a jmdict cite (hardening rules 2/3/5) —
   flagged, dismissal decided at adjudication.

Usage: python3 m11_verify_verdicts.py [--fix-report]
Writes sim/verdict-verify.json; prints summary. Exit 1 on any hard gap.
"""
import json, re, sys
from pathlib import Path

EVID = Path(__file__).resolve().parent.parent
CH = EVID / "review" / "chunks"
VD = EVID / "review" / "verdicts"
SIM = EVID / "sim"

Q = re.compile(r'"([^"]{3,})"')
CHUNK_ITEM = re.compile(r"^(\d+)\. ", re.M)
VERDICT = re.compile(r"^item (\d+): (ok|fix|known-limit)[:\s]", re.M)

def main():
    index = json.loads((CH / "index.json").read_text())
    report = {"missing": [], "number_gaps": [], "quote_fails": [],
              "cite_flags": [], "files_ok": 0}
    tot = {"ok": 0, "fix": 0, "kl": 0}
    for ent in index:
        cf, vf = CH / f"{ent['chunk']}.md", VD / f"{ent['chunk']}.md"
        if not vf.exists():
            report["missing"].append(ent["chunk"]); continue
        ctext = cf.read_text()
        vtext = vf.read_text()
        n_pos = len(CHUNK_ITEM.findall(ctext))
        clines = CHUNK_ITEM.split(ctext)  # not used; positional below
        citems = set(range(1, n_pos + 1))
        vitems = {}
        for n, cls in VERDICT.findall(vtext):
            vitems[int(n)] = cls
        if set(vitems) != citems:
            report["number_gaps"].append(
                {"chunk": ent["chunk"], "missing_in_verdicts": sorted(citems - set(vitems)),
                 "extra_in_verdicts": sorted(set(vitems) - citems)})
        for n, cls in vitems.items():
            tot["ok" if cls == "ok" else ("fix" if cls == "fix" else "kl")] += 1
            if cls != "fix":
                continue
            m = re.search(rf"^item {n}: fix[:\s](.*)$", vtext, re.M)
            line = m.group(1) if m else ""
            quotes = Q.findall(line)
            present = [q for q in quotes if q in ctext]
            if not present:
                # positional identity: does item n of the chunk contain any quoted string?
                pos_lines = [ln for ln in ctext.splitlines() if re.match(rf"^\d+\. ", ln)]
                pos_line = pos_lines[n - 1] if 1 <= n <= len(pos_lines) else ""
                if not any(q in pos_line for q in quotes):
                    report["quote_fails"].append({"chunk": ent["chunk"], "item": n, "quotes": quotes[:3]})
            is_ru = ent["pack"] == "ru"
            cite_ok = bool(re.search(r"table \[\[|gramota|wiktionary", line, re.I)) if is_ru \
                else bool(re.search(r"jmdict", line, re.I))
            if not cite_ok:
                report["cite_flags"].append({"chunk": ent["chunk"], "item": n,
                                             "line": line[:160]})
        report["files_ok"] += 1
    (SIM / "verdict-verify.json").write_text(json.dumps({"totals": tot, **report}, ensure_ascii=False, indent=1))
    hard = len(report["missing"]) + len(report["number_gaps"]) + len(report["quote_fails"])
    print(f"verdicts {report['files_ok']}/{len(index)} | items ok {tot['ok']} fix {tot['fix']} kl {tot['kl']} | "
          f"missing {len(report['missing'])} number_gaps {len(report['number_gaps'])} "
          f"quote_fails {len(report['quote_fails'])} cite_flags {len(report['cite_flags'])}")
    for k in ("missing", "number_gaps", "quote_fails"):
        if report[k]:
            print(k, json.dumps(report[k][:8], ensure_ascii=False))
    sys.exit(1 if hard else 0)

if __name__ == "__main__":
    main()
