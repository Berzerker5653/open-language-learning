#!/usr/bin/env python3
# trv0304_forensic.py - resolve what the R2 flunked wav spoke.
# Hypothesis A: R2 wav == render of the recorded injected IPA (32 chars, stul'a FINAL + slomana FINAL)
# Hypothesis B: R2 wav == render of the engine prediction IPA (33 chars, double stress + slomana FIRST)
# Method: render both candidates, RMS-scale to the R2 wav, Pearson-correlate (length-matched),
# plus a different-IPA baseline (hand_correct vs engine_orig).
import sys, os, json, wave, array
sys.path.insert(0, "/home/aih/kokoro-work")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
import torch, numpy as np, soundfile as sf
from kokoro import KModel

WORK = "/home/aih/kokoro-work"
OUT = "/home/aih/trv0304_out"
R2WAV = "/tmp/r2wav.wav"

MODJ = chr(0x02B2); STRESS = chr(0x02C8); SCHWA = chr(0x0259); TA = chr(0x0250); SA = chr(0x0251)
spinka = "sp" + MODJ + STRESS + "ink" + SCHWA
byla_sa = "byl" + STRESS + SA          # byl' a with script-a (engine_orig style)
byla_a = "byl" + STRESS + "a"          # byl'a with plain a (r2probe style)

# recorded injection (R2-decision.md literal, as reconstructed by trv0304_r2probe.py):
#   sp'inka stul'a(stress a FINAL) byl'a(stress a) slomana(stress FINAL, schwa)
r2_literal = (spinka + " stul" + STRESS + "a " + byla_a + " sl" + TA + "m" + TA + STRESS + "n" + SCHWA + ".")
# engine prediction (kokoro_render_ipa.json + render.py engine_orig):
engine_pred = (spinka + " st" + STRESS + "ul" + STRESS + SA + " " + byla_sa + " sl" + STRESS + "o" + "m" + SCHWA + "n" + SCHWA + ".")
# hand-correct shipped candidate (for the different-IPA baseline):
hand = ("sp" + MODJ + STRESS + "ink" + SCHWA + " " + "st" + STRESS + "ul" + SCHWA + " " +
        byla_sa + " sl" + TA + "m" + TA + "n" + STRESS + SA + ".")

model = KModel(repo_id="zaakirio/kokoro-ru", model=os.path.join(WORK, "kokoro-ru-v2-dima.pth")).eval()
pack = torch.load(os.path.join(WORK, "voices", "dima.pt"), map_location="cpu", weights_only=False)

def render(ipa):
    with torch.no_grad():
        out = model(ipa, pack[len(ipa) - 1], 1.0, return_output=True)
    a = out.audio
    if hasattr(a, "cpu"):
        a = a.cpu().numpy()
    return np.asarray(a, dtype=np.float32).flatten()

def read_wav(p):
    with wave.open(p, "rb") as w:
        n, sr = w.getnframes(), w.getframerate()
        a = array.array("h"); a.frombytes(w.readframes(n))
    return np.asarray(a, dtype=np.float32) / 32768.0, sr

r2, sr = read_wav(R2WAV)
print(f"R2 wav: {len(r2)} frames, {sr} Hz")

def corr(x, y):
    n = min(len(x), len(y))
    x = x[:n]; y = y[:n]
    x = x - x.mean(); y = y - y.mean()
    d = np.sqrt(np.sum(x * x)) * np.sqrt(np.sum(y * y))
    return float(np.sum(x * y) / d) if d > 0 else 0.0

res = {}
cands = {}
for name, ipa in [("r2_literal_A", r2_literal), ("engine_pred_B", engine_pred), ("hand_correct", hand)]:
    a = render(ipa)
    cands[name] = a
    p = os.path.join(OUT, "forensic_" + name + ".wav")
    sf.write(p, a, 24000, subtype="PCM_16")
    res[name] = {"ipa": ipa, "len_chars": len(ipa), "frames": len(a),
                 "corr_vs_R2wav": round(corr(a, r2), 4)}
    print(f"{name}: chars={len(ipa)} frames={len(a)} corr_vs_R2wav={res[name]['corr_vs_R2wav']}")

# determinism baseline for this boot (same-IPA second render vs first)
a_again = render(r2_literal)
res["determinism_r2_literal"] = round(corr(cands["r2_literal_A"], a_again), 4)
# different-IPA baselines
res["baseline_hand_vs_R2wav"] = res["hand_correct"]["corr_vs_R2wav"]
res["baseline_A_vs_B"] = round(corr(cands["r2_literal_A"], cands["engine_pred_B"]), 4)

with open(os.path.join(OUT, "forensic-results.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
print(json.dumps(res, ensure_ascii=False, indent=2))
print("DONE_FORENSIC")