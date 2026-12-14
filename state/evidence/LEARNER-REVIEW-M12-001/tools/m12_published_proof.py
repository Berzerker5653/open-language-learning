#!/usr/bin/env python3
"""LEARNER-REVIEW-M12-001 — republish-window proof (HEADLINE re-check).

M11 proved: RU 0.5.6 published == HEAD (rows rode, fix unlanded); JA fixed
M10-D rows repo-side pending republish; supply-audit 0.4.15 WIP must not
republish before its 6-surviving-string scope extension.

M12 re-runs the sha-verified archive + HEAD-text-diff method at the new
HEAD (FIX-M11-CONTENT-JA-001 + FIX-M9-CONTENT-JA-001 landed; RU-002 landed
at pack source but the 0.5.6->0.5.7 version bump is still uncommitted WIP):

  expectation: RU published 0.5.6 now DIFFERS from HEAD text (RU-002 fix
  landed repo-side, pending republish; HEAD still pins the 0.5.6 string);
  JA published 0.4.13 differs from HEAD 0.4.17 (fix lanes landed repo-side).

Defect-string exposure is re-counted over BOTH published archive bytes and
HEAD bytes, NFC and NFD, for:
  - the 36 RU strings of M10 C1 (addendum-4, class section),
  - the 37 JA strings of M10 C2 (M9-D rows),
  - all 40 M10-D-001..040 ledger rows (defect quote from the row header),
  - all 23 M11-D-001..023 ledger rows (defect string from the table row).

Outputs under sim/: published-archive-proof.json (string exposure per pack),
head-vs-published-text-diff.json (per-pack file-level verdicts),
published-text-diff-raw.json (raw per-file scan object).
"""
import hashlib
import json
import re
import unicodedata
import zipfile
from pathlib import Path

HOME = Path.home()
SCR = HOME / ".hermes/cache/scratch"
EVID = Path(__file__).resolve().parent.parent
M10 = EVID.parent / "LEARNER-REVIEW-M10-001"
M11 = EVID.parent / "LEARNER-REVIEW-M11-001"
WT = SCR / "lts-m12-review"
CATALOG = json.loads((WT / "catalog/packs.json").read_text())
PACKS = {p["locale"].lower().replace("-", "_").replace("ru_ru", "ru-0.5.6").replace("ja_jp", "ja-0.4.13"): p
         for p in CATALOG["packs"]}
LPK = {"ru-0.5.6": SCR / "ru-ru-reference-0.5.6.lpk", "ja-0.4.13": SCR / "ja-jp-reference-0.4.13.lpk"}
HEAD_TREE = {"ru-0.5.6": WT / "languages/ru-RU", "ja-0.4.13": WT / "languages/ja-JP"}
TEXT_EXT = {".jsonl", ".json", ".yaml", ".yml", ".md", ".txt"}


def sha256_file(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def defect_strings():
    out = {"ru": {}, "ja": {}}
    m10p = json.loads((M10 / "sim/published-archive-proof.json").read_text())
    for s in m10p["packs"]["ru-0.5.6"]["strings"]:
        out["ru"][f"C1:{s}"] = s
    for s in m10p["packs"]["ja-0.4.13"]["strings"]:
        out["ja"][f"C2:{s}"] = s
    row_re = re.compile(r"^- \*\*(M10-D-\d+)\*\* \[(ru|ja)\] \d+\. \[[^\]]*\] (.+)$")
    for line in (M10 / "defect-ledger.md").read_text(encoding="utf-8").splitlines():
        m = row_re.match(line)
        if m:
            out[m.group(2)][f"{m.group(1)}:{m.group(3)}"] = m.group(3)
    # M11 ledger is a markdown table: | id | pack | day | string | quote | class | fix |
    for line in (M11 / "defect-ledger.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\| (M11-D-\d+) \| (ru|ja) \| \d+ \| ([^|]+?) \|", line)
        if m:
            s = m.group(3).strip()
            out[m.group(2)][f"{m.group(1)}:{s}"] = s
    return out


def scan_archive_texts(lpk):
    out = {}
    with zipfile.ZipFile(lpk) as z:
        for name in z.namelist():
            if name == "MANIFEST.json":
                continue
            if Path(name).suffix in TEXT_EXT:
                out[name] = z.read(name)
    return out


def count_str(data: bytes, s: str):
    res = {}
    for form in ("NFC", "NFD"):
        t = unicodedata.normalize(form, data.decode("utf-8", "replace"))
        res[f"substr_{form.lower()}"] = t.count(unicodedata.normalize(form, s))
    return res


def main():
    report = {"generated": "2026-12-04", "catalog": "catalog/packs.json",
              "method": "sha-verified archive + HEAD-text-diff (M10/M11 method, M12 defect set)"}
    raw = {}
    defects = defect_strings()
    for key in ("ru-0.5.6", "ja-0.4.13"):
        pack = PACKS[key]
        lpk = LPK[key]
        want = pack["sha256"]
        got = sha256_file(lpk)
        assert got == want, f"{key}: archive sha {got} != catalog pin {want}"
        print(f"{key}: archive sha OK {got[:12]}")
        arch = scan_archive_texts(lpk)
        head = HEAD_TREE[key]
        head_map = {str(p.relative_to(head)): p.read_bytes() for p in head.rglob("*")
                    if p.is_file() and p.suffix in TEXT_EXT}
        files_both = sorted(set(arch) & set(head_map))
        differing = [f for f in files_both if arch[f] != head_map[f]]
        only_arch = sorted(set(arch) - set(head_map))
        only_head = sorted(set(head_map) - set(arch))
        raw[key] = {"files_compared": len(files_both),
                    "files_identical": len(files_both) - len(differing),
                    "differing_files": differing, "archive_only": only_arch,
                    "head_only": only_head}
        print(f"{key}: text files both={len(files_both)} identical={len(files_both)-len(differing)} "
              f"differing={len(differing)} arch_only={len(only_arch)} head_only={len(only_head)}")
        loc = "ru" if key.startswith("ru") else "ja"
        strings = {}
        for label, s in defects[loc].items():
            c_arch = {"substr_nfc": 0, "substr_nfd": 0, "files": []}
            c_head = {"substr_nfc": 0, "substr_nfd": 0, "files": []}
            for f, data in arch.items():
                c = count_str(data, s)
                if c["substr_nfc"] or c["substr_nfd"]:
                    c_arch["files"].append(f)
                    c_arch["substr_nfc"] += c["substr_nfc"]
                    c_arch["substr_nfd"] += c["substr_nfd"]
            for f, data in head_map.items():
                c = count_str(data, s)
                if c["substr_nfc"] or c["substr_nfd"]:
                    c_head["files"].append(f)
                    c_head["substr_nfc"] += c["substr_nfc"]
                    c_head["substr_nfd"] += c["substr_nfd"]
            strings[label] = {"published": c_arch, "head": c_head}
        report["packs"] = report.get("packs", {})
        report["packs"][key] = {
            "url": pack["url"], "sha256": got,
            "published_still_present": sum(1 for v in strings.values()
                                           if v["published"]["substr_nfc"] or v["published"]["substr_nfd"]),
            "head_still_present": sum(1 for v in strings.values()
                                      if v["head"]["substr_nfc"] or v["head"]["substr_nfd"]),
            "total_strings": len(strings),
            "strings": strings,
        }
    sim = EVID / "sim"
    (sim / "published-archive-proof.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    diff = {k: {kk: raw[k][kk] for kk in ("files_compared", "files_identical", "differing_files",
                                          "archive_only", "head_only")} for k in raw}
    diff["verdict"] = {
        "ru": "byte-identical published==HEAD" if not raw["ru-0.5.6"]["differing_files"] else "differs (RU-002 fix repo-side, pending republish)",
        "ja": "byte-identical published==HEAD" if not raw["ja-0.4.13"]["differing_files"] else "differs (fix lanes repo-side, pending republish)",
    }
    (sim / "head-vs-published-text-diff.json").write_text(
        json.dumps(diff, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (sim / "published-text-diff-raw.json").write_text(
        json.dumps(raw, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("verdict:", diff["verdict"])
    for key in ("ru-0.5.6", "ja-0.4.13"):
        p = report["packs"][key]
        print(f"{key}: published-present {p['published_still_present']}/{p['total_strings']}, "
              f"head-present {p['head_still_present']}/{p['total_strings']}")


if __name__ == "__main__":
    main()
