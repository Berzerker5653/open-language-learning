# FIX-RU-LEX-SHORT-PARTICIPLE-COVERAGE-001 — сломан/сломана now have a lexicon home

Board `t_16c6bb8a`, child of `FIX-RU-LEX-PRTF-LEXEME-SCOPE-001` (`t_c8a4fd7d`). Closed 2026-12-16.

## What happened

The scope repair removed 391 source-verb surfaces from 19 participle-adjective rows and
its census measured the accepted consequence: 217 surfaces credited nowhere, exactly 2 of
them used by the pack's own learner sentences — `сломана`
(`ru.sent.sup.travel.03`, `ru.sent.sup4.trv03.04`) and `сломан`
(`ru.sent.sup.problems.06`). They are the short passive participle of `сломать` used
predicatively (*the shelf / the chair back WAS BROKEN*), and no row in
`languages/ru-RU/lexicon/` credited them (there was no `сломать` row at all), so a learner
writing the word the pack itself prints got "not in dictionary".

**Decision: card candidate (a) — a proper verb row.** The short participle belongs to the
verb; the adjective row `ru.lex.instructions.slomannyi` was NOT re-widened (that would put
content back against the recorded `LEXEME_SCOPE` policy the parent just closed).
Candidate (b) (re-authoring the 3 sentences) was not needed once (a) was viable — the
sentences are good learner text.

## The row

`ru.lex.instructions.slomat`, `languages/ru-RU/lexicon/instructions.jsonl:14` — placed
directly after its participle-adjective sibling `ru.lex.instructions.slomannyi`, the card
that teaches the same event word adjectivally. Declared `verb`, reading `слома́ть`,
gloss *to break*, `forms[]` = 46 surfaces produced by the generator (`derive-ru-forms.py
--write`), i.e. the dictionary-attested whole-lexeme paradigm (`verb` is deliberately
unkeyed in `LEXEME_SCOPE`, so it keeps the verb paradigm a verb owns) — which includes the
short passive forms `сломан / сломана / сломано / сломаны` (PRTS) plus the finite,
infinitive, participial and gerund classes.

**Stress:** adjudicated against the vendored Zalizniak-2010 table at its pinned checkout
`c39322c` exactly as the bruise precedent does — `--explain 'слома́ть'` →
`table_placements_for_base [[5]]`, `in_heads: true`, verdict `CORROBORATED`; gate
`--check` exit 0 with class counts unchanged (`VERIFIED 44`, no allowlist/sidecar change —
see `adjudication.md`).

**Audio:** a new row is an audio-addressable item, and the audit makes a missing row an
error in every mode (`media_asset_missing`) — so this lane DID need a clip. Baked with the
proven piper lex fast-lane recipe (`bake_lex_clip.py`): multi-voice ladder, winner
`ru_RU-ruslan-medium`, normalized through the pack pipeline's own `normalize_wav`,
0.569 s. Fed the UNMARKED surface (espeak-ng ignores U+0301 and marks garble its G2P); the
render's stress placement was certified from the phonemizer instead — `espeak-ng --ipa
сломать` → `sɭʌmˈɑtʲ`, matching the table. Manifest row appended with the on-disk sha256
(`1de4211d…`); production ASR re-gate `qa-asr.py --ids` → **PASS ratio 1.0, heard
"сломать."** (`asr-regate.jsonl`, `lex-report.jsonl`). No pack version bump — version bumps
live in publish commits (the two nearest content lanes and this one all hold that rule).

## The lock (census)

`coverage_census.py` re-runs the parent's measurement **non-vacuously**: an ADDITION makes
a same-HEAD diff trivially green, so it compares the lexicon at the parent's pre-repair
base `002e6fc2` against this tree. Result (`coverage-census.txt`):

```
credited_at_base 72765 → credited_now 72568
surfaces_dropped_by_scope_repair_still_uncredited: 197  (was 217)
stranded_in_learner_text: 0                              (was 2)
probe сломан/сломана/сломано/сломаны/сломать: credited_now=True
```

All four short passive forms are credited; the two surfaces the pack writes are no longer
stranded; 20 of the 217 strandings are re-credited by this one row (the rest stay out —
finite verb surfaces of unrelated lexemes the pack never writes).

## Gates

`gate-battery.sh` in an isolated worktree at the shared-tree tip `0f22178a`
(the shared tree carries `t_670a6543`'s uncommitted lexicon+audio WIP and cannot give
attributable exits): **12/12 exit 0** (`battery/exits.tsv`) — `validate_handoff
--require-explicit-ledger-records` (PASS, 7630 data files; the one WARN naming this card
was the missing ledger record, which the closing commit adds), `check-ru-stress-paradigm
--check` + sidecar test, `derive-ru-forms.py --check` (entries 4652, touched 0, added 0 —
content and generator agree, the row's forms[] are exactly what the generator produces
under the current scope policy), langpack `validate|lint|test` 0 errors, `qa_stories` 20
PASS / 0 FAIL, both audits, this card's census, and the writing-practice pin
`tests::writing_check_ru_inflected_forms_light_usage_chips`.

**Media hygiene note:** the fresh worktree inherited two disk clips whose bytes disagree
with the committed manifest (`ru.lex.critical3.ustav`, `ru.lex.synthesis4.zamer` —
`t_670a6543`'s in-flight re-bakes in the shared tree, same two the parent lane hit). They
were re-pointed from the published 0.5.6 archive copies whose sha256 equals the committed
manifest rows (`9b63a502…`, `19df44d8…`); attribution by exclusion — this lane touches
neither row.

## Shared-tree landing

Landed on `main` (which had advanced only within this lane's session window) by the
explicit-path fast-forward pattern, with a surgery on `languages/ru-RU/media/manifest.jsonl`:
that file is dirty in the shared tree from `t_670a6543`'s uncommitted re-bake rows, so the
lane's single appended row was applied to the dirty file line-wise (their bytes preserved,
verified), then the index for that path was aligned to the new tip so nothing of theirs is
staged. `instructions.jsonl`, `tasks/`, `state/` landed by worktree restore. See
`landed-verify.txt`.

## Follow-up (recorded, not absorbed)

The new manifest row references an id the **published ru archive (0.5.6) does not carry**,
so CI's audio-restore step will stay red on packs that fetch the published archive until a
republish lands. That is the standing owner-gated republish card `t_55446456`
(`RU-REPUBLISH-057-001`); this card's row joins its pending set (commented there). No
version bump on this card per the lane rule.
