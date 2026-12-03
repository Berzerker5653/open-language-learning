#!/usr/bin/env python3
"""LEARNER-REVIEW-M11-001 fix-queue exposure counter (M10 defect set, status-updated).

Counts served-day exposure (days 301-330, raw walk logs) for the exact defect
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
    "FIX-M3 addendum-4 RU rows (FIX-M10-CONTENT-RU-002 UNLANDED, board-blocked; RU HEAD == published 0.5.6 — exposure month 8)": {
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
        "короче́": (f"короче{A}", "exact"),
        "слаще́": (f"слаще{A}", "exact"),
        "я́иц": (f"я{A}иц", "exact"),
        "врачи́ха (register)": (f"врачи{A}ха", "exact"),
        "вы́берите": (f"вы{A}берите", "exact"),
        "побе́да (served wrong)": (f"побе{A}да", "exact"),
        "а́кция": (f"а{A}кция", "exact"),
        "непри́вычно": (f"непри{A}вычно", "exact"),
        "при́вычно": (f"при{A}вычно", "exact"),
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
        "выхо́дные (wrong for выходны́е; homograph caution)": (f"выхо{A}дные", "substr"),
        "Это ______ да. (ungrammatical template)": ("Это ______ да.", "substr"),
        "крова́ть (transposition of кровать)": (f"кров{A}ать", "exact"),
        "Се́годня (sentence-template stress)": (f"Се{A}егодня", "substr"),
        "обяза́нности (wrong for обя́занности)": (f"обяза{A}нности", "exact"),
        "де́длайн (wrong for дедла́йн)": (f"де{A}длайн", "exact"),
    },
    "M9-D-001/002 (RU stress rows, in RU-002 scope, unlanded — exposure month 3)": {
        "Вечеро́м (M9-D-001 sentence template)": (f"Вечеро{A}м", "substr"),
        "со́звон (M9-D-002)": (f"со{A}звон", "substr"),
    },
    "M9-D-003..018 (JA lexicon/entries rows — NO FIX LANE EXISTS (queue gap found M11); M9-D-015 is a class not a string — exposure month 3)": {
        "ぐちょう (M9-D-003 voicing)": ("ぐちょう", "substr"),
        "れいしゅうしょを (M9-D-004)": ("れいしゅうしょを", "substr"),
        "がんこう (M9-D-005 voicing)": ("がんこう", "substr"),
        "ねんじ の みまい (M9-D-006)": ("ねんじ の みまい", "substr"),
        "ゆびんきょくで (M9-D-007)": ("ゆびんきょくで", "substr"),
        "あんしょ を だしました (M9-D-008)": ("あんしょ を だしました", "substr"),
        "ほうもんしょ (M9-D-009/010 non-word)": ("ほうもんしょ", "substr"),
        "いんかんしょう (M9-D-011 truncation)": ("いんかんしょう", "substr"),
        "がんかじょう (M9-D-012 inserted か)": ("がんかじょう", "substr"),
        "ちゅうおみまい (M9-D-013 truncation)": ("ちゅうおみまい", "substr"),
        "しょうかいじょ を かきました (M9-D-014)": ("しょうかいじょ を かきました", "substr"),
        "とうきょとどけ (M9-D-016/017 non-word)": ("とうきょとどけ", "substr"),
        "よろん の ぶんこう (M9-D-018)": ("よろん の ぶんこう", "substr"),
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
    "FIX-M7-CONTENT-JA-001 (SHIPPED repo-side e4997dd7 11-30 — prove ZERO)": {
        "かふく (wrong reading for 回復)": ("かふく", "substr"),
    },
    "FIX-M8-CONTENT-JA-001 (SHIPPED repo-side 95026717 11-30 — prove ZERO; ちゅ needs orth attribution)": {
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
        "きょうふきん (non-word, M8-D-020)": ("きょうふきん", "substr"),
        "さげん (wrong reading for 助言, M8-D-021)": ("さげん", "substr"),
        "きお (truncation of きおん, M8-D-022)": ("きお", "exact"),
        "きお token-in-sentence (M8-D-022)": ("きお ", "substr"),
        "さいてい きお (truncation, M8-D-023)": ("さいてい きお", "substr"),
    },
    "M10-D-001..039 (JA, fixed repo-side by FIX-M10-CONTENT-JA-001 e9d1cb49 — walk serves FIXED HEAD text: expect ZERO on the walk; published 0.4.13 still rides them)": {
        "M10-D-001": ("あつまりのにっていをちょうせいなかです。", "substr"),
        "M10-D-002": ("いいわけはやめてじじつをはしてください。", "substr"),
        "M10-D-003": ("きょうはうんこうがおそれているそうです。", "substr"),
        "M10-D-004": ("ぎいんかい", "substr"),
        "M10-D-005": ("このへやにはよきんがはいっていません。", "substr"),
        "M10-D-006": ("にじかいにもくるひとがいました。", "substr"),
        "M10-D-007": ("はがましのことばがうれしかったです。", "substr"),
        "M10-D-008": ("もちぬしにかいわがつうじませんでした。", "substr"),
        "M10-D-009": ("りんじんにてつたいをたのまれました。", "substr"),
        "M10-D-010": ("ちょうあん", "substr"),
        "M10-D-011": ("ちょうしょう", "substr"),
        "M10-D-012": ("ちょうしょう を だしました。", "substr"),
        "M10-D-013": ("けんこうほけんしょうをわすれてうけつけでやめられました。", "substr"),
        "M10-D-014": ("ごぜんはくじからじゅうにじです。", "substr"),
        "M10-D-015": ("もんしんはかんごしさんがいいました。", "substr"),
        "M10-D-016": ("こうねつひがおもうようにへりません。", "substr"),
        "M10-D-017": ("しめきりがのびるしゅうになりました。", "substr"),
        "M10-D-018": ("たいのうするととくそくがくます。", "substr"),
        "M10-D-019": ("にゅうきょのひにとりきゅうぎひきっこします。", "substr"),
        "M10-D-020": ("みつもりしょをさんつくらべてえびました。", "substr"),
        "M10-D-021": ("やちんをこうざからひききおとしにしました。", "substr"),
        "M10-D-022": ("パスポートのこうしんとききです。", "substr"),
        "M10-D-023": ("あいだちがいをしゅうせいしてもういちどでしました。", "substr"),
        "M10-D-024": ("おりへんしはこちらにでんわしてください。", "substr"),
        "M10-D-025": ("しょうこうな", "substr"),
        "M10-D-026": ("ぜんじつにかくにんのれんらくがはりました。", "substr"),
        "M10-D-027": ("いためるぐざいをひにかけるまえによういします。", "substr"),
        "M10-D-028": ("こぜるやさいをしおでしたあじをつけました。", "substr"),
        "M10-D-029": ("こむぎことぎゅうにゅうをボウルでこぜます。", "substr"),
        "M10-D-030": ("しちゃくしつ", "substr"),
        "M10-D-031": ("きょ", "substr"),
        "M10-D-032": ("このみせはてんいんのかぞくがたいですね。", "substr"),
        "M10-D-033": ("みせさきにあたいしたげのポスターがはってありました。", "substr"),
        "M10-D-034": ("めだかしょうひんをかいにかいてんまえにならびました。", "substr"),
        "M10-D-035": ("混ぜる______を塩で下味をつけました。", "substr"),
        "M10-D-036": ("混ぜる野菜を塩で下味をつけました。", "substr"),
        "M10-D-037": ("こうはん、てんをとりへんしてかちました。", "substr"),
        "M10-D-038": ("たんそううんどう", "substr"),
        "M10-D-039": ("はんそくをとられてとくてんをういました。", "substr"),
    },
    "M10-D-040 (RU е́щё, in RU-002 scope, unlanded — exposure month 2)": {
        "M10-D-040": ("е́щё", "substr"),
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
        if not (301 <= rec["day"] <= 330):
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
