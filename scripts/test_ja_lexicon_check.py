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

    SUBSUMPTION RECORD — FIX-JA-KANA-DRIFT-ALLROWS-001: V1 is POS-blind now, so
    the form==reading relation here is no longer this class's unique coverage
    (`AllRowsKanaDrift.test_positive_control_real_pack_vs_row_reading_goes_red`
    proves a drifted vs-class reading red through V1 itself). Nothing was
    dropped, and the measurement for why: V1 subsumes only that internal
    relation. It never checks the POS label, never pins the exact kana value
    (a form+reading moved together is V1-clean) and never checks form
    cardinality (a duplicate kana form is V1-clean) — the last two are measured
    in `test_vs_class_pin_covers_more_than_v1_does`, which is the shrink
    analysis in executable form.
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


class AllRowsKanaDrift(unittest.TestCase):
    """FIX-JA-KANA-DRIFT-ALLROWS-001.

    V1 used to run only inside `pos.startswith("verb")`, which is why the
    FIX-JA-SURU-VS-POS-TAXONOMY-001 relabel of the 38 JMdict `vs` rows to noun
    silently left them unguarded. These are the controls for the generalization:
    the drift class must go red on rows V1 could not previously SEE, the
    katakana script gets the same teeth as hiragana, the script-aware surface
    arm accepts the legitimate katakana-loanword shape without an allow-list,
    and the two exemptions the lane actually ships (the topic particle's
    orthography, and the 快調 row whose audio must move with its reading) are
    pinned to the rule they are allowed to excuse.
    """

    def run_row(self, row):
        with tempfile.TemporaryDirectory() as d:
            pack = Path(d)
            (pack / "lexicon").mkdir()
            (pack / "lexicon" / "t.jsonl").write_text(
                json.dumps(row, ensure_ascii=False) + "\n", encoding="utf-8")
            hard, _, _ = chk.check(pack)
            return hard

    @staticmethod
    def row(rid, pos, forms, readings, romaji="kemono"):
        return {
            "id": rid,
            "part_of_speech": pos,
            "forms": forms,
            "readings": readings + [
                {"text": romaji, "transliteration_system": "modified-hepburn"}],
            "glosses": {"en-US": ["a thing"]},
        }

    # ---- the class V1 could not see: drift on a row that is not a verb ----

    def test_positive_control_drifted_noun_reading_goes_red(self):
        # The exact shape the vs-class relabel left unguarded: a kanji-primary
        # NOUN row whose declared kana reading drifted away from its kana form.
        hard = self.run_row(self.row(
            "ja.lex.x.noun-drift", "noun",
            [{"text": "物", "script": "kanji", "is_primary": True},
             {"text": "もの", "script": "hiragana", "is_primary": False}],
            [{"text": "けもの", "script": "hiragana"}], romaji="kemone"))
        self.assertTrue(any("V1" in h for h in hard),
                        "a drifted kana reading on a NOUN row must violate V1: %r" % (hard,))

    def test_positive_control_drifted_noun_kana_form_goes_red(self):
        # The mirror image: the taught kana surface drifted, the reading is the
        # dictionary form. Same violation, and POS-blindness is what sees it.
        hard = self.run_row(self.row(
            "ja.lex.x.noun-drift2", "noun",
            [{"text": "快調", "script": "kanji", "is_primary": True},
             {"text": "かちょう", "script": "hiragana", "is_primary": False}],
            [{"text": "かいちょう", "script": "hiragana"}], romaji="kaichou"))
        self.assertTrue(any("V1" in h for h in hard),
                        "a drifted kana FORM on a noun row must violate V1: %r" % (hard,))

    def test_positive_control_real_pack_vs_row_reading_goes_red(self):
        # Not a synthetic shape: a REAL row the parent card moved out of the
        # verb scope, read out of the pack and perturbed one field. If a future
        # lane weakens V1 back to verb scope, this goes green and says so.
        rows = {r["id"]: r for _, _, r in chk.iter_rows(PACK)}
        r = dict(rows["ja.lex.sup2.admin.kaiyaku"])
        r["readings"] = [
            ({"text": "けいやく", "script": "hiragana"}
             if x.get("script") == "hiragana" else x) for x in r["readings"]]
        hard = self.run_row(r)
        self.assertTrue(any("V1" in h for h in hard),
                        "a drifted reading on a relabelled vs-class noun must violate V1: %r"
                        % (hard,))

    def test_all_38_vs_rows_are_inside_v1_scope(self):
        # The generalization subsumes what VsClassDisposition had to pin by
        # hand: every one of the 38 rows carries a kana reading AND a kana form,
        # so the POS-blind arm actually compares them.
        rows = {r["id"]: r for _, _, r in chk.iter_rows(PACK)}
        blind = []
        for rid, kana in VsClassDisposition.VS_ROWS:
            r = rows[rid]
            has_reading = any(x.get("script") in chk.KANA_SCRIPTS for x in r.get("readings", []))
            has_form = any(f.get("script") in chk.KANA_SCRIPTS for f in r.get("forms", []))
            if not (has_reading and has_form):
                blind.append(rid)
        self.assertEqual(blind, [], "these vs rows are invisible to V1")

    # ---- the katakana script gets the same teeth as hiragana ----

    def test_positive_control_drifted_katakana_noun_row_goes_red(self):
        hard = self.run_row(self.row(
            "ja.lex.x.kata-drift", "noun",
            [{"text": "エネルギー", "script": "katakana", "is_primary": True}],
            [{"text": "エレキルー", "script": "katakana"}], romaji="erekiru"))
        self.assertTrue(any("V1" in h and "katakana" in h for h in hard),
                        "a drifted katakana reading must violate V1: %r" % (hard,))

    def test_katakana_surface_satisfies_the_surface_arm(self):
        # The loanword convention the pack actually ships (measured 7 rows:
        # プレート/ぷれーと, エネルギー/えねるぎー, エコカー, ヘッドライン, アルバム,
        # デバイス, ガイドツアー): the taught surface is katakana, the declared
        # reading is its hiragana phonetic spelling. Scripts are never compared
        # against each other, so this is clean — and it is clean WITHOUT an
        # allow-list entry, which is why the surface arm is script-aware.
        self.assertEqual(self.run_row(self.row(
            "ja.lex.env.puratsu", "noun",
            [{"text": "プレート", "script": "katakana", "is_primary": True}],
            [{"text": "ぷれーと", "script": "hiragana"}], romaji="pureeto")), [])

    def test_positive_control_missing_kana_surface_goes_red_on_a_noun_row(self):
        hard = self.run_row(self.row(
            "ja.lex.x.noun-no-kana", "noun",
            [{"text": "環境", "script": "kanji", "is_primary": True}],
            [{"text": "かんきょう", "script": "hiragana"}], romaji="kankyou"))
        self.assertTrue(any("V1" in h for h in hard),
                        "a noun row with no kana surface must violate V1: %r" % (hard,))

    def test_positive_control_unscripted_kana_form_goes_red(self):
        # The class the two greeting rows were in before this card fixed them:
        # a kana form with NO script tag is invisible to every script-keyed
        # check, so it counts as no surface at all. Pinned here because the
        # lane fixed the rows instead of exempting the class — if the class
        # comes back, the gate says so.
        hard = self.run_row(self.row(
            "ja.lex.greeting.unscripted", "",
            [{"text": "さようなら", "is_primary": True}],
            [{"text": "さようなら", "script": "hiragana"}], romaji="sayounara"))
        self.assertTrue(any("V1" in h for h in hard),
                        "a form with no script tag must not satisfy the surface arm: %r"
                        % (hard,))

    # ---- the shipped exemptions, pinned to the rule they excuse ----
    # (ja.lex.edu.kachou was here until FIX-JA-KACHOU-READING-REBAKE-001: the
    # row's reading+romaji got the dictionary fix and the clip a re-take, so
    # the row left V1's violation set and the entry shrank away.)

    ALLOW_RULE = {
        "ja.lex.city.todokedemasu": "V2",
        "ja.lex.health.kuukimasu": "V2",
        "ja.lex.leisure.miimasu": "V2",
        "ja.lex.transport.norimasu": "V2",
        "ja.lex.functionword.ha-topic": "V1",
    }

    def test_allowlist_entries_fire_on_their_declared_rule_only(self):
        # ALLOW is keyed by row id, so an entry could in principle start
        # excusing a different, worse violation than the one it was added for.
        # Pin the rule each entry is allowed to cover; adding a second rule to
        # an existing row must be an explicit, reviewed change here too.
        _, all_v, _ = chk.check(PACK)
        seen = {}
        for v in all_v:
            seen.setdefault(v.split()[0], []).append(v)
        self.assertEqual(set(seen), set(self.ALLOW_RULE), "allow-list membership drifted")
        for rid, rule in self.ALLOW_RULE.items():
            kinds = {"V1" if "V1" in v else "V2" for v in seen[rid]}
            self.assertEqual(kinds, {rule},
                             f"{rid} is allow-listed for {rule} but fires {sorted(kinds)}")

    def test_particle_orthography_exemption_is_load_bearing(self):
        # The arm was NOT loosened to let the topic particle through: a row
        # declaring both the spelling form and the pronunciation still violates
        # V1, and only the named ALLOW entry excuses the real row. Proving this
        # stays red is what keeps the exemption a ledgered exception rather
        # than a hole (any drifted row could otherwise silence the gate by
        # declaring a second reading equal to its drifted form).
        hard = self.run_row(self.row(
            "ja.lex.functionword.ha-copy", "particle",
            [{"text": "は", "script": "hiragana", "is_primary": True}],
            [{"text": "わ", "script": "hiragana"}, {"text": "は", "script": "hiragana"}],
            romaji="wa"))
        self.assertTrue(any("V1" in h for h in hard),
                        "the reading-set loosening must NOT be reintroduced: %r" % (hard,))
        # And the real row is excused by the named entry, not by the arm: it
        # still fires exactly one V1 violation, and that violation is allow-listed.
        self.assertIn("ja.lex.functionword.ha-topic", chk.ALLOW)
        h, all_v, _ = chk.check(PACK)
        fired = [v for v in all_v if v.split()[0] == "ja.lex.functionword.ha-topic"]
        self.assertEqual(len(fired), 1, f"the topic-particle row must still fire once: {fired}")
        self.assertIn("V1", fired[0])
        self.assertNotIn("ja.lex.functionword.ha-topic", [v.split()[0] for v in h],
                         "the row may only be excused by ALLOW, never by the rule")

    def test_vs_class_pin_covers_more_than_v1_does(self):
        # "Which pins does the generalization subsume?" — measured, not
        # asserted. V1 does NOT see a duplicated kana form, and does NOT see a
        # form+reading moved together, because it compares form against reading
        # and never pins a value or a cardinality. That is exactly why the
        # VsClassDisposition stopgap stays rather than being deleted.
        rows = {r["id"]: r for _, _, r in chk.iter_rows(PACK)}
        base = rows["ja.lex.sup2.admin.kaiyaku"]
        kana = "かいやく"
        dup = dict(base)
        dup["forms"] = base["forms"] + [{"text": kana, "script": "hiragana",
                                         "is_primary": False}]
        self.assertEqual(self.run_row(dup), [],
                         "V1 is expected to accept a duplicate kana form")
        self.assertNotEqual([f["text"] for f in dup["forms"] if f.get("script") == "hiragana"],
                            [kana], "the cardinality pin in VsClassDisposition is the teeth")
        moved = dict(base)
        moved["forms"] = [
            ({"text": "けいやく", "script": "hiragana", "is_primary": bool(f.get("is_primary"))}
             if f.get("script") == "hiragana" else f) for f in base["forms"]]
        moved["readings"] = [
            ({"text": "けいやく", "script": "hiragana"}
             if x.get("script") == "hiragana" else x) for x in base["readings"]]
        self.assertEqual(self.run_row(moved), [],
                         "V1 is expected to accept a form and reading moved together")
        self.assertNotIn("けいやく", [x["text"] for x in base["readings"]],
                         "the exact-value pin in VsClassDisposition is the teeth")

    def test_verb_scope_shrink_would_be_caught(self):
        # Regression pin for the failure this card exists to fix: a verb row and
        # a noun row carrying the identical defect must BOTH go red. If someone
        # reintroduces `pos.startswith("verb")`, only the verb one fires here.
        def defect(pos):
            return self.row(
                "ja.lex.x.parity", pos,
                [{"text": "かえります", "script": "hiragana", "is_primary": True}],
                [{"text": "かえりざく", "script": "hiragana"}], romaji="kaerizaku")
        verb = self.run_row(defect("verb-masu"))
        noun = self.run_row(defect("noun"))
        self.assertTrue(any("V1" in h for h in verb), "verb row must stay red")
        self.assertTrue(any("V1" in h for h in noun),
                        "noun row must be red too — V1 is POS-blind now")


if __name__ == "__main__":
    unittest.main()
