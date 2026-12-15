#!/usr/bin/env python3
"""CONTENT-SUPPLY-JA-004 copy-back helper (run from repo root with ./.venv/bin/python).

Merges the BOSGAME-baked ja4 audio chain into the main tree:
  wavs  -> rsync (never --delete), files-from = local shard ids that have wavs on bosgame
  rows  -> extracted from bosgame manifest, appended locally (atomic replace)

Authority: the LOCAL shard files (lexicon+sentences supply-2026-12-15-ja4.jsonl) define
the exact id set (ja.lex.sup4.sleep.kaimin2 was dropped post-ids-file and is absent here,
so it is never fetched/recorded; delete its bosgame wav manually if it exists).
ASR-exhausted drops MUST be removed from shards+claims (and bosgame wavs left stranded)
BEFORE --merge; the shards are the merge contract.

Safety belts (per lts-pack-audio-qa + contract step 3):
  * assert zero .sup4. rows in the local manifest before append (idempotence guard);
  * record a row ONLY if wav landed locally AND real wav duration passes the
    production duration_cap(text,'ja') (belt — the bake script applies the same cap);
  * verify local wav sha256 == bosgame manifest row sha256 (zero-drift proof);
  * --sweep mode: report ANY media/*.wav without a manifest row (must be zero pre-commit).

Modes:  --census | --merge | --sweep
"""
import argparse, hashlib, importlib.util, json, os, subprocess, sys, tempfile, wave
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
PACK = REPO / "languages" / "ja-JP"
MEDIA = PACK / "media"
MANIFEST = MEDIA / "manifest.jsonl"
LEX = PACK / "lexicon" / "supply-2026-12-15-ja4.jsonl"
SEN = PACK / "sentences" / "supply-2026-12-15-ja4.jsonl"
REMOTE_MEDIA = "bosgame:/home/aih/LTS/languages/ja-JP/media/"
REMOTE_MANIFEST = "bosgame:~/LTS/languages/ja-JP/media/manifest.jsonl"

# load production duration_cap from scripts/qa-asr.py (hyphenated -> importlib)
_spec = importlib.util.spec_from_file_location("qa_asr", REPO / "scripts" / "qa-asr.py")
assert _spec is not None and _spec.loader is not None
_qa = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_qa)


def shard_ids():
    ids = []
    for p in (LEX, SEN):
        with p.open(encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    ids.append(json.loads(line)["id"])
    assert len(ids) == len(set(ids)), "duplicate ids across shards"
    assert not any("kaimin2" in i for i in ids), "kaimin2 still in shards"
    return set(ids)


def remote_rows_for(ids):
    """Fetch bosgame manifest rows for shard ids (one sup4 grep pass)."""
    out = subprocess.run(
        ["ssh", "bosgame", "grep -h '\\.sup4\\.' ~/LTS/languages/ja-JP/media/manifest.jsonl"],
        capture_output=True, text=True, timeout=120)
    if out.returncode not in (0, 1):  # grep rc=1 = no match, tolerated
        raise RuntimeError(out.stderr)
    rows = {}
    for line in out.stdout.splitlines():
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            continue  # tolerant of a partial trailing line while bake appends
        if r["id"] in ids:
            rows[r["id"]] = r
    return rows


def remote_wav_ids(ids):
    chunk = list(ids)
    found = set()
    # single ssh, list wavs matching shard ids on bosgame
    out = subprocess.run(
        ["ssh", "bosgame", "ls ~/LTS/languages/ja-JP/media/ | grep -E '\\.sup4\\.' || true"],
        capture_output=True, text=True, timeout=120)
    for ln in out.stdout.splitlines():
        name = ln.strip()
        if name.endswith(".wav"):
            i = name[:-4]
            if i in ids:
                found.add(i)
    return found


def sha256(p: Path):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def wav_seconds(p: Path):
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()


def sweep():
    man_ids = set()
    with MANIFEST.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                man_ids.add(json.loads(line)["id"])
    orphans = []
    for w in MEDIA.glob("*.wav"):
        if w.stem not in man_ids:
            orphans.append(w.name)
    print(f"SWEEP: manifest rows with id={len(man_ids)}, wavs on disk={sum(1 for _ in MEDIA.glob('*.wav'))}, "
          f"ORPHAN WAVS (no manifest row)={len(orphans)}")
    for o in sorted(orphans):
        print("  orphan:", o)
    return len(orphans)


def census():
    ids = shard_ids()
    print(f"shard ids (merge contract): {len(ids)}")
    have_local = sum(1 for i in ids if (MEDIA / f"{i}.wav").exists())
    print(f"local wavs already landed: {have_local}")
    rem = remote_wav_ids(ids)
    print(f"bosgame wavs present: {len(rem)} (missing on bosgame: {len(ids - rem)})")
    rows = remote_rows_for(ids)
    print(f"bosgame manifest rows for shard ids: {len(rows)}")
    no_row = rem - set(rows)
    if no_row:
        print(f"  wav-without-row on bosgame: {len(no_row)}: {sorted(no_row)[:10]} ...")


def merge():
    ids = shard_ids()
    with MANIFEST.open(encoding="utf-8") as f:
        existing = f.read().splitlines()
    assert not any('.sup4.' in ln for ln in existing), "local manifest already has sup4 rows — abort double-merge"

    rem = remote_wav_ids(ids)
    missing = ids - rem
    if missing:
        print(f"NOTE: {len(missing)} shard ids have NO wav on bosgame (record nothing): {sorted(missing)}")
    # rsync the landed wavs (files-from; additive, never --delete)
    flist = "\n".join(f"{i}.wav" for i in sorted(rem))
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as tf:
        tf.write(flist)
        lfile = tf.name
    r = subprocess.run(["rsync", "-a", "--files-from", lfile, REMOTE_MEDIA, str(MEDIA) + "/"],
                       capture_output=True, text=True, timeout=900)
    assert r.returncode == 0, r.stderr
    rows = remote_rows_for(ids)

    recorded, rejected = [], []
    for i in sorted(rem):
        p = MEDIA / f"{i}.wav"
        assert p.exists(), f"rsync lost {i}"
        row = rows.get(i)
        if row is None:
            rejected.append((i, "no bosgame manifest row")); p.unlink(); continue
        want, have = row["sha256"], sha256(p)
        if want != have:
            rejected.append((i, f"sha drift {have[:8]}!={want[:8]}")); p.unlink(); continue
        dur = wav_seconds(p)
        cap = _qa.duration_cap(row["text"], "ja")
        if dur > cap:
            rejected.append((i, f"duration {dur:.2f}s > cap {cap:.2f}s")); p.unlink(); continue
        recorded.append(row)
    print(f"recorded rows: {len(recorded)}  rejected(wav deleted): {len(rejected)}")
    for i, why in rejected:
        print("  REJECT:", i, why)

    tmp = MANIFEST.with_suffix(".jsonl.tmp")
    with tmp.open("w", encoding="utf-8") as out:
        for ln in existing:
            out.write(ln + "\n")
        for row in recorded:
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
    os.replace(tmp, MANIFEST)
    print(f"manifest appended atomically: {len(existing)} -> {len(existing)+len(recorded)} rows")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--census", action="store_true")
    g.add_argument("--merge", action="store_true")
    g.add_argument("--sweep", action="store_true")
    a = ap.parse_args()
    os.chdir(REPO)
    if a.census:
        census()
    elif a.sweep:
        sys.exit(1 if sweep() else 0)
    else:
        merge()
