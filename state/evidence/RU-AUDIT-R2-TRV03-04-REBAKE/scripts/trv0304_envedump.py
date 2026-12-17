#!/usr/bin/env python3
# trv0304_envedump.py - print the RMS envelope (50ms step) for the last-word region
# of the shipped wav, the swapped-mark probe, and engine_orig, so the stress
# position can be read directly. Also tail-vs-early energy ratios.
import sys, os, json
import numpy as np, soundfile as sf

OUT = "/home/aih/trv0304_out"

def envelope(path, t0=1.0, step=0.05):
    a, sr = sf.read(path)
    a = np.asarray(a, dtype=np.float32).flatten()
    w = int(0.025 * sr); hop = int(step * sr)
    n = max((len(a) - w) // hop, 1)
    rms = np.array([np.sqrt(np.mean(a[i * hop:i * hop + w] ** 2)) for i in range(n)])
    mx = float(rms.max())
    t = np.arange(len(rms)) * step
    # speech end: last frame above 15% of max
    voiced = np.where(rms > 0.15 * mx)[0]
    end_i = int(voiced[-1]) if len(voiced) else len(rms) - 1
    rows = []
    for i in range(len(rms)):
        if t0 <= t[i] <= t[end_i] + step:
            rows.append((round(t[i], 2), round(float(rms[i] / mx), 3)))
    # tail vs early within last word: tail = last 0.40s of speech
    tail = rms[end_i - int(0.40 / step):end_i + 1]
    early = rms[max(0, end_i - int(1.00 / step)):end_i - int(0.55 / step)]
    return {"speech_end_s": round(t[end_i], 2), "env": rows,
            "tail0.40s_mean": round(float(tail.mean() / mx), 3),
            "early0.45s_mean": round(float(early.mean() / mx), 3),
            "tail_over_early": round(float(tail.mean() / max(early.mean(), 1e-9)), 3)}

files = {
    "shipped_new_render": os.path.join(OUT, "probe_shipped_final_stress.wav"),
    "shipped_wav": os.path.join(OUT, "hand_correct_final.wav"),
    "swapped_new_render": os.path.join(OUT, "probe_swapped_first_stress.wav"),
    "engine_orig": os.path.join(OUT, "engine_orig.wav"),
}
res = {}
for name, p in files.items():
    if not os.path.exists(p):
        continue
    res[name] = envelope(p)
    r = res[name]
    print(f"== {name}: speech_end={r['speech_end_s']}s tail/early={r['tail_over_early']} "
          f"(tail={r['tail0.40s_mean']} early={r['early0.45s_mean']})")
    # compact env: only local maxima >= 0.3 of max
    env = r["env"]
    peaks = []
    for i, (t, v) in enumerate(env):
        if v >= 0.30 and (i == 0 or v >= env[i - 1][1]) and (i == len(env) - 1 or v >= env[i + 1][1]):
            peaks.append((t, v))
    print("   local-max syllable peaks (t, rel-rms):", peaks)

with open(os.path.join(OUT, "envedump-results.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
print("DONE_ENV_DUMP")