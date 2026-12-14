# FIX-JA-STORIES-QA-BAND-001 — ja story band derivation (DERIVED, not guessed)

Card decision (2): band VALUES are derived as sentences -> hosting unit(s)
-> goal_id -> goals.yaml band — the same mapping `tools/pool_census.py`
ja-chain mode uses (`goal_band_map`: `x['id']: x['band'].upper()` over
`curriculum/goals.yaml`; unit band: `goal_band.get(unit['goal_id'])`;
sentence hosts: union over `activities[].content_refs`). Stories whose
sentences span bands take the HIGHEST (frontier-most) band.

Band ladder used for "highest": `on-ramp < a1 < a2 < b1 < b2`
(goals.yaml band vocabulary: on-ramp, A1, B1, A2, B2 — measured
Counter({'B2':27,'A1':21,'B1':14,'A2':10,'on-ramp':5}) over 77 goals).
Story yaml values are lowercase to match the budget-band names of
`tools/vocab-budget-check.py` (`BUDGET = {a1,a2,b1,b2}`) and the RU
id-segment convention.

Machine-readable per-sentence derivation: `sim/ja-band-derivation.json`
(same directory). Generated with the pool_census mapping over
`languages/ja-JP/curriculum/units/*.yaml` + `curriculum/goals.yaml`.

## ja.story.at-the-shop -> band a2
| sentence | hosting units -> bands |
|---|---|
| ja.sent.greet-day | UNHOSTED (no unit content_ref; census "UNREACHABLE" shape — contributes no band) |
| ja.sent.what-is-this | ja.unit.this-and-that, ja.unit.subject-ga -> A1 |
| ja.sent.how-much | ja.unit.shopping-prices -> A1; ja.unit.shopping-money -> A2 (SPANS A1+A2) |
| ja.sent.hundred-yen | ja.unit.shopping-prices -> A1 |
| ja.sent.buy-bread | ja.unit.shopping-prices -> A1 |
| ja.sent.thanks-polite | ja.unit.politeness-basics -> on-ramp |

Bands spanned: on-ramp, A1, A2 -> highest = **A2** -> `band: a2`.

## ja.story.first-day -> band a1
| sentence | hosting units -> bands |
|---|---|
| ja.sent.greet-morning | ja.unit.greetings-times -> on-ramp |
| ja.sent.nice-meet | ja.unit.introduce-yourself -> on-ramp |
| ja.sent.my-name-wa | ja.unit.introduce-yourself -> on-ramp |
| ja.sent.this-is-book | ja.unit.this-and-that, ja.unit.subject-ga -> A1 |
| ja.sent.book-expensive | ja.unit.describe-things, ja.unit.adjective-not-and-was -> A1 |
| ja.sent.greet-day | UNHOSTED (as above) |
| ja.sent.see-you-tomorrow | ja.unit.partings -> on-ramp |

Bands spanned: on-ramp, A1 -> highest = **A1** -> `band: a1`.

## ja.story.my-day -> band a1
| sentence | hosting units -> bands |
|---|---|
| ja.sent.wake-up | ja.unit.daily-routine -> A1 |
| ja.sent.eat-breakfast | ja.unit.daily-routine -> A1 |
| ja.sent.go-school | ja.unit.go-to-places -> A1 |
| ja.sent.what-time | ja.unit.telling-time -> A1 |
| ja.sent.three-oclock | ja.unit.telling-time -> A1 |
| ja.sent.come-home | ja.unit.go-to-places -> A1 |
| ja.sent.sleep-night | ja.unit.daily-routine -> A1 |

Bands spanned: A1 only -> **A1** -> `band: a1`.

## Notes
- `ja.sent.greet-day` being unhosted is pre-existing (identical UNREACHABLE
  shape in pool_census band buckets); this card does not fix hosting — out
  of scope, recorded here because it touched both at-the-shop and first-day.
- Investigation (card decision 3): the vocab/new-lemma + stress sections are
  RU-morphology machinery — WORD_RE's token class is Cyrillic-only and
  lemmatization runs pymorphy3's RU task data. Measured: 0 of 1090
  ja-JP sentence rows contain a single Cyrillic letter (gate battery,
  `gates.log` LEG 1) -> those sections can never count a token on ja text.
  They are now gated off per pack-script (no-Cyrillic-in-pack predicate)
  and each story records a named `sections_skipped` NOTE. A ja-vocab/stress
  gate needs its own kana/kanji-aware design (future card), not this check
  silently disabled.
