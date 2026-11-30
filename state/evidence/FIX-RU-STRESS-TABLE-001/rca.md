# FIX-RU-STRESS-TABLE-001 — RCA: the RU stress-paradigm table `positions` scheme

Origin: LEARNER-REVIEW-M5-001 M5-D-006. Card premise: "positions are NOT stress
placements (вода=[[4]] — 2-vowel word; дом=[[2]]; хлеб=[[3]]; запчасть=[[6]] =
acute after с, impossible). Gate outputs INVALID incl. the M4 156-violation
baseline."

**Verdict: the corruption was REAL — for the two historical tables (M4 and M5
run-1 era) — and had ALREADY been fixed and rebuilt by FIX-M3-CONTENT-RU-002
RUN 2 (`d7de48f7`, 2026-11-29 15:54) ~2.5 h before this card opened. The card's
headline evidence mixes stale table state with a misread of the scheme.**

## The scheme (authoritative definition, now pinned by CI)

`positions[base]` = list of placement sets; a placement is the **1-based
CHARACTER INDEX of the stressed (acute) vowel in the accent-stripped base**.
NOT the index among vowels. This has been the documented scheme since
`d6bb9f66` ("position = index of the stressed vowel in the accent-stripped NFC
token, +1") and is what the pinned unit tests assert (`сло́во → {3}`,
`молоко́ → {6}`, `то́тча́с → {2,5}`). The acceptance invariant "positions ==
1-based stressed-vowel index in the stripped base" is satisfied by this
reading: `вода → [[4]]` because `вода́` has а at character 4.

Zalizniak source conventions (verified against the pinned checkout
`gramdict/zalizniak-2010 @ c39322c` and external authorities):

- **Acute ( ́ ) = main stress** → the registered placement.
- **Grave ( ̀ ) = optional/secondary stress** (5,951 lines in the 6th ed.) —
  e.g. `за̀пча́сть`, `э̀косисте́ма`, `бо̀й-ба́ба`. NOT a placement; it must not
  shift the acute index either. External confirmation: gramota metaslovar
  `ЭКОСИСТÉМА ... может произноситься с дополнительным ударением: э̀косисте́ма`;
  ru.wikt `за̀п-ча́сть` IPA `[ˌzapˈt͡ɕæsʲtʲ]`; Зализняк's main stress for
  запчасть is а5 — the common intuition "за́пчасть" is NOT the dictionary norm.
- **Two acutes (tóтча́с) = two admissible stresses** → registered as the
  combined set PLUS singleton expansions.

## How the scheme diverged (build script vs source parse) — the real bug

| build | commit | placement formula | mechanical anomalies (placement landing on a non-vowel) | запчасть | экосистема | тотчас |
|---|---|---|---|---|---|---|
| RUN 0 | `d6cd165c` (11-29 06:28, FIX-M3-CONTENT-RU-001) | raw combining-acute index in the NFC token | **3,997** / 104,239 surfaces | `[[6]]` (= `с`) | `[[9]]` (= `м`) | `[[2,6]]` (no expansions, wrong index) |
| RUN 1 | `d6bb9f66` (11:27, FIX-M3-CONTENT-RU-002 RUN 1) | raw index minus preceding ACUTES only | **3,234** | `[[6]]` | `[[9]]` | `[[2],[2,5],[5]]` (fixed) |
| RUN 2 | `d7de48f7` (15:54, FIX-M3-CONTENT-RU-002 RUN 2) | raw index minus ALL preceding combining marks | **0** | `[[5]]` ✓ | `[[8]]` ✓ | `[[2],[2,5],[5]]` ✓ |

The skew = the number of combining marks preceding the acute (grave-marked
heads, and the Nth acute in dual-stress tokens). For mark-free single-acute
tokens all three schemes agree — which is why the historical recipe pair
`вода=[[4]] / город=[[2]]` "held" while 3–4k grave/dual-stress placements were
wrong. **The M4 "156 allowlisted violations" baseline was produced by the
RUN-0 table and is invalid, exactly as M5-D-006 asserted.**

## Why M5-D-006 read it as "not stress placements"

- `запчасть=[[6]]` was TRUE of the table M5 read (pre-`d7de48f7`) — a genuine
  anomaly ("acute after с"). The 15:54 rebuild already replaced it with `[[5]]`.
- `вода=[[4]]` is identical in ALL three tables. Under the implemented
  char-index scheme it is the *correct* placement; only a vowel-count
  expectation ("2-vowel word ⇒ ≤2") makes it look impossible. The scheme was
  never vowel-count. (The M5 ledger's own fix-note then wrote "вода[[3]]-class
  ground truth", which is consistent with neither scheme.)
- Consequence for the card's premise: "the table cannot be used as authority
  until rebuilt" was correct policy when written, and is now satisfied: the
  table on main **is** the rebuild (verified byte-identical below), and a
  mechanical invariant test now guards it in CI so a corrupt table can never
  pass the gate again.

## Rebuild provenance (this card)

Fresh clone `gramdict/zalizniak-2010 @ c39322c`, rebuilt with the vendored
`--build-table` on the repo venv:

```
wrote .../table-rebuilt.json.gz: 104239 surfaces, 105401 heads, 109866 dict lines
json-payload sha256 committed: eac18e3835450efbcf4fbc7a3c00a3a5b86e5503a57b89348a6f8ed506551a05
json-payload sha256 rebuilt : eac18e3835450efbcf4fbc7a3c00a3a5b86e5503a57b89348a6f8ed506551a05
```

**The vendored `scripts/data/ru-stress-paradigm.json.gz` is byte-identical to a
fresh rebuild from the pinned source with the current build code — no content
change was needed or made.** `format=ru-stress-paradigm-v1b`, `lines=109866`.

## New gate baseline (re-run ONCE per contract — see gates.log)

`check-ru-stress-paradigm.py --check` under the repo venv with the valid table:
**5,243 tokens checked; 4,492 SUPPORTED / 625 UNVERIFIED / 45 SUSPECT /
81 VIOLATION; 81/81 allowlisted, 0 NEW violations → gate OK.** The new
baseline is **81 allowlisted violations** (was 156 under the corrupt RUN-0
table; the 156→93→81 walk is the FIX-M3-CONTENT-RU-002 fix ladder, each
reduction external-dictionary spot-checked). Do not compare content against
the corrupt-table 156 baseline.

## Permanent protection (shipped by this card)

`scripts/test_check_ru_stress_paradigm.py` (already a CI python-battery step)
gains `table_invariant()`:
1. every placement lands on a VOWEL of the stripped base (fails RUN-0 by 3,997,
   RUN-1 by 3,234 — mechanical, no linguistic judgment);
2. combined dual-stress placements imply their singleton expansions;
3. `placement_heads` keys are registered placements of their base;
4. 11 hand-checked ground-truth words with EXTERNAL provenance (gramota
   metaslovar paradigms / ru.wikt IPA), independent of the Zalizniak source:
   вода=[[4]] город=[[2]] дом=[[2]] хлеб=[[3]] молоко=[[6]] яиц=[[2]]
   запчасть=[[5]] экосистема=[[8]] папа=[[2]] слово=[[3]] тотчас=[[2],[2,5],[5]];
5. self-tests ("teeth"): synthesized corrupt tables reproducing the historical
   corruption shapes must be rejected by the scanner.

RU stress adjudication may again use the vendored table as authority (alongside
the external-dictionary method, which remains mandatory for cross-source
disputes per M4-D-012). LEARNER-REVIEW-M6-001's gate ("the vendored table is
NOT authority until FIX-RU-STRESS-TABLE-001 ships") is satisfied.
