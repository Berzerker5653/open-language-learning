# LEARNER-REVIEW-M6-001 — controller external spot-check (M4-D-012 / M5-D-007 rule)

Every fresh-lane `fix` claim re-adjudicated by the controller against the
RAW SERVED STRING (sim/raw day logs, ground truth) + external dictionaries
(ru.wiktionary.org raw wikitext incl. Зализняк accent classes/Академос
transcriptions; jmdict-sidecar for JA; orthography/register norms), BEFORE
any ledger entry. Raw lane files (verdicts/, tally-raw.json) untouched.
The rebuilt stress table (FIX-RU-STRESS-TABLE-001, e1b552cf) was used as
CORROBORATION only, per contract.

**Result: 26 of 31 claims VALID (5 false positives = 16% FP; M5 was 18/31 = 58%).**

## RU lane (9 claims -> 8 valid, 1 FP)

| item | served string | controller verdict | external evidence |
|---|---|---|---|
| ru-003#62 d151 | `Два коллекционера спорили, не слушая ни цен, ни друг друга.` | **FP — NOT ACTIONABLE** | Story is `Аукцион одной картины` (chunk ru-003 items 50-54): at an auction prices ARE heard/called — `не слушая ни цен, ни друг друга` is a defensible literary `ни…ни` ellipsis in context. Lane lacked story context. |
| ru-004#82 d151 | `Накупи́м сыра́, ма́сла и я́иц.` | **VALID — fix** | ru.wiktionary `яйцо`: `{{сущ-ru|яйцо́|с 5*d^|gen-pl=яи́ц}}` (Зализняк model 5*d^): gen. pl. **яи́ц**. Served `я́иц` has no dictionary support. Same token stands in the rebuilt table as a genuine gate violation (fix-card spot audit). |
| ru-030#706 d159 | `врачи́ха` | **VALID — fix** | МАС/Ushakov register label: врачиха = просторечие/разг.-сниж. (pejorative). Served as a neutral lesson_plan vocab entry = register defect; replace `женщина́-врач` or label. |
| ru-031#739 d160 | `вы́берите` | **VALID — fix** | Императив of `вы́брать`: `выбери́те` (stress ends; Zaliznyak verb class). `вы́берите` non-standard. |
| ru-038#901 d164 | `побе́да` | **VALID — fix** | Standard `победа́` (final stress, Зализняк/МАС). |
| ru-041#965 d166 | `Мы завтрака́ем в ку́хне.` | **VALID — fix** | Locative of кухня is `на кухне` in modern norm (Грамота/Академос). Repeat of the M5-D-004 preposition class (items 1101/1123) — same row in FIX-M3-CONTENT-RU-002 addendum, new served instance. |
| ru-050#1185 d172 | `а́кция` | **VALID — fix** | Standard `акци́я` (МАС; cf. акци́зный). |
| ru-059#1410 d180 | `непри́вычно` | **VALID — fix** | ru.wiktionary raw (Академос-derived headwords): `непривы́чно`, `непривы́чный`. |
| ru-059#1414 d180 | `при́вычно` | **VALID — fix** | ru.wiktionary raw: `привы́чный`, `привы́чнее` — stress fixed on -вы-; served `при́вычно` non-standard. |

All 8 valid RU fixes are lesson_plan/practice_plan/story surfaces — same
exposure class as M4-D-003/M5-D-003 (text, not audio): zero ASR-id overlap
(grep below). All 8 queue into **FIX-M3-CONTENT-RU-002** (still `ready`).

## JA lane (22 claims -> 18 valid, 4 FP)

| item | served string | verdict | controller note |
|---|---|---|---|
| ja-001#3 | `Not ... and ... was: い-adjective endings` | **VALID** | Engine-side label wording (opaque); not language content. Minor, UX label. |
| ja-015#341 d154 | `しょっぴんぐ` | **FP** | Raw grep d154: every occurrence is `しょっぴんぐ` — NO long vowel anywhere (grep `しょっぴ.*` shows surface/display/reading all `しょっぴんぐ`). Claim "extra long u" contradicts the served bytes. |
| ja-016#371 d154 | `やくばで じゅうしょを とどけます。` | **VALID** | 住所 is not delivered; collocation defect (carries M5-D-005 #517 — same defect re-served, still queued in FIX-M5-CONTENT-JA-001). |
| ja-018#414 d155 | `めっせーじ` | **FP** | Message → メッセージ = short me + geminate + long se + ji; `めっせーじ` is an exact kana rendering. Lane asserted an initial long vowel (confused with メール) — wrong; no dictionary supports initial-long メッセージ. Surface-style belongs to R-6/R-10 (see M6-D-006), not a defect. |
| ja-019#441 d156 | `みばい` | **VALID** | 見舞い standard read みまい/おみまい; carried M5-D-005 #513, still queued. |
| ja-023#543 d160 | `のみ` | **VALID** | Bare `のみ` slot with no cloze frame (raw: practice item); malformed. |
| ja-023#552 d160 | `やくし` | **VALID** | Verb stem as vocab entry; dictionary form やくす. Carries M5-D-005 #799, still queued. |
| ja-024#560 d161 | `かていにってい` | **VALID** | `家庭認定` is not a modern compound; meaningless as taught. |
| ja-024#564 d161 | `しな` | **VALID (P1-register)** | しな is archaic/offensive for China; in the food cluster → ちゅうか/チャーハン class. Highest-severity M6 JA item. |
| ja-024#568 d161 | `てんぽ` | **VALID** | Non-word; food-cluster intent → てんぷら. |
| ja-025#578 d161 | `よやくじま` | **VALID** | Ends in non-word じま; → よやくじかん (予約時間). |
| ja-025#580 d161 | `毎日 にってい を かきます。` | **VALID** | にってい matches no noun here; → 毎日 にっきを かきます。 |
| ja-026#604 d162 | `まいち` | **VALID** | Raw on-yomi fragment, not a word; → まいにち (cf. served item 605). |
| ja-035#823 d169 | `らいしゅう、てつだうよ。` | **FP** | Raw grep d169: served is `らいしゅう` (correct; 来週 らいしゅう has no geminate). Lane claim contradicts itself ("correct to らいしゅう…"). Served string already correct. |
| ja-035#829 d170 | `______に十分钟くらいかかります。` | **VALID** | 分钟 is Chinese; → じかん/ふんくらす. |
| ja-035#838 d170 | `手続きに十分钟くらいかかります。` | **VALID** | Same class. |
| ja-037#870 d173 | slot `よみ` | **FP** | Raw d173: recall-meaning drill slots `{text:"よみ", label:"the action stem"} + {text:"ます"}` — a deliberate stem+ending builder. `よみ` is correct and labeled; lane lacked drill context (M5 known FP class). |
| ja-037#886 d175 | `えいかんで えいがを みます。` | **VALID (wording corrected)** | Real defect is `えいかん` missing medial の (映画館 = えいがかん; grep d175 shows `えいかんで` + separate correct `えいがかん` rows). Lane said "えいがん typo" — misread; adjudicated against raw. |
| ja-039#914 d177 | `たいむ` | **VALID** | Unit context = team match; time/team swap → ちーむ. |
| ja-039#915 d177 | `たいむの まっちを みます。` | **VALID** | → `ちーむの まっちを みます。` |
| ja-040#949 d178 | `ぷりー` | **VALID** | Maps to no word (grep d178: surface/display `ぷりー`). |
| ja-042#987 d180 | `にょ` | **VALID** | Truncated non-word (grep d180). |

FP classes this month (recorded for the rubric): 2× "claim contradicts raw
bytes" (341, 823), 1× "lane lacked drill/story context" (870, 62), 1×
"wrong dictionary premise" (414). The M5 rubric already warns on the third;
341/823 show the rubric's "quote the served string FIRST" rule needs
enforcement — both FPs quote a wrong string.

## Exposure confirmations (re-verify items)

- FIX-M3-CONTENT-RU-002 (`ready`, unshipped): of the 4 allowlist-token
  surfaces served at M5 (запча́сть, короче́, шире́, слаще́), M6 served ONLY
  `запча́сть` (d167) — and per FIX-RU-STRESS-TABLE-001's RCA that string is
  NORM-CORRECT (the old table made it a violation). Net real-token exposure in
  M6 = 0 days for the remaining 3 tokens. M6 additionally served 8 new
  wrong-stress/register rows (table above) into the same queue.
- FIX-M5-CONTENT-JA-001 (`ready`, unshipped): 9/9 flagged strings still
  served in M6 (ぎゃ 15 days, みばい 7, あっぷ 7, めっせー* 17 (now the
  complete-but-style `めっせーじ`), いんとねーしょん 4, せいおん 4, やくし 8,
  住所をどどける collocation present as `じゅうしょを とどけます`, 783/513
  classes recurring) — expected exposure, card unchanged. *One M5-vs-M6
  conflict adjudicated: lane re-classified いんとねーしょん as
  known-limit-style; M5 controller ruled it a defect (matches no standard
  word). M5 precedence stands — the surface is non-standard beyond the
  R-6 script question.
- FIX-M3-REVIEW-QUEUE-001 4th window: CONFIRMED (see experience-review.md):
  ru 15 unique units / ja 26, max consecutive same-unit 1, due growth 594→770
  (ru) / 635→796 (ja) — honest growth tracking the new supply.
