#!/usr/bin/env python3
"""RU-VOICE-SWEEP-001 P1/P2: manifest census of the old-voice population.

READ-ONLY wrt the repo: reads languages/ru-RU/media/manifest.jsonl + wavs,
writes only inside state/evidence/RU-VOICE-SWEEP-001/.

Outputs:
  census-rows.jsonl   — one row per manifest entry: id, runtime, model, voice,
                        seconds, text, marked (U+0301/U+0300 present),
                        wav_exists, wav_bytes, kind (lex/sent/other)
  census-summary.json — tallies by (runtime, voice), old-voice population
                        definition, marked/unmarked split, wav-missing count
"""
import json, os, hashlib, sys, collections

REPO = "/home/hunter/game-dev/LTS"
PACK = os.path.join(REPO, "languages/ru-RU")
MANIFEST = os.path.join(PACK, "media/manifest.jsonl")
MEDIA = os.path.join(PACK, "media")
EV = os.path.join(REPO, "state/evidence/RU-VOICE-SWEEP-001")

STRESS_MARKS = {"\u0301", "\u0300"}

def main():
    rows = []
    with open(MANIFEST, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            rid = r.get("id", "")
            syn = r.get("synthesizer") or {}
            runtime = syn.get("runtime", "")
            model = syn.get("model", "")
            voice = syn.get("voice", "")
            text = r.get("text", "")
            seconds = r.get("seconds")
            wav_path = os.path.join(MEDIA, rid + ".wav")
            wav_exists = os.path.exists(wav_path)
            wav_bytes = os.path.getsize(wav_path) if wav_exists else None
            kind = "lex" if ".lex." in rid else ("sent" if ".sent." in rid else "other")
            rows.append({
                "id": rid, "runtime": runtime, "model": model, "voice": voice,
                "seconds": seconds, "text": text,
                "marked": any(m in text for m in STRESS_MARKS),
                "wav_exists": wav_exists, "wav_bytes": wav_bytes, "kind": kind,
            })

    os.makedirs(EV, exist_ok=True)
    out_rows = os.path.join(EV, "census-rows.jsonl")
    with open(out_rows, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    by_rv = collections.Counter((r["runtime"], r["voice"]) for r in rows)
    # Old-voice population (card census 2026-12-16): every row whose audio was
    # NOT re-baked in the standing dima voice = runtime != kokoro.
    # Measured: 5,912 total - 15 kokoro/kokoro-ru-v2-dima = 5,897 old-voice.
    # Screen assignment: qwen3-tts/* -> screen A (4,511); piper/* -> screen B
    # (1,371); silero*/* -> screen A-equivalent generics (15, card names two
    # screens only; silero gets S1/S2/S4 applied, reported separately).
    def screen_of(r):
        rt = r["runtime"]
        if rt.startswith("qwen3"):
            return "A-qwen3"
        if rt.startswith("piper"):
            return "B-piper"
        if rt.startswith("silero"):
            return "C-silero"
        return "other"

    old = [r for r in rows if r["runtime"] != "kokoro"]
    non_old = [r for r in rows if r["runtime"] == "kokoro"]
    for r in rows:
        r["screen"] = screen_of(r) if r["runtime"] != "kokoro" else "kokoro-dima(excluded)"
    by_screen = collections.Counter(r["screen"] for r in rows)
    summary = {
        "total_rows": len(rows),
        "by_runtime_voice": {f"{rt}/{v}": n for (rt, v), n in sorted(by_rv.items())},
        "old_voice_population": len(old),
        "old_voice_by_screen": dict(by_screen),
        "old_voice_marked": sum(1 for r in old if r["marked"]),
        "old_voice_unmarked": sum(1 for r in old if not r["marked"]),
        "old_voice_wav_missing": sum(1 for r in old if not r["wav_exists"]),
        "non_old_rows": len(non_old),
        "non_old_detail": [
            {"id": r["id"], "runtime": r["runtime"], "voice": r["voice"]}
            for r in non_old
        ],
        "silero_voices_seen": sorted({v for (rt, v) in by_rv if rt.startswith("silero")}),
    }
    with open(os.path.join(EV, "census-summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    print(json.dumps({k: v for k, v in summary.items() if k != "non_old_detail"},
                     ensure_ascii=False, indent=2))
    print("non_old ids:", [r["id"] for r in non_old])

if __name__ == "__main__":
    main()