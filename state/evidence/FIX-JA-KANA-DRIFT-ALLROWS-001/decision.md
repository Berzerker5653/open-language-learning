# FIX-JA-KANA-DRIFT-ALLROWS-001 — decision record

Card: board `t_3d0aa3b4` (lts board), spawned by `FIX-JA-SURU-VS-POS-TAXONOMY-001`
decision §7.1. Measurements behind every number here: `census.py`/`probe.py`/
`rule-shape.py` and their `*-HEAD.txt` outputs in this directory; run-2
re-verifications in `gates.log`.

## Premise corrections (measured at open, before any edit)

1. The board body put the `は`-topic particle in the *missing-kana-form* arm.
   Measured: the row carries a hiragana form (`は`, `script: "hiragana"`); it is
   caught by the **equality** arm, and it is the ONLY new coverage the equality
   arm gains besides `ja.lex.edu.kachou` (rule-shape M3, fresh run in gates.log §3).
2. The board body said `ja.lex.edu.kachou` "needs dictionary adjudication: 課長
   reads かちょう; かいちょう is a variant reading". Measured against the repo's
   own jmdict-simplified 3.6.2 build (dictDate 2026-11-02, `jmdict-kachou.txt`):
   the adjudication flips the direction — see `kachou-disposition.md`.

## D1 — V1 drift arm: POS-blind, per kana script, comparison semantics UNCHANGED

Every form in script S must equal the row's first declared reading in script S,
for S ∈ {hiragana, katakana}. Only the scope moves (verb → all rows) and the
script pairing generalizes (hiragana-only → same-script per kana script).
Non-weakening is measured, not asserted: the verb-flagged set is identical
old-vs-new (`[] == []`, lost 0 / gained 0) and M2 measures 0 verb rows carrying
a kana form only in katakana, so the katakana pass cannot excuse anything the
old hiragana arm rejected for a verb row.

## D2 — V1 surface arm: POS-blind and script-aware

A row that declares a kana reading must carry at least one kana form in ANY kana
script. This is what makes the 7 katakana-loanword rows (プレート/ぷれーと,
エネルギー/えねるぎー, エコカー, ヘッドライン, アルバム, デバイス, ガイドツアー —
measured ARM B in post-shape.txt) pass on the rule itself instead of on 7
allow-list entries: their taught surface IS the katakana form, and V1 never
compares one kana script against the other. Pinned by
`AllRowsKanaDrift.test_katakana_surface_satisfies_the_surface_arm`.

## D3 — the two greeting rows are fixed in data, not exempted

`ja.lex.greeting.konnichiwa` and `ja.expr.introduction.hajimemashite` carried
their kana form with NO `script` tag at all — measured to be the only two form
fields pack-wide without one, which is why every script-keyed check was blind to
them. Fix: add `"script": "hiragana"` (plus a dated notes annotation). No `text`
changed, so nothing the audio bake is fed changes (the bake consumes
`readings(script)`); `pick_reading`'s chosen reading is proved identical
before/after by the M4 simulation, and the lane banks disk sha == manifest sha
for both clips (`audio-invariance.py`, gates.log §4). **No re-bake, no ASR.**

## D4 — exactly one new allow-list entry: `ja.lex.functionword.ha-topic`

The topic particle is spelled は and pronounced わ; the row deliberately declares
both kana readings (JMdict ent_seq 2028920, dictionary info "pronounced わ in
modern Japanese"), and the audio bake is fed the first one (わ) — the clip is
correct. This is orthography, not drift.

REJECTED alternative, kept as measurement: loosening the arm to "form matches ANY
declared same-script reading" would pass both particle rows (M1 sizes the
population: exactly 2 rows pack-wide, `ha-topic` and `he`) with no allow-list.
It is strictly weaker than the shipped comparison, because any drifted row could
then silence the gate by declaring a second reading equal to its drifted form.
The card forbids weakening the arm, so the exception is named, allow-listed, and
pinned load-bearing by
`AllRowsKanaDrift.test_particle_orthography_exemption_is_load_bearing` (the
loosened shape is asserted to stay red on a synthetic copy of the row).

## D5 — `ja.lex.edu.kachou`: ALLOW with dictionary reason + follow-up card

The dictionary-correct fix is reading かちょう → かいちょう (and romaji kachou →
kaichou) — full adjudication in `kachou-disposition.md`. The reading is exactly
what the audio bake is fed and K-65 binds the media manifest `text` to the
declared reading, so changing the reading without re-baking that clip would red
the audio gate and ship a pack whose audio says 課長 while its surface says 快調.
One clip of re-take + ASR is a pack-audio lane on the BOSGAME runtime, budgeted
as board card `FIX-JA-KACHOU-READING-REBAKE-001`. Meanwhile the generalized V1
enumerates the row every run as ALLOWED-with-reason — visible, not invisible as
it was while the row sat outside the verb scope as a noun.

## Subsumption record — what the generalization takes out of VsClassDisposition

Nothing was dropped. V1 now covers the form==reading relation for all 38 vs rows
(`test_all_38_vs_rows_are_inside_v1_scope` proves every one of them is inside
the arm: each declares a kana reading AND carries a kana form), so that relation
is no longer `VsClassDisposition`'s unique coverage. The stopgap stays because
V1 subsumes ONLY that internal relation, measured in
`test_vs_class_pin_covers_more_than_v1_does`: V1 never checks the POS label (the
38 stay noun only because the pin says so), never pins an exact kana value (a
form+reading moved together is V1-clean), and never checks kana-form cardinality
(a duplicated kana form is V1-clean). Suite grew 15 → 27 (12 new
`AllRowsKanaDrift` controls).
