#!/usr/bin/env python3
"""FIX-SUPPLY-JA-BATCH-AUDIT-001 — mechanical screen of a2-supply-2026-11-30.jsonl.

Signals only, never verdicts: every flag is adjudicated by the linguistic
reviewer (worker pass + main-agent adjudication) with jmdict citations.

Checks per row:
  A. cloze_targets must appear verbatim in `text` (pack.rs contains-check class).
  B. reading-vs-text: pykakasi transliteration of `text` vs the `reading`
     field (punct/space-stripped kana), difflib opcodes report the drift spans.
     Catches the M10 C3 class (reading corruption against a sound kanji text).
  C. romaji-vs-reading: canonical Hepburn transliteration of `reading` vs the
     `romaji` field, punctuation/apostrophes folded; drift spans reported.
  D. gloss shape heuristics: doubled spaces, dangling function words,
     'be ed' style stripped words.

Run: ~/.venvs/lts-qa/bin/python screen_supply.py <rows.jsonl> <out.jsonl>
"""
import json
import re
import sys
import difflib
import unicodedata

import pykakasi
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import romaji_gen as _rg

PUNCT = "。、！？・…ー「」『』（）〜々 '’－ー "

HIRA2KATA = {}
for o in range(0x3041, 0x3097):
    HIRA2KATA[chr(o)] = chr(o + 96 if o != 0x3042 else 0x3042)  # placeholder, unused

def strip_punct(s: str) -> str:
    return re.sub(r"[\s。、！？・…「」『』（）〜ー'’－-]", "", s)

def kata_to_hira(s: str) -> str:
    out = []
    for ch in s:
        o = ord(ch)
        if 0x30A1 <= o <= 0x30F6 and ch not in "・ー":
            out.append(chr(o - 96))
        else:
            out.append(ch)
    return "".join(out)

_LONGV = {"あ": "a", "い": "i", "う": "u", "え": "e", "お": "o",
          "か": "a", "き": "i", "く": "u", "け": "e", "こ": "o",
          "さ": "a", "し": "i", "す": "u", "せ": "e", "そ": "o",
          "た": "a", "ち": "i", "つ": "u", "て": "e", "と": "o",
          "な": "a", "に": "i", "ぬ": "u", "ね": "e", "の": "o",
          "は": "a", "ひ": "i", "ふ": "u", "へ": "e", "ほ": "o",
          "ま": "a", "み": "i", "む": "u", "め": "e", "も": "o",
          "や": "a", "ゆ": "u", "よ": "o",
          "ら": "a", "り": "i", "る": "u", "れ": "e", "ろ": "o",
          "わ": "a", "を": "o", "ん": "n",
          "が": "a", "ぎ": "i", "ぐ": "u", "げ": "e", "ご": "o",
          "ざ": "a", "じ": "i", "ず": "u", "ぜ": "e", "ぞ": "o",
          "だ": "a", "ぢ": "i", "づ": "u", "で": "e", "ど": "o",
          "ば": "a", "び": "i", "ぶ": "u", "べ": "e", "ぼ": "o",
          "ぱ": "a", "ぴ": "i", "ぷ": "u", "ぺ": "e", "ぽ": "o"}

def expand_long(s: str) -> str:
    out = []
    for ch in s:
        if ch == "ー" and out and out[-1] in _LONGV:
            out.append(_LONGV[out[-1]])
        else:
            out.append(ch)
    return "".join(out)

def norm_kana(s: str) -> str:
    s = strip_punct_keep_long(s)
    s = kata_to_hira(s)
    s = expand_long(s)
    return s

def strip_punct_keep_long(s: str) -> str:
    return re.sub(r"[\s。、！？・…「」『』（）〜'’－-]", "", s)

_kakasi = pykakasi.Kakasi()  # convert() yields per-morpheme 'hira' + 'hepburn'

def text_to_kana(text: str) -> str:
    """Approximate all-hiragana transliteration of the kanji text."""
    out = []
    for m in _kakasi.convert(text):
        out.append(m["hira"])
    return strip_punct_keep_long("".join(out))

_HEPBURN = {
    "あ": "a", "い": "i", "う": "u", "え": "e", "お": "o",
    "か": "ka", "き": "ki", "く": "ku", "け": "ke", "こ": "ko",
    "さ": "sa", "し": "shi", "す": "su", "せ": "se", "そ": "so",
    "た": "ta", "ち": "chi", "つ": "tsu", "て": "te", "と": "to",
    "な": "na", "に": "ni", "ぬ": "nu", "ね": "ne", "の": "no",
    "は": "ha", "ひ": "hi", "ふ": "fu", "へ": "he", "ほ": "ho",
    "ま": "ma", "み": "mi", "む": "mu", "め": "me", "も": "mo",
    "や": "ya", "ゆ": "yu", "よ": "yo",
    "ら": "ra", "り": "ri", "る": "ru", "れ": "re", "ろ": "ro",
    "わ": "wa", "を": "wo", "ん": "n",
    "が": "ga", "ぎ": "gi", "ぐ": "gu", "げ": "ge", "ご": "go",
    "ざ": "za", "じ": "ji", "ず": "zu", "ぜ": "ze", "ぞ": "zo",
    "だ": "da", "ぢ": "ji", "づ": "zu", "で": "de", "ど": "do",
    "ば": "ba", "び": "bi", "ぶ": "bu", "べ": "be", "ぼ": "bo",
    "ぱ": "pa", "ぴ": "pi", "ぷ": "pu", "ぺ": "pe", "ぽ": "po",
    "きゃ": "kya", "きゅ": "kyu", "きょ": "kyo",
    "しゃ": "sha", "しゅ": "shu", "しょ": "sho",
    "ちゃ": "cha", "ちゅ": "chu", "ちょ": "cho",
    "にゃ": "nya", "にゅ": "nyu", "にょ": "nyo",
    "ひゃ": "hya", "ひゅ": "hyu", "ひょ": "hyo",
    "みゃ": "mya", "みゅ": "myu", "みょ": "myo",
    "りゃ": "rya", "りゅ": "ryu", "りょ": "ryo",
    "ぎゃ": "gya", "ぎゅ": "gyu", "ぎょ": "gyo",
    "じゃ": "ja", "じゅ": "ju", "じょ": "jo",
    "びゃ": "bya", "びゅ": "byu", "びょ": "byo",
    "ぱゃ": "pya", "ぴゅ": "pyu", "ぴょ": "pyo",
}

def kana_to_romaji(kana: str, long_vowel: str = "LONG") -> str:
    """Hepburn-ish romaji from hiragana (reading surface). ー expands to the
    previous mora's vowel doubled."""
    s = norm_kana(kana)
    out = []
    i = 0
    prev_vowel = ""
    while i < len(s):
        c = s[i]
        two = s[i:i+2]
        if len(two) == 2 and two in _HEPBURN and s[i+1] in "ゃゆよ":
            out.append(_HEPBURN[two])
            prev_vowel = {"ゃ": "a", "ゆ": "u", "よ": "o"}[s[i+1]]
            i += 2
            continue
        if c == "ー":
            if prev_vowel:
                out.append(prev_vowel)
            i += 1
            continue
        if c == "っ":
            # small tsu: geminate marker; render nothing (fold compares loosely)
            i += 1
            continue
        if c in _HEPBURN:
            r = _HEPBURN[c]
            out.append(r)
            for v in "aeiou":
                if r.endswith(v):
                    prev_vowel = v
            i += 1
            continue
        out.append(c)  # latin/unknown passthrough
        i += 1
    return "".join(out)

def canon_rom(r: str) -> str:
    """Fold Hepburn variants so engine-style spelling drift does not flag."""
    r = re.sub(r"[\s'’－-]", "", r).lower()
    for a, b in (("si", "shi"), ("ty", "chi"), ("ti", "chi"), ("tu", "tsu"),
                 ("hu", "fu"), ("zy", "ji"), ("di", "ji"), ("dy", "ji")):
        r = r.replace(a, b)
    return r

GLOSS_FLAGS = [
    (re.compile(r"  +"), "double-space (stripped word)"),
    (re.compile(r"\b(the|a|an|of|to|in|is|are|be|from|and) \."), "dangling word before period"),
    (re.compile(r"\bbe +ed\b|\b to be  \b"), "stripped verb ('be ed')"),
    (re.compile(r"\b(the|a|an|to|of|my|your) +\."), "function word stranded at end"),
    (re.compile(r"^\s*\."), "gloss starts with period"),
    (re.compile(r"\b\w+ed from my\b.*\bbe\b| be ed"), "missing participle"),
    (re.compile(r"\(\s*\)"), "empty-parens artifact"),
    (re.compile(r"\b(?:the|a|an|of|to|in|at|on|as|by|for|with)\s+\."), "function word stranded at period (ext)"),
    (re.compile(r"\bto \.|\ba \.$"), "stripped object after preposition/article"),
]

def main():
    src, out = sys.argv[1], sys.argv[2]
    rows = [json.loads(l) for l in open(src) if l.strip()]
    flags_total = {"cloze": 0, "reading": 0, "romaji": 0, "gloss": 0}
    fo = open(out, "w", buffering=1)
    for idx, r in enumerate(rows, 1):
        flags = {}
        # A. cloze
        bad = [t for t in r.get("cloze_targets", []) if t not in r["text"]]
        if bad:
            flags["cloze"] = {"not_in_text": bad}
            flags_total["cloze"] += 1
        # B. reading vs text
        tk = norm_kana(text_to_kana(r["text"]))
        rk = norm_kana(r["reading"])
        sm = difflib.SequenceMatcher(None, tk, rk)
        if sm.ratio() < 0.97:
            diffs = []
            for tag, i1, i2, j1, j2 in sm.get_opcodes():
                if tag != "equal":
                    diffs.append({"op": tag, "text_kana": tk[i1:i2], "reading": rk[j1:j2]})
            flags["reading"] = {"ratio": round(sm.ratio(), 3), "diffs": diffs[:6],
                                "text_kana": tk, "reading_kana": rk}
            flags_total["reading"] += 1
        # C. romaji vs reading — EXACT equality against the canonical generator
        # (romaji_gen; replaces the old fold-ratio check whose own youon bug
        #  let the batch-wide y-glide corruption class through — C3 lesson)
        dr = _rg.kana_to_romaji(r["reading"])
        rr = r.get("romaji", "")
        if dr != rr:
            flags["romaji"] = {"expected": dr, "stored": rr}
            flags_total["romaji"] += 1
        # D. gloss
        gflags = [name for pat, name in GLOSS_FLAGS if pat.search(r.get("gloss", ""))]
        if gflags:
            flags["gloss"] = {"patterns": gflags, "gloss": r.get("gloss", "")}
            flags_total["gloss"] += 1
        rec = {"n": idx, "id": r["id"], "flags": flags}
        fo.write(json.dumps(rec, ensure_ascii=False) + "\n")
    fo.close()
    print("rows:", len(rows))
    for k, v in flags_total.items():
        print(f"flagged {k}: {v}")

if __name__ == "__main__":
    main()
