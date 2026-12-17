#!/usr/bin/env python3
"""RU-VOICE-SWEEP-001 P1/P2: screen S3 — espeak-G2P stress-risk proxy (piper rows).

DISCLOSED PROXY: the system espeak-ng 1.52 is NOT piper's bundled phonemizer;
measured divergence exists (espeak-ng predicts ˈutrʌm for утром while piper
rendered the second syllable — canary round 1/3 evidence). So S3 output is a
LOW-CONFIDENCE lexeme risk list (words where RU G2P stress norms disagree
between espeak-ng and the Zalizniak table), NOT a rendering-defect predictor.
The primary piper screen per card constraint 2(b) is S1 (ASR word-level,
reference-large-v3-confirmed).

Per B-piper row, per content token with a table reading:
  espeak syllable (vowel ordinal of the syllable carrying ˈ in espeak IPA)
  vs table syllable (vowel ordinal of the stressed vowel at table position)
  mismatch -> stress-risk token (citation gate before any re-bake rec)
  mapping uncertain (espeak IPA vowel count != orthographic vowel count)
  -> mapping-uncertain bucket, reported separately.
Outputs: s3-piper-risk.jsonl, s3-summary.json
"""
import argparse
import gzip
import json
import os
import re
import subprocess
import unicodedata
from collections import Counter

REPO = "/home/hunter/game-dev/LTS"
EV = os.path.join(REPO, "state/evidence/RU-VOICE-SWEEP-001")
TABLE = os.path.join(REPO, "scripts/data/ru-stress-paradigm.json.gz")
MARK = "\u0301"
IPA_VOWELS = set("aeioouwyɛɪʌɑɒɔəɘʉɨøœɵɷæɐ")
ORTHO_VOWELS = set("аеёиоуыэюя")
# mark-aware word regex (U+0301 binds to preceding vowel; plain [а-яё]+ would
# split «ве́село» into «ве»+«село» — measured corruption in S4 v1)
WORD_RE = re.compile(r"[а-яёА-ЯЁ]+(?:\u0301[а-яёА-ЯЁ]+)*", re.UNICODE)

_ipa_cache = {}


def espeak_ipa(word):
    if word not in _ipa_cache:
        p = subprocess.run(["espeak-ng", "-v", "ru", "--ipa", "-q", word],
                           capture_output=True, text=True, timeout=10)
        _ipa_cache[word] = p.stdout.strip()
    return _ipa_cache[word]


def espeak_stress_syllable(ipa):
    """(syllable_ordinal_1based, vowel_count_ipa) of the stressed syllable."""
    if "\u02c8" not in ipa:
        return None, sum(1 for c in ipa if c in IPA_VOWELS)
    i = ipa.index("\u02c8")
    # first IPA vowel at/after the stress mark
    j = i + 1
    while j < len(ipa) and ipa[j] not in IPA_VOWELS:
        j += 1
    if j >= len(ipa):
        return None, sum(1 for c in ipa if c in IPA_VOWELS)
    syn = sum(1 for c in ipa[:j] if c in IPA_VOWELS) + 1
    return syn, sum(1 for c in ipa if c in IPA_VOWELS)


def table_stress_syllable(surface, readings):
    """Vowel ordinal of the stressed vowel for the FIRST attested reading;
    returns (syllable, char_pos) or None."""
    if not readings:
        return None
    inner = readings[0]
    if not inner:
        return None
    pos = inner[0]  # 1-based char idx of stressed vowel
    if pos - 1 >= len(surface):
        return None
    syn = sum(1 for c in surface[:pos - 1] if c.lower() in ORTHO_VOWELS) + 1
    return syn, pos


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", default=os.path.join(EV, "census-rows.jsonl"))
    ap.add_argument("--out", default=os.path.join(EV, "s3-piper-risk.jsonl"))
    args = ap.parse_args()

    with gzip.open(TABLE, "rt", encoding="utf-8") as f:
        positions = json.load(f)["positions"]

    rows = [json.loads(l) for l in open(args.rows, encoding="utf-8") if l.strip()]
    piper = [r for r in rows if (r.get("runtime") or "") == "piper"]

    stats = Counter()
    risk_tokens = Counter()
    with open(args.out, "w", encoding="utf-8") as fo:
        for r in piper:
            findings = []
            for mt in WORD_RE.findall(r["text"]):
                surface = unicodedata.normalize("NFC", mt.replace(MARK, "").lower())
                readings = positions.get(surface)
                if readings is None:
                    stats["table-miss"] += 1
                    continue
                ipa = espeak_ipa(surface)
                esyn, vcount = espeak_stress_syllable(ipa)
                tsyn = table_stress_syllable(surface, readings)
                if esyn is None:
                    stats["espeak-no-stress-mark"] += 1
                    continue
                ortho_vowels = sum(1 for c in surface if c in ORTHO_VOWELS)
                if vcount != ortho_vowels:
                    stats["mapping-uncertain"] += 1
                if tsyn and esyn != tsyn[0]:
                    stats["stress-mismatch"] += 1
                    risk_tokens[surface] += 1
                    findings.append({"token": surface, "espeak_syl": esyn,
                                     "table_syl": tsyn[0], "table_pos": tsyn[1],
                                     "espeak_ipa": ipa,
                                     "mapping_uncertain": vcount != ortho_vowels})
                else:
                    stats["agree"] += 1
            if findings:
                fo.write(json.dumps({"id": r["id"], "voice": r["voice"],
                                     "findings": findings}, ensure_ascii=False) + "\n")
    summary = {"piper_rows": len(piper), "token_stats": dict(stats),
               "unique_risk_tokens": len(risk_tokens),
               "top_risk_tokens": risk_tokens.most_common(40)}
    with open(os.path.join(EV, "s3-summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)
    print(json.dumps(summary, ensure_ascii=False, indent=1)[:2500])


if __name__ == "__main__":
    main()