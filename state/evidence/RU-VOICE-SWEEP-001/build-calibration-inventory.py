#!/usr/bin/env python3
"""RU-VOICE-SWEEP-001 P1: calibration inventory builder.

Maps every human verdict on disk to its wav, era, voice, label class and the
screens that must reproduce it. READ-ONLY wrt repo; writes only evidence dir.
Also: (a) recovers the R1-era synthesizer voice for sup4 ids from git history
(commit a25fbf45, CONTENT-SUPPLY-RU-004) via subprocess; (b) sha256-compares
R1 evidence wavs against current media copies for the 5 ear-approved GOODs;
(c) sha256-compares round-3 REJECTED wavs against the piper-ruslan
STRESSDEFECT evidence wavs to pin the round-3 engine identity.
"""
import json, os, hashlib, subprocess, collections

REPO = "/home/hunter/game-dev/LTS"
EV = os.path.join(REPO, "state/evidence/RU-VOICE-SWEEP-001")
CAN = os.path.join(REPO, "state/evidence/FIX-M1-CANARY-P34-P36-001")
R1 = os.path.join(REPO, "state/evidence/RU-SUPPLY-AUDIT-BATCH-001")
R2 = os.path.join(REPO, "state/evidence/RU-SUPPLY-AUDIT-BATCH-001R2")
RB = os.path.join(REPO, "state/evidence/RU-AUDIT-R2-TRV03-04-REBAKE")
MEDIA = os.path.join(REPO, "languages/ru-RU/media")

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

# --- (a) R1-era voice for sup4 ids from git ---
out = subprocess.run(
    ["git", "-C", REPO, "show", "a25fbf45:languages/ru-RU/media/manifest.jsonl"],
    capture_output=True, text=True, check=True).stdout
r1_voice = {}
for line in out.splitlines():
    if "sup4" not in line:
        continue
    r = json.loads(line)
    rid = r["id"]
    syn = r.get("synthesizer") or {}
    r1_voice[rid] = (syn.get("runtime"), syn.get("model"), syn.get("voice"))
r1_voices = collections.Counter(v[2] for v in r1_voice.values())
r1_runtimes = collections.Counter(v[0] for v in r1_voice.values())

# --- verdict sources ---
SOURCES = [
    (os.path.join(R1, "verdicts.jsonl"), "R1-old-voice", R1, "old"),
    (os.path.join(CAN, "verdicts.round3.jsonl"), "canary-round3", CAN, "canary-r3"),
    (os.path.join(R2, "verdicts.jsonl"), "R2-dima", R2, "dima"),
    (os.path.join(CAN, "verdicts.round4.jsonl"), "canary-round4", CAN, "canary-r4"),
    (os.path.join(CAN, "verdicts.jsonl"), "canary-r5", CAN, "canary-r5"),
    (os.path.join(RB, "verdicts.jsonl"), "trv0304-v2-rebake", RB, "dima-v2"),
]

# round3/round4 item->wav maps (from items files + REJECTED naming)
CAN_R3_WAV = {
    "p34-new": os.path.join(CAN, "ru.sent.cp.p34.REJECTED-r3-2026-12-15.wav"),
    "p36-new": os.path.join(CAN, "ru.sent.cp.p36.REJECTED-r3-2026-12-15.wav"),
}
CAN_R4_WAV = {
    "p34A-r4": os.path.join(CAN, "ru.sent.cp.p34.R4alt-kokoro-dima.wav"),
    "p34G-r4": os.path.join(CAN, "ru.sent.cp.p34.R4-kokoro-dima.wav"),
    "p36-r4": os.path.join(CAN, "ru.sent.cp.p36.R4-kokoro-dima.wav"),
}
CAN_R5_WAV = {"p34-r5": os.path.join(CAN, "ru.sent.cp.p34.R5-kokoro-dima.wav")}
V2_WAV = {"ru.sent.sup4.trv03.04": os.path.join(RB, "ru.sent.sup4.trv03.04.wav")}
# R2 dir names the two corn variants with double underscore: verdict id
# ru.lex.sup4.wb05.corn -> corn__v1.wav, ru.lex.sup4.wb05.corn.v2 -> corn__v2.wav
R2_WAV_OVERRIDE = {
    "ru.lex.sup4.wb05.corn": os.path.join(R2, "ru.lex.sup4.wb05.corn__v1.wav"),
    "ru.lex.sup4.wb05.corn.v2": os.path.join(R2, "ru.lex.sup4.wb05.corn__v2.wav"),
}

inventory = []
for path, srcname, wavdir, era in SOURCES:
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            v = json.loads(line)
            vid, verdict, comment = v["id"], v["verdict"], v.get("comment", "")
            if srcname == "canary-round3":
                wav = CAN_R3_WAV.get(vid)
            elif srcname == "canary-round4":
                wav = CAN_R4_WAV.get(vid)
            elif srcname == "canary-r5":
                wav = CAN_R5_WAV.get(vid)
            elif srcname == "trv0304-v2-rebake":
                wav = V2_WAV.get(vid)
            elif srcname == "R2-dima" and vid in R2_WAV_OVERRIDE:
                wav = R2_WAV_OVERRIDE[vid]
            else:
                wav = os.path.join(wavdir, vid + ".wav")
            entry = {
                "verdict_id": vid, "source": srcname, "era": era,
                "verdict": verdict, "comment": comment, "ts": v.get("ts"),
                "wav": wav,
                "wav_exists": bool(wav and os.path.exists(wav)),
                "wav_sha256": sha(wav) if wav and os.path.exists(wav) else None,
            }
            if vid in r1_voice and era == "old":
                rt, mo, vc = r1_voice[vid]
                entry["r1_era_runtime"] = rt
                entry["r1_era_model"] = mo
                entry["r1_era_voice"] = vc
            inventory.append(entry)

# --- (b) R1 GOOD wavs vs current media copies ---
good_media_check = []
for e in inventory:
    if e["source"] == "R1-old-voice" and e["verdict"] == "good":
        media_wav = os.path.join(MEDIA, e["verdict_id"] + ".wav")
        good_media_check.append({
            "id": e["verdict_id"],
            "evidence_sha": e["wav_sha256"],
            "media_sha": sha(media_wav) if os.path.exists(media_wav) else None,
            "identical": (e["wav_sha256"] is not None
                          and os.path.exists(media_wav)
                          and e["wav_sha256"] == sha(media_wav)),
        })

# --- (c) round-3 REJECTED vs STRESSDEFECT evidence wavs ---
r3_identity = []
for vid, wav in CAN_R3_WAV.items():
    stem = "ru.sent.cp." + vid.split("-")[0]
    sd = os.path.join(CAN, stem + ".piper-ruslan-STRESSDEFECT-evidence.wav")
    r3_identity.append({
        "verdict_id": vid, "r3_wav": wav,
        "stressdefect_wav": sd if os.path.exists(sd) else None,
        "r3_sha": sha(wav) if os.path.exists(wav) else None,
        "sd_sha": sha(sd) if os.path.exists(sd) else None,
        "identical": (os.path.exists(wav) and os.path.exists(sd)
                      and sha(wav) == sha(sd)),
    })

result = {
    "r1_batch_voices": dict(r1_voices),
    "r1_batch_runtimes": dict(r1_runtimes),
    "r1_sup4_ids_recovered": len(r1_voice),
    "inventory": inventory,
    "r1_good_media_check": good_media_check,
    "r3_engine_identity": r3_identity,
}
os.makedirs(EV, exist_ok=True)
with open(os.path.join(EV, "calibration-inventory.json"), "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print("R1 batch voices:", dict(r1_voices), "runtimes:", dict(r1_runtimes))
print("inventory rows:", len(inventory))
print("missing wavs:", [e["verdict_id"] for e in inventory if not e["wav_exists"]])
print("R1-good media identical:", [(g["id"], g["identical"]) for g in good_media_check])
print("r3 identity:", [(r["verdict_id"], r["identical"]) for r in r3_identity])