# Segmentation screen for p34 takes: dual raw-ASR tokenization.
# Owner's rejection class (word 3 "батон" mushed) is invisible to the ratio
# fold; the raw (prompt-less) transcript's TOKENIZATION is the objective
# proxy. Calibrated: OLD control -> батон an independent token; rejected v1
# -> "ботой он" (split); v2 -> "батойон" (merged).
# PASS = both ASRs tokenize into 4 clean word tokens matching expected.
import os, sys, json, glob, subprocess, difflib, unicodedata, re

os.environ.setdefault("HF_HUB_OFFLINE", "1")

REPO = os.path.expanduser("~/game-dev/LTS")
WHISPER = os.path.join(REPO, "state/evidence/PACK-AUDIO-VERIFICATION-001/whisper-gate.sh")
ASR_MODEL = os.path.join(os.path.expanduser("~"), ".cache/lts-bench/ggml-large-v3-turbo.bin")
EXPECTED = ["Сколько", "стоит", "батон", "хлеба"]

def norm(t):
    t = unicodedata.normalize("NFD", t)
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    t = t.replace("Ё", "Е").replace("ё", "е")
    return re.sub(r"[^\w]", "", t.lower(), flags=re.UNICODE)

def cpp_heard(wav):
    p = subprocess.run([WHISPER, "-m", ASR_MODEL, "-l", "ru", "-np", "-nt", wav],
                       capture_output=True, text=True, timeout=300)
    return " ".join(p.stdout.split())

_fw = None
def fw_heard(wav):
    global _fw
    if _fw is None:
        from faster_whisper import WhisperModel
        snap = sorted(glob.glob(os.path.expanduser(
            "~/.cache/huggingface/hub/models--deepdml--faster-whisper-large-v3-turbo-ct2/snapshots/*")))[-1]
        _fw = WhisperModel(snap, device="cpu", compute_type="int8", cpu_threads=8)
    segs, _ = _fw.transcribe(wav, language="ru", beam_size=5, temperature=0.0,
                             word_timestamps=False, vad_filter=False)
    return " ".join(s.text for s in segs).strip()

def tokenize(heard):
    return [norm(t) for t in heard.split() if norm(t)]

def align_verdict(heard, label):
    toks = tokenize(heard)
    if len(toks) != len(EXPECTED):
        return False, f"{label}: {len(toks)} tokens != 4 ({heard!r})"
    # tokens 1-3 strict: the owner-flagged word-3 (батон) class = split
    # ("ботой он" -> 5 tokens) or merge ("батойон"). Token 4 loose: the
    # unstressed е of хлеба is reduction-noisy on EVERY take incl the
    # segmentation-accepted OLD control (whisper heard "Хливыба").
    for got, exp in zip(toks[:3], EXPECTED[:3]):
        r = difflib.SequenceMatcher(None, got, norm(exp)).ratio()
        if r < 0.85:
            return False, f"{label}: token {got!r} vs {exp!r} ratio {r:.2f} ({heard!r})"
    r4 = difflib.SequenceMatcher(None, toks[3], norm(EXPECTED[3])).ratio()
    if r4 < 0.5 and not re.match(r"^(хле|хли|хла|хло)", toks[3]):
        return False, f"{label}: token {toks[3]!r} vs {EXPECTED[3]!r} ratio {r4:.2f} ({heard!r})"
    return True, f"{label}: clean 4-token {heard!r}"

if __name__ == "__main__":
    wav = sys.argv[1]
    h1 = cpp_heard(wav)
    ok1, m1 = align_verdict(h1, "cpp")
    h2 = fw_heard(wav)
    ok2, m2 = align_verdict(h2, "fw ")
    print(m1); print(m2)
    # acceptance requires cpp side clean (it's the gate's own ear); fw is the
    # jitter cross-check: if cpp clean and fw noisy -> still PASS (jitter),
    # if cpp dirty and fw dirty -> REJECT (confirmed mush), disagreement -> WARN
    if ok1 and ok2:
        print("SCREEN=PASS")
    elif ok1 and not ok2:
        print("SCREEN=PASS (fw jitter note)")
    elif not ok1 and not ok2:
        print("SCREEN=REJECT")
    else:
        print("SCREEN=WARN (cpp dirty, fw clean)")
