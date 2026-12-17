#!/usr/bin/env python3
"""RU-VOICE-SWEEP-001 P1/P2: screen S1 (ASR word-level garble) + S2 (duration).

Runs on BOSGAME (whisper-gate.sh wrapper, CPU-pinned). Input: jsonl of
{key, wav, text, ...}; output: jsonl of per-clip signals, line-buffered +
fsynced per row, resumable by key (house style per lts-pack-audio-qa).

Signals per clip (all recorded, combined flag decided by the analysis step):
  s2_duration      — wave-header duration > qa.duration_cap tiers (v5 + word tiers)
  prod_*           — production qa-asr verdict() on (text, heard): ok/ratio/
                     reasons/rescued  (baseline sensitivity: the production gate
                     let round-3 canaries pass at ratio 0.91/0.95)
  word_flags       — per expected content token, best-window IPA-fold ratio;
                     flag when ratio < word_threshold (default 0.60)
  insertions       — best-match pair where one side's IPA is a subsequence of
                     the other's with 1..3 extra phonemes (й-epenthesis /
                     лишняя-буква class: мода->мойда, potnica+o)
  deletions        — same, other direction (dropped sound class)
  s1_flag          — any word_flag / insertion / deletion / prod reasons /
                     prod MISMATCH

qa-asr.py must sit next to this script (md5-pinned copy of scripts/qa-asr.py).
"""
import argparse
import concurrent.futures as cf
import difflib
import importlib.util
import json
import os
import re
import subprocess
import sys
import unicodedata
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
QA_PATH = os.path.join(HERE, "qa-asr.py")
_spec = importlib.util.spec_from_file_location("qa_asr", QA_PATH)
qa = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(qa)

_PUNCT = " .,!?;:—-…\'\"«»()"
_VOWEL_IPA = set("aeioouwyɛɪʌɑɒɔəɘʉɨøœɵɷæ.y•̩́")


def strip_marks(s):
    return s.replace("\u0301", "").replace("\u0300", "")


def tokenize(s):
    s = strip_marks(s).lower()
    s = re.sub(r"[^\w\d]+", " ", s, flags=re.UNICODE)
    toks = [t for t in s.split() if re.fullmatch(r"[а-яё0-9]+", t)]
    return toks


def ipa(tok):
    # qa._ipa_word is lru-cached; espeak-ng per word, stress stripped
    return qa._ipa_word(tok)


def is_subsequence(small, big):
    it = iter(big)
    return all(ch in it for ch in small)


def best_window_ratio(exp_ipa, heard_toks_ipa, pos, span=3):
    """Max difflib ratio of exp_ipa against heard tokens near proportional pos,
    plus a global scan (short lists). Returns (best_ratio, best Heard tok)."""
    best, best_tok = 0.0, None
    lo = max(0, pos - span)
    hi = min(len(heard_toks_ipa), pos + span + 1)
    for j in range(lo, hi):
        r = difflib.SequenceMatcher(None, exp_ipa, heard_toks_ipa[j]).ratio()
        if r > best:
            best, best_tok = r, heard_toks_ipa[j]
    for j, h in enumerate(heard_toks_ipa):
        if lo <= j < hi:
            continue
        r = difflib.SequenceMatcher(None, exp_ipa, h).ratio()
        if r > best:
            best, best_tok = r, h
    return best, best_tok


def word_level(text, heard, word_threshold):
    exp = tokenize(text)
    hr = tokenize(heard)
    if not exp:
        return {"word_flags": [], "insertions": [], "deletions": [],
                "min_word_ratio": None, "n_exp": 0, "n_heard": len(hr)}
    exp_ipa = [ipa(t) for t in exp]
    hr_ipa = [ipa(t) for t in hr]
    flags, ins, dels = [], [], []
    min_ratio = 1.0
    per_token = []
    for i, (tok, e) in enumerate(zip(exp, exp_ipa)):
        # proportional position in heard list
        pos = int(round(i * (len(hr_ipa) - 1) / max(1, len(exp) - 1))) if len(exp) > 1 else 0
        pos = min(max(pos, 0), max(0, len(hr_ipa) - 1)) if hr_ipa else 0
        if not hr_ipa:
            flags.append({"token": tok, "reason": "no-heard-tokens"})
            min_ratio = 0.0
            per_token.append({"token": tok, "ratio": 0.0})
            continue
        r, h = best_window_ratio(e, hr_ipa, pos)
        min_ratio = min(min_ratio, r)
        per_token.append({"token": tok, "ratio": round(r, 3)})
        if h is not None and r < 1.0:
            # insertion/deletion detection on the best pair
            if is_subsequence(e, h) and 1 <= len(h) - len(e) <= 3:
                ins.append({"expected": tok, "heard": None, "exp_ipa": e,
                            "note": f"heard superset +{len(h)-len(e)} phonemes"})
            elif is_subsequence(h, e) and 1 <= len(e) - len(h) <= 3:
                dels.append({"expected": tok, "note": f"heard subset -{len(e)-len(h)} phonemes"})
        if r < word_threshold:
            flags.append({"token": tok, "best_ratio": round(r, 3),
                          "heard_token": hr_ipa[pos] if hr_ipa else None})
    # match heard tokens to insertion detail: re-run best pair for ins entries
    for rec in ins:
        e = rec["exp_ipa"]
        best, bh = 0.0, None
        for h in hr_ipa:
            if is_subsequence(e, h) and len(h) > len(e):
                r = difflib.SequenceMatcher(None, e, h).ratio()
                if r > best:
                    best, bh = r, h
        rec["heard_ipa"] = bh
    return {"word_flags": flags, "insertions": ins, "deletions": dels,
            "per_token": per_token,
            "min_word_ratio": round(min_ratio, 3) if min_ratio < 1.0 else 1.0,
            "n_exp": len(exp), "n_heard": len(hr)}


def check(row, model, whisper, word_threshold):
    key, wavp, text = row["key"], row["wav"], row.get("text") or ""
    if not os.path.exists(wavp):
        return {"key": key, "status": "wav-missing"}
    out = {"key": key, "status": "ok", "text": text}
    # S2 duration (wave header, no ASR needed)
    try:
        with wave.open(wavp, "rb") as w:
            dur = w.getnframes() / float(w.getframerate())
        cap = qa.duration_cap(text, "ru")
        out["dur"] = round(dur, 3)
        out["cap"] = round(cap, 3)
        out["s2_duration"] = dur > cap
    except Exception as e:
        out["s2_duration"] = None
        out["dur_error"] = f"{type(e).__name__}: {e}"
    # ASR
    try:
        p = subprocess.run([whisper, "-m", model, "-l", "ru", "-np", "-nt", wavp],
                           capture_output=True, text=True, timeout=300)
    except subprocess.TimeoutExpired:
        out["status"] = "timeout"
        return out
    heard = p.stdout.strip()
    out["heard"] = heard
    try:
        ok, ratio, reasons, rescued = qa.verdict(text, heard, "ru")
        out["prod_ok"] = ok
        out["prod_ratio"] = round(ratio, 3)
        if reasons:
            out["prod_reasons"] = reasons
        if rescued:
            out["prod_rescued"] = True
    except Exception as e:
        out["status"] = "check-error"
        out["error"] = f"{type(e).__name__}: {e}"
        return out
    try:
        wl = word_level(text, heard, word_threshold)
        out.update(wl)
    except Exception as e:
        out["status"] = "check-error"
        out["error"] = f"word_level {type(e).__name__}: {e}"
        return out
    s1 = bool(out.get("word_flags") or out.get("insertions") or out.get("deletions")
              or out.get("prod_reasons") or out.get("prod_ok") is False)
    out["s1_flag"] = s1
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--whisper", default=os.path.expanduser("~/lts-qa/whisper-gate.sh"))
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--word-threshold", type=float, default=0.60)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    rows = [json.loads(l) for l in open(args.input, encoding="utf-8") if l.strip()]
    done = set()
    if os.path.exists(args.out):
        for l in open(args.out, encoding="utf-8"):
            if l.strip():
                try:
                    done.add(json.loads(l)["key"])
                except Exception:
                    pass  # torn line: key treated as unsettled, will re-run
    rows = [r for r in rows if r["key"] not in done]
    if args.limit:
        rows = rows[:args.limit]
    print(f"start: {len(rows)} rows ({len(done)} settled carried), "
          f"model={args.model}, workers={args.workers}, thr={args.word_threshold}",
          file=sys.stderr, flush=True)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    sink = open(args.out, "a", encoding="utf-8", buffering=1)
    ex = cf.ThreadPoolExecutor(max_workers=args.workers)
    try:
        futs = [ex.submit(check, r, args.model, args.whisper, args.word_threshold)
                for r in rows]
        for i, f in enumerate(cf.as_completed(futs), 1):
            res = f.result()
            sink.write(json.dumps(res, ensure_ascii=False) + "\n")
            sink.flush()
            os.fsync(sink.fileno())
            if i % 100 == 0:
                print(f"... {i}/{len(rows)}", file=sys.stderr, flush=True)
    finally:
        ex.shutdown(wait=False, cancel_futures=True)
        sink.close()
    print("DONE", file=sys.stderr, flush=True)


if __name__ == "__main__":
    main()