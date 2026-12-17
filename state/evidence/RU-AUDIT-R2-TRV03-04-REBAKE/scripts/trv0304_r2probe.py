#!/usr/bin/env python3
# Reproduce the R2-decision.md "injected" IPA to identify what the flunked wav spoke.
import sys, os, hashlib
sys.path.insert(0, "/home/aih/kokoro-work")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
import torch, numpy as np, soundfile as sf
from kokoro import KModel
WORK="/home/aih/kokoro-work"
model = KModel(repo_id="zaakirio/kokoro-ru", model=os.path.join(WORK,"kokoro-ru-v2-dima.pth")).eval()
pack = torch.load(os.path.join(WORK,"voices","dima.pt"), map_location="cpu", weights_only=False)
MODJ=chr(0x02B2); STRESS=chr(0x02C8); SCHWA=chr(0x0259); TA=chr(0x0250); SA=chr(0x0251)
spinka="sp"+MODJ+STRESS+"ink"+SCHWA
def render(ipa):
    with torch.no_grad():
        out=model(ipa, pack[len(ipa)-1], 1.0, return_output=True)
    a=out.audio
    if hasattr(a,"cpu"): a=a.cpu().numpy()
    a=np.asarray(a,dtype=np.float32).flatten()
    pk=float(np.max(np.abs(a))) if a.size else 0
    if pk>0: a=a*(0.70/pk)
    return a
# R2-decision.md literal injected IPA: spʲˈinkə stulˈa bylˈa slɐmɐˈnə.
r2_literal = spinka+" stul"+STRESS+"a byl"+STRESS+"a sl"+TA+"m"+TA+STRESS+"n"+SCHWA+"."
# variant: сломана final stress slɐmɐnˈə
r2_var2 = spinka+" stul"+STRESS+"a byl"+STRESS+"a sl"+TA+"m"+TA+"n"+STRESS+SCHWA+"."
for name,ipa in [("r2_literal",r2_literal),("r2_var2",r2_var2)]:
    a=render(ipa)
    print(f"{name}: ipa={ipa!r} len={len(ipa)} dur={len(a)/24000:.3f}s")