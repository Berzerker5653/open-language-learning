#!/usr/bin/env python3
"""FIX-M1-CONTENT-JA-001 regression gate: ja-JP lexicon kana integrity.

Verb-card integrity was the origin; since FIX-JA-KANA-DRIFT-ALLROWS-001 the V1
arm covers every lexicon row, POS-blind (see the rule record below).

Root cause this gate locks out: the 2026-10-05 ai-screening fix_reading pass
(docs/review/ai-screening-2026-10-05/applied.jsonl) "recovered" polite -masu
readings that are not JMdict headwords into real-but-wrong words (かえりざく
for "to go back", あるきだす for "to walk", ねかす for "to sleep", ...), and
the same corruption pattern reached 15 further verb rows found by the card's
sweep. Two hard rules:

  V1  a row's kana FORM must EQUAL its kana READING, and a row that declares a
      kana reading must carry that kana form at all (one surface, taught as one
      word — no silent form/reading drift).
      V1 compares KANA against KANA, and now compares within one script. A
      kanji `is_primary` form is the pack's logographic surface, not V1's
      object: docs/04_LANGUAGE_PACK_SPEC.md declares the bare-script
      `forms[].script`/`readings[].script` labels to be what "the engine's kana
      and ruby checks compare against", and `pick_reading` in
      apps/desktop/src-tauri/src/lib.rs takes the reading written in a
      DIFFERENT script from the primary form as the one that "explains a
      logographic surface" — and it, never the surface, is what feeds the
      reader's furigana and the audio bake.
      Scope record — FIX-JA-KANA-DRIFT-ALLROWS-001 (2026-12-14): V1 runs over
      EVERY lexicon row, POS-blind, once per kana script (hiragana, then
      katakana). It used to run only inside `pos.startswith("verb")`, and the
      vs-class relabel (FIX-JA-SURU-VS-POS-TAXONOMY-001: JMdict `vs` is "noun
      or participle which takes the aux. verb suru") moved 38 rows out of that
      scope with no test noticing. The COMPARISON is unchanged from the
      narrowing below — only the scope moved — and the verb arm not being
      weakened is measured, not asserted: the verb-flagged set is identical
      under the old and the new rule, and no verb row carries a katakana-only
      kana surface
      (state/evidence/FIX-JA-KANA-DRIFT-ALLROWS-001/rule-shape-HEAD.txt M2/M3).
      The surface arm is script-aware on purpose: a declared kana reading is
      satisfied by a kana form in EITHER kana script, because that is exactly
      the shape a katakana loanword row has (プレート taught in katakana with
      ぷれーと declared as its phonetic reading). Making the arm hiragana-only
      would have needed seven allow-list entries for a legitimate shape.
      Narrowing record — FIX-JA-LEXICON-V1-CI-RED-001 (2026-12-14): V1 was
      first coded as `primary form != kana reading`, which fires on EVERY
      kanji-primary verb row. That made the gate red on 67 dictionary-verified
      supply rows (許す + kana form ゆるす + reading ゆるす), and because it is
      a CI fail-fast step it silently un-enforced every python gate behind it
      for the whole scan window. The narrowed test keeps the drift class and
      the missing-kana-surface class red; both are pinned as positive controls
      in scripts/test_ja_lexicon_check.py, together with the shipped
      `-masu`/D-009 shape (caught by V2, which was not narrowed and stays
      verb-scoped — its invariant is about a `-masu` id slug).
  V2  a verb-masu row whose id slug ends in "masu" must carry a hepburn
      reading derivable from that slug: the slug itself, stem+"ru"
      (ichidan), or stem i->u (godan). This is the invariant the D-009
      cards violated (slug kaerimasu, reading kaerizaku).

Known, ledgered anomalies are allow-listed with a reason; the test file
ratchets the list so it can only shrink, and fails if a violation moves
without the list being edited in the same change.

Also REPORT-ONLY (not a failure, drift visibility for the katakana
loanword-convention follow-up): forms/readings that carry the katakana
long-vowel mark ー while declared non-katakana script.

Usage: python3 scripts/check_ja_lexicon.py [pack_dir]   (default languages/ja-JP)
Exit 0 = clean, 1 = violations.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

# id -> reason. Add ONLY with a ledger entry; remove when fixed (ratchet).
ALLOW = {
    "ja.lex.leisure.miimasu":
        "id slug 'miimasu' is malformed (correct masu form of 見る is "
        "mimasu, already the clean anchor ja.lex.verbs.mimasu); display/gloss "
        "restored to みます. Slug kept as the stable learner anchor. Ledger: "
        "state/evidence/FIX-M1-CONTENT-JA-001/defects-extension.md",
    "ja.lex.city.todokedemasu":
        "id slug 'todokedemasu' is itself malformed (correct masu form of "
        "届ける is todokemasu); display とどける matches the gloss. Ledger: "
        "state/evidence/FIX-M1-CONTENT-JA-001/defects-extension.md",
    "ja.lex.health.kuukimasu":
        "id slug 'kuukimasu' matches no breathe-verb reading; display+gloss "
        "restored to すいます (吸う). Slug kept as the stable learner anchor. "
        "Ledger: state/evidence/FIX-M1-CONTENT-JA-001/defects-extension.md",
    "ja.lex.transport.norimasu":
        "display のりこむ (乗込む) is a compound whose own meaning matches "
        "the gloss 'to get on; to board' — not the ai-screening corruption "
        "class. Ledgered observation, kept. "
        "state/evidence/FIX-M1-CONTENT-JA-001/defects-extension.md",
    # --- the two V1 exemptions added by FIX-JA-KANA-DRIFT-ALLROWS-001. Each is
    # V1-scoped by construction (neither row has a -masu slug, so neither can
    # reach V2) and pinned arm-by-arm in test_ja_lexicon_check.py, so an entry
    # can never start silently covering a different, worse violation. ---
    "ja.lex.edu.kachou":
        "V1 drift, dictionary-adjudicated 2026-12-14, and NOT this check's "
        "false positive: the taught word is 快調 'feeling fine' — JMdict "
        "1200110 (adj-na/adj-no/n), whose only reading is かいちょう and whose "
        "gloss 'good (condition); going well; fine; smooth' is this row's "
        "gloss. The row's kanji form, kana form and gloss therefore agree; "
        "the drifted fields are the declared kana READING かちょう and romaji "
        "kachou, which fell into the かちょう homophone class (9 headwords — "
        "課長 1195840 'section manager', 花鳥, 蚊帳, 加重, 家長, 佳調, 可聴, "
        "化調, 卦兆 — none glossing 'feeling fine', none listing かいちょう as "
        "a variant reading). It is the residue of JA-B1-003-FIX-001: review "
        "rev-2026-11-20-b1leg-255 asked for かいちょう/快調 'feeling fine' and "
        "rev-2026-11-21-b1legfix1-068 moved forms+gloss but left readings+romaji "
        "behind, so the shipped clip speaks かちょう (media manifest note: "
        "'spoken かちょう instead of written かいちょう'). The reading is what "
        "the audio bake is fed and K-65 binds the manifest text to it, so a "
        "reading-only fix would red the audio gate; the row fix must land with "
        "a re-bake + ASR on the BOSGAME runtime as FIX-JA-KACHOU-READING-REBAKE-001. "
        "Evidence: state/evidence/FIX-JA-KANA-DRIFT-ALLROWS-001/kachou-disposition.md",
    "ja.lex.functionword.ha-topic":
        "V1 drift by the letter, orthography by the fact: the topic particle "
        "is WRITTEN は and PRONOUNCED わ (JMdict ent_seq 2028920, dictionary "
        "info 'pronounced わ in modern Japanese'). The row declares both kana "
        "readings on purpose (わ = pronunciation, は = the spelling form "
        "annotations use), the audio bake is fed the first one (わ — the clip "
        "is correct), and the same convention holds for ja.lex.functionword.he, "
        "which V1 passes because its first reading is its spelling. Exempting "
        "the row is the honest shape: loosening the arm to 'form matches ANY "
        "declared reading' would let any drifted row silence the gate by "
        "declaring a second reading equal to the drifted form. "
        "state/evidence/FIX-JA-KANA-DRIFT-ALLROWS-001/decision.md",
}

LONG_VOWEL = "\u30fc"

KANA_SCRIPTS = ("hiragana", "katakana")


def iter_rows(pack_dir: Path):
    for path in sorted((pack_dir / "lexicon").glob("*.jsonl")):
        for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not raw.strip():
                continue
            yield path, lineno, json.loads(raw)


def check(pack_dir: Path):
    violations = []
    loan_drift = []
    for path, lineno, row in iter_rows(pack_dir):
        pos = row.get("part_of_speech", "")
        rid = row.get("id", "?")
        forms = row.get("forms", [])
        readings = row.get("readings", [])
        for x in forms + readings:
            if LONG_VOWEL in x.get("text", "") and x.get("script") != "katakana":
                loan_drift.append(f"{rid}: {x['text']!r} script={x.get('script')}")
        # ---- V1: POS-blind, one pass per kana script --------------------------
        # V1 is kana-vs-kana and now also script-vs-script: a row's kana surface
        # in script S is compared against the first reading declared in that same
        # script. `is_primary` is still not V1's comparison term — it is the
        # learner's display surface and may legitimately be the kanji form (see
        # the module docstring); comparing it to a kana reading rejects every
        # kanji-primary row, dictionary-perfect ones included
        # (FIX-JA-LEXICON-V1-CI-RED-001). What changed here in
        # FIX-JA-KANA-DRIFT-ALLROWS-001 is only the SCOPE (every row, not only
        # `pos.startswith("verb")`) and the script pairing (a katakana form is
        # compared against a katakana reading; the two scripts are never compared
        # against each other, which is what makes a kanji or katakana surface a
        # legitimate shape instead of a violation).
        v1_hit = False
        first_kana_reading = None
        kana_form_present = any(f.get("script") in KANA_SCRIPTS for f in forms)
        for script in KANA_SCRIPTS:
            readings_in_script = [x["text"] for x in readings if x.get("script") == script]
            if not readings_in_script:
                continue
            if first_kana_reading is None:
                first_kana_reading = readings_in_script[0]
            forms_in_script = [f["text"] for f in forms if f.get("script") == script]
            if not forms_in_script:
                # The surface arm below decides whether this is a violation; a
                # row taught with a katakana surface and a hiragana phonetic
                # reading (プレート / ぷれーと) is legitimately in this branch.
                continue
            drifted = [f for f in forms_in_script if f != readings_in_script[0]]
            if drifted:
                v1_hit = True
                violations.append(
                    f"{rid} [{path.name}:{lineno}] V1 {script} form {drifted[0]!r} != reading "
                    f"{readings_in_script[0]!r} (pos {pos or 'unset'}, forms "
                    f"{[f.get('text') for f in forms]})")
        # The surface arm is script-aware on purpose: a declared kana reading
        # needs *a* kana surface, in either kana script. See the module docstring.
        if first_kana_reading is not None and not kana_form_present:
            v1_hit = True
            violations.append(
                f"{rid} [{path.name}:{lineno}] V1 row has no kana form for reading "
                f"{first_kana_reading!r} (forms {[f.get('text') for f in forms]}, the taught kana surface is missing)")
        # ---- V2: still verb-scoped, by design -------------------------------
        # V2's invariant is about a `-masu` id slug deriving the taught hepburn
        # reading, which is a verb-row property. A row that already violated V1
        # skips V2, exactly as before (per-row `continue` in the old shape).
        if v1_hit or not pos.startswith("verb"):
            continue
        slug = rid.split(".")[-1].replace("-", "")
        if slug.endswith("masu"):
            romaji = next((x["text"] for x in readings if x.get("transliteration_system")), "")
            norm = romaji.replace("-", "").replace(" ", "").lower()
            stem = slug[:-4]
            cands = {slug, stem + "ru"}
            # godan: final masu-stem mora maps to its u-row mora (aruki->aruku,
            # hanashi->hanasu, neme->nemu via the plain i->u case)
            for i_row, u_row in [("shi", "su"), ("chi", "tsu"), ("ki", "ku"),
                                 ("gi", "gu"), ("ji", "zu"), ("bi", "bu"),
                                 ("pi", "pu"), ("mi", "mu"), ("ni", "nu"),
                                 ("ri", "ru"), ("di", "zu"), ("i", "u")]:
                if stem.endswith(i_row):
                    cands.add(stem[: -len(i_row)] + u_row)
                    break
            if norm and norm not in cands:
                violations.append(f"{rid} [{path.name}:{lineno}] V2 romaji {romaji!r} not derivable from slug {slug!r} (gloss {row.get('glosses')})")
    hard = [v for v in violations if v.split()[0] not in ALLOW]
    return hard, violations, loan_drift


def main(argv):
    pack = Path(argv[1]) if len(argv) > 1 else Path(__file__).resolve().parent.parent / "languages/ja-JP"
    hard, all_v, drift = check(pack)
    allowed = [v for v in all_v if v.split()[0] in ALLOW]
    print(f"{pack}: {len(all_v)} lexicon rule violation(s) "
          f"(V1 kana form/reading, all rows + V2 -masu slug, verb rows; "
          f"{len(allowed)} allow-listed, {len(hard)} hard)")
    for v in all_v:
        tag = "ALLOWED" if v.split()[0] in ALLOW else "VIOLATION"
        print(f"  [{tag}] {v}")
    print(f"  report-only loanword orthography drift (long-vowel mark in non-katakana script): {len(drift)} row field(s)")
    if drift:
        print(f"    first 5: {[d.split(':')[0] for d in drift[:5]]}")
    return 1 if hard else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
