#!/usr/bin/env python3
# Render trv03.04 stress-fix candidates on kokoro-ru-v2 dima (BOSGAME).
# Manual IPA injection per card; bypass RUAccent mark-adding for the ship candidate.
import sys, os, hashlib, wave, struct
sys.path.insert(0, "/home/aih/kokoro-work")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
import torch, numpy as np, soundfile as sf
from kokoro import KModel

WORK = "/home/aih/kokoro-work"
MODEL = os.path.join(WORK, "kokoro-ru-v2-dima.pth")
VOICE = os.path.join(WORK, "voices", "dima.pt")
OUTDIR = "/home/aih/trv0304_out"
os.makedirs(OUTDIR, exist_ok=True)

# byte-safe IPA building blocks
MODJ   = chr(0x02B2)  # ʲ
STRESS = chr(0x02C8)  # ˈ
SCHWA  = chr(0x0259)  # ə
TA     = chr(0x0250)  # ɐ (turned a)
SA     = chr(0x0251)  # ɑ (script a)

spinka = "sp" + MODJ + STRESS + "ink" + SCHWA      # spʲˈinkə  (и stressed)
stula  = "st" + STRESS + "ul" + SCHWA              # stˈulə     (у stressed, root)
byla   = "b" + "yl" + STRESS + SA                  # bylˈɑ      (final а)

# сломана variants
sl_engine = "sl" + STRESS + "o" + "m" + SCHWA + "n" + SCHWA   # slˈomənə  (first-syll, RUAccent default)
sl_r2eng  = "sl" + STRESS + "o" + "m" + SCHWA + "n" + SCHWA
sl_ruaccC = "sl" + STRESS + "o" + "m" + TA + "n" + STRESS + SA  # slˈomɐnˈɑ (RUAccent var C, double stress)
sl_hand   = "sl" + TA + "m" + TA + "n" + STRESS + SA           # slɐmɐnˈɑ  (hand, single final stress)

candidates = {
    "engine_orig": spinka + " " + "st" + STRESS + "ul" + STRESS + SA + " " + byla + " " + sl_engine + ".",
    "ruaccent_C" : spinka + " " + stula + " " + byla + " " + sl_ruaccC + ".",
    "hand_correct": spinka + " " + stula + " " + byla + " " + sl_hand + ".",
}

print("=== IPA candidates (fed to model) ===")
for k, v in candidates.items():
    print(f"  {k}: {v!r}  (len={len(v)})")

model = KModel(repo_id="zaakirio/kokoro-ru", model=MODEL).eval()
pack = torch.load(VOICE, map_location="cpu", weights_only=False)

def render(ipa, spd=1.0):
    with torch.no_grad():
        out = model(ipa, pack[len(ipa) - 1], spd, return_output=True)
    audio = out.audio
    if hasattr(audio, "cpu"):
        audio = audio.cpu().numpy()
    audio = np.asarray(audio, dtype=np.float32).flatten()
    # peak-normalize to 0.70
    peak = float(np.max(np.abs(audio))) if audio.size else 0.0
    if peak > 0:
        audio = audio * (0.70 / peak)
    return audio

results = {}
for name, ipa in candidates.items():
    audio = render(ipa, 1.0)
    path = os.path.join(OUTDIR, name + ".wav")
    sf.write(path, audio, 24000, subtype="PCM_16")
    with open(path, "rb") as f:
        data = f.read()
    sha = hashlib.sha256(data).hexdigest()
    dur = len(audio) / 24000.0
    results[name] = {"path": path, "sha256": sha, "bytes": len(data), "dur": round(dur, 3)}
    print(f"RENDER {name}: dur={dur:.3f}s bytes={len(data)} sha256={sha}")

# compare to existing R2 flunked wav
r2 = "/home/hunter/game-dev/LTS/state/evidence/RU-SUPPLY-AUDIT-BATCH-001R2/ru.sent.sup4.trv03.04.wav"
print("\n=== R2 flunked wav reference ===")
if os.path.exists(r2):
    with open(r2, "rb") as f:
        d = f.read()
    print(f"  R2 wav: bytes={len(d)} sha256={hashlib.sha256(d).hexdigest()}")
else:
    print("  R2 wav not found on this box (expected; it lives on GamingPC)")

print("\nDONE_MARKER_TRV0304")