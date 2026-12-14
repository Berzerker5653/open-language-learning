# FIX-JA-SURU-VS-POS-TAXONOMY-001 — decision: JMdict `vs` (suru) rows, POS value and surface policy

Card: board `t_41101980`, spawned from `FIX-JA-LEXICON-V1-CI-RED-001` (board `t_60c9a32f`,
gates.log §2e). Decision date 2026-12-14. Every number below is **measured** on this tree by
`suru-census.py` (this directory) against the repo's local dictionary build; nothing is recalled.

## Question (verbatim scope from the parent's §2e)

JMdict `vs` headwords land in the pack as `part_of_speech: "verb"` — 37 supply rows plus
(curated candidates), with surface forms that never contain する. Does `vs` deserve its own POS
value, and/or a する-bearing surface?

## 1. Dictionary evidence (AGENTS.md research discipline)

**Sources** (all accessed 2026-12-14):

- `jmdict-simplified` 3.6.2 JSON build, local cache `tmp/jmdict/jmdict-eng-3.6.2.json`
  (`dictDate 2026-11-02`; JSON conversion of JMdict by scriptin/jmdict-simplified). Same build
  the FIX-A2-SUPPLY-JA-DEFECTS-001 / FIX-SUPPLY-JA-BATCH-AUDIT-001 / FIX-JA-LEXICON-V1-CI-RED-001
  lanes used, so verdicts are comparable across cards.
- JMdict/EDICT data: © James William Breen and the Electronic Dictionary Research and
  Development Group, **CC BY-SA 4.0** — licence statement https://www.edrdg.org/edrdg/licence.html;
  project page https://www.edrdg.org/wiki/index.php/JMdict-EDICT_Dictionary_Project.
- Official POS-tag definitions: JMdictDB help POS table
  http://edrdg.org/jmdictdb/cgi-bin/edhelp.py?svc=jmdict and the JMdict DTD entity declarations
  https://edrdg.org/jmdict/jmdict_dtd_h.html.
- EDICT documentation (the dictionary's author, Jim Breen):
  http://edrdg.org/jmdict/edict_doc_2009.html.

**1a. The dictionary's own class definition for `vs` is a noun.** The tag definition, identical
in the local build's `tags` map, the JMdictDB POS table and the DTD:

```
vs   noun or participle which takes the aux. verb suru
```

The verb in the class is the **auxiliary する**, a separate word; the headword itself is the noun.

**1b. The dictionary's own gloss rule for `vs` entries forbids verb-infinitive glosses.**
EDICT documentation, design decisions section: *"For entries which have (vs), do not enter them
as verb infinitives (e.g. "to cook"), instead enter them as gerunds/participles/whatever (e.g.
cooking (vs))"* and *"Nouns which can form a verb with the auxiliary verb suru only appear in
their noun form, but have a POS marker: vs, to indicate the existence of a verbal form."*
So the dictionary prescribes exactly the shape the pack mostly has: stem-only headword,
nominal gloss, noun-side label.

**1c. Subclasses.** `vs` also has irregular variants `vs-i`, `vs-s`, `vs-c`. Measured: **zero**
of the 38 disposition rows carry an irregular suru tag — they are all plain `vs`, combined with
`n` in every single one of them (tag sets `n,vs`, `n,vi,vs`, `n,vs,vt`, `adj-no,n,vs,vt`,
`exp,n,vi,vs`, `ctr,n,vi,vs`). There is no dictionary-correct verb-only reading of these entries.

## 2. The pack's own convention (measured at HEAD `f04c1a47`, pre-change)

```
lexicon rows                                   4435
rows whose kana reading matches a JMdict vs headword   1083
  by pack part_of_speech:
    noun            1027
    verb              38   <- 37 supply-2026-12-03-ja2 rows + ja.lex.rel.yori-modosu
    na-adjective      11
    adverb             5
    expression         1
    adjective          1
rows with する in any form or reading           0 / 4435
each of the 38 ids appears in exactly ONE lexicon shard (id-keyed sweep; 0 duplicates, and 0
   other rows share a surface form or kana reading with any of the 38)
```

Common suru-predicates elsewhere in the pack are **noun-labeled stems**: べんきょう/勉強,
りょこう/旅行, うんどう/運動, けっこん, でんわ/電話, しゃしん/写真, かいもの, そうじ,
せんたく, れんしゅう, あんない/案内, はっぴょう/発表, しごと/仕事 … (POS `noun`, no する).
The 38 were the only outliers. する reaches the learner through **sentence content**, which the
corpus shows directly: けんかのあと、なかなおりします。(`ja.lex.rel.yori-modosu`'s own sentence —
the curated noun-stem taught with します); 深呼吸をしてから水分を摂ると…; 保険の継続を解約する…;
二人は和解して誤解を許しました。; 検温してから待合室で待つ…; 集荷の引受時刻を尋ねたら…（nominal).

POS is **not learner-visible**. Measured consumers: `crates/langpack/src/leximport.rs` (verbatim
passthrough), and `apps/desktop/src-tauri/src/lib.rs` `is_closed_class_pos` — particle/copula/
auxiliary/conjunction only, whose own doc-comment says the label is *"used only for the
closed-class tie-break in span lookup (never for grading or scheduling)"*; no frontend component
renders POS. The third reader is `scripts/check_ja_lexicon.py` itself (`pos.startswith("verb")`
scope for V1/V2).

## 3. Decision

**D1 — POS vocabulary: NO new value. The `vs` class takes `noun`.**
- Dictionary-primary: the tag definition classes these headwords as nouns (1a); the verb is a
  separate auxiliary word.
- Pack-consistent: 1027 vs-class rows are already `noun`; 38 were outliers.
- Engineering-honest: a `suru-verb`/`vs` value would feed **no consumer** (2), and would
  *silently* drop the rows out of the V1 verb-rule scope exactly like the relabel does — but
  without any test noticing, because a POS the checker has never heard of is indistinguishable
  from `noun` inside `check_ja_lexicon.py`. `verb` + a free-text note keeps the label
  contradicting both the dictionary and the pack majority. Neither is acceptable.

**D2 — Surface policy: the taught surface stays the stem WITHOUT する, in the existing
kanji-primary shape.** For verb rows generally (dictionary verbs included) the pack's canonical
row shape remains `{kanji form (is_primary), kana form, kana reading, romaji}` — the shape
`docs/04_LANGUAGE_PACK_SPEC.md` and `pick_reading`/ruby/furigana exist for (established by the
parent card's §2b, unchanged here). For the `vs` class specifically:
- forms/readings/romaji stay as they are (the noun stem); する is supplied by the sentence;
- glosses are nominal (gerund/participle style), matching EDICT's gloss rule (1b) and the pack's
  noun gloss style;
- no lexeme surface may carry する (measured pack invariant 0/4435), pinned by
  `test_no_lexeme_surface_carries_suru`; changing that is a ledgered surface-policy decision,
  not a drive-by edit.

**D3 — the verb-labeled true verbs are untouched.** The other 29 of the parent's 67 rows
(24 from supply-2026-11-30 + 6 from supply-2026-12-03-ja2: 延びる, かけ直す, 許す, 切れる, 急ぐ …)
are JMdict v1/v5 verbs with no `vs`; they stay `verb` and stay inside V1. The 5 further curated
rows the parent's §2e listed as suru precedent (`city2.todoku` 届く v5k/1457200,
`city2.hairu` 入る v5r/1465590, `city2.hirosu` 拾う v5u/1332570, `health4.ukuu` 効く v5k/1591100,
`science2.fukumu2` 含む v5m/1216880) are **not** `vs` — measured, listed for the record; no
action. The card body's "~6 curated" premise is thus corrected to **1** curated vs row.

## 4. Per-row disposition — 38 rows enumerated

`disposition-38.md` (this directory) is the per-row table: id, file:line, kanji form, kana
(form=reading), JMdict entry id, JMdict POS tags, gloss, disposition. Machine artifact:
`vs-class.json`.

- **37 supply rows** (`supply-2026-12-03-ja2.jsonl`): `part_of_speech` verb → **noun**, nothing
  else changes. Their glosses are already nominal (集荷 "package pick-up", 配送 "delivery of
  goods", 抽選 "raffle, lottery" …) — the batch author followed EDICT's gloss rule and only the
  POS was mis-set; the relabel makes POS agree with the glosses that already ship.
- **`ja.lex.rel.yori-modosu`** (仲直り/なかなおり, JMdict 1426000, n,vs,vi): verb → **noun**;
  gloss "to reconcile" → **"reconciliation; making up, being friends again"** (composed from this
  entry's own JMdict glosses: *reconciliation; making up (with); being friends again*); notes
  signed with the card id. This was the only verb-infinitive vs gloss in the pack.
- Forms, readings, romaji, media manifest rows and wav bytes: **untouched for all 38.**

## 5. Audio / bake consequence

The bake engine is fed only the kana reading (`scripts/generate-pack-audio.py`: readings with a
`script` tag; "Romaji (`transliteration_system`) is NEVER fed"; the manifest records the exact
string fed), and K-65 requires the manifest `text` to equal the declared reading. Readings were
not touched, so all 38 clips' fed text is byte-identical: 38/38 manifest rows verify
disk sha256 == manifest sha256, byte sizes match, `text` == row kana reading (proof battery in
gates.log §3). **No re-bake, no ASR run** — there is no audio whose input changed. No publish,
no tag, no version bump (ja manifest stays 0.4.18; `catalog/packs.json` pin stays 0.4.13; the
relabel makes repo-vs-archive POS drift a *pack-data* difference — POS ships in the pack archive,
so the republish lane's existing archive-drift topic absorbs it; nothing new is gated by it).

## 6. Rejected alternatives, with the cost that rejected them

| option | why rejected |
|---|---|
| new POS value `suru-verb`/`vs` | zero consumers (§2); would silently exit V1 scope with no test signal — the same scope change D1 makes deliberately but with the pin added; splits the class vocabulary 1083-way for a label nothing renders |
| keep `verb` + note | label contradicts the dictionary class definition and the 1027:38 pack majority; a note has no consumer and no gate |
| する-bearing surfaces (集荷する / しゅうかする) | would require: 38 kana-reading changes (V1's form==reading invariant forces the kana form to move too); 38 audio re-bakes + ASR on the BOSGAME lane; a ruby/okurigana render path no pack row exercises (0/4435 today); romaji/cloze re-audit. For 集荷 the learner surface would also hide the kanji-read (熟語+okurigana ruby) the pack's furigana path exists for. Rejected: the pedagogy says する arrives with the sentence, and the corpus already shows it arriving (2). Re-open only with a concrete drill need (e.g. a future suru-conjugation exercise), budgeted as its own card. |
| relabel the 1027 noun rows to verb | inverts the dictionary class definition (1a) and its gloss rule (1b); rejected |

## 7. Consequences and follow-ups

1. **V1 coverage moves, honestly.** The 38 leave `pos.startswith("verb")` scope. What V1 guarded
   for them (exactly one hiragana form, form == reading) is now pinned directly by
   `scripts/test_ja_lexicon_check.py::VsClassDisposition` (15/15 suite). Generalizing V1 to all
   rows is a separate change: measured, exactly **1** non-verb row violates form==reading today
   (`ja.lex.edu.kachou` かいちょう form vs かちょう reading — needs its own dictionary
   adjudication), and the "missing kana surface" arm would need exemptions for ~10 legitimate
   katakana/greeting/particle rows. Filed as a board follow-up at close.
2. The 11/5/1/1 na-adjective/adverb/expression/adjective vs-class rows are untouched — each is
   a dictionary-plausible usage (`adj-no`, adverbial noun use), not a taxonomy conflict.
3. All 87 `verb`-labeled rows whose kana reading matches **no** JMdict headword end in ～ます
   (measured): polite forms are not headwords; not a defect class; recorded so the next lane
   does not re-derive it.
4. Parent-card correction for the record: its §2e said "plus 5 further curated rows" were
   suru precedent — measured they are godan verbs (D3 above). The curated vs-class population
   of the pack is exactly one row (`ja.lex.rel.yori-modosu`), and the full class of
   verb-labeled vs rows is exactly the 38 in `disposition-38.md` — there are no others hiding in
   any shard (census over all 4435 rows).
