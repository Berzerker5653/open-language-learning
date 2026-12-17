#!/usr/bin/env python3
"""RU-VOICE-SWEEP-001 P1/P2: screen S4 — stress-tier adjudication map. (v2)

Text-side. Per old-voice row and per content token:
  marked token   -> declared stress position (char idx of marked vowel + 1,
                    the Zalizniak-table convention per check-ru-stress-paradigm.py)
  table hit      -> positions[surface]: list of pos-sets (attested readings)
  declared in any reading  -> MARK-VERIFIED (monosyllables: trivially verified)
  declared not in readings -> MARK-TABLE-MISMATCH (citation gate resolves)
  unmarked + hit           -> DICT-KNOWN (engine guessed; risk tier)
  unmarked + miss + whitelisted -> WHITELISTED
  unmarked + miss + not whitelisted -> CITATION-TIER (inflected/OOV form;
                    gramota/wiktionary citation gate before any re-bake rec)
  UNKN / abbreviation tokens -> TEXT-FRAGMENT tier (data-quality report,
                    excluded from stress workload)

Whitelist v2 (measured against pymorphy3 homograph parses; v1's strict
all-parses-function rule whitelisted only 34 tokens and missed в/мы/у/с/было):
  1. monosyllable (one orthographic vowel after mark strip): no stress
     placement choice exists -> whitelisted
  2. first (most frequent) parse POS in {PREP, CONJ, PRCL, NPRO, INTJ}
  3. any parse ADJF with Apro character (pronominal: мой, наш, своё)
  4. curated atonic set {было, были, ещё, здесь, там, тут, вон, вот}
  Fragments (UNKN / all-abbreviation parses) are NOT whitelisted; they get
  their own tier.
Tokenization is mark-aware: U+0301 binds to the preceding vowel (v1's
а-яё-only regex split «ве́село» into «ве»+«село», corrupting every marked row).

Run with the repo venv: .venv/bin/python screen-s4.py ...
Outputs: s4-rows.jsonl, s4-miss-forms.json, s4-whitelist.json, s4-summary.json
"""
import argparse
import gzip
import json
import os
import re
import unicodedata
from collections import Counter, defaultdict

REPO = "/home/hunter/game-dev/LTS"
EV = os.path.join(REPO, "state/evidence/RU-VOICE-SWEEP-001")
TABLE = os.path.join(REPO, "scripts/data/ru-stress-paradigm.json.gz")
MARK = "\u0301"
FUNCTION_POS = {"PREP", "CONJ", "PRCL", "NPRO", "INTJ"}
CURATED_ATONIC = {"было", "были", "ещё", "здесь", "там", "тут", "вон", "вот"}
# indeclinable borrowings: pymorphy3 parses them UNKN, but they are real words
# WITH stress (ко́фе/кофе́ is a classic contested pair) -> citation tier, not
# text-fragment. Measured 2026-12-16: all 25 UNKN tokens in the old-voice
# population were indeclinables; zero true garbage fragments remained after
# the mark-aware tokenizer fix.
INDECLINABLE = {"арго", "вето", "жюри", "интервью", "кино", "клише", "кофе",
                "либретто", "медиа", "меню", "метро", "пальто", "плато",
                "портмоне", "портфолио", "радио", "резюме", "табло", "табу",
                "такси", "фойе", "фото", "хобби", "шоссе", "эссе"}
VOWELS_RU = set("аеёиоуыэюя")
# mark-aware word: letters with optional U+0301 after any letter
WORD_RE = re.compile(r"[а-яёА-ЯЁ]+(?:\u0301[а-яёА-ЯЁ]+)*", re.UNICODE)


def norm_token(s):
    return unicodedata.normalize("NFC", s.replace(MARK, "").lower())


def declared_pos(token_marked):
    """1-based char idx (in the accent-stripped NFC-lowered token) of the
    vowel carrying U+0301, else None."""
    base_n = 0
    prev_ch = None
    prev_idx = None
    for ch in token_marked:
        if ch == MARK:
            if prev_idx is not None and unicodedata.normalize("NFC", prev_ch).lower() in VOWELS_RU:
                return prev_idx
        else:
            base_n += 1
            prev_ch = ch
            prev_idx = base_n
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", default=os.path.join(EV, "census-rows.jsonl"))
    ap.add_argument("--out-dir", default=EV)
    args = ap.parse_args()

    from pymorphy3 import MorphAnalyzer
    morph = MorphAnalyzer()

    with gzip.open(TABLE, "rt", encoding="utf-8") as f:
        table = json.load(f)
    positions = table["positions"]

    rows = [json.loads(l) for l in open(args.rows, encoding="utf-8") if l.strip()]

    def screen_of(r):
        rt = r.get("runtime") or ""
        if rt == "kokoro":
            return "kokoro-dima(excluded)"
        if rt == "qwen3-tts":
            return "A-qwen3"
        if rt == "piper":
            return "B-piper"
        if rt in ("silero", "silero-tts"):
            return "C-silero"
        return "other"

    for r in rows:
        r["screen"] = screen_of(r)
    old = [r for r in rows if r["screen"] != "kokoro-dima(excluded)"]

    # ---- whitelist build over unique surfaces (mark-aware tokenization) ----
    all_surfaces = set()
    for r in old:
        for mt in WORD_RE.findall(r["text"]):
            all_surfaces.add(norm_token(mt))
    all_surfaces.discard("")

    whitelist = {}
    fragments = set()
    parse_fail = []
    for t in sorted(all_surfaces):
        vowels = [c for c in t if c in VOWELS_RU]
        if len(vowels) <= 1:
            whitelist[t] = ["monosyllable"]
            continue
        try:
            parses = morph.parse(t)
        except Exception:
            parse_fail.append(t)
            continue
        if not parses:
            fragments.add(t)
            continue
        pos_sets = []
        for p in parses:
            tagstr = str(p.tag)
            pos = p.tag.POS
            pos_str = str(pos) if pos else "UNKN"
            pos_sets.append((pos_str, "Apro" in tagstr,
                             "Abbr" in tagstr or "Fixd" in tagstr))
        first_pos, first_apro, _ = pos_sets[0]
        if first_pos in FUNCTION_POS:
            whitelist[t] = ["pos:" + str(first_pos)]
        elif any(ap and pos == "ADJF" for pos, ap, _ in pos_sets):
            whitelist[t] = ["aprop"]
        elif t in CURATED_ATONIC:
            whitelist[t] = ["curated"]
        elif all(pos in (None, "UNKN") or abbr for pos, _, abbr in pos_sets):
            if t in INDECLINABLE:
                pass  # falls through to citation-eligible (real word, needs citation)
            else:
                fragments.add(t)
        elif any(pos in FUNCTION_POS for pos, _, _ in pos_sets):
            # functional homograph exists but is not the most frequent parse;
            # keep OUT of whitelist (strict: lexical reading dominates)
            pass
        else:
            pass
    # anything neither whitelisted nor fragment stays citation-eligible

    row_out = []
    tier_counts = Counter()
    token_tier_counts = Counter()
    miss_forms = Counter()
    miss_rows = defaultdict(list)
    mismatch_forms = []
    fragment_forms = Counter()
    dict_known_by_screen = Counter()
    for r in old:
        row_tiers = []
        has_fragment = False
        for mt in WORD_RE.findall(r["text"]):
            surface = norm_token(mt)
            if not surface:
                continue
            has_mark = MARK in mt
            readings = positions.get(surface)
            if surface in fragments:
                tier = "text-fragment"
                fragment_forms[surface] += 1
                has_fragment = True
            elif has_mark:
                dp = declared_pos(mt)
                n_vowels = sum(1 for c in surface if c in VOWELS_RU)
                if n_vowels <= 1:
                    tier = "mark-verified-trivial"
                elif readings is None:
                    tier = "citation-tier"
                    miss_forms[surface] += 1
                    miss_rows[surface].append(r["id"])
                elif dp is None:
                    tier = "marked-no-vowel-mark"
                elif any(dp in inner for inner in readings):
                    tier = "mark-verified"
                else:
                    tier = "mark-table-mismatch"
                    mismatch_forms.append({"id": r["id"], "token": surface,
                                           "declared": dp, "readings": readings})
            else:
                if readings is not None:
                    tier = "dict-known"
                    dict_known_by_screen[r["screen"]] += 1
                elif surface in whitelist:
                    tier = "whitelisted"
                else:
                    tier = "citation-tier"
                    miss_forms[surface] += 1
                    miss_rows[surface].append(r["id"])
            token_tier_counts[tier] += 1
            row_tiers.append({"token": surface, "tier": tier,
                              "declared_pos": declared_pos(mt) if has_mark else None})
        tiers = [t["tier"] for t in row_tiers]
        if has_fragment:
            row_flag = "text-fragment"
        elif "mark-table-mismatch" in tiers:
            row_flag = "mark-table-mismatch"
        elif "citation-tier" in tiers:
            row_flag = "citation-tier"
        elif "dict-known" in tiers:
            row_flag = "dict-known-risk"
        elif "mark-verified" in tiers or "mark-verified-trivial" in tiers:
            row_flag = "mark-verified"
        else:
            row_flag = "whitelisted-only"
        tier_counts[row_flag] += 1
        row_out.append({"id": r["id"], "screen": r["screen"], "runtime": r["runtime"],
                        "voice": r["voice"], "kind": r["kind"], "marked": r["marked"],
                        "row_tier": row_flag, "tokens": row_tiers})

    os.makedirs(args.out_dir, exist_ok=True)
    with open(os.path.join(args.out_dir, "s4-rows.jsonl"), "w", encoding="utf-8") as f:
        for r in row_out:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(os.path.join(args.out_dir, "s4-miss-forms.json"), "w", encoding="utf-8") as f:
        json.dump({"unique_miss_forms": len(miss_forms),
                   "forms": {k: {"count": v, "rows": miss_rows[k][:20]}
                             for k, v in miss_forms.most_common()}}, f,
                  ensure_ascii=False, indent=1)
    with open(os.path.join(args.out_dir, "s4-whitelist.json"), "w", encoding="utf-8") as f:
        json.dump({"whitelist_size": len(whitelist), "whitelist": whitelist,
                   "fragments": sorted(fragments),
                   "parse_fail": parse_fail[:200]}, f, ensure_ascii=False, indent=1)
    summary = {
        "old_voice_rows": len(old),
        "row_tier_counts": dict(tier_counts),
        "token_tier_counts": dict(token_tier_counts),
        "unique_miss_forms": len(miss_forms),
        "total_miss_token_instances": sum(miss_forms.values()),
        "citation_tier_rows": tier_counts.get("citation-tier", 0),
        "mark_mismatch_instances": len(mismatch_forms),
        "mark_mismatch_rows": len({m["id"] for m in mismatch_forms}),
        "whitelist_size": len(whitelist),
        "fragment_forms": len(fragment_forms),
        "fragment_top": fragment_forms.most_common(20),
        "dict_known_by_screen": dict(dict_known_by_screen),
        "top_miss_forms": miss_forms.most_common(30),
    }
    with open(os.path.join(args.out_dir, "s4-summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)
    print(json.dumps(summary, ensure_ascii=False, indent=1)[:3500])


if __name__ == "__main__":
    main()