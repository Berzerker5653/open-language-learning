# AUDIT-RU-STRESS-TABLE-001 — mismatch table (board `t_cc30c6e3`, 2026-12-14)

Audit question (from the LEARNER-REVIEW-M12-001 close, `t_7aaaea39`): does
`scripts/check-ru-stress-paradigm.py`'s table contradict dictionary norms, and is
it manufacturing false-positive fix claims?

## Method (reproducible)

* `sweep.py` (this dir) walks exactly the surfaces the gate walks
  (`languages/ru-RU/{lexicon/*.jsonl, sentences/*.jsonl, stories/*.yaml,
  media/labels.jsonl, media/words.jsonl}`) and classifies every stress-marked
  token against the vendored table → `sweep.jsonl`.
* Per-base provenance read out of `scripts/data/ru-stress-paradigm.json.gz`
  (`positions` + `placement_heads`), so each printed placement is traced to the
  dictionary head whose text printed it.
* Sources: **ru.wiktionary inflection paradigms**, accessed 2026-12-14
  (`https://ru.wiktionary.org/w/api.php?action=parse&prop=text&page=<page>`;
  rendered HTML, so the paradigm forms carry the acute). gramota.ru returned
  **HTTP 429** all session, so the two SOURCE DISPUTE rows carry the gramota
  citation already recorded in `scripts/data/ru-stress-verified.jsonl` instead.
* Table read at HEAD `356abbf3` (`ru-stress-paradigm-v1b`, 104,239 surfaces).

## Totals (measured, not estimated)

5,687 stress-marked tokens walked: **agree 5,046 · silent 614 · noisy 27**.
`noisy` = the table prints a placement and it is NOT the served one — the only
class that can manufacture a claim, because a lane sees a number and a mismatch.
Those 27 occurrences collapse to **8 distinct bases**, enumerated below in full.
`silent` (base absent from the table) cannot manufacture anything: the review
helper already prints "base not in table — cite a dictionary" for it.

## The table

| base | pack row(s) served | table print | source (accessed 2026-12-14) | verdict |
|---|---|---|---|---|
| `стоит` | `sentences/content-parity-2026-10-12.jsonl:14` `ru.sent.cp.p14` "Сто́л стои́т в классной ко́мнате." (stands); mirrored `media/labels.jsonl:905`, `media/words.jsonl:2577,4679` | `[[3]]` (printed by head **свеча** = the cost verb сто́ит) | ru.wiktionary.org/wiki/стоять — present **стою́, стои́шь, стои́т, стои́м, стои́те, стоя́т** = [4] | **PACK RIGHT, TABLE CANNOT ADJUDICATE.** Zalizniak never prints verb personal forms; the printed [3] belongs to a different lexeme. Both M12 fix claims (ru-078 i7, i18) were FPs. |
| `стоит` | `lexicon/shopping.jsonl:42` `ru.lex.shopping.stoit` gloss **"costs, is worth"**, reading `стои́т`; `sentences/content-parity-2026-10-12.jsonl:34` `ru.sent.cp.p34` "Ско́лько стои́т бато́н хлеба́?" (costs); mirrored `media/labels.jsonl:925`, `media/words.jsonl:4698`, `media/manifest.jsonl:2674` | `[[3]]` | ru.wiktionary.org/wiki/стоить — present **сто́ю, сто́ишь, сто́ит, сто́им, сто́ите, сто́ят** = [3]; `стои́т` appears nowhere on the page | **PACK WRONG, TABLE RIGHT** (the reverse of the card's premise). The cost verb is stem-stressed; these rows serve the stand-verb stress. New defect class → FIX card (baked audio implicated). |
| `полка` | none — this row is the **card's own premise** | `[[2]]` (heads полка, полочный) | ru.wiktionary.org/wiki/полка — senses **по́лка** (I–III) and полка́ (I–II); syllabification `по́л\|ка` | **CARD CLAIM REFUTED.** By the documented convention (1-based char index, п1 о2 л3 к4 а5) `[[2]]` **is** по́лка. The reported "table says [2], wiktionary says по́лка" was a lane miscount, not a mismatch. Coverage gap noted: homograph полка́ [5] absent. |
| `хлеба` | `sentences/content-parity-2026-10-12.jsonl:34` `ru.sent.cp.p34` "бато́н хлеба́"; `media/labels.jsonl:925`, `media/words.jsonl:4698` | `[[3]]` (= хле́ба) printed by head **кроха** | ru.wiktionary.org/wiki/хлеб — two blocks: `{{сущ-ru\|хле́б\|м 1a}}` and `{{сущ-ru\|хле́б\|м 1c(1)}}`; the 1c(1) paradigm prints **хлеба́, хлеба́м, хлеба́ми, хлеба́х** | **PACK RIGHT, TABLE FORM-BLIND.** The print is a different form of the same lexeme (gen pl / 1a gen sg), the row is the 1c(1) gen sg. Sidecar already licenses it (gramota, 2026-11-29). ⚠️ **M12-D-002 contradicts that licence** — the M12 close promoted a row saying "fix хлеба́ → хле́ба"; applying it would corrupt a corroborated form. |
| `сахара` | `sentences/content-parity-2026-10-12.jsonl:16` `ru.sent.cp.p16` "Я люблю́ чай без сахара́."; `media/labels.jsonl:907`, `media/words.jsonl:4681` | `[[4]]` (= са́хара) printed by head **сахара** — the proper noun (the desert) | ru.wiktionary.org/wiki/сахар — paradigm **сахара́, сахара́м, сахара́ми, сахара́х** | **PACK RIGHT, TABLE PROPER-NOUN COLLISION.** Textbook proof that `positions` is a string index, not a lexeme index. |
| `голоса` | `lexicon/respect.jsonl:50` `ru.lex.respect.golosa2` (forms are the plural paradigm голосам/голосами/голосах) | `[[2]]` (= го́лоса, gen sg, head голос) | ru.wiktionary.org/wiki/голос — `{{transcriptions-ru\|го́лос\|голоса́}}`, `основа=го́лос`, `Р=го́лосу` | **PACK RIGHT, TABLE FORM-BLIND** — the print is gen sg, the row is the nominative plural голоса́. |
| `ряды` | `lexicon/soc3.jsonl:16` `ru.lex.soc.ryady` (gloss "rows", non-military) | `[[4]]` (= ряды́) printed by heads **вздваивать, вздвоить, сдваивать, сдвоить** | ru.wiktionary.org/wiki/ряд — `{{сущ-ru\|ря́д\|м 1c, П₂(в)\|Сч=ряда́}}` → nominative plural **ря́ды** = [2] | **PACK RIGHT, TABLE CROSS-QUOTE** — the print comes from other entries quoting ряды́, not from `ряд`. |
| `устав` | `lexicon/critical3.jsonl:40` `ru.lex.critical3.ustav` reading `у́став`; `media/words.jsonl:459` | `[[4]]` (= уста́в) head устав | ru.wiktionary.org/wiki/устав — `{{сущ-ru\|уста́в\|м 1a}}` + `{{также\|рег.\|у́став}}` (regional variant); sidecar cites gramota.ru "и.п. у́став" (2026-11-30) | **SOURCE DISPUTE — PACK ROW MAY BE WRONG.** Table and ru.wiktionary agree on уста́в; the repo's own sidecar licensed у́став from gramota. Not a table defect. Owner/native pick → FIX card; do **not** auto-fix either way. |
| `шире` | `lexicon/comparisons.jsonl:18` `ru.lex.comparisons.shire` reading `шире́`; `media/words.jsonl:300` | `[[2]]` (= ши́ре) head широкий | ru.wiktionary.org/wiki/широкий — `|степень=ши́ре`; gramota.ru (Большой орфоэпический) cites **ши́ре//шире́** | **SOURCE DISPUTE — TABLE NOT WRONG.** Table matches ru.wiktionary; the pack row is the gramota-licensed variant (sidecar). ⚠️ **M12-D-003 conflicts with that licence.** Owner/native pick. |
| `лесу` | `sentences/content-parity-2026-10-12.jsonl:26` `ru.sent.cp.p26` "В лесу́ тихо и зе́лено."; `stories/walk-in-the-forest.yaml:3`; `media/labels.jsonl:917`, `media/words.jsonl:4691` | `[[2]]` printed by head лес | ru.wiktionary.org/wiki/лес — клитика `по́ лесу`, `и́з лесу` (end-stressed locative) | **PACK RIGHT, TABLE SILENT-AND-NOISY** — the locative лесу́ is never printed as a surface, while an unrelated léшу-shape occupies the base. |

## What the audit did *not* find

* **Zero cases of a table entry that misstates its own dictionary source.** Every
  printed placement traces to real text in the pinned Zalizniak-2010 source
  (`placement_heads` provenance above). Therefore **no table entry was corrected**
  — correcting one would destroy the source fidelity the gate's VIOLATION class
  depends on. The defect lives in the *adjudication layer*, and that is what this
  card fixes (docstring convention + `--explain` verdict + test).
* Zero pack-content edits in this lane (per card scope). The two real content
  defects found (`стои́т` cost-sense ×2 surfaces + baked audio; the `у́став`
  dispute) are filed as a separate FIX card.
* The 614 `silent` occurrences are not mismatches — they are the table honestly
  saying "I cannot corroborate", which the helper already prints as such.
