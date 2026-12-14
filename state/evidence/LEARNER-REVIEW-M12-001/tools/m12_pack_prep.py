#!/usr/bin/env python3
"""LEARNER-REVIEW-M12-001 pack prep — build the installed packs the days
331-360 walk will serve, so served bytes == repo HEAD text (229496682c):

- RU: HEAD pins 0.5.7 (FIX-M10-CONTENT-RU-002 landed: 225 new clips; the
  5291 pre-existing media rows are sha-identical to published 0.5.6,
  re-verified here). Build the installed dir from the clean HEAD worktree
  text; for each HEAD media row take the wav whose sha256 == the row:
  main-tree disk wavs first, published 0.5.6 archive (sha256-verified vs
  catalog pin 73da897b...) as fallback. Fail on any row with no match.
- JA: HEAD pins 0.4.17 (FIX-M9-CONTENT-JA-001 + FIX-M11-CONTENT-JA-001 +
  reading-punct guard + supply-audit fixes landed since published 0.4.13).
  Same build: worktree text + disk wavs (all 5350 rows verified matching
  pre-flight) + published 0.4.13 archive fallback.

Usage: python3 m12_pack_prep.py   (writes pack dirs + prep-report.json)
"""
import hashlib
import json
import shutil
import zipfile
import sys
from pathlib import Path

HOME = Path.home()
SCR = HOME / ".hermes/cache/scratch"
RU_LPK = SCR / "ru-ru-reference-0.5.6.lpk"
JA_LPK = SCR / "ja-jp-reference-0.4.13.lpk"
RU_SHA = "73da897bd12a202d6321a831977588f16a3371aae5b26f9be2ce5d9af802a5cf"
JA_SHA = "a0f40d9a74cc2931fd7e7c60cc77448322106d232d9e13db6d987755e21764e3"
WT = SCR / "lts-m12-review"          # clean worktree @ HEAD 229496682c
MAIN = Path("/home/hunter/game-dev/LTS")
RU_PACKS = HOME / ".hermes/sim-chains/lts-m12-ru-data/packs/org.openlanguage.ru-ru.reference"
JA_PACKS = HOME / ".hermes/sim-chains/lts-m12-ja-data/packs/org.openlanguage.ja-jp.reference"
EVID = Path(__file__).resolve().parent.parent
TEXT_EXT = {".jsonl", ".json", ".yaml", ".yml", ".md", ".txt"}


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_lpk(path: Path, want: str):
    got = sha256(path)
    if got != want:
        sys.exit(f"FATAL: {path.name} sha256 {got} != catalog pin {want}")
    print(f"lpk sha OK: {path.name}")


def pack_version(tag: str) -> str:
    for line in (WT / f"languages/{tag}/manifest.yaml").read_text().splitlines():
        if line.startswith("version:"):
            return line.split(":", 1)[1].strip().strip('"')
    sys.exit(f"FATAL: no version in {tag} manifest.yaml")


def prep(tag: str, lpk: Path, lpk_sha: str, packs_root: Path):
    verify_lpk(lpk, lpk_sha)
    src = WT / f"languages/{tag}"
    ver = pack_version(tag)
    dst = packs_root / ver
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("*.wav"))
    rows = [json.loads(l) for l in
            (src / "media/manifest.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    disk_media = MAIN / f"languages/{tag}/media"
    stat = {"disk": 0, "archive": 0, "fail": []}
    with zipfile.ZipFile(lpk) as z:
        arch_wav = {n.split("/")[-1]: n for n in z.namelist()
                    if n.startswith("media/") and n.endswith(".wav")}
        for r in rows:
            fname = r["file"].split("/")[-1]
            disk = disk_media / fname
            placed = dst / "media" / fname
            if disk.is_file() and sha256(disk) == r["sha256"]:
                shutil.copy2(disk, placed)
                stat["disk"] += 1
            elif fname in arch_wav:
                with z.open(arch_wav[fname]) as zin, placed.open("wb") as zout:
                    shutil.copyfileobj(zin, zout)
                if sha256(placed) == r["sha256"]:
                    stat["archive"] += 1
                else:
                    stat["fail"].append(r["id"])
                    placed.unlink()
            else:
                stat["fail"].append(r["id"])
    if stat["fail"]:
        print(f"{tag} FATAL: {len(stat['fail'])} rows with no wav matching HEAD "
              f"manifest sha256, e.g. {stat['fail'][:10]}")
        sys.exit(1)
    listed = {r["file"].split("/")[-1] for r in rows}
    strays = [p.name for p in (dst / "media").glob("*.wav") if p.name not in listed]
    if strays:
        sys.exit(f"FATAL: {len(strays)} unlisted wavs in install dir: {strays[:5]}")
    (packs_root / "current").write_text(ver)
    n_text = sum(1 for p in dst.rglob("*") if p.is_file() and p.suffix in TEXT_EXT)
    print(f"{tag} installed {ver}: text={n_text} rows={len(rows)} "
          f"wav_from_disk={stat['disk']} wav_from_archive={stat['archive']} strays=0")
    return {"installed": str(dst), "version": ver, "text_files": n_text,
            "rows": len(rows), "wav_from_disk": stat["disk"],
            "wav_from_archive": stat["archive"], "strays": 0}


def main():
    report = {"packs": {
        "ru": prep("ru-RU", RU_LPK, RU_SHA, RU_PACKS),
        "ja": prep("ja-JP", JA_LPK, JA_SHA, JA_PACKS),
    }}
    out = EVID / "sim/pack-prep-report.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("wrote", out)


if __name__ == "__main__":
    main()
