"""FIX-M1-CONTENT-JA-001: gate tests for scripts/check_ja_lexicon.py.

Runs the checker against the real ja-JP pack (ratchet: zero hard violations,
allow-list may only shrink — an entry that no longer violates is itself a
failure until the list is edited in the same change), and unit-tests the
rules on synthetic rows reproducing the D-009 defect class.
"""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_ja_lexicon as chk  # noqa: E402

PACK = Path(__file__).resolve().parent.parent / "languages/ja-JP"


def make_row(rid, pos="verb-masu", form="かえります", reading="かえります", romaji="kaerimasu"):
    return {
        "id": rid,
        "part_of_speech": pos,
        "forms": [{"text": form, "script": "hiragana", "is_primary": True}],
        "readings": [
            {"text": reading, "script": "hiragana"},
            {"text": romaji, "transliteration_system": "modified-hepburn"},
        ],
        "glosses": {"en-US": ["to go back"]},
    }


class PackRatchet(unittest.TestCase):
    def test_no_hard_violations(self):
        hard, all_v, _ = chk.check(PACK)
        self.assertEqual(hard, [], "ja-JP verb-card integrity violations")

    def test_allowlist_is_exactly_the_known_set(self):
        _, all_v, _ = chk.check(PACK)
        seen = {v.split()[0] for v in all_v}
        self.assertEqual(seen, set(chk.ALLOW),
                         "allow-list drifted: fix rows and shrink ALLOW, never add silently")

    def test_pinned_d009_rows_are_fixed(self):
        rows = {r["id"]: r for _, _, r in chk.iter_rows(PACK)}
        for rid, form, romaji in [
            ("ja.lex.verbs.kaerimasu", "かえります", "kaerimasu"),
            ("ja.lex.verbs.arukimasu", "あるきます", "arukimasu"),
            ("ja.lex.verbs.nemasu", "ねます", "nemasu"),
        ]:
            r = rows[rid]
            primary = next(f["text"] for f in r["forms"] if f.get("is_primary"))
            readings = [x["text"] for x in r["readings"]]
            self.assertEqual(primary, form, rid)
            self.assertIn(romaji, readings, rid)


class RuleUnitCases(unittest.TestCase):
    def run_row(self, row):
        with tempfile.TemporaryDirectory() as d:
            pack = Path(d)
            (pack / "lexicon").mkdir()
            (pack / "lexicon" / "t.jsonl").write_text(
                json.dumps(row, ensure_ascii=False) + "\n", encoding="utf-8")
            hard, _, _ = chk.check(pack)
            return hard

    def test_d009_shape_rejected(self):
        # exactly the shipped defect: slug kaerimasu, wrong word kaerizaku
        # (V2 — the reading/slug invariant; this row's form and reading agree,
        # so V1 is not what catches it, and V2 was not narrowed)
        self.assertTrue(self.run_row(make_row(
            "ja.lex.verbs.kaerimasu", form="かえりざく", reading="かえりざく", romaji="kaerizaku")))

    def test_compound_verb_gloss_mismatch_rejected(self):
        # あるきだす under slug arukimasu (the second pinned defect)
        self.assertTrue(self.run_row(make_row(
            "ja.lex.verbs.arukimasu", form="あるきだす", reading="あるきだす", romaji="arukidasu")))

    def test_form_reading_drift_rejected(self):
        self.assertTrue(self.run_row(make_row(
            "ja.lex.x.test", form="ねかす", reading="ねます", romaji="nemasu")))

    def test_fixed_rows_accepted(self):
        self.assertEqual(self.run_row(make_row("ja.lex.verbs.kaerimasu")), [])
        ichidan = make_row("ja.lex.t.hanashimasu", form="はなす", reading="はなす", romaji="hanasu")
        self.assertEqual(self.run_row(ichidan), [])

    def test_masu_surface_accepted(self):
        row = make_row("ja.lex.verbs.nemasu", form="ねます", reading="ねます", romaji="nemasu")
        self.assertEqual(self.run_row(row), [])


def kanji_row(rid, kanji, kana, reading=None, romaji="yurusu", pos="verb"):
    """A row in the pack's logographic-surface shape: kanji `is_primary` form
    (what the learner reads), a kana form (the taught kana surface), and a
    kana reading (the furigana / bake source). `reading=None` means "the
    reading equals the kana form" (the clean shape); pass `kana=None` to remove
    the taught kana surface while keeping the reading."""
    forms = [{"text": kanji, "script": "kanji", "is_primary": True}]
    if kana is not None:
        forms.append({"text": kana, "script": "hiragana", "is_primary": False})
    if reading is None:
        reading = kana
    return {
        "id": rid,
        "part_of_speech": pos,
        "forms": forms,
        "readings": [
            {"text": reading, "script": "hiragana"},
            {"text": romaji, "transliteration_system": "modified-hepburn"},
        ],
        "glosses": {"en-US": ["to forgive"]},
    }


class V1NarrowingControls(unittest.TestCase):
    """FIX-JA-LEXICON-V1-CI-RED-001.

    V1 was narrowed from `primary form != kana reading` to `kana FORM != kana
    READING` (plus a required kana surface). These are the controls that make
    that narrowing auditable: the corruption class V1 exists to catch must stay
    red — including inside the exact kanji-surface row shape the narrowing
    stopped flagging — while the dictionary-verified supply shape goes green.
    """

    def run_row(self, row):
        with tempfile.TemporaryDirectory() as d:
            pack = Path(d)
            (pack / "lexicon").mkdir()
            (pack / "lexicon" / "t.jsonl").write_text(
                json.dumps(row, ensure_ascii=False) + "\n", encoding="utf-8")
            hard, _, _ = chk.check(pack)
            return hard

    def test_positive_control_kana_reading_drift_off_the_kana_form(self):
        # The V1 corruption class itself: the taught kana surface says かえります
        # while the declared reading drifted to the real-but-wrong word
        # かえりざく (the 2026-10-05 ai-screening fix_reading shape).
        hard = self.run_row(kanji_row(
            "ja.lex.verbs.kaerimasu", "帰ります", "かえります", reading="かえりざく",
            romaji="kaerizaku", pos="verb-masu"))
        self.assertTrue(any("V1" in h for h in hard),
                        "a drifted kana reading must still violate V1: %r" % (hard,))

    def test_positive_control_drift_inside_a_kanji_surface_row(self):
        # Same corruption class, in the row shape the narrowing newly accepts
        # (kanji primary form). A kanji surface must not become a way to hide a
        # drifted kana reading: only the kana comparison catches this, and it
        # must still catch it.
        hard = self.run_row(kanji_row(
            "ja.lex.sup2.x.test", "返り咲く", "かえります", reading="かえりざく",
            romaji="kaerizaku"))
        self.assertTrue(any("V1" in h for h in hard),
                        "drift inside a kanji-primary row must still violate V1: %r" % (hard,))

    def test_positive_control_missing_kana_surface_rejected(self):
        # V1 has no teeth without a kana surface to compare, so a verb row that
        # declares a kana reading but carries no kana form is itself a violation.
        hard = self.run_row(kanji_row("ja.lex.sup2.x.test2", "許す", None, reading="ゆるす"))
        self.assertTrue(any("V1" in h for h in hard),
                        "a verb row without a kana surface must violate V1: %r" % (hard,))

    def test_pack_logographic_shape_accepted(self):
        # The shape the 67 flagged supply rows carry, verified against
        # jmdict-simplified 3.6.2: 許す surface + ゆるす kana form + ゆるす reading.
        self.assertEqual(
            self.run_row(kanji_row("ja.lex.sup2.relationships.yurusu", "許す", "ゆるす")), [])

    def test_pack_supply_shape_still_in_the_pack_and_clean(self):
        # Regression pin: if a later lane drops the kana form from a claimed
        # supply verb row, the gate goes red instead of silently losing the
        # comparison.
        rows = {r["id"]: r for _, _, r in chk.iter_rows(PACK)}
        r = rows["ja.lex.sup2.relationships.yurusu"]
        self.assertTrue(any(f.get("is_primary") and f.get("script") == "kanji" for f in r["forms"]),
                        "ja.lex.sup2.relationships.yurusu is expected to be kanji-primary")
        kana_forms = [f["text"] for f in r["forms"] if f.get("script") == "hiragana"]
        kana_reads = [x["text"] for x in r["readings"] if x.get("script") == "hiragana"]
        self.assertEqual(kana_forms, kana_reads)
        self.assertEqual(self.run_row(r), [])


class VsClassDisposition(unittest.TestCase):
    """FIX-JA-SURU-VS-POS-TAXONOMY-001.

    JMdict `vs` headwords — tag definition "noun or participle which takes the
    aux. verb suru" — are taught as the noun stem WITHOUT する. Measured pack
    convention at the decision: 1083 of 4435 lexicon rows match a vs headword,
    1027 of them already `noun`; the 38 enumerated below were the only vs rows
    labeled verb, and 0 of 4435 carry する in any form or reading. する comes
    from sentence content (深呼吸をしてから…, 仲直りに時間がかかりました,
    集荷の引受時刻を尋ねたら…). Decision + dictionary evidence:
    state/evidence/FIX-JA-SURU-VS-POS-TAXONOMY-001/decision.md.

    The relabel moved these 38 rows out of V1's `pos.startswith("verb")` scope,
    so this class pins what V1 would otherwise have guarded: each row keeps
    exactly one hiragana form and it equals its hiragana reading — plus the two
    decided pack invariants: the 38 stay noun-labeled (no silent verb relabel),
    and no lexeme surface anywhere carries する (that policy change needs a
    ledgered decision, not a drive-by edit).
    """

    # (row id, kana form == kana reading) — the 38 rows the card relabeled
    VS_ROWS = [
        ("ja.lex.rel.yori-modosu", "なかなおり"),
        ("ja.lex.sup2.admin.kaiyaku", "かいやく"),
        ("ja.lex.sup2.admin.keizoku", "けいぞく"),
        ("ja.lex.sup2.admin.kichou", "きちょう"),
        ("ja.lex.sup2.admin.kinyuu", "きにゅう"),
        ("ja.lex.sup2.admin.saihakkou", "さいはっこう"),
        ("ja.lex.sup2.clinic.kenon", "けんおん"),
        ("ja.lex.sup2.clinic.shinsatsu", "しんさつ"),
        ("ja.lex.sup2.comm.chakushin", "ちゃくしん"),
        ("ja.lex.sup2.comm.horyuu", "ほりゅう"),
        ("ja.lex.sup2.comm.konsen", "こんせん"),
        ("ja.lex.sup2.comm.outou", "おうとう"),
        ("ja.lex.sup2.comm.tsuuwa", "つうわ"),
        ("ja.lex.sup2.food.kinen", "きんえん"),
        ("ja.lex.sup2.food.kitsuen", "きつえん"),
        ("ja.lex.sup2.gym.kashidashi", "かしだし"),
        ("ja.lex.sup2.gym.kokyuu", "こきゅう"),
        ("ja.lex.sup2.gym.shinkokyuu", "しんこきゅう"),
        ("ja.lex.sup2.parcel.shuuka", "しゅうか"),
        ("ja.lex.sup2.parcel.tsuiseki", "ついせき"),
        ("ja.lex.sup2.relationships.jiman", "じまん"),
        ("ja.lex.sup2.relationships.kyoukan", "きょうかん"),
        ("ja.lex.sup2.relationships.shitto", "しっと"),
        ("ja.lex.sup2.relationships.wakai", "わかい"),
        ("ja.lex.sup2.seasons.amayadori", "あまやどり"),
        ("ja.lex.sup2.seasons.hanami", "はなみ"),
        ("ja.lex.sup2.seasons.tsuyuake", "つゆあけ"),
        ("ja.lex.sup2.shop.haisou", "はいそう"),
        ("ja.lex.sup2.shop.konpou", "こんぽう"),
        ("ja.lex.sup2.shop.shishoku", "ししょく"),
        ("ja.lex.sup2.shop.tokubai", "とくばい"),
        ("ja.lex.sup2.venues.chuusen", "ちゅうせん"),
        ("ja.lex.sup2.venues.enshutsu", "えんしゅつ"),
        ("ja.lex.sup2.venues.jouen", "じょうえん"),
        ("ja.lex.sup2.venues.kaien", "かいえん"),
        ("ja.lex.sup2.venues.maeuri", "まえうり"),
        ("ja.lex.sup2.venues.shikai", "しかい"),
        ("ja.lex.sup2.venues.shuuen", "しゅうえん"),
    ]

    def test_vs_rows_are_noun_labeled_and_kana_clean(self):
        rows = {r["id"]: r for _, _, r in chk.iter_rows(PACK)}
        self.assertEqual(len(self.VS_ROWS), 38)
        for rid, kana in self.VS_ROWS:
            r = rows[rid]
            self.assertEqual(r["part_of_speech"], "noun",
                             f"{rid}: vs-class rows are noun per decision "
                             "FIX-JA-SURU-VS-POS-TAXONOMY-001")
            kana_forms = [f["text"] for f in r.get("forms", []) if f.get("script") == "hiragana"]
            kana_reads = [x["text"] for x in r.get("readings", []) if x.get("script") == "hiragana"]
            self.assertEqual(kana_forms, [kana], rid)
            self.assertEqual(kana_reads, [kana], rid)

    def test_no_lexeme_surface_carries_suru(self):
        # する-surface policy (decision.md §2): the taught surface is the noun
        # stem; する is supplied by the sentence, never baked into the lexeme.
        offenders = []
        for _, _, r in chk.iter_rows(PACK):
            surfaces = list(r.get("forms", [])) + [
                x for x in r.get("readings", []) if not x.get("transliteration_system")]
            if any("する" in x.get("text", "") for x in surfaces):
                offenders.append(r["id"])
        self.assertEqual(
            offenders, [],
            "no lexeme form/reading may carry する without a ledgered surface-policy "
            "change (FIX-JA-SURU-VS-POS-TAXONOMY-001, decision.md §2)")


if __name__ == "__main__":
    unittest.main()
