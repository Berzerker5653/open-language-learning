#!/usr/bin/env python3
"""CONTENT-SUPPLY-EXPLANATIONS-001 — author `explanation` fields for the first RU batch.

Batch: the full ru-RU Cyrillic orthography set (34 rows) + the complete on-ramp
lexicon window (units 000-009, 50 rows) = 84 rows.

Byte-safety architecture: every template is pure-ASCII English with
placeholders ({sym}, {item}, {d1}..{d3}, {g1}..{g3}). All non-ASCII content
(the item's own surface/symbol, distractor surfaces) is interpolated from the
pack's own row data at apply time — no Cyrillic is ever typed into this file,
so transport normalization cannot corrupt a surface.

Stage rule (owner, 2026-12-17): explanations stay at or below the learner's
current stage. Alphabet-stage sound anchors are English words only. Distractor
surfaces named in a lexicon explanation must be taught at the item's own unit
or an earlier unit (checked by audit_stage_rule.py against the curriculum).

Field placement: `explanation` is inserted as a sibling of `mnemonic`
(orthography) / `glosses` (lexicon), per PACK-SPEC-EXPLAIN-001. Untouched rows
are kept byte-identical (line-level passthrough).
"""
import json
import sys

REPO = "/home/hunter/game-dev/LTS"
ORTHO = f"{REPO}/languages/ru-RU/orthography/cyrillic.jsonl"
LEX_SHARDS = {
    "greetings": f"{REPO}/languages/ru-RU/lexicon/greetings.jsonl",
    "personal": f"{REPO}/languages/ru-RU/lexicon/personal.jsonl",
    "classroom": f"{REPO}/languages/ru-RU/lexicon/classroom.jsonl",
    "everyday": f"{REPO}/languages/ru-RU/lexicon/everyday.jsonl",
    "numbers-time": f"{REPO}/languages/ru-RU/lexicon/numbers-time.jsonl",
}

# ---------------------------------------------------------------- orthography
# Templates use {sym} = the row's own symbol (interpolated from row data).
# Sound anchors are English words/names only (stage rule, alphabet stage).
# Sibling letters are referenced by English shape description, never by
# Cyrillic surface or letter name (the learner cannot read them yet).
ORTHO_EXPLANATIONS = {
    "ru.orth.cyrillic.a":
        "The Russian {sym} is your own a — it looks like our a and sounds like "
        "the a in father. If your answer was the closed oval with no stem, you "
        "picked the o-letter: {sym} keeps a straight right stem.",
    "ru.orth.cyrillic.o":
        "The Russian {sym} is a closed oval — it sounds like the o in more and "
        "has no stem at all. If your answer kept a straight right stem, you "
        "picked the a-letter: {sym} is the round one with no stem.",
    "ru.orth.cyrillic.m":
        "The Russian {sym} sounds like the m in man — two outer legs with a "
        "middle point reaching down, like your M. If your answer was a flat "
        "top bar on one centre stem, you picked the t-letter: {sym} stands on "
        "two legs.",
    "ru.orth.cyrillic.t":
        "The Russian {sym} is your own t — a flat top bar with one stem down "
        "the centre, like the t in top. If your answer had two legs and a "
        "middle point, you picked the m-letter: {sym} stands on one stem.",
    "ru.orth.cyrillic.k":
        "The Russian {sym} is a friendly letter — it sounds like the k in kite "
        "and looks like your K. One detail keeps it honest: the two arms meet "
        "at the middle of the stem, not at the top.",
    "ru.orth.cyrillic.e":
        "The Russian {sym} looks like your e but sounds like the ye in yes — a "
        "y-glide before the vowel. If your answer sounded like the plain e in "
        "bed, you answered the English sound: {sym} always carries the y.",
    "ru.orth.cyrillic.n":
        "The Russian {sym} looks like the Latin H in your alphabet, but it "
        "sounds like the n in no — never like the h in hat. If your answer "
        "used the h sound, you answered the English letter, not this one.",
    "ru.orth.cyrillic.s":
        "The Russian {sym} looks like your c but sounds like the s in sun — "
        "the curve stays open on the right. If your answer closed the curve "
        "into a full oval, you picked a different letter: {sym} never closes.",
    "ru.orth.cyrillic.r":
        "The Russian {sym} looks exactly like the Latin p, but it sounds like "
        "the r in run — never like the p in pen. If your answer used the p "
        "sound, you answered the English letter, not this one.",
    "ru.orth.cyrillic.v":
        "The Russian {sym} looks like the Latin B, but it sounds like the v in "
        "vase — never like the b in bad. If your answer used the b sound, you "
        "answered the English letter, not this one.",
    "ru.orth.cyrillic.u":
        "The Russian {sym} looks like the Latin y, but it sounds like the oo "
        "in moon — never like the y in yes. If your answer used the y sound, "
        "you answered the English letter, not this one.",
    "ru.orth.cyrillic.kh":
        "The Russian {sym} looks like the Latin x, but its sound is scraped "
        "from the throat — like the ch in the German name Bach. If your answer "
        "sounded like the ks in box or the h in hat, you picked an English "
        "sound: {sym} wants the throat.",
    "ru.orth.cyrillic.b":
        "The Russian {sym} sounds like the b in bed. Its shape is the digit 6 "
        "with a flat arm at the top — if you read it as a plain 6 or a Latin "
        "b, you missed the arm that makes it this letter.",
    "ru.orth.cyrillic.p":
        "The Russian {sym} sounds like the p in spin — two legs joined by a "
        "flat top bar, like a gate. If your answer was one stem under a top "
        "arm, you picked the g-letter: {sym} stands on two legs.",
    "ru.orth.cyrillic.d":
        "The Russian {sym} sounds like the d in dog — a box sitting on two "
        "feet that hang below the line. If your answer was the open gate on "
        "two straight legs, you picked the p-letter: {sym}'s box is closed and "
        "rides on feet.",
    "ru.orth.cyrillic.g":
        "The Russian {sym} sounds like the g in go — a top arm with one stem "
        "on the left, like the Greek letter gamma. If your answer stood on two "
        "legs, you picked the p-letter: {sym} has one stem only.",
    "ru.orth.cyrillic.l":
        "The Russian {sym} sounds like the l in love — two legs with the left "
        "one flaring out at the bottom. If your answer stood on two straight "
        "legs under a flat top bar, you picked the gate-letter: {sym}'s left "
        "leg leans out.",
    "ru.orth.cyrillic.z":
        "The Russian {sym} sounds like the z in zoo and looks exactly like the "
        "digit 3 — two curves stacked, open to the left. If your answer was "
        "the letter with arms radiating from a centre stem, you picked the "
        "zh-letter: {sym} is two simple curves, no arms.",
    "ru.orth.cyrillic.zh":
        "The Russian {sym} sounds like the zh in measure — arms radiating from "
        "a centre stem, like a small bug or a six-pointed star. If your answer "
        "was two simple stacked curves, you picked the z-letter: {sym} has "
        "arms on both sides of its centre stem.",
    "ru.orth.cyrillic.i":
        "The Russian {sym} sounds like the ee in see — it looks like an N whose "
        "diagonal climbs from the bottom-left to the top-right instead of "
        "falling. If you read it as a plain N, check the diagonal: {sym}'s "
        "climbs.",
    "ru.orth.cyrillic.y":
        "The Russian {sym} is a vowel with no exact English twin — it sits "
        "between the i in sit and the u in cup. It looks like two shapes "
        "standing together: a small bowl on a left stem next to a plain right "
        "stem. If you answered a letter with only one stem, you dropped half "
        "of {sym}.",
    "ru.orth.cyrillic.short-i":
        "The Russian {sym} sounds like the quick y in yes — it is the "
        "N-shaped vowel wearing a small breve hat. If your answer was the same "
        "letter without the hat, you dropped the mark that makes it {sym}: "
        "the breve is part of the letter, not decoration.",
    "ru.orth.cyrillic.yo":
        "The Russian {sym} sounds like the yo in yoga — it is the e-letter "
        "carrying two dots on top. If your answer was the plain e-letter with "
        "no dots, you dropped the marks that make it {sym}: the two dots are "
        "never optional.",
    "ru.orth.cyrillic.yu":
        "The Russian {sym} sounds like the English word you — a y-glide into "
        "oo. Its shape is a stem with a mid-arm leading into a circle, like an "
        "H whose right leg is an o. If you answered the bare circle-letter, "
        "you dropped the stem and arm: {sym} is not a plain o.",
    "ru.orth.cyrillic.ya":
        "The Russian {sym} sounds like the ya in yard — it looks like a "
        "mirrored r, with the loop flipped to the left side. If you read it as "
        "a plain r with the loop on the right, you missed the mirror: {sym}'s "
        "loop sits on the left.",
    "ru.orth.cyrillic.eh":
        "The Russian {sym} sounds like the e in bed — a curve with a short bar "
        "through the middle, like a mirrored E. If you answered the letter "
        "that sounds like ye, you picked the wrong e: {sym} is the pure e in "
        "bed, with no y-glide.",
    "ru.orth.cyrillic.f":
        "The Russian {sym} sounds like the f in fun — an oval with a vertical "
        "stem running through it and past both ends. If you answered an oval "
        "with no stem, or a stem with no oval, you picked a different letter: "
        "{sym} is both, stem through the middle.",
    "ru.orth.cyrillic.ts":
        "The Russian {sym} sounds like the ts at the end of cats — a u-shaped "
        "body with a small tail hanging from the bottom-right. If you answered "
        "the y-lookalike that sounds like oo, you picked the wrong letter: "
        "{sym} carries the tail, and its sound is ts.",
    "ru.orth.cyrillic.ch":
        "The Russian {sym} sounds like the ch in church — a right-hand stem "
        "with a hook curving in from the upper left. If you answered the "
        "three-stem letter, you picked the sh-letter: {sym} has one stem and "
        "one hook, and the stem runs below the join.",
    "ru.orth.cyrillic.sh":
        "The Russian {sym} sounds like the sh in ship — three upright stems "
        "standing on a common base. If your answer included a tail hanging "
        "from the bottom-right, you added something {sym} does not have: "
        "three stems on a base, no tail.",
    "ru.orth.cyrillic.shch":
        "The Russian {sym} sounds like sh and ch run together — it is the "
        "three-stem sh-letter with a tail hanging from the bottom-right. If "
        "you answered the three-stem letter with no tail, you dropped the mark "
        "that makes it {sym}: the tail is part of the letter.",
    "ru.orth.cyrillic.soft-sign":
        "The soft sign has no sound of its own — it softens the consonant "
        "before it, like the n in new or the t in tune spoken smoothly. It "
        "looks like a b with no tall stem: a stem with a bowl at the "
        "bottom-right and no arm on top. If you tried to give it a sound, "
        "that was the trap: {sym} only changes the consonant next to it.",
    "ru.orth.cyrillic.hard-sign":
        "The hard sign has no sound of its own either — it splits a word into "
        "parts and keeps the consonant before it hard. It looks like a b with "
        "a small arm at the top-left of its stem. If you tried to pronounce "
        "it, that was the trap: {sym} is a separator, not a sound.",
    "ru.orth.cyrillic.stress-mark":
        "This little mark is not a letter — it sits above a vowel to show "
        "which syllable carries the stress. English marks stress by saying "
        "(PRE-sent vs pre-SENT); Russian writes it down. If you tried to read "
        "it as a letter, that was the trap: the accent has no sound of its "
        "own — it points at the vowel it sits on.",
}

# ------------------------------------------------------------------- lexicon
# Templates use {item} = the row's own primary surface, {dN}/{gN} = distractor
# surface (interpolated from the distractor's own row) + gloss label (typed
# English in DISTRACTORS below). Distractor surfaces must be taught at the
# item's unit or earlier (stage rule; audited against the curriculum).
LEX_EXPLANATIONS = {
    # -- greetings (units 000/001) --
    "ru.lex.greetings.zdravstvuyte":
        "{item} is the polite hello you use when you meet someone. It is not "
        "{d1} ({g1}) or {d2} ({g2}): those are tied to a time of day — {item} "
        "is the general greeting for meeting anyone.",
    "ru.lex.greetings.do-svidaniya":
        "{item} is what you say when you leave — literally 'until we see each "
        "other'. It is not {d1} ({g1}): if your pick was a greeting, that "
        "belongs to arriving; {item} belongs to leaving.",
    "ru.lex.greetings.dobroe-utro":
        "{item} is your good morning — the greeting for the morning hours. It "
        "is not {d1} ({g1}) or {d2} ({g2}): the time of day picks the "
        "greeting.",
    "ru.lex.greetings.dobryy-den":
        "{item} is your good day — the greeting from midday through the "
        "afternoon. It is not {d1} ({g1}) or {d2} ({g2}): the time of day "
        "picks the greeting.",
    "ru.lex.greetings.dobryy-vecher":
        "{item} is your good evening — the greeting as day turns to night. It "
        "is not {d1} ({g1}) or {d2} ({g2}): the time of day picks the "
        "greeting.",
    "ru.lex.greetings.spasibo":
        "{item} is your thank you — said when you receive something or help. "
        "It is not {d1} ({g1}): if your pick was a greeting, remember — "
        "{item} belongs to gratitude, not to meeting someone.",
    "ru.lex.greetings.izvinite":
        "{item} is your polite excuse me — for getting attention, passing by, "
        "or a small apology. It is not {d1} ({g1}): both are polite formulas, "
        "but {item} acknowledges a disturbance while {d1} softens a request "
        "or answers thanks.",
    "ru.lex.greetings.pozhaluysta":
        "{item} is your please — it softens a request, and it also answers "
        "{d2} ({g2}). It is not {d1} ({g1}): if your pick was an apology "
        "formula, please belongs on the request side.",
    "ru.lex.greetings.da":
        "{item} is your yes — agreement and affirmation. It is not {d1} "
        "({g1}): the two are opposites, so if your pick said the opposite of "
        "agreement, you answered {d1}.",
    "ru.lex.greetings.net":
        "{item} is your no — disagreement and negation. It is not {d1} "
        "({g1}): the two are opposites, so if your pick was agreement, you "
        "answered {d1}.",
    # -- personal (units 002/003) --
    "ru.lex.personal.ya":
        "{item} is your I — the speaker, pointing at yourself. It is not {d1} "
        "({g1}): if your pick pointed at the other person, remember — {item} "
        "always points back at the one speaking.",
    "ru.lex.personal.ty":
        "{item} is the familiar you — one friend, family member, or someone "
        "you are close to. It is not {d1} ({g1}): if your pick was the polite "
        "or plural form, remember — {item} is for one familiar person.",
    "ru.lex.personal.vy":
        "{item} is the polite or plural you — for strangers, elders, or more "
        "than one person. It is not {d1} ({g1}): if your pick was the "
        "familiar form, remember — {item} keeps a respectful distance or "
        "addresses many.",
    "ru.lex.personal.on":
        "{item} is your he — for a male person already named or understood. "
        "It is not {d1} ({g1}): if your pick pointed at a female, remember — "
        "{item} is the male one.",
    "ru.lex.personal.ona":
        "{item} is your she — for a female person already named or "
        "understood. It is not {d1} ({g1}): if your pick pointed at a male, "
        "remember — {item} is the female one.",
    "ru.lex.personal.imya":
        "{item} is the word for name itself — the category, not an example. "
        "It is not {d1} ({g1}) or {d2} ({g2}): if your pick was a name, "
        "remember — those are examples; {item} is the word that labels them.",
    "ru.lex.personal.anna":
        "{item} is a common Russian given name for women. It is not {d1} "
        "({g1}): if your pick was the male name, remember — {item} is the "
        "female one.",
    "ru.lex.personal.ivan":
        "{item} is a classic Russian given name for men — the default John of "
        "Russian stories. It is not {d1} ({g1}): if your pick was the female "
        "name, remember — {item} is the male one.",
    "ru.lex.personal.kak-vas-zovut":
        "{item} is the polite question 'what is your name?' — literally 'how "
        "are you calling you'. It is not {d1} ({g1}): if your pick was the "
        "answer half, remember — this one asks; {d1} replies.",
    "ru.lex.personal.menya-zovut":
        "{item} is how you introduce yourself — literally 'they call me', and "
        "your name follows. It is not {d1} ({g1}): if your pick was the "
        "question, remember — {item} is the answer half.",
    # -- classroom (units 004/005) --
    "ru.lex.classroom.bukva":
        "{item} is a letter — one symbol of the alphabet. It is not {d1} "
        "({g1}): if your pick was the bigger unit, remember — {item} is what "
        "{d1} is built from.",
    "ru.lex.classroom.chitayte":
        "{item} is the polite or plural command 'read' — what a teacher says "
        "to a group. It is not {d1} ({g1}): if your pick was the other hand "
        "action, remember — {item} is for the eyes, {d1} is for the pen.",
    "ru.lex.classroom.pishite":
        "{item} is the polite or plural command 'write' — the pen action in "
        "class. It is not {d1} ({g1}): if your pick was the eyes action, "
        "remember — {item} is for the pen, {d1} is for reading.",
    "ru.lex.classroom.slovo":
        "{item} is a word — the unit that letters build. It is not {d1} "
        "({g1}): if your pick was the smaller unit, remember — {item} is what "
        "letters are.",
    "ru.lex.classroom.vyberite":
        "{item} is the polite or plural command 'choose, select' — like "
        "picking the right answer. It is not {d1} ({g1}): both are classroom "
        "commands, but {item} asks for a pick and {d1} asks for writing.",
    "ru.lex.classroom.povtorite":
        "{item} is the polite or plural command 'repeat' — say or do it "
        "again. It is not {d1} ({g1}): if your pick was the short everyday "
        "phrase, remember — {item} is the full polite command; {d1} is the "
        "casual 'again'.",
    "ru.lex.classroom.obyasnite":
        "{item} is the polite request 'explain' — the follow-up when {d2} "
        "({g2}) is not enough. It is not {d1} ({g1}): if your pick was the "
        "general help request, remember — {item} asks specifically for an "
        "explanation.",
    "ru.lex.classroom.pomogite":
        "{item} is the polite or plural request 'help' — the general one. It "
        "is not {d1} ({g1}): if your pick was the explanation request, "
        "remember — {item} is for any help, {d1} is only for explanation.",
    "ru.lex.classroom.ne-ponimayu":
        "{item} is your fixed 'I do not understand' — the admission that "
        "opens a clarification. It is not {d1} ({g1}): if your pick was the "
        "request, remember — {item} is the admission; {d1} is what you ask "
        "next.",
    "ru.lex.classroom.eshchyo-raz":
        "{item} is the short everyday 'once more, again'. It is not {d1} "
        "({g1}): if your pick was the formal command, remember — {item} is "
        "the casual phrase, {d1} is the polite classroom command.",
    # -- everyday (units 006/007) --
    "ru.lex.everyday.dom":
        "{item} is a house or home — the building you live in. It is not {d1} "
        "({g1}) or {d2} ({g2}): those are things inside; {item} is the "
        "building around them.",
    "ru.lex.everyday.eto":
        "{item} is the little pointer word — 'this is / that is'. It is not "
        "the thing itself: if your pick named an object ({d1}, {d2}), "
        "remember — {item} points at it.",
    "ru.lex.everyday.kniga":
        "{item} is a book — the thing you read. It is not the pen you write "
        "with: if your pick was a writing tool, remember — {item} is read, "
        "not written with.",
    "ru.lex.everyday.mama":
        "{item} is your mom — the family word that sounds alike in many "
        "languages, so the sound is already familiar. It is not {d1} ({g1}) "
        "or {d2} ({g2}): those are things and places — {item} is a person, "
        "your mother.",
    "ru.lex.everyday.papa":
        "{item} is your dad — the everyday family word. It is not {d1} "
        "({g1}): if your pick was the mother, remember — {item} is the "
        "father.",
    "ru.lex.everyday.drug":
        "{item} is your friend — specifically a male friend. It is not {d1} "
        "({g1}): if your pick was the female form, remember — {item} is the "
        "male one.",
    "ru.lex.everyday.podruga":
        "{item} is your female friend — the feminine twin of the male-friend "
        "word. It is not {d1} ({g1}): if your pick was the male form, "
        "remember — {item} is the female one.",
    "ru.lex.everyday.ruchka":
        "{item} is a pen — the tool you write with. It is not {d1} ({g1}): if "
        "your pick was the reading thing, remember — {item} writes, {d1} is "
        "read.",
    "ru.lex.everyday.stol":
        "{item} is your table — the flat surface on legs that you eat or work "
        "on. It is not {d1} ({g1}): {d1} is the building around the table, "
        "and {item} is furniture inside it.",
    "ru.lex.everyday.stul":
        "{item} is your chair — the seat you sit on. It is not {d1} ({g1}): "
        "if your pick was the flat surface, remember — {item} holds you, {d1} "
        "holds things.",
    # -- numbers (units 008/009) --
    "ru.lex.numbers-time.nol":
        "{item} is zero — the 0 that means none; counting starts after it. It "
        "is not {d1} ({g1}): if your pick was the first count, remember — "
        "{item} is the absence of count.",
    "ru.lex.numbers-time.odin":
        "{item} is one — the first number, the start of counting. It is not "
        "{d1} ({g1}): if your pick was the next step, remember — {item} is "
        "the single start.",
    "ru.lex.numbers-time.dva":
        "{item} is two — the count after {d2} ({g2}). It is not {d1} ({g1}): "
        "if your pick was the next count, remember — {item} is 2.",
    "ru.lex.numbers-time.tri":
        "{item} is three — the count after {d2} ({g2}). It is not {d1} "
        "({g1}): if your pick was the next count, remember — {item} is 3.",
    "ru.lex.numbers-time.chetyre":
        "{item} is four — the number after three. It is not {d1} ({g1}): if "
        "your pick was the count before, remember — {item} is 4, not 3.",
    "ru.lex.numbers-time.pyat":
        "{item} is five — the count after four, and the number of fingers on "
        "one hand. It is not {d1} ({g1}): if your pick was the next count, "
        "remember — {item} is 5.",
    "ru.lex.numbers-time.shest":
        "{item} is six — the count after five. It is not {d1} ({g1}): if "
        "your pick was the next count, remember — {item} is 6.",
    "ru.lex.numbers-time.sem":
        "{item} is seven — the count after six, like the days of the week. It "
        "is not {d1} ({g1}): if your pick was the next count, remember — "
        "{item} is 7.",
    "ru.lex.numbers-time.vosem":
        "{item} is eight — the count after seven. It is not {d1} ({g1}): if "
        "your pick was the next count, remember — {item} is 8.",
    "ru.lex.numbers-time.devyat":
        "{item} is nine — the last single-digit number, after eight. It is "
        "not {d1} ({g1}): if your pick was the count before, remember — "
        "{item} is 9.",
}

# Distractor lists: item id -> [(distractor id, English gloss label), ...]
# Gloss labels are typed English (byte-safe). Distractor SURFACES come from
# the pack rows at apply time. Order in the list = order of {d1},{d2},{d3}.
DISTRACTORS = {
    "ru.lex.greetings.zdravstvuyte": [
        ("ru.lex.greetings.dobroe-utro", "good morning"),
        ("ru.lex.greetings.dobryy-den", "good day"),
    ],
    "ru.lex.greetings.do-svidaniya": [
        ("ru.lex.greetings.zdravstvuyte", "hello"),
    ],
    "ru.lex.greetings.dobroe-utro": [
        ("ru.lex.greetings.dobryy-den", "good day"),
        ("ru.lex.greetings.dobryy-vecher", "good evening"),
    ],
    "ru.lex.greetings.dobryy-den": [
        ("ru.lex.greetings.dobroe-utro", "good morning"),
        ("ru.lex.greetings.dobryy-vecher", "good evening"),
    ],
    "ru.lex.greetings.dobryy-vecher": [
        ("ru.lex.greetings.dobroe-utro", "good morning"),
        ("ru.lex.greetings.dobryy-den", "good day"),
    ],
    "ru.lex.greetings.spasibo": [
        ("ru.lex.greetings.zdravstvuyte", "hello"),
    ],
    "ru.lex.greetings.izvinite": [
        ("ru.lex.greetings.pozhaluysta", "please / you're welcome"),
    ],
    "ru.lex.greetings.pozhaluysta": [
        ("ru.lex.greetings.izvinite", "excuse me"),
        ("ru.lex.greetings.spasibo", "thank you"),
    ],
    "ru.lex.greetings.da": [
        ("ru.lex.greetings.net", "no"),
    ],
    "ru.lex.greetings.net": [
        ("ru.lex.greetings.da", "yes"),
    ],
    "ru.lex.personal.ya": [
        ("ru.lex.personal.ty", "you, one familiar person"),
    ],
    "ru.lex.personal.ty": [
        ("ru.lex.personal.vy", "the polite or plural you"),
    ],
    "ru.lex.personal.vy": [
        ("ru.lex.personal.ty", "the familiar you"),
    ],
    "ru.lex.personal.on": [
        ("ru.lex.personal.ona", "she"),
    ],
    "ru.lex.personal.ona": [
        ("ru.lex.personal.on", "he"),
    ],
    "ru.lex.personal.imya": [
        ("ru.lex.personal.anna", "Anna"),
        ("ru.lex.personal.ivan", "Ivan"),
    ],
    "ru.lex.personal.anna": [
        ("ru.lex.personal.ivan", "Ivan"),
    ],
    "ru.lex.personal.ivan": [
        ("ru.lex.personal.anna", "Anna"),
    ],
    "ru.lex.personal.kak-vas-zovut": [
        ("ru.lex.personal.menya-zovut", "my name is"),
    ],
    "ru.lex.personal.menya-zovut": [
        ("ru.lex.personal.kak-vas-zovut", "what is your name?"),
    ],
    "ru.lex.classroom.bukva": [
        ("ru.lex.classroom.slovo", "word"),
    ],
    "ru.lex.classroom.chitayte": [
        ("ru.lex.classroom.pishite", "write"),
    ],
    "ru.lex.classroom.pishite": [
        ("ru.lex.classroom.chitayte", "read"),
    ],
    "ru.lex.classroom.slovo": [
        ("ru.lex.classroom.bukva", "letter"),
    ],
    "ru.lex.classroom.vyberite": [
        ("ru.lex.classroom.pishite", "write"),
    ],
    "ru.lex.classroom.povtorite": [
        ("ru.lex.classroom.eshchyo-raz", "once more"),
    ],
    "ru.lex.classroom.obyasnite": [
        ("ru.lex.classroom.pomogite", "help"),
        ("ru.lex.classroom.ne-ponimayu", "I do not understand"),
    ],
    "ru.lex.classroom.pomogite": [
        ("ru.lex.classroom.obyasnite", "explain"),
    ],
    "ru.lex.classroom.ne-ponimayu": [
        ("ru.lex.classroom.obyasnite", "explain"),
    ],
    "ru.lex.classroom.eshchyo-raz": [
        ("ru.lex.classroom.povtorite", "repeat"),
    ],
    "ru.lex.everyday.dom": [
        ("ru.lex.everyday.stol", "table"),
        ("ru.lex.everyday.kniga", "book"),
    ],
    "ru.lex.everyday.eto": [
        ("ru.lex.everyday.dom", "house"),
        ("ru.lex.everyday.kniga", "book"),
    ],
    "ru.lex.everyday.kniga": [],
    "ru.lex.everyday.mama": [
        ("ru.lex.everyday.stol", "table"),
        ("ru.lex.everyday.dom", "house"),
    ],
    "ru.lex.everyday.papa": [
        ("ru.lex.everyday.mama", "mom"),
    ],
    "ru.lex.everyday.drug": [
        ("ru.lex.everyday.podruga", "female friend"),
    ],
    "ru.lex.everyday.podruga": [
        ("ru.lex.everyday.drug", "male friend"),
    ],
    "ru.lex.everyday.ruchka": [
        ("ru.lex.everyday.kniga", "book"),
    ],
    "ru.lex.everyday.stol": [
        ("ru.lex.everyday.dom", "house"),
    ],
    "ru.lex.everyday.stul": [
        ("ru.lex.everyday.stol", "table"),
    ],
    "ru.lex.numbers-time.nol": [
        ("ru.lex.numbers-time.odin", "one"),
    ],
    "ru.lex.numbers-time.odin": [
        ("ru.lex.numbers-time.dva", "two"),
    ],
    "ru.lex.numbers-time.dva": [
        ("ru.lex.numbers-time.tri", "three"),
        ("ru.lex.numbers-time.odin", "one"),
    ],
    "ru.lex.numbers-time.tri": [
        ("ru.lex.numbers-time.chetyre", "four"),
        ("ru.lex.numbers-time.dva", "two"),
    ],
    "ru.lex.numbers-time.chetyre": [
        ("ru.lex.numbers-time.tri", "three"),
    ],
    "ru.lex.numbers-time.pyat": [
        ("ru.lex.numbers-time.shest", "six"),
    ],
    "ru.lex.numbers-time.shest": [
        ("ru.lex.numbers-time.sem", "seven"),
    ],
    "ru.lex.numbers-time.sem": [
        ("ru.lex.numbers-time.vosem", "eight"),
    ],
    "ru.lex.numbers-time.vosem": [
        ("ru.lex.numbers-time.devyat", "nine"),
    ],
    "ru.lex.numbers-time.devyat": [
        ("ru.lex.numbers-time.vosem", "eight"),
    ],
}


def primary_surface(row):
    forms = row.get("forms") or []
    for f in forms:
        if f.get("is_primary"):
            return f["text"]
    return forms[0]["text"] if forms else row.get("surface", "")


def insert_after(row, anchor_key, key, value):
    """Return a new dict with `key` inserted right after `anchor_key`."""
    out = {}
    inserted = False
    for k, v in row.items():
        out[k] = v
        if k == anchor_key and not inserted:
            out[key] = value
            inserted = True
    if not inserted:
        out[key] = value
    return out


def main():
    dry = "--dry-run" in sys.argv
    touched = {"ortho": 0, "lex": 0}
    lex_rows = {}  # id -> row (for distractor surface lookup, all shards)
    for shard, path in LEX_SHARDS.items():
        for line in open(path, encoding="utf-8"):
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            lex_rows[r["id"]] = r

    # ---- orthography shard ----
    lines = open(ORTHO, encoding="utf-8").read().splitlines()
    out_lines = []
    for line in lines:
        if not line.strip():
            out_lines.append(line)
            continue
        row = json.loads(line)
        rid = row["id"]
        if rid in ORTHO_EXPLANATIONS:
            expl = ORTHO_EXPLANATIONS[rid].format(sym=row["symbol"])
            new = insert_after(row, "mnemonic", "explanation", expl)
            out_lines.append(json.dumps(new, ensure_ascii=False))
            touched["ortho"] += 1
        else:
            out_lines.append(line)  # byte-identical passthrough
    if not dry:
        with open(ORTHO, "w", encoding="utf-8") as f:
            f.write("\n".join(out_lines) + "\n")

    # ---- lexicon shards ----
    for shard, path in LEX_SHARDS.items():
        lines = open(path, encoding="utf-8").read().splitlines()
        out_lines = []
        for line in lines:
            if not line.strip():
                out_lines.append(line)
                continue
            row = json.loads(line)
            rid = row["id"]
            if rid in LEX_EXPLANATIONS:
                template = LEX_EXPLANATIONS[rid]
                d_list = DISTRACTORS.get(rid, [])
                vals = {"item": primary_surface(row)}
                for i, (d_id, g_label) in enumerate(d_list, start=1):
                    vals[f"d{i}"] = primary_surface(lex_rows[d_id])
                    vals[f"g{i}"] = g_label

                class _D(dict):
                    def __missing__(self, k):
                        raise KeyError(f"unknown placeholder {{{k}}}")
                expl = template.format_map(_D(vals))
                new = insert_after(row, "glosses", "explanation", expl)
                out_lines.append(json.dumps(new, ensure_ascii=False))
                touched["lex"] += 1
            else:
                out_lines.append(line)  # byte-identical passthrough
        if not dry:
            with open(path, "w", encoding="utf-8") as f:
                f.write("\n".join(out_lines) + "\n")

    print(f"touched: ortho={touched['ortho']} lex={touched['lex']} "
          f"(templates: ortho={len(ORTHO_EXPLANATIONS)} lex={len(LEX_EXPLANATIONS)})")
    expected_ortho = len(ORTHO_EXPLANATIONS)
    expected_lex = len(LEX_EXPLANATIONS)
    assert touched["ortho"] == expected_ortho, "ortho row count mismatch"
    assert touched["lex"] == expected_lex, "lex row count mismatch"
    if dry:
        print("DRY RUN — no files written")


if __name__ == "__main__":
    main()