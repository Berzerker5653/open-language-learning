#!/usr/bin/env python3
"""RU-VOICE-SWEEP-001 P2: tier the population turbo output with the P1-FROZEN
S1/S2 logic. The analysis functions below are copied VERBATIM from
calibrate.py lines 35-129 (commit 4f1c849d) -- thresholds are frozen at P1
and are NOT re-tuned here. Joins census-rows.jsonl for screen/voice/marked;
writes s1s2-population-tiered.jsonl + tier-summary.json. Malformed (torn)
jsonl lines are counted, never silently dropped."""
import difflib
import importlib.util
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SWEEP = os.path.dirname(HERE)
_spec = importlib.util.spec_from_file_location("qa_asr", os.path.join(HERE, "qa-asr.py"))
qa = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(qa)

MARK = "\u0301"


def strip_marks(s):
    return s.replace(MARK, "")


def tokenize(s):
    s = strip_marks(s).lower()
    s = re.sub(r"[^\w\d]+", " ", s, flags=re.UNICODE)
    return [t for t in s.split() if re.fullmatch(r"[а-яё0-9]+", t)]


def is_subsequence(small, big):
    it = iter(big)
    return all(ch in it for ch in small)


def insertion_strength(e_ipa, h_ipa, ratio):
    """Greedy leftmost subsequence match; classify extras internal/edge."""
    matched = set()
    j = 0
    for ch in e_ipa:
        while j < len(h_ipa) and h_ipa[j] != ch:
            j += 1
        if j < len(h_ipa):
            matched.add(j)
            j += 1
    extras = [i for i in range(len(h_ipa)) if i not in matched]
    if not extras:
        return None
    internal = any(0 < i < len(h_ipa) - 1 for i in extras)
    if internal or ratio < 0.85:
        return "strong"
    return "weak"


def best_window(e_ipa, hr_ipa, pos, span=3):
    best, bt = 0.0, None
    lo, hi = max(0, pos - span), min(len(hr_ipa), pos + span + 1)
    for j in range(lo, hi):
        r = difflib.SequenceMatcher(None, e_ipa, hr_ipa[j]).ratio()
        if r > best:
            best, bt = r, hr_ipa[j]
    for j, h in enumerate(hr_ipa):
        if lo <= j < hi:
            continue
        r = difflib.SequenceMatcher(None, e_ipa, h).ratio()
        if r > best:
            best, bt = r, h
    return best, bt


def analyze(text, heard):
    exp, hr = tokenize(text), tokenize(heard)
    if not exp or not hr:
        return {"minwr": 0.0 if exp else 1.0, "strong_ins": 0, "weak_ins": 0,
                "strong_del": 0, "details": []}
    exp_ipa = [qa._ipa_word(t) for t in exp]
    hr_ipa = [qa._ipa_word(t) for t in hr]
    minwr = 1.0
    si = wi = sd = 0
    details = []
    for i, (tok, e) in enumerate(zip(exp, exp_ipa)):
        pos = int(round(i * (len(hr_ipa) - 1) / max(1, len(exp) - 1))) if len(exp) > 1 else 0
        pos = min(max(pos, 0), max(0, len(hr_ipa) - 1))
        r, h = best_window(e, hr_ipa, pos)
        minwr = min(minwr, r)
        if h is not None and r < 1.0:
            if is_subsequence(e, h) and 1 <= len(h) - len(e) <= 3:
                st = insertion_strength(e, h, r)
                if st == "strong":
                    si += 1
                    details.append({"tok": tok, "kind": "ins-strong", "+": len(h) - len(e), "r": round(r, 3)})
                elif st == "weak":
                    wi += 1
                    details.append({"tok": tok, "kind": "ins-weak", "+": len(h) - len(e), "r": round(r, 3)})
            elif is_subsequence(h, e) and 1 <= len(e) - len(h) <= 3:
                st = insertion_strength(h, e, r)  # deletion: extras in expected
                if st == "strong":
                    sd += 1
                    details.append({"tok": tok, "kind": "del-strong", "-": len(e) - len(h), "r": round(r, 3)})
        if r < 0.75:
            details.append({"tok": tok, "kind": "low-ratio", "r": round(r, 3)})
    return {"minwr": round(minwr, 3), "strong_ins": si, "weak_ins": wi,
            "strong_del": sd, "details": details}


def tier(a, prod):
    if (a["minwr"] < 0.75 or a["strong_ins"] >= 1 or a["strong_del"] >= 1
            or prod.get("prod_reasons") or prod.get("prod_ok") is False):
        return "HARD"
    if 0.75 <= a["minwr"] < 0.85:
        return "BORDER"
    return "CLEAN"


SCREEN = {"qwen3-tts": "A-qwen3", "piper": "B-piper", "silero": "C-silero"}
EXPECTED = {"A-qwen3": 4511, "B-piper": 1371, "C-silero": 15}


def main():
    census = {}
    for line in open(os.path.join(SWEEP, "census-rows.jsonl"), encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            census[r["id"]] = r
    inp_keys = set()
    for line in open(os.path.join(SWEEP, "population-input-bosgame.jsonl"), encoding="utf-8"):
        if line.strip():
            inp_keys.add(json.loads(line)["key"])

    seen = set()
    malformed = 0
    dupes = 0
    bad_status = {}
    out_rows = []
    for line in open(os.path.join(SWEEP, "s1s2-population.jsonl"), encoding="utf-8"):
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except Exception:
            malformed += 1
            continue
        key = r.get("key")
        if key in seen:
            dupes += 1
            continue
        seen.add(key)
        c = census.get(key, {})
        row = {"key": key,
               "screen": SCREEN.get(c.get("runtime"), "?"),
               "voice": c.get("voice"),
               "marked": c.get("marked"),
               "kind": c.get("kind"),
               "status": r.get("status")}
        if r.get("status") != "ok":
            row["tier"] = "ERROR"
            row["error_status"] = r.get("status")
            bad_status[r.get("status")] = bad_status.get(r.get("status"), 0) + 1
        else:
            a = analyze(r.get("text", ""), r.get("heard", ""))
            row.update({"tier": tier(a, r), "minwr": a["minwr"],
                        "strong_ins": a["strong_ins"], "weak_ins": a["weak_ins"],
                        "strong_del": a["strong_del"], "details": a["details"],
                        "s2": r.get("s2_duration"),
                        "prod_ratio": r.get("prod_ratio"),
                        "prod_reasons": r.get("prod_reasons"),
                        "heard": r.get("heard")})
        out_rows.append(row)

    NL = chr(10)
    with open(os.path.join(SWEEP, "s1s2-population-tiered.jsonl"), "w", encoding="utf-8") as f:
        for row in out_rows:
            f.write(json.dumps(row, ensure_ascii=False) + NL)

    by_screen = {}
    tier_voice = {}
    s2_flags = 0
    hard_keys = []
    for row in out_rows:
        s = row["screen"]
        b = by_screen.setdefault(s, {"total": 0, "HARD": 0, "BORDER": 0, "CLEAN": 0, "ERROR": 0})
        b["total"] += 1
        b[row["tier"]] = b.get(row["tier"], 0) + 1
        vk = s + "|" + str(row.get("voice"))
        tv = tier_voice.setdefault(vk, {"total": 0, "HARD": 0, "BORDER": 0})
        tv["total"] += 1
        if row["tier"] in ("HARD", "BORDER"):
            tv[row["tier"]] += 1
        if row.get("s2"):
            s2_flags += 1
        if row["tier"] == "HARD":
            hard_keys.append(row["key"])

    missing = sorted(inp_keys - seen)
    summary = {"rows_tiered": len(out_rows), "input_keys": len(inp_keys),
               "missing_keys": len(missing), "missing_sample": missing[:20],
               "expected_by_screen": EXPECTED, "expected_total": 5897,
               "by_screen": by_screen, "tier_x_voice": tier_voice,
               "s2_flags": s2_flags, "malformed_lines": malformed,
               "duplicate_keys": dupes, "bad_status_counts": bad_status,
               "hard_keys": sorted(hard_keys),
               "reconciles": (len(out_rows) == 5897 and not missing)}
    with open(os.path.join(SWEEP, "tier-summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: summary[k] for k in ("rows_tiered", "missing_keys", "malformed_lines",
                                              "duplicate_keys", "by_screen", "s2_flags", "reconciles")},
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
