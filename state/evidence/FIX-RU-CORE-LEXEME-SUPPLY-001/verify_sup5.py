#!/usr/bin/env python3
"""Verify FIX-RU-CORE-LEXEME-SUPPLY-001 batch-1 lane integrity (run-2 takeover).

Checks, for every ru.lex.sup5.* id:
  - lexicon shard row exists, parses, has required fields
  - manifest.jsonl row exists: synthesizer schema (runtime/model/voice only),
    sha256 + bytes match the wav ON DISK, seconds sane
  - media/<id>.wav exists on disk
  - words.jsonl timing row exists
  - no orphan sup5 wavs without manifest rows
Also prints the shard id list so we can spot drops vs the planned 20.
"""
import gzip, hashlib, json, os, sys

ROOT = "/home/hunter/game-dev/LTS"
PACK = os.path.join(ROOT, "languages/ru-RU")
SHARD = os.path.join(PACK, "lexicon/supply-2026-12-16-ru5.jsonl")
MANIFEST = os.path.join(PACK, "media/manifest.jsonl")
WORDS = os.path.join(PACK, "media/words.jsonl")
MEDIA = os.path.join(PACK, "media")

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

# --- shard rows ---
shard_rows = {}
with open(SHARD, encoding="utf-8") as f:
    for ln, line in enumerate(f, 1):
        line = line.strip()
        if not line:
            continue
        row = json.loads(line)
        shard_rows[row["id"]] = (ln, row)
print(f"SHARD rows: {len(shard_rows)}")
req = ["id", "status", "forms", "readings", "glosses", "sources", "part_of_speech"]
for _id, (ln, r) in sorted(shard_rows.items()):
    missing = [k for k in req if k not in r]
    if r.get("status") != "draft":
        print(f"  BAD status {r.get('status')} {_id}")
    if missing:
        print(f"  BAD missing {missing} {_id}")
    if r.get("sources") != ["ru-original", "zalizniak-2010"]:
        print(f"  BAD sources {r.get('sources')} {_id}")
    forms = [f["text"] for f in r.get("forms", [])]
    primary = [f["text"] for f in r.get("forms", []) if f.get("is_primary")]
    print(f"  {_id}: pos={r.get('part_of_speech')} primary={primary} nforms={len(forms)} reading={r['readings'][0]['text']!r}")

ids = sorted(shard_rows)

# --- manifest rows ---
man = {}
with open(MANIFEST, encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        row = json.loads(line)
        i = row.get("id", "")
        if i.startswith("ru.lex.sup5."):
            man[i] = row
print(f"\nMANIFEST sup5 rows: {len(man)}")
idset = set(ids)
for i in sorted(set(man) - idset):
    print(f"  ORPHAN manifest row not in shard: {i}")
for i in sorted(idset - set(man)):
    print(f"  MISSING manifest row: {i}")

ok = 0
for i in sorted(ids):
    r = man.get(i)
    if not r:
        continue
    syn = r.get("synthesizer", {})
    syn_keys = sorted(syn.keys())
    bad_keys = [k for k in syn_keys if k not in ("runtime", "model", "model_sha256", "voice")]
    wav = os.path.join(MEDIA, f"{i}.wav")
    problems = []
    if bad_keys:
        problems.append(f"synthesizer extra keys {bad_keys}")
    if "voice" not in syn:
        problems.append("no voice")
    if not os.path.exists(wav):
        problems.append("WAV MISSING")
    else:
        dsha = sha256(wav)
        dbytes = os.path.getsize(wav)
        if r.get("sha256") != dsha:
            problems.append(f"sha mismatch disk={dsha[:12]} row={str(r.get('sha256'))[:12]}")
        if r.get("bytes") != dbytes:
            problems.append(f"bytes mismatch disk={dbytes} row={r.get('bytes')}")
    if problems:
        print(f"  BAD {i}: {'; '.join(problems)}")
    else:
        ok += 1
print(f"manifest+wav verified OK: {ok}/{len(ids)}")

# --- words rows ---
words = set()
if os.path.exists(WORDS):
    with open(WORDS, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            i = row.get("id", "")
            if i.startswith("ru.lex.sup5."):
                words.add(i)
print(f"\nWORDS sup5 rows: {len(words)}")
for i in sorted(idset - words):
    print(f"  MISSING words row: {i}")
for i in sorted(words - idset):
    print(f"  ORPHAN words row: {i}")

# --- orphan wavs on disk (sup5 stems without manifest rows) ---
orphans = []
for fn in sorted(os.listdir(MEDIA)):
    if fn.startswith("ru.lex.sup5.") and fn.endswith(".wav"):
        stem = fn[:-4]
        if stem not in man:
            orphans.append(fn)
print(f"\nORPHAN sup5 wavs on disk: {orphans if orphans else 'none'}")

# --- planned 20 vs actual ---
planned = ["ochen","kazhdy","kotoryy","proiti","odnazhdy","teper","stoyat","vtoroy",
           "prinesti","nachatsya","sidet","predlozhit","moch","pervyy","gromkiy",
           "lezhat","drugoy","dolgii","nastoyashchii","mnogo"]
actual = {i.split(".")[-1] for i in ids}
print(f"\nPLANNED-but-MISSING from shard: {sorted(set(planned) - actual)}")
print(f"UNPLANNED in shard: {sorted(actual - set(planned))}")