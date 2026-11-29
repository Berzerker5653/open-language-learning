# FIX-M3-CONTENT-RU-002 RUN 2 — external dictionary spot-check log (M4-D-012)

Every allowlist removal must name an external-dictionary spot-check; this is
the log for RUN 2's removals (2026-11-29). Sources: gramota.ru search pages
(Russian academic orthoepic dictionaries) and ru.wiktionary.org headword
transcriptions (independent editorial project; transcriptions carry
Zalizniak-style pre-tonic graves, matching the pack-row placement under the
fixed gate). The pinned internal source is the gramdict/zalizniak-2010
checkout c39322c — per RUN 1's lesson (the запчасть anomaly, root-caused
this run to the grave-skew table defect), it is never sufficient alone.

## REMOVED (12 allowlist keys / 11 unique words) — row stress is CORRECT

| token | internal (Zalizniak after gate fixes) | external spot-check |
|---|---|---|
| экосисте́ма | `э̀косисте́ма ж 1a` | gramota hit `экосисте́ма` |
| запча́сть (x2 rows) | `за̀пча́сть ж 8e` | gramota hit `запча́сть` |
| автобиогра́фия | `а̀втобиогра́фия ж 7a` | wiktionary `а̀втобиогра́фия` |
| робототе́хника | `ро̀бототе́хника ж 3a` | wiktionary `ро̀бототе́хника` |
| налогообложе́ние | `нало̀гообложе́ние с 7a` | wiktionary `нало̀гообложе́ние` |
| нонконформи́ст | `но̀нконформи́ст мо 1a` | wiktionary `но̀нконформи́ст` (transcription + stem fields) |
| у́зел | `1-2/у́зел м 1*b` | wiktionary `у́зел` + gramota hit `у́зел` |
| найти́ | `1-2/найти́ св` | wiktionary `найти́` + gramota hit `найти́` |
| па́па | `1-2/па́па мо <жо 1a>` | gramota hit `па́па` |
| по́лка | `1-3/по́лка ж 3*a` | gramota hit `по́лка` |
| блины́ | `блины́ мн. _от_ м 1b` | gramota hit `блины́` |

All 11 words: the pack row stress == the external attested stress. The
violations were gate artifacts (see state/notes/FIX-M3-CONTENT-RU-002.md
RUN 2 defects A/B). Re-emit after the table rebuild: ZERO new violations.

## ADJUDICATION EXCERPTS for REMAINING tokens (no removals these — kept)

| token | internal Zalizniak (fixed) | external | call |
|---|---|---|---|
| постмóдерн row `постмо́дерн` | `по̀стмоде́рн м 1a` | wiktionary `по̀стмоде́рн` | ROW ERROR → `постмодéрн` |
| антиге́рой (row) | hero-class `антигеро́й` (gen `антигеро́я` quoted) | wiktionary `а̀нтигеро́й` | ROW ERROR → `антигеро́ем` (instr) |
| антиутопи́я (row) | `а̀нтиуто́пия ж 7a` | wiktionary `а̀нтиуто́пия` | ROW ERROR → `антиуто́пия` |
| марке́р (row) | `2/маркёр` + variant `ма́ркер` | gramota returns only `ма́ркер` | ROW ERROR → `ма́ркер` |
| пе́тля | `пе́тля ж 2*a [//петля́]` | gramota `пе́тля` (+ variant петля́) | row CORRECT → artifact |
| э́то (reading) | dict `это част.` (unaccented) | gramota shows `э́то` | row CORRECT → artifact |
| лесу́ | idiom `и́з лесу//из ле́су//…` | gramota hit `лесу́` | row CORRECT → artifact (phrase stress) |
| ря́ды | only `ряды́` (military) quoted | gramota shows BOTH `ря́ды` and `ряды́` | row CORRECT in "rows" sense → artifact (context soc3) |
| голоса́ | `го́лос … Р2` (ending-stressed pl) | gramota `голоса́` | row CORRECT → artifact (paradigm class) |
| времена́ | quoted only in `о́ный` idiom | gramota `времена́` | row CORRECT → artifact (paradigm class) |
| короче́ | `_сравн._ коро́че` | gramta `короче́` | SOURCE DISPUTE (row matches modern norm, Zalizniak differs) — do NOT row-fix off Zalizniak alone |
| слаще́ | `_сравн._ сла́ще` | gramota `слаще́` | SOURCE DISPUTE as above |
| шире́ | `_сравн._ ши́ре` | gramota shows `ши́ре` and `шире́` | variant norm — artifact class, adjudicate with sidecar |
| флуктуа́ция | variant head `[//флуктуа́ция]` unregistered | — (429) | row CORRECT → artifact (variant-head mechanism) |
| хлеба́ | `хлеб … Р2`; only `хле́ба` (pl) quoted | 429 — RETRY RUN 3 | artifact-likely, unverified |
| законопро́ект (row) | `зако̀нопрое́кт м 1a` | 429 — RETRY RUN 3 | row-error-likely, unverified |
| маловеро́ятный (row) | `ма̀ловероя́тный п 1*a` | 429 — RETRY RUN 3 | row-error-likely, unverified |

Fetch failures are marked `429 — RETRY RUN 3` (rate limiting); nothing was
removed on their account.
