# LEARNER-REVIEW-M12-001 defect ledger (days 331-360, RU+JA)

Pass-2 fresh-context lanes: 159 chunks / 3,806 learner-facing items (ru 2,083 / ja 1,723).
Verdict tallies (recomputed over `review/verdicts/`): ru ok 1,707 / known-limit 367 / fix 9;
ja ok 1,579 / known-limit 137 / fix 7. Controller gate `m12_verify_verdicts.py` green:
159/159 files, numbering parity 0 gaps, quote-verbatim 0 fails (3 cite-shape flags resolved
at adjudication). Adjudication record: `sim/claim-adjudication.json`
(16 fix claims → 9 new rows, 2 dedup prior-month rows, 5 false positives, FP 5/16).

## New rows M12-D-001..009

| row | pack | day/item | served string | problem | evidence class | disposition |
|---|---|---|---|---|---|---|
| M12-D-001 | ru | ru-003 i22 | `сыра́` | wrong genitive stress; normative partitive `сы́ра` | gramota.ru quote (table empty per lookup) | needs FIX card (ru lexicon/messages stress) |
| M12-D-002 | ru | ru-004 i16 | `хлеба́` | claimed wrong genitive stress → `хле́ба` | WITHDRAWN 2026-12-14 (FIX-RU-STRESS-STOIT-COST-001, board t_0edb6521): the cited `[[3]]` print is a string-index quote of `кроха`, not a verdict on this lexeme+form (see AUDIT-RU-STRESS-TABLE-001), and the repo's own cited sidecar `scripts/data/ru-stress-verified.jsonl:15` (gramota.ru, 2026-11-29) says GEN sg of хлеб is `хлеба́` and the row stress is CORRECT; ru.wiktionary хлеб 1c(1) paradigm prints `хлеба́` (accessed 2026-12-14) | RETRACTED — served content is corroborated, do NOT apply `хле́ба` |
| M12-D-003 | ru | ru-024 i5 | `шире́` | claimed comparative stress → `ши́ре` | DOWNGRADED 2026-12-14 (FIX-RU-STRESS-STOIT-COST-001, board t_0edb6521): the repo's own cited sidecar `scripts/data/ru-stress-verified.jsonl:16` (gramota.ru, 2026-11-29) cites BOTH `ши́ре` and `шире́` — served `шире́` is a licensed variant; the table print is a string-index print and not a dictionary verdict (PLACEMENT CONVENTION) | VARIANT DISPUTE — owner/native pick, do NOT auto-fix |
| M12-D-004 | ru | ru-007 i12 | `го́тово` | wrong stress; `гото́во` | ru.wiktionary го-то́-во + same-root table `гото́вый/гото́вить [[4]]` | needs FIX card |
| M12-D-005 | ru | ru-052 i9 | `радиаля` | not a Russian word (transport wordlist) → `радиа́льная линия`/`радиа́лка` | ru.wiktionary API missing; table empty | needs FIX card |
| M12-D-006 | ru | ru-071 i13 | `завтрака́ем` | verb is stem-stressed `за́втракаем` | ru.wiktionary `основа=за́втрака`; table empty | needs FIX card |
| M12-D-007 | ru | ru-075 i2 | `вари́т` | dated/end-stressed present; modern norm `вáрит` | ru.wiktionary marks the paradigm устаревший | LOW-CONFIDENCE: owner/native pick, do not auto-fix |
| M12-D-008 | ja | ja-004 i6 | `みじんきりり` | doubled り typo → `みじんぎり` | jmdict 微塵切り/みじんぎり; served form 0 entries | surface `sentences/a2-supply-2026-11-30.jsonl` + media row → belongs to the blocked FIX-SUPPLY-JA-BATCH-AUDIT-001 scope extension |
| M12-D-009 | ja | ja-016 i12 | `くつ下をお手洗いで直しました。` | `お手洗い` = restroom used as mending instrument (misleading) | jmdict お手洗い gloss | same a2-supply batch → supply-audit scope extension |

## Dedup (NOT new rows)

- `あめがやむのをおくないでまちました。` (ja-015 i8) = **M11-D-005** — re-served in the
  M12 walk and still live at HEAD (`sentences/a2-supply-2026-11-30.jsonl`,
  `media/manifest.jsonl`): surviving a2-supply defect, exposure month 2.
- `いあんしょ` (ja-015 i9) = **M9-D-008** (month-9 queue gap) — STILL live at HEAD in
  `lexicon/formal2.jsonl` + `media/manifest.jsonl` + `media/words.jsonl` although
  FIX-M9-CONTENT-JA-001 landed (22949668). The fix lane missed the lexicon surface →
  see headline R-21.

## Dismissed claims (FP 5/16) with the exact reason

1. `ru-078 i7` + `ru-078 i18` `стои́т → сто́ит`: the lane read the table placement as a
   dictionary verdict. Placement is a **1-based character index of the accented vowel**
   inside the accent-stripped base (с1 т2 о3 и4 т5): the served row claims [4] (= стои́т,
   the dictionary norm) and the table prints [3] (= сто́ит). The TABLE entry is wrong,
   the pack row is right → auto-dismissed (M4-D-012/M5-D-007 class). Real finding filed
   under "table-audit defect" below.
2. `ja-004 i7` `ふくらんできました`: the te-form of the v5m 膨らむ **is** 膨らんで, so
   膨らん+できます is the regular 膨らんで+来る form — not a broken conjugation.
3. `ja-012 i2` `またおこしください。`: V-ます-stem + ください is grammatical
   (お待ちください). Register preference, which the rubric forbids flagging.
4. `ja-034 i13` `すぷん`: the claim asserted a missing long vowel, but jmdict prints
   kana `["スプーン","スプン"]` for spoon — the served mora string is an ATTESTED
   variant and the only deviation is the all-hiragana loanword surface (R-6/R-10) →
   reclassified known-limit.

FP root causes are two (both rubric-wording items for M13, not content classes):
(a) treating a table placement as a dictionary verdict instead of resolving which
character it indexes, (b) asserting a conjugation/government rule without re-deriving it.

## Table-audit defect (tooling, not pack content)

`scripts/check-ru-stress-paradigm.py` table entry for base `стоит` prints
`table_placements_for_base [[3]]` (= сто́ит) while the dictionary norm is стои́т [4];
two lanes independently tripped on it (one filed a fix, one filed a known-limit). Same
session, `полка` printed `[[2]]` against ru.wiktionary по́лка. **A pass-2 lane cannot
distinguish "content wrong" from "table wrong" for these bases** — audit the table before
M13 or the FP class grows. Evidence: adjudication record + lane reports.
