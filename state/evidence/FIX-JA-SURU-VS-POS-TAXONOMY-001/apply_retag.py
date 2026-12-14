#!/usr/bin/env python3
"""FIX-JA-SURU-VS-POS-TAXONOMY-001 apply pass.

38 JMdict `vs` (verbal-noun) rows carry part_of_speech "verb" against a pack
convention of 1027 noun-labeled vs rows. Flip POS verb->noun for exactly the
enumerated 38 ids (byte-minimal single substring replacement per line), plus
the one verb-infinitive gloss (ja.lex.rel.yori-modosu "to reconcile") to the
dictionary-nominal form. Forms/readings/romaji untouched everywhere => audio
fed-text (readings(script), generate-pack-audio.py) byte-identical.
"""
import json
from pathlib import Path

REPO = Path("/home/hunter/game-dev/LTS")
LEX = REPO / "languages/ja-JP/lexicon"
census = json.loads((Path("/home/hunter/.hermes/cache/scratch/ja/vs-census.json")).read_text(encoding="utf-8"))
vs_verb = [c for c in census if c["vs"] and str(c["pos"]).startswith("verb")]
ids38 = {c["id"] for c in vs_verb}
assert len(ids38) == 38, f"expected 38 vs-verb rows, got {len(ids38)}"

OLD_POS = '"part_of_speech": "verb"'
NEW_POS = '"part_of_speech": "noun"'

changes = {"pos": 0, "gloss": 0, "notes": 0}
files = {}
for fname in sorted({c["file"] for c in vs_verb}):
    p = LEX / fname
    lines = p.read_text(encoding="utf-8").splitlines(keepends=True)
    for c in vs_verb:
        if c["file"] != fname:
            continue
        i = c["line"] - 1
        raw = lines[i]
        row = json.loads(raw)
        assert row["id"] == c["id"], (fname, c["line"], row["id"])
        assert raw.count(OLD_POS) == 1, f"{row['id']}: POS substring count != 1"
        new = raw.replace(OLD_POS, NEW_POS, 1)
        changes["pos"] += 1
        if row["id"] == "ja.lex.rel.yori-modosu":
            OLD_G = '"glosses": {"en-US": ["to reconcile"]}'
            NEW_G = '"glosses": {"en-US": ["reconciliation; making up, being friends again"]}'
            assert new.count(OLD_G) == 1, "gloss substring count != 1"
            new = new.replace(OLD_G, NEW_G, 1)
            changes["gloss"] += 1
            OLD_N = 'Corrected per JA-A2-002 review 2026-11-20 (ai-assisted).'
            NEW_N = ('Corrected per JA-A2-002 review 2026-11-20 (ai-assisted). '
                     'POS verb->noun and gloss nominalized per FIX-JA-SURU-VS-POS-TAXONOMY-001 '
                     '(ai-assisted): JMdict 1426000 仲直り/なかなおり n,vs,vi, glosses '
                     '(reconciliation; making up with); EDICT/JMdict glossing rule for vs '
                     'entries - noun form, gerund/participle gloss, no suru in the headword.')
            assert new.count(OLD_N) == 1, "notes substring count != 1"
            new = new.replace(OLD_N, NEW_N, 1)
            changes["notes"] += 1
        assert json.loads(new)["id"] == row["id"]
        assert json.loads(new)["forms"] == row["forms"], "forms must not move"
        assert json.loads(new)["readings"] == row["readings"], "readings must not move"
        lines[i] = new
    files[p] = lines

for p, lines in files.items():
    p.write_text("".join(lines), encoding="utf-8")
print("changes:", changes)

# post-verification across the whole lexicon
rows = {}
for p in sorted(LEX.glob("*.jsonl")):
    for raw in p.read_text(encoding="utf-8").splitlines():
        if raw.strip():
            r = json.loads(raw)
            assert r["id"] not in rows, f"id collision {r['id']}"
            rows[r["id"]] = r
assert len(rows) == 4435, f"row count moved: {len(rows)}"
for rid in sorted(ids38):
    r = rows[rid]
    assert r["part_of_speech"] == "noun", (rid, r["part_of_speech"])
    kana_read = [x["text"] for x in r["readings"] if x.get("script") == "hiragana"]
    kana_form = [f["text"] for f in r["forms"] if f.get("script") == "hiragana"]
    assert kana_form and kana_form == kana_read, (rid, kana_form, kana_read)
    assert not any("する" in f["text"] for f in r["forms"]), rid
    assert not any("する" in x["text"] for x in r["readings"] if not x.get("transliteration_system")), rid
g = rows["ja.lex.rel.yori-modosu"]["glosses"]["en-US"]
assert g == ["reconciliation; making up, being friends again"], g
print("post-verification: 38/38 noun, kana form==reading, 0 surfaces carry する; gloss:", g)
