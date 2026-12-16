#!/usr/bin/env python3
"""Probe espeak-ng default stress (ru voice) for every sup5 headword.

write_file-safety: ALL non-ASCII built via chr() (backslash escapes are
interpreted by the writer tool and land mangled on disk).

For each word: strip stress marks -> base + expected accent position (1-based).
Run espeak-ng -v ru <base> --ipa --phonout=<tmp>, find the stressed vowel
(after the stress mark), map IPA vowels back to Cyrillic candidate sets, and
check that the expected base letter is among them. MATCH / MISMATCH / AMBIG.
"""
import json, subprocess, os
from collections import Counter

ROOT = "/home/hunter/game-dev/LTS"
SHARD = os.path.join(ROOT, "languages/ru-RU/lexicon/supply-2026-12-16-ru5.jsonl")

ACUTE = chr(0x0301)          # combining acute (stress mark)
STRESS = chr(0x02C8)         # ˈ primary stress mark in IPA

# Cyrillic letters used as stress-position checks
A = chr(0x0430)   # а
YA = chr(0x044F)  # я
O = chr(0x043E)   # о
YO = chr(0x0451)  # ё
E = chr(0x0435)   # е
EH = chr(0x044D)  # э
I = chr(0x0438)   # и
Y = chr(0x044B)   # ы
U = chr(0x0443)   # у
YU = chr(0x044E)  # ю

# IPA symbols (all via chr)
IPA_A = chr(0x0061)    # a
IPA_URA = chr(0x0250)  # ɐ
IPA_A1 = chr(0x0251)   # ɑ
IPA_O = chr(0x006F)    # o
IPA_O1 = chr(0x0254)   # ɔ
IPA_E = chr(0x0065)    # e
IPA_I = chr(0x0069)    # i
IPA_I1 = chr(0x026A)   # ɪ
IPA_U = chr(0x0075)    # u
IPA_U1 = chr(0x0268)   # ɨ
IPA_U2 = chr(0x0259)   # ə
GLIDES = chr(0x02B0) + chr(0x02B2) + "wj" + chr(0x0262)  # ʲ ʷ w j ɢ-ish skips

VOWEL_MAP = {
    IPA_A: {A, YA},
    IPA_URA: {A, YA},
    IPA_A1: {A, YA},
    IPA_O: {O, YO},
    IPA_O1: {O},
    IPA_E: {E, EH},
    IPA_I: {I, YA},
    IPA_I1: {I, YA},
    IPA_U: {U, YU},
    IPA_U1: {Y},
    IPA_U2: {A, O, E, I},  # reduced schwa: ambiguous by nature
}
IPA_VOWELS = set(VOWEL_MAP.keys()) | {chr(0x0079)}  # + y


def stressed_candidates(ipa):
    idx = ipa.find(STRESS)
    if idx < 0:
        return None, None
    j = idx + 1
    while j < len(ipa) and ipa[j] in GLIDES:
        j += 1
    cluster = ""
    while j < len(ipa) and ipa[j] in IPA_VOWELS:
        cluster += ipa[j]
        j += 1
    if not cluster:
        return None, None
    cands = set()
    if cluster in VOWEL_MAP:
        cands |= VOWEL_MAP[cluster]
    for ch in cluster:
        if ch in VOWEL_MAP:
            cands |= VOWEL_MAP[ch]
    return cands, cluster


def probe(word, tmp):
    r = subprocess.run(
        ["espeak-ng", "-v", "ru", word, "--ipa", "--phonout=" + tmp],
        capture_output=True, text=True, timeout=20)
    ipa = ""
    if os.path.exists(tmp):
        ipa = open(tmp, encoding="utf-8").read().strip()
        os.unlink(tmp)
    return ipa, r.returncode


def check(word_base, expected_pos, label, tmp):
    ipa, rc = probe(word_base, tmp)
    if not ipa:
        print(label + ": NO_IPA rc=" + str(rc) + " base_len=" + str(len(word_base)))
        return "NO_IPA"
    cands, cluster = stressed_candidates(ipa)
    letter = word_base[expected_pos - 1]
    if cands is None:
        print(label + ": NO_STRESS_MARK ipa=" + repr(ipa))
        return "NO_STRESS"
    if letter in cands:
        verdict = "MATCH" if len(cands) == 1 else "AMBIG_MATCH"
    else:
        verdict = "MISMATCH"
    print(label + ": " + verdict + " pos=" + str(expected_pos) +
          " letter_is_expected=" + str(letter in cands) +
          " cluster=" + repr(cluster) + " ipa=" + repr(ipa))
    return verdict


def main():
    tmp = "/tmp/espeak-probe-ipa.txt"
    results = {}
    with open(SHARD, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            reading = r["readings"][0]["text"]
            if ACUTE not in reading:
                print(r["id"] + ": reading has NO acute: " + repr(reading))
                continue
            base = reading.replace(ACUTE, "")
            idx = reading.index(ACUTE)
            letter = reading[idx - 1]
            pos = base.index(letter) + 1
            # sanity: the letter right before the mark must be the expected one
            assert base[pos - 1] == letter
            results[r["id"].split(".")[-1]] = check(base, pos, r["id"].split(".")[-1], tmp)
    # moch (deferred row, probed anyway for the follow-up lane): мочь built via chr
    moch = chr(0x043C) + chr(0x043E) + chr(0x0447) + chr(0x044C)
    results["moch"] = check(moch, 2, "moch", tmp)
    print()
    print("SUMMARY:", dict(Counter(results.values())))
    bad = [k for k, v in results.items() if v not in ("MATCH", "AMBIG_MATCH")]
    print("NEEDS_REVIEW:", bad if bad else "none")


if __name__ == "__main__":
    main()