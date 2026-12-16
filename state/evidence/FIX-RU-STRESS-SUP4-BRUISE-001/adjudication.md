# FIX-RU-STRESS-SUP4-BRUISE-001 — adjudication of `ru.lex.sup4.wb05.bruise`

Card: board `t_63425f07` · lane: RU supply content adjudication · date: 2026-12-15
Fix sha: `a5f582bf` (one line appended to `scripts/data/ru-stress-verified.jsonl`; lexicon row and audio NOT touched)

## The violation (repro, pinned venv matching CI python 3.12)

```
VIOLATION supply-2026-12-15-ru4.jsonl:16 ru.lex.sup4.wb05.bruise |
"уши́б (placement attested only under ['ушиб'], taught lexeme 'ушибить')"
1 new violations (allowlisted: 0)
```

## What the row actually is

`languages/ru-RU/lexicon/supply-2026-12-15-ru4.jsonl:16` — `part_of_speech: noun`,
gloss `bruise`, primary form `ушиб`, single reading `уши́б` (stress on и).
The reading was auto-marked from the vendored Zalizniak-2010 table, whose ONLY
placement for base `ушиб` is [и] registered under head `ушиб`
(measured: `placement_heads['ушиб'] == {"3": ["ушиб"]}`, `positions['ушиб'] == [[3]]`).

## Why the gate fired (mechanism, measured)

`check-ru-stress-paradigm.py::lexeme_primary_lemma` derives the taught lexeme
mechanically: pymorphy3 top parse of the primary surface. For `ушиб` the parse
is a **3-way score tie** (measured scores):

```
ушиб → ушибить  VERB,perf masc,sing,past  0.333   ← top (tie-break order, not frequency)
ушиб → ушиб     NOUN,inan masc,sing,nomn  0.333
ушиб → ушиб     NOUN,inan masc,sing,accs  0.333
```

The verb wins the tie, so the gate checks the reading against lemma `ушибить`
while the row teaches the noun. That is exactly the wrong-head class the checker
docstring and the FIX-RU-STRESS-STOIT-COST-001 precedent describe: *the CORRECT
norm trips the rule because the dictionary encodes the verb's paradigm by class,
not as printed surfaces.* The token path — same surface, no lexeme — says
CORROBORATED ("the table attests the served placement itself — there is no
stress defect to file here").

## Dictionary adjudication (primary source = the vendored table's own provenance)

Zalizniak-2010 6th ed., `github.com/gramdict/zalizniak-2010` @ pinned checkout
`c39322c` (the commit recorded inside `scripts/data/ru-stress-paradigm.json.gz`;
clone + grep read-only, source untouched; verbatim lines in
`zalizniak-source-excerpt.txt`):

1. `Нарицательные/Б.txt:58` — `уши́б м 1a`.
   The noun (bruise) exists in the dictionary and its headword carries the
   stress exactly as served: `уши́б` [и].
2. `Глаголы/Ь.txt:12175` — `зашиби́ть св △b: … прош. заши́б …`.
3. `Глаголы/Ь.txt:12186` — `ушиби́ть св, спряж. см. зашиби́ть`.
   `ушиби́ть`'s paradigm is the `зашиби́ть` paradigm, so its past masculine is
   `уши́б` [и] — same stress as served. The table build never prints this
   surface under the verb head precisely because the entry encodes the paradigm
   **by reference** (the mechanically-unverifiable class the checker documents).

**Verdict: the served reading `уши́б` is dictionary-correct under BOTH readings**
— the noun the row teaches, and the verb the gate mechanically derives. There is
no stress defect. The VIOLATION is solely the taught-lexeme attribution artifact.

## Disposition (card option 2 — sidecar, measured cost per option)

- Reading change: ruled out — the reading is already correct; changing it would
  teach a wrong stress AND force a drill-clip re-bake (bake-bestof + ASR gate).
- Row lexeme attribution change: ruled out mechanically — the gate derives the
  lexeme from the primary surface `ушиб`, and no legitimate edit to the row can
  change pymorphy3's tie-break on that surface; replacing forms/POS fields does
  not enter `lexeme_primary_lemma`. The verb-paradigm form-set contamination on
  this noun row is a **separate content defect** (follow-up card, not a gate lever).
- **Chosen: lemma-scoped VERIFIED sidecar row** in `scripts/data/ru-stress-verified.jsonl`
  with the dictionary citation above — the precedent mechanism
  (FIX-RU-STRESS-STOIT-COST-001 / FIX-RU-LINT-STRESS-MARKS-001). Zero audio impact:
  the reading field is untouched, so no re-bake, no manifest change, no ASR numbers.
  Lemma-scoped to `ушибить`: licenses ONLY this taught-lexeme attribution of the
  surface; any other lexeme claiming it still goes VIOLATION; the token path can
  never fire lemma-scoped rows (`lemma is None` there).

## Audio dependency — measured

Drill clip bakes from the `readings` field; `readings[0].text` is unchanged
(`уши́б`, NFC, as served since the batch). `git show --stat a5f582bf`: only
`scripts/data/ru-stress-verified.jsonl`. Re-bake required: NO.

## Live assertions

- Parent `77ae0dda`, pristine worktree: gate exit **1** (`gate-red-at-parent-77ae0dda.log`).
- Fix `a5f582bf`, pristine worktree: gate exit **0**, VERIFIED 43→44, no other class moved
  (`gate-green-at-fix-pristine.log`).
- `--explain 'уши́б' --lemma 'ушибить'` at fix: verdict **SIDEWAY_LICENSED**.
- Allowlist untouched; vendored table + gate untouched (hard rules honored).
- CI schemas run on the fix sha: see `gates.log` (step table, run id).
