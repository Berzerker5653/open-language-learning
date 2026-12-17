#!/usr/bin/env python3
# RMS energy envelope per candidate: where does the stress peak land?
# Correct сломана́ = final stress -> late energy peak in the last word.
import numpy as np, soundfile as sf, sys, os
OUT="/home/aih/trv0304_out"
for name in ["engine_orig","ruaccent_C","hand_correct"]:
    p=os.path.join(OUT,name+".wav")
    if not os.path.exists(p): 
        print(name,"MISSING"); continue
    a,sr=sf.read(p)
    a=np.asarray(a,dtype=np.float32).flatten()
    # RMS in 25ms windows, 10ms hop
    w=int(0.025*sr); hop=int(0.010*sr)
    n=(len(a)-w)//hop
    rms=np.array([np.sqrt(np.mean(a[i*hop:i*hop+w]**2)) for i in range(max(n,1))])
    t=np.arange(len(rms))*hop/sr
    # top 5 energy frames
    idx=np.argsort(rms)[::-1][:400]
    # cluster: pick local maxima separated by >0.15s
    peaks=[]
    for i in idx:
        if all(abs(t[i]-tp)>0.15 for tp in peaks):
            peaks.append(t[i])
        if len(peaks)>=6: break
    print(f"== {name} == dur={len(a)/sr:.3f}s")
    print("   top energy-peak times (s):", [round(x,2) for x in sorted(peaks)])
    # energy in last 0.6s vs the сломана region (approx last 30%)
    last=a[int(len(a)*0.70):]
    print(f"   rms_last30%={np.sqrt(np.mean(last**2)):.4f}  rms_overall={np.sqrt(np.mean(a**2)):.4f}")