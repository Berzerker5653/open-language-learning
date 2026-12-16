# Stress adjudication — new reading `слома́ть` (ru.lex.instructions.slomat)

Card `FIX-RU-LEX-SHORT-PARTICIPLE-COVERAGE-001` (board `t_16c6bb8a`). A NEW lexicon row
carries a NEW stress-marked reading, so per the lane posture (see
`state/evidence/FIX-RU-STRESS-SUP4-BRUISE-001/adjudication.md` for the precedent) the
reading is adjudicated against the vendored Zalizniak-2010 grammatical dictionary
(github `gramdict/zalizniak-2010`, pinned checkout `c39322c`) as vendored into
`scripts/data/ru-stress-paradigm.json.gz` — the same authority `scripts/check-ru-stress-paradigm.py`
runs on in CI. The allowlist (`scripts/data/ru-stress-allowlist.jsonl`) and the
`VERIFIED` sidecar (`scripts/data/ru-stress-verified.jsonl`) were NOT touched: the reading
is table-corroborated outright, so no licence is needed and none was manufactured.

## Verdict: table-corroborated — сломать attested [[5]] = слома́ть

Gate explanation, banked verbatim (`--explain`, the gate's own adjudicator):

```json
{
 "surface": "слома́ть",
 "base": "сломать",
 "claimed_placements": [
  5
 ],
 "table_placements_for_base": [
  [
   5
  ]
 ],
 "in_heads": true,
 "placement_convention": "1-based CHARACTER index of the accented letter in the accent-stripped base (по́лка=[2], сто́ит=[3], стои́т=[4])",
 "top_parse": {
  "normal_form": "сломать",
  "tag": "ИНФ,сов,перех"
 },
 "verb_personal_form": false,
 "verdict": "CORROBORATED",
 "usable_as_correction_evidence": false,
 "advice": "the table attests the served placement itself — there is no stress defect to file here"
}
```

(The sweep counts every stress-marked token as SUPPORTED/UNVERIFIED/SUSPECT/VERIFIED;
`--explain` labels the single-token adjudication `CORROBORATED` — the placement the pack
serves is attested for this very base. `usable_as_correction_evidence: false` is correct
and unrelated: that flag marks corrections to *other* rows, and here there is nothing to
correct.)

- Placement convention (gate docstring, AUDIT-RU-STRESS-TABLE-001): 1-based character
  index of the accented letter in the accent-stripped lowercased token —
  с1 л2 о3 м4 **а5** т6 ь7 → `[5]`.
- `in_heads: true` — `сломать` is itself a dictionary headword, so this is not the
  wrong-head attribution class (the `доро́гой`/`уши́б` homograph problem): the reading's
  placement is attested under the entry's own primary-form lemma, exactly what the
  gate's taught-lexeme rule demands.
- Full-gate re-run at this row (`scripts/check-ru-stress-paradigm.py --check`, battery step
  `ru_stress_gate`): **exit 0, `tokens checked: 6281 {'SUPPORTED': 5565, 'UNVERIFIED': 624, 'SUSPECT': 48, 'VERIFIED': 44}`, 0 new violations** —
  the class counts are byte-identical to the parent lane's banked baseline except the
  reading this card added; `VERIFIED 44` unchanged means the parent's sidecar licences
  are untouched.

## Audio-side stress check (piper/espeak)

`piper` phonemizes with espeak-ng, and espeak-ng **ignores U+0301** (and a mark can garble
its G2P — RU-STORIES-MEDIA-001 lesson), so the clip is fed the UNMARKED surface `сломать`
and the render's stress placement is certified from the phonemizer itself:

```
$ /usr/sbin/espeak-ng -v ru --ipa сломать
sɭʌmˈɑtʲ
$ /usr/sbin/espeak-ng -v ru --ipa слома́ть
sɭʌmˈɑtʲ
```

The primary stress marker `ˈ` precedes `ɑ` — stress on the second syllable, the same
placement the vendored table attests for the taught lexeme. Marked and unmarked input
fold to the identical phonemization, so the feed deviation changes nothing audible and
only avoids the G2P garble class.

## The short-form surfaces

`сломан / сломана / сломано / сломаны` live in `forms[]` UNSTRESSED (the whole pack's
convention: `forms[]` carries plain surfaces, stress lives only in `readings`), so the
stress gate never evaluates them and no placement claim is being made for them. For the
record: Zalizniak encodes the verb's past/passive paradigm by stress class rather than
printing every form as a surface — the vendored surface index has no entry for these
bases, which is the gate's documented `UNVERIFIED`-by-construction class, not a conflict.

## Reproduce

```
python3 scripts/check-ru-stress-paradigm.py --explain 'слома́ть'
python3 scripts/check-ru-stress-paradigm.py --check
espeak-ng -v ru --ipa сломать
```
