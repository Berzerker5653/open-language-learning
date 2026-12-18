# Stage-rule audit — CONTENT-SUPPLY-EXPLANATIONS-001

Batch: 34 orthography rows (full Cyrillic set) + 50 lexicon rows (complete on-ramp window, units 000-009).

## Method

1. **Cyrillic containment (check A, programmatic):** every Cyrillic token in an explanation must be a substring of the item's own surface/symbol (orthography) or of the item/distractor surfaces (lexicon). Sibling letters are referenced by English description only — at alphabet stage the learner cannot read them, and the owner's rule forbids target-language reference words at that stage.

2. **Distractor stage rule (check B, programmatic):** a lexicon explanation may name a distractor only if that distractor is taught at the item's own curriculum unit or earlier. First-teaching units computed from `languages/ru-RU/curriculum/units/*.yaml`.

3. **Length (check C, programmatic):** 1-3 sentences per contract ("feedback, not a lecture").

4. **Sound anchors (check D, manual review, recorded below):** every orthography explanation anchors the sound in an English word or name. No validator can distinguish an English anchor from a Russian one (PACK-SPEC-EXPLAIN-001 decision 3), so the anchors are recorded per item for review.

## Result: PASS (84 rows audited, 0 errors)

## Orthography rows — sound anchors (check D)

| item | symbol | English sound anchor(s) |
|---|---|---|
| ru.orth.cyrillic.a | а | a in father |
| ru.orth.cyrillic.o | о | o in more |
| ru.orth.cyrillic.m | м | m in man / Latin M |
| ru.orth.cyrillic.t | т | t in top / Latin T |
| ru.orth.cyrillic.k | к | k in kite / Latin K |
| ru.orth.cyrillic.e | е | ye in yes (vs plain e in bed) |
| ru.orth.cyrillic.n | н | n in no (vs h in hat) |
| ru.orth.cyrillic.s | с | s in sun |
| ru.orth.cyrillic.r | р | r in run (vs p in pen) |
| ru.orth.cyrillic.v | в | v in vase (vs b in bad) |
| ru.orth.cyrillic.u | у | oo in moon (vs y in yes) |
| ru.orth.cyrillic.kh | х | ch in Bach (German) |
| ru.orth.cyrillic.b | б | b in bed / digit 6 + hat |
| ru.orth.cyrillic.p | п | p in spin / gate |
| ru.orth.cyrillic.d | д | d in dog / box on feet |
| ru.orth.cyrillic.g | г | g in go / Greek gamma |
| ru.orth.cyrillic.l | л | l in love / flared left leg |
| ru.orth.cyrillic.z | з | z in zoo / digit 3 |
| ru.orth.cyrillic.zh | ж | zh in measure / six-pointed star |
| ru.orth.cyrillic.i | и | ee in see / N with climbing diagonal |
| ru.orth.cyrillic.y | ы | between i in sit and u in cup |
| ru.orth.cyrillic.short-i | й | quick y in yes / breve hat |
| ru.orth.cyrillic.yo | ё | yo in yoga / e-letter + two dots |
| ru.orth.cyrillic.yu | ю | English word you / H with o leg |
| ru.orth.cyrillic.ya | я | ya in yard / mirrored r |
| ru.orth.cyrillic.eh | э | e in bed / mirrored E |
| ru.orth.cyrillic.f | ф | f in fun / oval + stem |
| ru.orth.cyrillic.ts | ц | ts at end of cats / u + tail |
| ru.orth.cyrillic.ch | ч | ch in church / stem + hook |
| ru.orth.cyrillic.sh | ш | sh in ship / three stems + base |
| ru.orth.cyrillic.shch | щ | sh + ch run together / sh + tail |
| ru.orth.cyrillic.soft-sign | ь | n in new, t in tune (softening) |
| ru.orth.cyrillic.hard-sign | ъ | separator (no sound) |
| ru.orth.cyrillic.stress-mark | ́ | PRE-sent vs pre-SENT |

## Lexicon rows — distractor stage check (check B)

| item | unit | distractors (unit) |
|---|---|---|
| ru.lex.greetings.zdravstvuyte | 000 | dobroe-utro (000), dobryy-den (000) |
| ru.lex.greetings.dobroe-utro | 000 | dobryy-den (000), dobryy-vecher (000) |
| ru.lex.greetings.dobryy-den | 000 | dobroe-utro (000), dobryy-vecher (000) |
| ru.lex.greetings.dobryy-vecher | 000 | dobroe-utro (000), dobryy-den (000) |
| ru.lex.greetings.spasibo | 000 | zdravstvuyte (000) |
| ru.lex.greetings.do-svidaniya | 001 | zdravstvuyte (000) |
| ru.lex.greetings.pozhaluysta | 001 | izvinite (001), spasibo (000) |
| ru.lex.greetings.izvinite | 001 | pozhaluysta (001) |
| ru.lex.greetings.da | 001 | net (001) |
| ru.lex.greetings.net | 001 | da (001) |
| ru.lex.personal.ya | 002 | ty (002) |
| ru.lex.personal.ty | 002 | vy (002) |
| ru.lex.personal.vy | 002 | ty (002) |
| ru.lex.personal.on | 002 | ona (002) |
| ru.lex.personal.ona | 002 | on (002) |
| ru.lex.personal.anna | 003 | ivan (003) |
| ru.lex.personal.ivan | 003 | anna (003) |
| ru.lex.personal.imya | 003 | anna (003), ivan (003) |
| ru.lex.personal.menya-zovut | 003 | kak-vas-zovut (003) |
| ru.lex.personal.kak-vas-zovut | 003 | menya-zovut (003) |
| ru.lex.classroom.chitayte | 004 | pishite (004) |
| ru.lex.classroom.pishite | 004 | chitayte (004) |
| ru.lex.classroom.vyberite | 004 | pishite (004) |
| ru.lex.classroom.slovo | 004 | bukva (004) |
| ru.lex.classroom.bukva | 004 | slovo (004) |
| ru.lex.classroom.povtorite | 005 | eshchyo-raz (005) |
| ru.lex.classroom.ne-ponimayu | 005 | obyasnite (005) |
| ru.lex.classroom.obyasnite | 005 | pomogite (005), ne-ponimayu (005) |
| ru.lex.classroom.pomogite | 005 | obyasnite (005) |
| ru.lex.classroom.eshchyo-raz | 005 | povtorite (005) |
| ru.lex.everyday.eto | 006 | dom (006), kniga (006) |
| ru.lex.everyday.dom | 006 | stol (006), kniga (006) |
| ru.lex.everyday.stol | 006 | dom (006) |
| ru.lex.everyday.kniga | 006 | — |
| ru.lex.everyday.mama | 006 | stol (006), dom (006) |
| ru.lex.everyday.papa | 007 | mama (006) |
| ru.lex.everyday.drug | 007 | podruga (007) |
| ru.lex.everyday.podruga | 007 | drug (007) |
| ru.lex.everyday.ruchka | 007 | kniga (006) |
| ru.lex.everyday.stul | 007 | stol (006) |
| ru.lex.numbers-time.nol | 008 | odin (008) |
| ru.lex.numbers-time.odin | 008 | dva (008) |
| ru.lex.numbers-time.dva | 008 | tri (008), odin (008) |
| ru.lex.numbers-time.tri | 008 | chetyre (008), dva (008) |
| ru.lex.numbers-time.chetyre | 008 | tri (008) |
| ru.lex.numbers-time.pyat | 009 | shest (009) |
| ru.lex.numbers-time.shest | 009 | sem (009) |
| ru.lex.numbers-time.sem | 009 | vosem (009) |
| ru.lex.numbers-time.vosem | 009 | devyat (009) |
| ru.lex.numbers-time.devyat | 009 | vosem (009) |

## Verdict

PASS — all 84 explanations satisfy the stage rule: English-anchored sounds at alphabet stage, no untaught-word references, distractors named only from the item's own or earlier units, 1-3 sentences each.
