#!/usr/bin/env python3
# trv0304_final_v2.py - FINAL corrected trv03.04 re-bake (card FIX-RU-AUDIT-R2-TRV03-04-001).
# Target stresses (dictionary-verified, see bake-log.md):
#   spin-ka FIRST (sp'inka) | stu-la FIRST/root (st'ula - gramota: стул never shifts)
#   by-la FINAL (byl'a) | slo-ma-na FIRST (sl'omana - wiktionary short forms +
#   1956 rules 65: slo-man, slo-ma-na, slo-ma-no; full form slo-mannyj first-stressed)
# The engine's own G2P for the unmarked pack text produces exactly this; we feed the
# supply text, verify the fresh IPA codepoint-by-codepoint, then render.
# Normalization matches the R2 batch (~0.050 RMS, 0.70 peak ceiling), 24 kHz PCM_16.
import sys, os, json, hashlib, subprocess, importlib.util, wave, array, re
sys.path.insert(0, "/home/aih/kokoro-work")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
import torch, numpy as np, soundfile as sf
from kokoro import KModel
from ru_g2p import RuG2P

WORK = "/home/aih/kokoro-work"
OUT = "/home/aih/trv0304_out"
R2WAV = "/tmp/r2wav.wav"

MODJ = chr(0x02B2); STRESS = chr(0x02C8); SCHWA = chr(0x0259); TA = chr(0x0250)
SA = chr(0x0251); ACUTE = chr(0x0301)

# supply text (languages/ru-RU/sentences/supply-2026-12-15-ru4.jsonl):
#   Sp'inka(stress i) stu-la by-la slo-ma-na.  -- codepoints only
TEXT = (chr(0x421)+chr(0x43F)+chr(0x438)+ACUTE+chr(0x43D)+chr(0x43A)+chr(0x430) + " " +
        chr(0x441)+chr(0x442)+chr(0x443)+chr(0x43B)+chr(0x430) + " " +
        chr(0x431)+chr(0x44B)+chr(0x43B)+chr(0x430) + " " +
        chr(0x441)+chr(0x43B)+chr(0x43E)+chr(0x43C)+chr(0x430)+chr(0x43D)+chr(0x430) + ".")
assert TEXT.count(ACUTE) == 1

# expected engine IPA (fresh G2P must equal this; built from codepoints):
EXP_IPA = ("sp"+MODJ+STRESS+"ink"+SCHWA + " " +
           "st"+STRESS+"ul"+SCHWA + " " +
           "byl"+STRESS+SA + " " +
           "sl"+STRESS+"om"+SCHWA+"n"+SCHWA + ".")

res = {"card": "FIX-RU-AUDIT-R2-TRV03-04-001", "candidate": "v2-root-stress-both-words"}
res["fed_text_codepoints"] = [hex(ord(c)) for c in TEXT]

# ---- 1. fresh G2P + codepoint verification ----------------------------------
g2p = RuG2P()
ipa, oov = g2p(TEXT)
res["fresh_g2p_ipa"] = ipa
res["fresh_g2p_oov"] = sorted(oov) if oov else []
res["g2p_matches_expected"] = (ipa == EXP_IPA)
if not res["g2p_matches_expected"]:
    res["expected_ipa"] = EXP_IPA
    print(json.dumps(res, ensure_ascii=False, indent=2))
    sys.exit("G2P MISMATCH - do not render; investigate")

# stress-position assertions (root stress on стул and сломана, final on была/spинка)
marks = [i for i, c in enumerate(ipa) if c == STRESS]
assert len(marks) == 4, f"expected 4 stress marks, got {len(marks)}"
# each mark must be immediately followed by its stressed vowel
for i in marks:
    assert ipa[i+1] in ("i", "u", "o", SA), f"mark at {i} precedes {ipa[i+1]!r}"
# стул: mark before u (0x75) -> root stress; сломана: mark before o (0x6F) -> first syllable
stu_idx = ipa.index("st"+STRESS)
assert ipa[stu_idx+3] == "u", "стул stress must be on у (root)"
slo_idx = ipa.index("sl"+STRESS)
assert ipa[slo_idx+3] == "o", "сломана stress must be on о (first syllable)"
res["stress_positions_verified"] = True
res["ipa_codepoints"] = [hex(ord(c)) for c in ipa]

# ---- 2. render ---------------------------------------------------------------
model = KModel(repo_id="zaakirio/kokoro-ru", model=os.path.join(WORK, "kokoro-ru-v2-dima.pth")).eval()
pack = torch.load(os.path.join(WORK, "voices", "dima.pt"), map_location="cpu", weights_only=False)
with torch.no_grad():
    out = model(ipa, pack[len(ipa) - 1], 1.0, return_output=True)
a = out.audio
if hasattr(a, "cpu"):
    a = a.cpu().numpy()
a = np.asarray(a, dtype=np.float32).flatten()
raw_rms = float(np.sqrt(np.mean(a ** 2)))
a2 = a * (0.050 / raw_rms)
pk2 = float(np.max(np.abs(a2)))
ceiling = False
if pk2 > 0.70:
    a2 = a2 * (0.70 / pk2); ceiling = True
out_path = os.path.join(OUT, "hand_correct_v2.wav")
sf.write(out_path, a2, 24000, subtype="PCM_16")
with open(out_path, "rb") as f:
    data = f.read()
res["v2_wav"] = {"path": out_path, "bytes": len(data), "dur": round(len(a2) / 24000, 3),
                 "rms": round(float(np.sqrt(np.mean((a2 / 32768.0) ** 2))), 4),
                 "peak": round(float(np.max(np.abs(a2 / 32768.0))), 4),
                 "sha256": hashlib.sha256(data).hexdigest(),
                 "peak_ceiling_applied": ceiling, "raw_rms": round(raw_rms, 4)}
print("V2:", json.dumps(res["v2_wav"]))

# ---- 3. distinctness from the two failed/stale candidates -------------------
def read_wav(p):
    with wave.open(p, "rb") as w:
        n = w.getnframes()
        ar = array.array("h"); ar.frombytes(w.readframes(n))
    return np.asarray(ar, dtype=np.float32) / 32768.0

def corr(x, y):
    n = min(len(x), len(y))
    x = x[:n] - x[:n].mean(); y = y[:n] - y[:n].mean()
    d = np.sqrt(np.sum(x * x)) * np.sqrt(np.sum(y * y))
    return float(np.sum(x * y) / d) if d > 0 else 0.0

v2 = read_wav(out_path)
if os.path.exists(R2WAV):
    res["corr_v2_vs_R2flunked"] = round(corr(v2, read_wav(R2WAV)), 4)
sup = os.path.join(OUT, "hand_correct_final.wav")
if os.path.exists(sup):
    res["corr_v2_vs_superseded_handcorrect"] = round(corr(v2, read_wav(sup)), 4)
    with open(sup, "rb") as f:
        res["superseded_handcorrect_sha256"] = hashlib.sha256(f.read()).hexdigest()

# ---- 4. production ASR gate --------------------------------------------------
GATE = "/home/aih/lts-qa/whisper-gate.sh"
MODEL_BIN = "/home/aih/.cache/lts-bench/ggml-large-v3-turbo.bin"
r = subprocess.run([GATE, "-m", MODEL_BIN, "-l", "ru", "-np", "-nt", out_path],
                   capture_output=True, text=True, timeout=300)
heard = r.stdout.strip()
spec = importlib.util.spec_from_file_location("qa_asr", "/home/aih/lts-qa/scripts/qa-asr.py")
qa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(qa)
ok, ratio, reasons, rescued = qa.verdict(TEXT, heard, "ru")
cap = qa.duration_cap(TEXT, "ru")
dur = res["v2_wav"]["dur"]
res["asr_gate"] = {"status": "ok" if (ok and dur <= cap) else "MISMATCH",
                   "ratio": round(ratio, 2), "reasons": reasons, "rescued": rescued,
                   "heard": heard, "dur": dur, "cap": round(cap, 2), "dur_ok": dur <= cap,
                   "gate_script": "/home/aih/lts-qa/scripts/qa-asr.py",
                   "gate_script_md5": hashlib.md5(open("/home/aih/lts-qa/scripts/qa-asr.py","rb").read()).hexdigest()}

with open(os.path.join(OUT, "v2-verify.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
print(json.dumps(res, ensure_ascii=False, indent=2))
print("DONE_V2_TRV0304")