#!/usr/bin/env python3
"""RU-VOICE-SWEEP-001 P1: build the calibration input jsonl.

Joins calibration-inventory.json (39 human verdicts -> wavs) with era-correct
expected text sources, and adds the trv03.04 stress-probe pair as a special
audio-side stress calibration entry. Output: calib-input.jsonl
  {key, verdict_id, source, era, voice, label(good/bad), audio_label,
   comment, wav, text, text_source, screen}

Screen assignment per measured R1 voice attribution (git a25fbf45):
  qwen3-tts clips -> A-qwen3 ; piper clips -> B-piper ; kokoro-dima canaries/v2
  -> D-dima (stress pair + engine-escalation controls; not in the old-voice
  population but used to calibrate the stress-screen probe + S1 generically).
Text priority: era-specific source first (items labels / texts2 / asr-final),
current manifest text (census-rows.jsonl) as fallback.
"""
import json, os, re

REPO = "/home/hunter/game-dev/LTS"
EV = os.path.join(REPO, "state/evidence/RU-VOICE-SWEEP-001")
CAN = os.path.join(REPO, "state/evidence/FIX-M1-CANARY-P34-P36-001")
R1 = os.path.join(REPO, "state/evidence/RU-SUPPLY-AUDIT-BATCH-001")
R2 = os.path.join(REPO, "state/evidence/RU-SUPPLY-AUDIT-BATCH-001R2")


def load_json(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def main():
    inv = load_json(os.path.join(EV, "calibration-inventory.json"))
    census = {}
    with open(os.path.join(EV, "census-rows.jsonl"), encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            census[r["id"]] = r

    # era text sources
    r1_items = {it["id"]: it for it in load_json(os.path.join(R1, "items.json"))}
    r4_items = {it["id"]: it for it in load_json(os.path.join(CAN, "items.round4.json"))}
    r5_items = {it["id"]: it for it in load_json(os.path.join(CAN, "items.json"))}
    asr4 = {}
    with open(os.path.join(CAN, "asr-final-4id.jsonl"), encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            asr4[r["id"]] = r.get("text")
    # R2 texts2.json: dict id->text OR list of {id,text}
    t2 = load_json(os.path.join(R2, "texts2.json"))
    r2_texts = {}
    if isinstance(t2, dict):
        for k, v in t2.items():
            r2_texts[k] = v if isinstance(v, str) else (v.get("text") if isinstance(v, dict) else None)
    elif isinstance(t2, list):
        for it in t2:
            if isinstance(it, dict) and it.get("id"):
                r2_texts[it["id"]] = it.get("text")

    # round3 verdict ids map to pack ids for the asr-final text lookup
    r3_pack_id = {"p34-new": "ru.sent.cp.p34", "p36-new": "ru.sent.cp.p36"}

    def era_text(e):
        vid, src = e["verdict_id"], e["source"]
        if src == "R1-old-voice":
            it = r1_items.get(vid)
            if it and it.get("label"):
                return it["label"], "R1 items.json label"
        if src == "canary-round3":
            pid = r3_pack_id.get(vid)
            if pid and asr4.get(pid):
                return asr4[pid], "asr-final-4id.jsonl text (round-3 era)"
        if src == "canary-round4":
            it = r4_items.get(vid)
            if it and it.get("label"):
                return it["label"], "items.round4.json label"
        if src == "canary-r5":
            it = r5_items.get(vid)
            if it and it.get("label"):
                return it["label"], "canary items.json label"
        if src == "R2-dima":
            base = vid.replace(".v2", "")
            if base in r2_texts and r2_texts[base]:
                return r2_texts[base], "R2 texts2.json"
        # fallback: current manifest text
        c = census.get(vid) or census.get(vid.replace(".v2", ""))
        if c:
            return c["text"], "current manifest (census-rows)"
        return None, "UNRESOLVED"

    def screen_of(e):
        v = (e.get("r1_era_voice") or "")
        rt = (e.get("r1_era_runtime") or "")
        if e["era"] == "old":
            if rt == "qwen3-tts" or v == "ono_anna":
                return "A-qwen3"
            if rt == "piper":
                return "B-piper"
        if e["source"] == "canary-round3":
            return "A-qwen3"  # round-3 takes were qwen3 re-bakes (notes run-1)
        return "D-dima"  # canary r4/r5 + trv03.04 v2 + R2 dima-era verdicts

    out = []
    for e in inv["inventory"]:
        text, tsrc = era_text(e)
        # audio-quality label per builder's calibration targets
        if e["source"] == "canary-round4" and e["verdict"] == "bad":
            audio_label = "phrasing-excluded"  # audio explicitly correct
        elif e["verdict"] == "good":
            audio_label = "good"
        elif e["verdict"] == "bad":
            audio_label = "bad"
        else:
            audio_label = "unknown"
        out.append({
            "key": f"{e['source']}::{e['verdict_id']}",
            "verdict_id": e["verdict_id"], "source": e["source"], "era": e["era"],
            "voice": e.get("r1_era_voice"), "runtime": e.get("r1_era_runtime"),
            "verdict": e["verdict"], "audio_label": audio_label,
            "comment": e["comment"], "ts": e["ts"],
            "wav": e["wav"], "wav_sha256": e["wav_sha256"],
            "text": text, "text_source": tsrc,
            "screen": screen_of(e),
        })

    # trv03.04 stress pair (audio-side stress probe calibration)
    pair = [
        {"key": "stresspair::trv0304-R2-bad", "verdict_id": "ru.sent.sup4.trv03.04",
         "source": "stress-pair", "era": "dima", "voice": "kokoro-ru-v2-dima",
         "runtime": "kokoro", "verdict": "bad", "audio_label": "bad",
         "comment": "Ударение в словах стул и сломан непраильное (R2 final-stress render)",
         "wav": os.path.join(R2, "ru.sent.sup4.trv03.04.wav"),
         "text": census.get("ru.sent.sup4.trv03.04", {}).get("text"),
         "text_source": "current manifest (census-rows)", "screen": "D-dima",
         "role": "stress-probe-bad"},
        {"key": "stresspair::trv0304-v2-good", "verdict_id": "ru.sent.sup4.trv03.04.v2",
         "source": "stress-pair", "era": "dima-v2", "voice": "kokoro-ru-v2-dima",
         "runtime": "kokoro", "verdict": "good", "audio_label": "good",
         "comment": "", "wav": os.path.join(REPO, "state/evidence/RU-AUDIT-R2-TRV03-04-REBAKE/ru.sent.sup4.trv03.04.wav"),
         "text": census.get("ru.sent.sup4.trv03.04", {}).get("text"),
         "text_source": "current manifest (census-rows)", "screen": "D-dima",
         "role": "stress-probe-good"},
    ]
    for p in pair:
        import hashlib
        h = hashlib.sha256()
        with open(p["wav"], "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        p["wav_sha256"] = h.hexdigest()
    out.extend(pair)

    with open(os.path.join(EV, "calib-input.jsonl"), "w", encoding="utf-8") as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    unresolved = [r["key"] for r in out if not r["text"]]
    missing_wav = [r["key"] for r in out if not os.path.exists(r["wav"])]
    by_screen = {}
    for r in out:
        by_screen.setdefault(r["screen"], []).append(r["audio_label"])
    print("rows:", len(out))
    print("unresolved text:", unresolved)
    print("missing wav:", missing_wav)
    for s, labels in sorted(by_screen.items()):
        from collections import Counter
        print(f"  {s}: {dict(Counter(labels))}")


if __name__ == "__main__":
    main()