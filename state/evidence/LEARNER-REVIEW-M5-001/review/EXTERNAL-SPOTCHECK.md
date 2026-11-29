# M5 controller external spot-check log (M4-D-012 rule) — 2026-11-29

Every RU fresh-lane stress/word fix claim was checked BEFORE the ledger against
(a) the vendored Zalizniak table, (b) a served-string grep over the days 121-150
raw sim logs, (c) external dictionaries. Results per claim:

## Table check — FAILS GLOBALLY (defect)

`scripts/data/ru-stress-paradigm.json.gz` `positions` are NOT 1-based stress
placements: `вода → [[4]]` (word has 2 vowels), `дом → [[2]]`, `хлеб → [[3]]`.
The run-1 recipe validation pair (вода[[4]]/город[[2]]) does not actually hold
(город=[[2]] coincides with its 2nd vowel only). The earlier M5 table-bug
suspicion (запчасть [[6]]) is now confirmed at table level. The table must not
be used for stress adjudication until rebuilt.

## Served grep (days 121-150, state/evidence/LEARNER-REVIEW-M5-001/sim/raw)

All flagged forms confirmed served. Surfaces: lesson_plan only (a few
practice_plan / practice_task / practice_submit mentions of the preposition and
greeting items). ZERO audio-bearing response nodes; zero overlap with
`sim/asr-ids-ru.txt` — no pack audio carries any flagged token.

## External dictionary spot-checks (primary/authoritative sources)

| item | served form | claim | external evidence | verdict |
|---|---|---|---|---|
| 46/47 | Добро́ (пожа́ловать) | stress first syllable | Зализняк/gramota `до́бро`; ru.wikt `пожа́ловать` | VALID |
| 504 | тяжелее́ | comparative stress | 2021 Orthography Rules §19; rus-gos.spbu dict: `тяжелéе` (устар. тяже́ле) | VALID (lane's suggested form text was imprecise; norm = тяжеле́е) |
| 793 | трина́дцать | tri- first | dicts `три́надцать` | VALID |
| 847 | выходны́е | fix to вы́ходные | gramota meta: `выходно́й/выходны́е` | FALSE POSITIVE (served correct) |
| 1060 | ко́нчиться | fix to кончи́ться | gramota meta `ко́нчиться`; ru.wikt transcription `[ˈkonʲt͡ɕɪt͡sə]` | FALSE POSITIVE (served correct) |
| 1066 | обе́д | о́бед | Зализняк + ru.wikt `о́бед` | VALID |
| 1101/1123 | в ку́хне | preposition | idiom `на ку́хне` | VALID (preposition, not stress) |
| 1113 | федера́нт claimed | typo claim | served string is `официа́нт` (correct) | FALSE POSITIVE (lane mis-transcription) |
| 1131 | плате́ж | ё required | Академос/МАС `платёж` | VALID (ё spelling) |
| 1137 | сче́т | ё required | Академос/МАС `счёт` | VALID (ё spelling) |
| 1177 | выхо́дные | fix to вы́ходные | literary norm `выходны́е` (gramota) | FALSE POSITIVE (served correct) |
| 1204 | нали́чные | fix to на́личные | dicts `нали́чные` | FALSE POSITIVE (lane fix wrong) |
| 1206 | обслу́живать | fix to обслужива́ть | only openrussian (obslú-zhivat) supports table; Zaliznyak-table [[5]]; no decisive 2nd source | OPEN (low-confidence, not acted) |
| 1211 | прие́мная | ё | `приёмная` standard external (ё, stress ё) | VALID (ё spelling) |
| 1228 | опла́чивать | fix to оплачи́вать | gramota/orth dicts `опла́чивать` | FALSE POSITIVE (served correct) |
| 674 | Хорошее утро | calque | greeting norm `Доброе утро` | VALID (naturalness) |
| 48 | но | conjunction | naturalness | VALID (not stress) |
| 295-306 | sound-name lines | "too trivial" | rubric: lesson_plan label lines judged on wording only | ANNOTATION-ONLY (12 claims, no content action) |

RU lane fix FP rate this pass: 6/31 false positives + 12 annotation-only
misclassifications = 18/31 (58%) not actionable as stated; only 12/31 valid
after adjudication. (M4 lane FP was 8/16.) JA claims required no stress
adjudication; the 9 JA fix claims pass the grammar-collocation check.
