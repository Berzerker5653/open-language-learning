#!/usr/bin/env python3
"""LEARNER-REVIEW-M9-001 fix-queue exposure counter.

Counts served-day exposure (days 241-270, raw walk logs) for the exact defect
strings of the open fix queue, and proves zero-exposure for shipped cards.
Match classes:
  exact   - a served text field stripped-equals the string (token-level)
  substr  - the string occurs inside a longer served text field
Writes sim/exposure.json + prints a per-card summary.

Granularity follows M6/M7/M8: per-string day sets from the raw served bytes.
"""
import json
from collections import defaultdict
from pathlib import Path

EVID = Path(__file__).resolve().parent.parent
RAW = EVID / "sim" / "raw"
A = "\u0301"  # combining acute

# card -> {(label, string, mode)}; mode: exact | substr
CARDS = {
    "FIX-M3-CONTENT-RU-002 (ready, 6th month — count exposure)": {
        # M5-D-004 addendum (12 rows; запчасть/шире RETIRED norm-correct)
        "Добро́ (greeting stress)": (f"Добро{A}", "substr"),
        "добро́ (lower)": (f"добро{A}", "substr"),
        "тяжелее́": (f"тяжелее{A}", "exact"),
        "трина́дцать": (f"трина{A}дцать", "exact"),
        "Хорошее утро (calque)": ("Хорошее утро", "substr"),
        "обе́д (wrong-stress surface)": (f"обе{A}д", "exact"),
        "в ку́хне (preposition)": (f"в ку{A}хне", "substr"),
        "плате́ж": (f"плате{A}ж", "exact"),
        "сче́т": (f"сче{A}т", "exact"),
        "прие́мная": (f"прие{A}мная", "exact"),
        "короче́ (dispute resolved row-error, unshipped)": (f"короче{A}", "exact"),
        "слаще́ (dispute resolved row-error, unshipped)": (f"слаще{A}", "exact"),
        # M6-D-001 addendum-2 (8 rows)
        "я́иц": (f"я{A}иц", "exact"),
        "врачи́ха (register)": (f"врачи{A}ха", "exact"),
        "вы́берите": (f"вы{A}берите", "exact"),
        "побе́да (served wrong)": (f"побе{A}да", "exact"),
        "а́кция": (f"а{A}кция", "exact"),
        "непри́вычно": (f"непри{A}вычно", "exact"),
        "при́вычно": (f"при{A}вычно", "exact"),
        # M7-D-001 addendum-3 (8 rows; served surfaces per defect ledger)
        "хо́лодное (wrong for холодное)": (f"хо{A}лодное", "substr"),
        "ябло́ко (wrong for я́блоко)": (f"ябло{A}ко", "exact"),
        "го́стья (wrong lexeme for гость)": (f"го{A}стья", "exact"),
        "пи́ем (non-form for пьём)": (f"пи{A}ем", "exact"),
        "и́наче (dual-accent headword served verbatim)": (f"и{A}наче", "exact"),
        "еще́ (served for ещё)": (f"еще{A}", "exact"),
        "за́висит (wrong for зависит)": (f"за{A}висит", "exact"),
        "по́может (wrong for поможет)": (f"по{A}может", "exact"),
        "поме́шает (wrong for помешает)": (f"поме{A}шает", "exact"),
        "Вечеро́м (wrong for вечером)": (f"Вечеро{A}м", "exact"),
        # M8-D-001..007 addendum-4 (7 rows; exact served strings per M8 raw quotes)
        "выхо́дные (wrong for weekend выходны́е; homograph caution)": (f"выхо{A}дные", "substr"),
        "Это ______ да. (ungrammatical template)": ("Это ______ да.", "substr"),
        "крова́ть (transposition of кровать)": (f"кров{A}ать", "exact"),
        "Се́годня (sentence-template stress, 2 items)": (f"Се{A}егодня", "substr"),
        "обяза́нности (wrong for обя́занности)": (f"обяза{A}нности", "exact"),
        "де́длайн (wrong for дедла́йн)": (f"де{A}длайн", "exact"),
    },
    "FIX-M5-CONTENT-JA-001 (SHIPPED 490471f9 — prove ZERO)": {
        "きいて ならいます": ("きいて ならいます", "substr"),
        "みばい": ("みばい", "exact"),
        "やくばで じゅうしょを とどけます。": ("やくばで じゅうしょを とどけます。", "substr"),
        "あっぷ (standalone)": ("あっぷ", "exact"),
        "めっせー (standalone)": ("めっせー", "exact"),
        "いんとねーしょん": ("いんとねーしょん", "substr"),
        "せいおん": ("せいおん", "exact"),
        "ぎゃ (known-limit row)": ("ぎゃ", "exact"),
        "やくし (standalone)": ("やくし", "exact"),
    },
    "FIX-M6-CONTENT-JA-001 (SHIPPED 13495364 — prove ZERO)": {
        "のみ (bare)": ("のみ", "exact"),
        "かていにってい": ("かていにってい", "exact"),
        "しな (P1-register)": ("しな", "exact"),
        "てんぽ (RETIRED norm-correct)": ("てんぽ", "exact"),
        "よやくじま": ("よやくじま", "exact"),
        "毎日 にってい を かきます。": ("毎日 にってい を かきます。", "substr"),
        "まいち": ("まいち", "exact"),
        "十分钟": ("十分钟", "substr"),
        "えいかんで えいがを みます。": ("えいかんで えいがを みます。", "substr"),
        "たいむ (standalone)": ("たいむ", "exact"),
        "たいむの まっちを みます。": ("たいむの まっちを みます。", "substr"),
        "ぷりー": ("ぷりー", "exact"),
        "にょ (truncated)": ("にょ", "exact"),
    },
    "FIX-M7-CONTENT-JA-001 (ready — count exposure)": {
        "かふく (wrong reading for 回復)": ("かふく", "substr"),
    },
    "FIX-M8-CONTENT-JA-001 (ready — count exposure; 16 rows M8-D-008..023)": {
        "とうか (wrong for とおか, M8-D-008/009)": ("とうか", "substr"),
        "ほけんじょう (wrong for ほけんしょう, M8-D-010)": ("ほけんじょう", "substr"),
        "のうほうしょ (unattested kana, M8-D-011/012)": ("のうほうしょ", "substr"),
        "とらいおん (non-word, M8-D-013)": ("とらいおん", "substr"),
        "ちゅ (defect tile, M8-D-014)": ("ちゅ", "exact"),
        "コーヒーは国がありますか (M8-D-015)": ("コーヒーは国がありますか", "substr"),
        "気を中止します (frame x2, M8-D-016/018)": ("気を中止します", "substr"),
        "よがで気を中止します (M8-D-018 full)": ("よがで気を中止します", "substr"),
        "ぱてん (non-word, M8-D-017)": ("ぱてん", "exact"),
        "ますーじ (non-word, M8-D-019)": ("ますーじ", "exact"),
        "きょうふきん (non-word, M8-D-020)": ("きょうふきん", "exact"),
        "さげん (wrong reading for 助言, M8-D-021)": ("さげん", "substr"),
        "きお (truncation of きおん, M8-D-022)": ("きお", "exact"),
        "きお token-in-sentence (M8-D-022)": ("きお ", "substr"),
        "さいてい きお (truncation, M8-D-023)": ("さいてい きお", "substr"),
    },
}

TEXT_KEYS = {
    "text", "surface", "reading", "gloss", "prompt", "label", "title",
    "sentence", "question", "answer", "body", "line", "meaning", "hint",
    "transcript", "translation", "romanization", "cue", "reason", "heading",
    "displayName", "value", "word", "w",
}


def iter_texts(obj, _d=0):
    if _d > 12:
        return
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "args":
                continue
            if isinstance(v, str):
                if v.strip():
                    yield k, v
            else:
                yield from iter_texts(v, _d + 1)
    elif isinstance(obj, list):
        for v in obj:
            yield from iter_texts(v, _d + 1)


def main():
    logs = {}
    for f in sorted(RAW.glob("*-day*.json")):
        rec = json.loads(f.read_text())
        if not (241 <= rec["day"] <= 270):
            continue
        logs.setdefault(rec["pack"], {})[rec["day"]] = rec
    out = {}
    for card, targets in CARDS.items():
        crows = {}
        for label, (s, mode) in targets.items():
            hits = defaultdict(int)  # (pack, day) -> count
            for pack, days in logs.items():
                for day, rec in days.items():
                    for call in rec["calls"]:
                        for _k, t in iter_texts(call.get("resp")):
                            ts = t.strip()
                            if (ts == s) if mode == "exact" else (s in t):
                                hits[(pack, day)] += 1
            crows[label] = {
                "string": s,
                "mode": mode,
                "total_hits": sum(hits.values()),
                "days": sorted(d for (_p, d) in hits),
                "per_day": {f"{p}": {str(d): c for (pp, d), c in hits.items() if pp == p}
                            for p in logs},
            }
        out[card] = crows
    (EVID / "sim" / "exposure.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    for card, rows in out.items():
        print(f"\n== {card}")
        for label, r in rows.items():
            tag = "ZERO" if r["total_hits"] == 0 else f"{r['total_hits']} hits / {len(r['days'])} days"
            print(f"  {label}: {tag}" + (f"  days={r['days']}" if r["days"] else ""))


if __name__ == "__main__":
    main()
