"""Independent verification of the repaired bruise row (controller run 2).

Cyrillic literals are built from chr() on purpose: non-ASCII tokens typed straight
into a tool call are not byte-safe (transport normalization drops/reorders characters,
and it hits Cyrillic combining stress marks in particular).

Asserts, against pymorphy3 dictionary-attested parses only:
  1. every surface in forms[] has at least one dictionary-attested NOUN parse
  2. no surface in forms[] is verb-class-only
  3. the surface set equals the pymorphy3 noun lexeme paradigm of the taught lemma
  4. the primary form, readings[0] and status are the untouched values
"""
import json
import pymorphy3

WORD = chr(0x443) + chr(0x448) + chr(0x438) + chr(0x431)          # u-sh-i-b
READING = WORD[:3] + chr(0x0301) + WORD[3:]                        # same with U+0301 after и

LINE = 16
PATH = "languages/ru-RU/lexicon/supply-2026-12-15-ru4.jsonl"

row = None
with open(PATH, encoding="utf-8") as fh:
    for n, line in enumerate(fh, 1):
        if n == LINE:
            row = json.loads(line)
assert row is not None
assert row["id"] == "ru.lex.sup4.wb05.bruise", row["id"]

analyzer = pymorphy3.MorphAnalyzer()
forms = row["forms"]
surfaces = [f["text"] for f in forms]
primaries = [f["text"] for f in forms if f.get("is_primary")]

print("line:", LINE, "| id:", row["id"], "| pos:", row["part_of_speech"],
      "| reading codepoints:", [hex(ord(c)) for c in row["readings"][0]["text"]],
      "| n_forms:", len(forms))
print("primary flags:", primaries)
print("surfaces:", ", ".join(surfaces))

verb_only, no_noun_parse = [], []
for s in surfaces:
    parses = analyzer.parse(s)
    pos = sorted({str(t.tag.POS).lower() for t in parses if t.tag.POS})
    if "noun" not in pos:
        no_noun_parse.append(s)
        if any(str(t.tag.POS).lower() == "verb" for t in parses if t.tag.POS):
            verb_only.append(s)
    print("  %-10s POS=%-12s %s" % (s, "/".join(pos) or "-",
                                     " | ".join(str(p.tag) for p in parses[:2])))

noun_paradigm = set()
for p in analyzer.parse(WORD):
    if p.tag.POS and str(p.tag.POS).lower() == "noun":
        for inf in p.lexeme:
            noun_paradigm.add(str(inf.word))
print("pymorphy3 noun lexeme paradigm (%d):" % len(noun_paradigm),
      ", ".join(sorted(noun_paradigm)))

assert set(surfaces) == noun_paradigm, ("MISMATCH", set(surfaces) ^ noun_paradigm)
assert not no_noun_parse, ("surfaces with no noun parse", no_noun_parse)
assert not verb_only, ("verb-only surfaces", verb_only)
assert row["readings"][0]["text"] == READING
assert primaries == [WORD]
assert row["status"] == "draft"
print("VERDICT: PASS - all %d surfaces carry a dictionary-attested NOUN parse, "
      "zero verb-only surfaces, surface set == pymorphy3 noun lexeme paradigm, "
      "primary/reading/status untouched" % len(surfaces))
