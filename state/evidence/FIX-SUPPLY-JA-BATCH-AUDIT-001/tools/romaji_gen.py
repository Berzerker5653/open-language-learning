#!/usr/bin/env python3
"""FIX-SUPPLY-JA-BATCH-AUDIT-001 — canonical Hepburn romaji generator for ja rows.

romaji is a DERIVED field: generate it from the `reading` surface, never
hand-write it. The supply batch carried hand-written romaji with a corrupt
y-oon rule (y-glides dropped: ちょう->"chiu") and lost geminates. This
generator is the gate: stored romaji must equal kana_to_romaji(reading).

Rules: youon (きゃ…ぴょ + foreign ふぉ-class combos), small-tsuu gemination
(っ doubles the next mora's onset; っち->"cchi"), long vowels (ー and お/う
doubles: しゅう->shuu, こう->kou), を->wo. ASCII-lowercase output guaranteed.

Usage: python3 romaji_gen.py <rows.jsonl>   -> per-row {"id","romaji"} jsonl
"""
import json, re, sys

BASE = {
 "あ":"a","い":"i","う":"u","え":"e","お":"o","か":"ka","き":"ki","く":"ku","け":"ke","こ":"ko",
 "さ":"sa","し":"shi","す":"su","せ":"se","そ":"so","た":"ta","ち":"chi","つ":"tsu","て":"te","と":"to",
 "な":"na","に":"ni","ぬ":"nu","ね":"ne","の":"no","は":"ha","ひ":"hi","ふ":"fu","へ":"he","ほ":"ho",
 "ま":"ma","み":"mi","む":"mu","め":"me","も":"mo","や":"ya","ゆ":"yu","よ":"yo",
 "ら":"ra","り":"ri","る":"ru","れ":"re","ろ":"ro","わ":"wa","を":"wo","ん":"n",
 "が":"ga","ぎ":"gi","ぐ":"gu","げ":"ge","ご":"go","ざ":"za","じ":"ji","ず":"zu","ぜ":"ze","ぞ":"zo",
 "だ":"da","ぢ":"ji","づ":"zu","で":"de","ど":"do","ば":"ba","び":"bi","ぶ":"bu","べ":"be","ぼ":"bo",
 "ぱ":"pa","ぴ":"pi","ぷ":"pu","ぺ":"pe","ぽ":"po",
}
YOON = {
 "きゃ":"kya","きゅ":"kyu","きょ":"kyo","しゃ":"sha","しゅ":"shu","しょ":"sho",
 "ちゃ":"cha","ちゅ":"chu","ちょ":"cho","にゃ":"nya","にゅ":"nyu","にょ":"nyo",
 "ひゃ":"hya","ひゅ":"hyu","ひょ":"hyo","みゃ":"mya","みゅ":"myu","みょ":"myo",
 "りゃ":"rya","りゅ":"ryu","りょ":"ryo","ぎゃ":"gya","ぎゅ":"gyu","ぎょ":"gyo",
 "じゃ":"ja","じゅ":"ju","じょ":"jo","びゃ":"bya","びゅ":"byu","びょ":"byo",
 "ぱゃ":"pya","ぴゅ":"pyu","ぴょ":"pyo","でょ":"dyo","てょ":"tyo",
}
_VSMALL = {"ゃ":"a","ゅ":"u","ょ":"o","ぁ":"a","ぃ":"i","ぅ":"u","ぇ":"e","ぉ":"o"}

def _kata_to_hira(s):
    return "".join(chr(ord(c)-96) if (0x30A1<=ord(c)<=0x30F6 and c not in "・ー") else c for c in s)

def kana_to_romaji(kana: str) -> str:
    s = _kata_to_hira(re.sub(r"[\s。、！？・…「」『』（）〜'’－-]", "", kana))
    out = []
    i = 0
    prev_v = None
    gem = False
    while i < len(s):
        c = s[i]
        two = s[i:i+2]
        nxt = s[i+1:i+2]
        if c == 'っ':
            gem = True
            i += 1
            continue
        if c == 'ー':
            if prev_v:
                out.append(prev_v)
            i += 1
            continue
        if two in YOON:
            mora = YOON[two]; i += 2
        elif c in BASE and nxt in _VSMALL:
            b = BASE[c]
            mora = (b[:-1] if b[-1] == 'u' else b) + _VSMALL[nxt]
            i += 2
        elif c in BASE:
            mora = BASE[c]; i += 1
        elif c in "ゃゅょぁぃぅぇぉ":
            mora = {"ゃ":"ya","ゅ":"yu","ょ":"yo","ぁ":"a","ぃ":"i","ぅ":"u","ぇ":"e","ぉ":"o"}[c]
            i += 1
        elif c == 'ゔ':
            mora = "vu"; i += 1
        else:
            mora = c; i += 1
        if gem and mora:
            out.append('t' if mora.startswith('chi') else mora[0])
            gem = False
        out.append(mora)
        if mora and mora[-1] in 'aeiou':
            prev_v = mora[-1]
    return "".join(out)

def main():
    for l in open(sys.argv[1]):
        if not l.strip():
            continue
        r = json.loads(l)
        rom = kana_to_romaji(r["reading"])
        assert re.fullmatch(r"[a-z]+", rom), (r["id"], rom)
        print(json.dumps({"id": r["id"], "romaji": rom}, ensure_ascii=False))

if __name__ == "__main__":
    main()
