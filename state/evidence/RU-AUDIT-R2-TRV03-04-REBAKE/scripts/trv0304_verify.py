#!/usr/bin/env python3
# trv0304_verify.py - verification battery for the corrected ru.sent.sup4.trv03.04 re-bake.
# Card: FIX-RU-AUDIT-R2-TRV03-04-001. Runs on BOSGAME with ~/.venvs/kokoro-ru/bin/python.
# All non-ASCII strings are built from chr() codepoints (byte-safety rule).
import sys, os, json, hashlib, subprocess, importlib.util, wave
sys.path.insert(0, "/home/aih/kokoro-work")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
import torch, numpy as np, soundfile as sf
from kokoro import KModel

WORK = "/home/aih/kokoro-work"
OUT = "/home/aih/trv0304_out"
FINAL = os.path.join(OUT, "hand_correct_final.wav")
ENGINE_ORIG = os.path.join(OUT, "engine_orig.wav")

MODJ = chr(0x02B2); STRESS = chr(0x02C8); SCHWA = chr(0x0259); TA = chr(0x0250); SA = chr(0x0251)

# Shipped-candidate IPA (exactly as trv0304_final.py rendered it):
#   sp'inka(stress i)  st'ula(stress u, ROOT - gramota: стул never shifts)
#   byl'a(stress final) slomana(stress FINAL - short participle)
spinka = "sp" + MODJ + STRESS + "ink" + SCHWA
stula = "st" + STRESS + "ul" + SCHWA
byla = "byl" + STRESS + SA
sl_hand = "sl" + TA + "m" + TA + "n" + STRESS + SA
IPA_FINAL = spinka + " " + stula + " " + byla + " " + sl_hand + "."
# mark-sensitivity probe: identical string with every 0x02C8 removed
IPA_NOMARK = IPA_FINAL.replace(STRESS, "")

# Pack supply text (languages/ru-RU/sentences/supply-2026-12-15-ru4.jsonl):
#   Spin-ka(stress i) stu-la by-la slo-ma-na.  -- built from codepoints, asserted below
TEXT = (chr(0x421)+chr(0x43F)+chr(0x438)+chr(0x0301)+chr(0x43D)+chr(0x43A)+chr(0x430) + " " +
        chr(0x441)+chr(0x442)+chr(0x443)+chr(0x43B)+chr(0x430) + " " +
        chr(0x431)+chr(0x44B)+chr(0x43B)+chr(0x430) + " " +
        chr(0x441)+chr(0x43B)+chr(0x43E)+chr(0x43C)+chr(0x430)+chr(0x43D)+chr(0x430) + ".")
# sanity: 23 codepoints, one combining acute (0x0301) after и (0x438)
assert TEXT.count(chr(0x0301)) == 1, "expected exactly one stress mark in pack text"
assert chr(0x438)+chr(0x0301) in TEXT, "acute must follow и"

def sha256_file(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

def wav_facts(p):
    with wave.open(p, "rb") as w:
        n, sr = w.getnframes(), w.getframerate()
        import array
        a = array.array("h"); a.frombytes(w.readframes(n))
    peak = max(abs(x) for x in a) / 32768.0
    rms = (sum(x * x for x in a) / len(a)) ** 0.5 / 32768.0
    return {"bytes": os.path.getsize(p), "frames": n, "sr": sr, "dur": round(n / sr, 3),
            "peak": round(peak, 4), "rms": round(rms, 4), "sha256": sha256_file(p)}

def load_model():
    model = KModel(repo_id="zaakirio/kokoro-ru", model=os.path.join(WORK, "kokoro-ru-v2-dima.pth")).eval()
    pack = torch.load(os.path.join(WORK, "voices", "dima.pt"), map_location="cpu", weights_only=False)
    return model, pack

def render(model, pack, ipa):
    with torch.no_grad():
        out = model(ipa, pack[len(ipa) - 1], 1.0, return_output=True)
    a = out.audio
    if hasattr(a, "cpu"):
        a = a.cpu().numpy()
    return np.asarray(a, dtype=np.float32).flatten()

def energy_profile(path, region_lo=0.70):
    """RMS envelope (25ms win / 10ms hop); top peaks >0.15s apart; focus on last-word region."""
    a, sr = sf.read(path)
    a = np.asarray(a, dtype=np.float32).flatten()
    w = int(0.025 * sr); hop = int(0.010 * sr)
    n = max((len(a) - w) // hop, 1)
    rms = np.array([np.sqrt(np.mean(a[i * hop:i * hop + w] ** 2)) for i in range(n)])
    t = np.arange(len(rms)) * hop / sr
    idx = np.argsort(rms)[::-1]
    peaks = []
    for i in idx:
        if all(abs(t[i] - tp) > 0.15 for tp in peaks):
            peaks.append(t[i])
        if len(peaks) >= 6:
            break
    dur = len(a) / sr
    lo = dur * region_lo
    reg_peaks = [p for p in peaks if p >= lo]
    reg_max = None
    if reg_peaks:
        reg_max = max(reg_peaks)
        # position of the region max as a fraction OF the region
        frac = (reg_max - lo) / max(dur - lo, 1e-9)
    else:
        frac = None
    return {"dur": round(dur, 3),
            "top_peaks_s": [round(p, 2) for p in sorted(peaks)],
            "last30pct_peaks_s": [round(p, 2) for p in sorted(reg_peaks)],
            "last30pct_max_s": round(reg_max, 2) if reg_max else None,
            "last30pct_max_frac_of_region": round(frac, 2) if frac is not None else None}

def corr(x, y):
    n = min(len(x), len(y))
    x = x[:n] - x[:n].mean(); y = y[:n] - y[:n].mean()
    d = (np.sqrt(np.sum(x * x)) * np.sqrt(np.sum(y * y)))
    return float(np.sum(x * y) / d) if d > 0 else 0.0

results = {"card": "FIX-RU-AUDIT-R2-TRV03-04-001", "id": "ru.sent.sup4.trv03.04"}

# ---- 1. recorded inputs ----------------------------------------------------
results["text_codepoints"] = [hex(ord(c)) for c in TEXT]
results["ipa_fed"] = IPA_FINAL
results["ipa_fed_codepoints"] = [hex(ord(c)) for c in IPA_FINAL]
results["ipa_nomark_probe"] = IPA_NOMARK

# ---- 2. shipped wav facts ---------------------------------------------------
results["final_wav"] = wav_facts(FINAL)
if os.path.exists(ENGINE_ORIG):
    results["engine_orig_wav"] = wav_facts(ENGINE_ORIG)

# ---- 3. energy stress proof -------------------------------------------------
results["energy_final"] = energy_profile(FINAL)
if os.path.exists(ENGINE_ORIG):
    results["energy_engine_orig"] = energy_profile(ENGINE_ORIG)

# ---- 4. determinism + mark-sensitivity probes -------------------------------
model, pack = load_model()
a1 = render(model, pack, IPA_FINAL)
a2 = render(model, pack, IPA_FINAL)
results["determinism_same_ipa_corr"] = round(corr(a1, a2), 6)
p1 = os.path.join(OUT, "probe_final_rerun.wav")
sf.write(p1, a1 * (0.050 / max(float(np.sqrt(np.mean(a1 ** 2))), 1e-9)), 24000, subtype="PCM_16")
results["probe_final_rerun_sha256"] = sha256_file(p1)

anm = render(model, pack, IPA_NOMARK)
results["nomark_dur"] = round(len(anm) / 24000.0, 3)
results["nomark_vs_final_corr"] = round(corr(a1, anm), 6)
p2 = os.path.join(OUT, "probe_nomark.wav")
pk = float(np.max(np.abs(anm))) or 1.0
sf.write(p2, anm * (min(0.050 / max(float(np.sqrt(np.mean(anm ** 2))), 1e-9), 1.0) if pk else 1.0), 24000, subtype="PCM_16")
results["nomark_wav_facts"] = wav_facts(p2)

# ---- 5. fresh RuG2P run on corrected marked text ----------------------------
from ru_g2p import RuG2P
g2p = RuG2P()
ipa_g2p, oov = g2p(TEXT)
results["rug2p_corrected_marked"] = {"ipa": ipa_g2p, "oov": sorted(oov) if oov else [],
                                     "ipa_codepoints": [hex(ord(c)) for c in ipa_g2p]}

# ---- 6. production ASR gate (turbo, synced qa-asr.py verdict()) -------------
GATE = "/home/aih/lts-qa/whisper-gate.sh"
MODEL_BIN = "/home/aih/.cache/lts-bench/ggml-large-v3-turbo.bin"
r = subprocess.run([GATE, "-m", MODEL_BIN, "-l", "ru", "-np", "-nt", FINAL],
                   capture_output=True, text=True, timeout=300)
heard = r.stdout.strip()
spec = importlib.util.spec_from_file_location("qa_asr", "/home/aih/lts-qa/scripts/qa-asr.py")
qa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(qa)
ok, ratio, reasons, rescued = qa.verdict(TEXT, heard, "ru")
cap = qa.duration_cap(TEXT, "ru")
dur = results["final_wav"]["dur"]
dur_ok = dur <= cap
gate = {"status": "ok" if (ok and dur_ok) else "MISMATCH", "ratio": round(ratio, 2),
        "reasons": reasons, "rescued": rescued, "heard": heard,
        "dur": dur, "cap": round(cap, 2), "dur_ok": dur_ok}
results["asr_gate"] = gate

with open(os.path.join(OUT, "verify-results.json"), "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
print(json.dumps(results, ensure_ascii=False, indent=2))
print("DONE_VERIFY_TRV0304")