#!/usr/bin/env python3
# trv0304_stressprobe.py - controlled proof that the 0x02C8 mark POSITION controls
# perceived stress placement in kokoro-ru-v2 audio.
# Shipped IPA last word: slTA mTA n STRESS SA  (stress on FINAL syllable, slomana-)
# Swapped probe:          sl STRESS TA mTA n SA (stress on FIRST syllable)
# Same characters, same length; only the mark moves. Energy argmax inside the
# last-word region must move with the mark.
import sys, os, json
sys.path.insert(0, "/home/aih/kokoro-work")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
import torch, numpy as np, soundfile as sf
from kokoro import KModel

WORK = "/home/aih/kokoro-work"
OUT = "/home/aih/trv0304_out"
MODJ = chr(0x02B2); STRESS = chr(0x02C8); SCHWA = chr(0x0259); TA = chr(0x0250); SA = chr(0x0251)

spinka = "sp" + MODJ + STRESS + "ink" + SCHWA
stula = "st" + STRESS + "ul" + SCHWA
byla = "byl" + STRESS + SA
sl_shipped = "sl" + TA + "m" + TA + "n" + STRESS + SA   # slomana- FINAL stress (shipped)
sl_swapped = "sl" + STRESS + TA + "m" + TA + "n" + SA   # slomana- FIRST stress (probe)
assert len(sl_shipped) == len(sl_swapped)
assert sl_shipped.replace(STRESS, "") == sl_swapped.replace(STRESS, "")

IPA_SHIPPED = spinka + " " + stula + " " + byla + " " + sl_shipped + "."
IPA_SWAPPED = spinka + " " + stula + " " + byla + " " + sl_swapped + "."
assert len(IPA_SHIPPED) == len(IPA_SWAPPED)

model = KModel(repo_id="zaakirio/kokoro-ru", model=os.path.join(WORK, "kokoro-ru-v2-dima.pth")).eval()
pack = torch.load(os.path.join(WORK, "voices", "dima.pt"), map_location="cpu", weights_only=False)

def render(ipa):
    with torch.no_grad():
        out = model(ipa, pack[len(ipa) - 1], 1.0, return_output=True)
    a = out.audio
    if hasattr(a, "cpu"):
        a = a.cpu().numpy()
    return np.asarray(a, dtype=np.float32).flatten()

def lastword_argmax(a, sr, region_s=1.05, sil_frac=0.15):
    """RMS envelope; find speech end; argmax of energy in [end-region, end]; report fraction."""
    w = int(0.025 * sr); hop = int(0.010 * sr)
    n = max((len(a) - w) // hop, 1)
    rms = np.array([np.sqrt(np.mean(a[i * hop:i * hop + w] ** 2)) for i in range(n)])
    mx = float(rms.max())
    voiced = np.where(rms > sil_frac * mx)[0]
    if len(voiced) == 0:
        return None
    end_i = int(voiced[-1])
    start_i = max(0, end_i - int(region_s / (hop / sr)))
    seg = rms[start_i:end_i + 1]
    arg_i = int(np.argmax(seg))
    frac = arg_i / max(len(seg) - 1, 1)
    t_end = end_i * hop / sr
    return {"speech_end_s": round(t_end, 3),
            "region_s": [round(start_i * hop / sr, 3), round(t_end, 3)],
            "argmax_s": round((start_i + arg_i) * hop / sr, 3),
            "argmax_frac_of_region": round(frac, 3),
            "region_rms_max": round(float(seg[arg_i]), 4),
            "region_rms_mean": round(float(seg.mean()), 4)}

res = {}
for name, ipa in [("shipped_final_stress", IPA_SHIPPED), ("swapped_first_stress", IPA_SWAPPED)]:
    a = render(ipa)
    p = os.path.join(OUT, "probe_" + name + ".wav")
    rms0 = float(np.sqrt(np.mean(a ** 2))) or 1.0
    sf.write(p, a * (0.050 / rms0), 24000, subtype="PCM_16")
    res[name] = {"ipa": ipa, "dur": round(len(a) / 24000.0, 3),
                 "lastword_energy": lastword_argmax(a, 24000)}
    print(name, "dur", res[name]["dur"], json.dumps(res[name]["lastword_energy"]))

# same region analysis on the two existing diagnostic wavs
for name, p in [("hand_correct_final_shipped", os.path.join(OUT, "hand_correct_final.wav")),
                ("engine_orig", os.path.join(OUT, "engine_orig.wav"))]:
    if not os.path.exists(p):
        continue
    a, sr = sf.read(p)
    a = np.asarray(a, dtype=np.float32).flatten()
    res[name] = {"lastword_energy": lastword_argmax(a, sr)}
    print(name, json.dumps(res[name]["lastword_energy"]))

with open(os.path.join(OUT, "stressprobe-results.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
print("DONE_STRESSPROBE")