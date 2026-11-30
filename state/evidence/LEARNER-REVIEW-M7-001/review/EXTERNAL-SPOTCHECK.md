# Controller adjudication of pass-2 raw fix verdicts — LEARNER-REVIEW-M7-001 (days 181-210)

Rule M4-D-012 as hardened by M5-D-007/M6: no lane claim enters the ledger until
verified against the RAW served bytes (chunks = extracted verbatim from the
sim raw logs) + an external dictionary (Zalizniak-2010 vendored paradigm table
`scripts/data/ru-stress-paradigm.json.gz` as corroboration, ru.wiktionary raw
pages, jmdict-3.6.2 `tmp/jmdict/`) + pack source-row greps. Table alone is
never adjudication; the lane FP guard (quote raw verbatim) is now enforced
against the lane: claims quoting text that contradicts the chunk bytes are FP.

## RU table (21 raw claims)

| claim | verdict | evidence |
|---|---|---|
| ru-003#63 `Ко́фе горя́чий…` gender | **VALID (defect) — lane FIX WRONG** | ru.wiktionary raw: `кофе` = «мужской род» (Zarva orthoepic dict cited). Gender agreement claim REJECTED. The sentence's real defect: `хо́лодное` violates the table (`холодное` [[4]] -> `холо́дное`). New ledger row. |
| ru-016#379 `проры́в` | **FP** | Table: `прорыв` [[5]] = served placement. Norm-correct. |
| ru-016#380 `просы́паться` | **FP** | Table: `просыпаться` [[5],[7]] dual; served = attested. |
| ru-018#415 `Ябло́ко` | VALID (defect) | Table `яблоко` [[1]] vs served 4 -> `я́блоко`. (lane quote mangled `па́хло`) |
| ru-032#752 `впеча́тления` | **FP** | Table: `впечатления` [[5]] = served (plural of впечатле́ние). M6 already ruled -тле́- class; lane inverted it. |
| ru-038#891 `го́стья` | VALID (as гостья) — lane FIX WRONG | Table: `гостья` [[2]] attests the surface. Defect = WRONG LEXEME (taught гость 'guest'; гостья 'guest-f.' is not a valid гость form). Lane's `го́сти` suggestion is the plain plural — not the fix. |
| ru-040#949 `Мы завтрака́ем в ку́хне.` | VALID (defect) | M5-D-004 class repeat, already a FIX-M3-CONTENT-RU-002 addendum row; re-served d194 (2 days). |
| ru-044#1038 `быстре́е` | **FP** | Table has no `быстрее`; comparative class UNVERIFIED per gate posture; `быстре́е` is the dictionary comparative form (Zalizniak быстре́е); the lane's бы́стрее is a non-form. |
| ru-055#1316 `слаще́` | **FP** | Table: `слаще` [[3]] = served placement (also an M5 queue token, R-7 unjudged — no new defect claim). |
| ru-055#1319 `пи́ем` | VALID (defect) | `пить` 1pl present = пьём; `пи́ем` unattested. New ledger row. |
| ru-058#1370 `и́на́че` | VALID (defect) | Dual-accent dictionary headword token served verbatim as a lesson item. (The sentence `Вечеро́м` in ru-055#1319's lesson is ALSO a table violation, `ве́чером` [[2]] — lane missed; controller-found ledger row.) |
| ru-059#1405 `еще́` | VALID (defect) — lane FIX WRONG | ru.wiktionary lists `ещо` as an OLDER variant; modern norm е́щё. Fix = `е́щё`; lane suggestion `ещо́` matches nothing. |
| ru-059#1406 `за́висит` | VALID (defect) | Lemma `зависеть` [[4]] -> зависи́т. |
| ru-059#1411 `нали́чные` | **FP** | Table: `наличные` [[4]] = served. |
| ru-061#1458 `полка` / 1464 `поэтому` | reclassified **known-limit** | marked/unmarked pair inconsistency = D-013 owner-intent class; lane filed as fix contrary to the rubric calibration. |
| ru-063#1503 `по́может` | VALID (defect) | Lemma `помочь` [[2]]/[[4]] placement classes; served 2 on the wrong о (помо́жет). |
| ru-063#1504 `поме́шает` | VALID (defect) | Lemma `мешать` [[4]] -> помеша́ет. |
| ru-068#1621 `пропо́рция` | **FP** | Table: `пропорция` [[5]] = served (lane's про́порция is the non-attested placement). |

## JA table (15 raw claims)

| claim | verdict | evidence |
|---|---|---|
| ja-004#81 `こののうほうしょは…` / ja-007#149 `のうほうしょ` | **FP** | Pack row `ja.lex.admin2.nauhousho` = のうほうしょ/納付書 'payment slip'; jmdict: のうふしょ is the standard reading and のうほうしょ is a variant; surface is not a non-word. |
| ja-006#136/137 `とうきょとどけ`(+sentence) | **FP** | `ja.lex.admin.jushou-todoke` = とうきょとどけ/転居届; jmdict てんきょとどけ 転居届 attested (compound reading ok). |
| ja-008#172 `ほけんじょう` | VALID (defect) | `ja.lex.admin.hoken-jo` glosses 'insurance certificate' = 保険証 = ほけん**しょう** (jmdict). The surfaceほけんじょう is a real word, 保健所 'public health center' (jmdict) — wrong-lexeme row (same class as доро́гой). M6 already logged the row; re-served d181. |
| ja-011#264 `ちょ` / ja-012#282 `りゃ` | **known-limit** | Served as drill symbols of `ja.orth.hira.cho` / `ja.orth.hira.rya` (small-ya kana drills, status review-needed). Content-plan artifact class; NOT the same as M5 `ぎゃ` (a lexicon-surface practice item). |
| ja-018#418 `てんぽ` | **FP (M6 premise re-adjudicated)** | jmdict: てんぽ = 店舗 'shop; store' (common). `ja.lex.city.tenpo` = てんぽ/店舗 'shop' — norm-correct as shipped. M6's `てんぽ` row is now REJECTED (evidence: this row + jmdict). NOTE: FIX-M6-CONTENT-JA-001 carries it; that card's row must be retired. |
| ja-024#566 `______に十分钟…` | DEFECT CONFIRMED | `ja.sent.a2.*` rows still carry 分钟 (Chinese) — FIX-M6-CONTENT-JA-001 still ready/unshipped; served 2 days (exposure, not new). |
| ja-025#599 `やまからでんわ…` | **FP** | Raw bytes: served item is `やまだからでんわがありました。` (= pack `ja.sent.a2.phone.call-was-from`, reading やまだ…). The lane quoted a string that does not exist in the raw logs — quote-contradicts-bytes class, 2nd instance in a row. |
| ja-033#775/790, ja-034#802 `たいく`(+sentences) | **FP (gloss sub-issue -> known-limit)** | jmdict: たいく = 体育 'physical education; PE' — the reading is valid. `ja.lex.body.taiku` glosses it 'exercise' (non-standard gloss). Lane's 'not a Japanese word' claim false. |
| ja-034#807 `かふく` | VALID (defect) | `ja.lex.body.fukkyuu` = かふく/回復 'recovery (from illness)'. jmdict: 回復 = かいふく; かふく = 下腹 'lower abdomen'. Reading/form mismatch (wrong-reading row). NEW defect. |
| ja-039#917 `えいかんで…` | DEFECT CONFIRMED (carry) | `ja.sent.movie-cinema` text/reading `えいかんで` — 映画館 = えいがかん (jmdict). M6 row; re-served d199 (exposure, not new). |
| ja-043#1023 `たいむの まっち…` | DEFECT CONFIRMED (carry) | `ja.sent.team-match` + `ja.lex.ent.taimu` 'team' — team = ちーむ (jmdict 隊務 = military duty only). M6 row; re-served d202 (exposure). |
| ja-045#1071 `つうちょう` | **FP** | `ja.lex.admin.tsuuka-chou` = つうちょう/通帳 'bankbook'; jmdict つうちょう 通帳 attested. |

## Tally

36 raw claims -> **VALID defect claims: 10** (ru 7: 415,949,1319,1370,1405,1406,1503,1504 — note 949 is a carry row; ja 3 carried + 1 new: 807 new, 172 row-carried via M6, 566/917/1023 carry-exposure) + **controller-found lane missed: 2** (холо́дное, ве́чером) + **FP: 14 (39%)** + **known-limit/reclassified: 10**.
Lane FP classes this month: (a) stress "corrections" that contradict the Zalizniak placement table (7/14 — largest class; M6 FP guard fixed the quoting half, not the dictionary half — M8 rubric: stress claims must CITE the table placement, not freehand the norm); (b) jmdict-absence asserted without checking compound-variant readings (4/14); (c) quote-contradicts-raw-bytes repeat (1/15 JA — ja-025#599); (d) known-limit calibration ignored (2/36).

## FP rate

14/36 = 39% (M6 16%, M5 58%, M4 50%). Not monotonic; stress-claim lane is the dominant FP source. M8 rubric: (1) stress claims must quote the table placement number; (2) JA word-claims must quote the jmdict entry id/gloss or the compound kanji form.
