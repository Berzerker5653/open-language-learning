#!/usr/bin/env python3
"""RU-VOICE-SWEEP-001 P1: calibration analysis + report.

Joins calib-input.jsonl (39 human verdicts + stress pair) with the BOSGAME
turbo ASR pass (calib-s1s2-turbo.jsonl), recomputes the word-level signals
with the REFINED insertion rule, derives tier thresholds, and writes
calibration-report.md + calib-analysis.json.

Refined insertion rule (measured against the calibration set):
  extra phonemes strictly INTERNAL to the heard token -> strong (real defect
  class: craft +o, открытый +s, утром +j, мода +j)
  extra phonemes at word EDGES only -> weak UNLESS min ratio < 0.85
  (edge-only + high ratio = ASR morphology artifact: signal->сигнальные +ɪ)

Tiers (decided at analysis time, raw signals preserved in the jsonl):
  HARD   : min_word_ratio < 0.75 OR strong insertion/deletion >= 1
           OR prod_reasons OR prod_ok == False
  BORDER : 0.75 <= min_word_ratio < 0.85, no strong signal  -> ear sampling
  CLEAN  : otherwise
"""
import difflib
import importlib.util
import json
import os
import re
from collections import Counter, defaultdict

REPO = "/home/hunter/game-dev/LTS"
EV = os.path.join(REPO, "state/evidence/RU-VOICE-SWEEP-001")

spec = importlib.util.spec_from_file_location("qa_asr", os.path.join(REPO, "scripts/qa-asr.py"))
qa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(qa)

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


def main():
    inp = {}
    for l in open(os.path.join(EV, "calib-input.jsonl"), encoding="utf-8"):
        r = json.loads(l)
        inp[r["key"]] = r
    res = {}
    for l in open(os.path.join(EV, "calib-s1s2-turbo.jsonl"), encoding="utf-8"):
        r = json.loads(l)
        res[r["key"]] = r

    # dedupe by wav sha (stress pair duplicates R2 trv03.04 audio)
    by_sha = defaultdict(list)
    for k, i in inp.items():
        by_sha[i.get("wav_sha256")].append(k)

    rows = []
    for sha, keys in by_sha.items():
        k = keys[0]
        i, s = inp[k], res.get(k, {})
        a = analyze(i["text"], s.get("heard", ""))
        t = tier(a, s)
        rows.append({"key": k, "keys": keys, "screen": i["screen"],
                     "audio_label": i["audio_label"], "comment": i["comment"],
                     "voice": i.get("voice"), "era": i["era"],
                     "minwr": a["minwr"], "prod_ratio": s.get("prod_ratio"),
                     "strong_ins": a["strong_ins"], "weak_ins": a["weak_ins"],
                     "strong_del": a["strong_del"], "tier": t,
                     "s2": s.get("s2_duration"), "details": a["details"],
                     "heard": s.get("heard")})

    # metrics
    def metrics(labels):
        bad = [r for r in rows if r["audio_label"] == "bad"]
        good = [r for r in rows if r["audio_label"] == "good"]
        excl = [r for r in rows if r["audio_label"] == "phrasing-excluded"]
        out = {"n_bad": len(bad), "n_good": len(good), "n_phrasing_excluded": len(excl)}
        for name, pred in [("HARD", lambda r: r["tier"] == "HARD"),
                           ("HARD+BORDER", lambda r: r["tier"] in ("HARD", "BORDER"))]:
            tp = sum(1 for r in bad if pred(r))
            fp = sum(1 for r in good if pred(r))
            out[name] = {"bad_recalled": tp, "bad_recall": round(tp / max(1, len(bad)), 3),
                         "good_flagged_FP": fp,
                         "good_FP_rate": round(fp / max(1, len(good)), 3),
                         "precision": round(tp / max(1, tp + fp), 3)}
        out["bad_missed_invisible"] = [
            {"key": r["key"], "minwr": r["minwr"], "comment": r["comment"][:60]}
            for r in bad if r["tier"] == "CLEAN"]
        out["good_flagged"] = [
            {"key": r["key"], "tier": r["tier"], "minwr": r["minwr"],
             "details": r["details"]}
            for r in good if r["tier"] != "CLEAN"]
        # per screen
        per_screen = {}
        for scr in ("A-qwen3", "B-piper", "D-dima"):
            sb = [r for r in bad if r["screen"] == scr]
            sg = [r for r in good if r["screen"] == scr]
            if not sb and not sg:
                continue
            per_screen[scr] = {
                "bad": len(sb), "good": len(sg),
                "bad_HARD": sum(1 for r in sb if r["tier"] == "HARD"),
                "bad_BORDER": sum(1 for r in sb if r["tier"] == "BORDER"),
                "bad_CLEAN": sum(1 for r in sb if r["tier"] == "CLEAN"),
                "good_flagged": sum(1 for r in sg if r["tier"] != "CLEAN"),
            }
        out["per_screen"] = per_screen
        out["s2_flags"] = sum(1 for r in rows if r["s2"])
        return out

    analysis = {"metrics": metrics(rows), "rows": rows}
    with open(os.path.join(EV, "calib-analysis.json"), "w", encoding="utf-8") as f:
        json.dump(analysis, f, ensure_ascii=False, indent=1)

    m = analysis["metrics"]
    lines = []
    A = lines.append
    A("# RU-VOICE-SWEEP-001 — P1 Calibration Report")
    A("")
    A(f"Generated 2026-12-16 (MST). Screens S1/S2 calibrated on BOSGAME "
      f"(whisper.cpp turbo, CPU-pinned, 8 workers); text-side S3/S4 on GamingPC.")
    A("")
    A("## Calibration set (measured from disk, per builder's correction)")
    A("")
    A("- 39 human verdicts + 2 stress-pair entries; the 2 stress-pair wavs duplicate "
      "R2-dima trv03.04 (bad) and v2-rebake trv03.04 (good) -> 39 unique audios.")
    A("- Known-bad AUDIO: 16 (R1 13 + round-3 canary 2 + trv03.04 R2 1).")
    A("- Known-good AUDIO: 21 (R1 old-voice 5 = constraint-3 positive controls + dima-era 16).")
    A("- Phrasing-excluded: 2 (round-4 p34A/p34G — audio explicitly correct; structural blind spot disclosed).")
    A("- EXCLUDED from calibration (circularity): bulk-piper-verdicts.jsonl (machine ASR, not human).")
    A("")
    A("## S1 (ASR word-level garble) + S2 (duration) — measured")
    A("")
    A(f"- HARD tier: bad recall {m['HARD']['bad_recall']} ({m['HARD']['bad_recalled']}/{m['n_bad']}), "
      f"good FP {m['HARD']['good_flagged_FP']}/{m['n_good']}, precision {m['HARD']['precision']}")
    A(f"- HARD+BORDER: bad recall {m['HARD+BORDER']['bad_recall']} "
      f"({m['HARD+BORDER']['bad_recalled']}/{m['n_bad']}), "
      f"good FP {m['HARD+BORDER']['good_flagged_FP']}/{m['n_good']}, "
      f"precision {m['HARD+BORDER']['precision']}")
    A(f"- S2 duration flags on calibration set: {m['s2_flags']} (prospective guard; "
      f"no duration-defective samples exist in the labeled set)")
    A("")
    A("Per screen:")
    A("")
    for scr, ps in m["per_screen"].items():
        A(f"- {scr}: bad={ps['bad']} (HARD {ps['bad_HARD']}, BORDER {ps['bad_BORDER']}, "
          f"CLEAN {ps['bad_CLEAN']}), good={ps['good']}, good-flagged={ps['good_flagged']}")
    A("")
    A("### Bad clips NOT flagged (machine-invisible classes — disclosed, not papered over)")
    A("")
    for r in m["bad_missed_invisible"]:
        A(f"- {r['key']}: min_word_ratio={r['minwr']} — {r['comment']}")
    A("")
    A("Class breakdown of the 4 misses: vowel-quality (corn/мозоль — ASR hears correct "
      "word), timbre («Пациент» wb05.06 — whisper transcription PERFECT, defect inaudible "
      "to ASR), velar-R/картавит (shipment — ASR-invisible), stress (trv03.04 R2 — ASR is "
      "stress-blind per doctrine floor). These classes cannot be prioritized by S1/S2; "
      "they need ear sampling or the audio-side stress probe (below).")
    A("")
    A("### Insertion-rule refinement (measured)")
    A("")
    A("- Initial rule flagged ps09.signal (R1 GOOD, piper): heard «Сигнальные» = word-final "
      "+ɪ morphology artifact (edge-only extra, ratio 0.952) -> FALSE POSITIVE.")
    A("- Refined: internal extras strong; edge-only extras weak unless ratio < 0.85.")
    A("- True positives kept: craft +o (0.933), sp09.01 +ё-class, sp09.06, ps09.05, "
      "p36-new Открытый +s (0.941) / утром +j (0.833) — all internal.")
    A("")
    A("## S3 (espeak-G2P stress proxy, piper) — disclosed proxy, measured")
    A("")
    s3 = json.load(open(os.path.join(EV, "s3-summary.json"), encoding="utf-8"))
    A(f"- Piper rows: {s3['piper_rows']}; token stats: {json.dumps(s3['token_stats'])}")
    A(f"- Unique risk tokens: {s3['unique_risk_tokens']} (top: "
      f"{', '.join(t for t, _ in s3['top_risk_tokens'][:8])})")
    A("- Divergence disclosed: system espeak-ng 1.52 predicts ˈutrʌm for утром while "
      "piper rendered second-syllable stress (canary evidence) -> S3 is a LOW-CONFIDENCE "
      "lexeme risk list (heteronyms замок/опера/договор surface correctly), NOT a "
      "rendering-defect predictor. Primary piper screen per constraint 2(b) is S1 + "
      "reference-large-v3 confirmation on the population run.")
    A("")
    A("## S4 (stress-tier adjudication map) — measured on the full 5,897 population")
    A("")
    s4 = json.load(open(os.path.join(EV, "s4-summary.json"), encoding="utf-8"))
    A(f"- Row tiers: {json.dumps(s4['row_tier_counts'], ensure_ascii=False)}")
    A(f"- Citation tier: {s4['citation_tier_rows']} rows / {s4['unique_miss_forms']} unique "
      f"forms / {s4['total_miss_token_instances']} instances (after whitelist v2: "
      f"{s4['whitelist_size']} tokens; indeclinables included as citation candidates).")
    A(f"- Mark-table-mismatch: {s4['mark_mismatch_rows']} row — FINDING: ru.sent.cp.p14 "
      f"manifest text «Сто́л стои́т в классной ко́мнате.» declares стои́т (pos 4); the only "
      f"attested reading is стОит (pos 3). Text-mark defect; citation gate confirms; "
      f"fix is a future card (this card is evidence-only).")
    A("- Whitelist v2 measured: monosyllable rule + first-parse function POS + Apro "
      "pronominal + curated atonic; v1's strict all-parses rule whitelisted only 34 "
      "tokens and missed в/мы/у/с/было (card-named examples). Mark-aware tokenizer fix: "
      "v1 split «ве́село» into «ве»+«село» (U+0301 not in [а-яё]) corrupting every marked row.")
    A("")
    A("### Audio-side stress probe (trv03.04 pair) — feasibility evidence, scope-limited")
    A("")
    A("- Known pair measured earlier (stressprobe-results.json + forensics): correct "
      "final-stress render (v2, ear-GOOD) energy-argmax frac 0.038 vs wrong-stress "
      "render 0.238 in the last-word region; forensic waveform correlation 0.9952 "
      "ties the R2-bad wav to the r2_literal_A IPA render.")
    A("- A real acoustic stress signal EXISTS for this pair, but generalizing it to the "
      "population needs per-clip word-region alignment — out of scope here. Population "
      "stress screening = text-side S4 + citation gate (constraint 1 hard gate).")
    A("")
    A("## Constraint-3 positive controls (R1 ear-approved GOODs)")
    A("")
    goods_flagged = m["good_flagged"]
    if not goods_flagged:
        A("- 0/21 known-good audio flagged at HARD+BORDER. The 5 R1 old-voice GOODs "
          "(srv04.03 qwen3 + campfire/furniture/signal/graduate piper) all CLEAN. "
          "No ear-approved clip is queued for auto-rebake; any population flag on an "
          "R1-GOOD id routes to sampled ear re-check, never silent re-bake.")
    else:
        for g in goods_flagged:
            A(f"- FLAGGED: {g['key']} tier={g['tier']} minwr={g['minwr']} {g['details']}")
    A("")
    A("## Threshold decisions (for the population run)")
    A("")
    A("- HARD: min_word_ratio < 0.75 OR strong insertion/deletion OR prod_reasons OR "
      "prod MISMATCH -> re-bake candidate queue (ear sampling first per constraint 3/6).")
    A("- BORDER: 0.75 <= min_word_ratio < 0.85 -> ear sampling tier.")
    A("- CLEAN: no action; recorded with signals for audit.")
    A("- Piper population: S1-flagged rows get reference-large-v3 confirmation "
      "(constraint 2b; TV box MC-occupied tonight -> large-v3 downloaded to BOSGAME, "
      "3,095,033,483 bytes, confirmation pass runs there).")
    A("")
    A("## Caveats")
    A("")
    A("- Small n: 16 bad / 21 good. Rates are indicative, not population-grade. "
      "The 4 missed classes are structural (ASR-invisible), not threshold-tunable.")
    A("- Whisper nondeterminism: single pass per clip; population run keeps raw heard "
      "text for audit.")
    A("- Round-3 p34/p36 identity: sha256 mismatch vs piper-ruslan STRESSDEFECT wavs "
      "resolved by canary notes (run-1: round-3 takes were qwen3 re-bakes, "
      "d9c67e74/df9a379e; STRESSDEFECT wavs are the ORIGINAL piper clips).")
    with open(os.path.join(EV, "calibration-report.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines[:40]))
    print("...")
    print("WROTE calibration-report.md + calib-analysis.json")


if __name__ == "__main__":
    main()