# FIX-RU-LEX-PRTF-LEXEME-SCOPE-001 — write-up

Board `t_c8a4fd7d` · parent `t_3fec2078` (`FIX-RU-SUP4-BRUISE-FORMS-001`, code
`fcbe9656`) · lane notes (the decision record):
`state/notes/FIX-RU-LEX-PRTF-LEXEME-SCOPE-001.md`

## 1. What was wrong
A `part_of_speech: adjective` row whose headword is a participle used as an
adjective teaches one word and, for 19 of them, credited the source verb's
whole finite paradigm:

| row | teaches | also credited (wrong lexeme) |
|---|---|---|
| `ru.lex.argue4.vveshennyy` | взвешенный — balanced, weighed | взвесил, взвесила, взвесит, взвесить, взвесь |
| `ru.lex.critical3.obvinyaemyy` | обвиняемый — defendant | обвиняет, обвиняла, обвинять, обвиняй |
| `ru.lex.sci.garantirovannyy` | гарантированный — guaranteed | гарантировал, гарантируют, гарантировать |
| … 16 more (argue4, critical2, critical3, instructions, neg3, neg4, prof, prof3, prof4, sci, sci4, soc2, soc3, soc4) | | |

Measured on the parent's ledger commit: **19 rows, 1071 credited surfaces, 391 of
them not adjectival** — 254 VERB/INFN (plus a few NOUN-only), 88 PRTS, 49 GRND.
An independent re-census (this lane) reproduced exactly the 19 rows the parent's
sweep flagged under `other_pos_foreign_surfaces / top_parse_pos: PRTF`.

## 2. Why the parent's guard could not catch it
`POS_CLASS_COMPAT` answers *"may this lexeme supply this row at all"* — and a
participle (PRTF) may legitimately supply an adjective row, so the row passes.
The overreach happens one level down: pymorphy3 builds `Parse.lexeme` for a
participle out of the **whole source verb**, so the append inherited
finite/infinite forms with it. Different bug, different lever: the parent needed
a refusal; this needed a **scope**.

## 3. The consumer, and why "over-credit" is a correctness bug
`used_targets` and `build_writing_tasks` are forms-list-driven: a written token
credits a target only if it normalizes to a surface in that row's `forms[]`
(`state/notes/FIX-WRITE-PRACTICE-FORMS-001.md`, pin
`tests::writing_check_ru_inflected_forms_light_usage_chips`). So while
`взвешенный` listed `взвесил`, a learner who wrote *he weighed* lit the card
teaching *balanced*. The chip is the app asserting "that word you wrote is the
word this card teaches"; for a finite verb form the assertion is false. Candidate
(b) — accept current behavior with a rationale — is therefore **rejected**.

## 4. Decision (a): adjectival surfaces only
`LEXEME_SCOPE` in `scripts/derive-ru-forms.py`, keyed by the row's declared POS:

```python
LEXEME_SCOPE: dict[str, set[str]] = {
    "adjective": {"ADJF", "ADJS", "COMP", "PRTF"},
}
```

A lexeme member is credited only if its **own** dictionary-attested parse (the
existing doctrine — predictive parses stay refused) is in that set. Kept: the
full adjectival and full participial paradigm (including the participle's own
active forms `обвиняющий`, `взвесивший` and every case form of the taught
surface, which is what keeps substantivised participles like `обвиняемого`
writable), short adjectives and comparatives. Refused: VERB/INFN (the verb's
finite paradigm), GRND (gerund: adverbial, never an adjective inflection), PRTS
(short passive participle: the verb's voice paradigm — and already outside the
classes the lane's own census accepts for an adjective row, so generator, content
and census end up on one rule instead of two).

Only `adjective` is keyed. Every other declared POS keeps whole-lexeme behavior,
so no row outside this card's decision changes content; `POS_CLASS_COMPAT` and
its `pos-mismatch` refusal are untouched, verified drift-neutral (§6).

## 5. Applied to content
`repair_prtf_rows.py` (dry-run by default) imports `LEXEME_SCOPE` from the
generator so the two cannot drift apart, and refuses to write unless:
each line's untouched round-trip is byte-identical (no unrelated bytes move), the
headword is never a removal candidate (18 of these 19 rows never set
`is_primary`), and **no surface it removes is one the generator would want to
re-append** — the repair proves its own agreement with the filter before
touching a file.

```
adjective_prtf_rows: 19   rows_repaired: 19
surfaces_kept: 680        surfaces_removed: 391
```

Per row (forms before → after): argue4 46→26 ×2, critical2 45→27, critical3
58→39 ×2, instructions 46→26, neg3 96→65, neg4 58→39 ×2, prof 47→26, prof3
45→26 & 46→27, prof4 46→26, sci 58→39, sci4 76→53, soc2 46→26 & 76→53, soc3
45→26, soc4 75→52. Every row stays multi-form and `status: draft`; each carries
a dated provenance sentence naming the scope applied.

## 6. The lock that makes it stick (and how it is measured)
`derive-ru-forms.py --check` is not merely idempotence here: it re-evaluates what
the generator would append to each row, and **every removed surface is still in
the lexeme**. If the scope filter had failed to exclude those classes, `--check`
would see them as new forms and report drift.

```
entries 4651, touched 0, added_forms 0,
multi_before 4406 == multi_after 4406,
skips: no-new-forms 4611, phrase-or-unparsed 24, predictive-only 10,
       pos-mismatch:GRND 3, :NOUN 1, :PRCL 1, :VERB 1     (unchanged: the guard
       still refuses exactly the 6 rows it refused before this card)
```

`check_idempotence.py` re-runs the repair and requires 0 rows / 0 surfaces still
out of policy (green: 19 rows, 0 out of policy).

## 7. Independent proof (`verify_policy.py`, exit 0, 0 failures)
Re-derived from the tree + pymorphy3 without reusing the repair's decisions:
19 rows checked; **661 credited non-headword surfaces each carry a
dictionary-attested parse inside the scope**; 391 surfaces absent versus the card's base commit `002e6fc2` and
absent from storage (nothing half-removed); headword, readings, glosses,
`part_of_speech`, gender, level, status and `is_primary` marks byte-identical to the base commit; no duplicate surfaces under the app's token normalization; line counts
unchanged in all shards.

## 8. Sweep counters re-banked (`sweep_pos_forms.py`, same script as the parent's)
| counter | parent lane | this card |
|---|---|---|
| `B_other_pos_foreign_surfaces` | 23 | **4** |
| `B_rows_with_pos_impossible_surface` | 24 | **5** |
| `B_impossible_surface_count` | 479 | **137** |
| `A_top_parse_pos_mismatch` | 5 | 5 (untouched — no POS relabels here) |

The arithmetic cross-checks the two lenses: the census counted 342 surfaces
outside `{ADJF, ADJS, COMP, PRTF, GRND}`, exactly this lane's 391 removals minus
the 49 gerunds the census tolerated. The 4 survivors (`устав`, `отлив`,
`дорого́й`, `петля`) belong to `FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001`
(`t_670a6543`) — a POS-label/reading adjudication, not this class.

## 9. Audio: zero impact, measured
Forms-only: headword, readings and `media/manifest.jsonl` are byte-identical to the
base commit `002e6fc2`, and `generate-pack-audio.py` feeds the engine from those fields, so no clip
input moved. Verified rather than assumed: `verify_policy.py` hashes all **19
clips on disk against their manifest `sha256` (19/19 match)** and diffs the
manifest against the base commit (identical). No re-bake, no manifest edit, no ASR re-gate.

## 10. Accepted consequence, measured and escalated
Removing a surface removes its writing-practice credit. `coverage_census.py`:
pack-credited surfaces **72,765 → 72,548**; 217 surfaces no longer credited
anywhere; **2 are used by the pack's own learner text** — `сломан`
(`ru.sent.sup.problems.06`) and `сломана` (`ru.sent.sup.travel.03`,
`ru.sent.sup4.trv03.04`) — the short passive participle of `сломать` used
predicatively ("the chair back was broken"). No row anywhere teaches them: there
is no `сломать` row at all.

A short passive participle belongs to the **verb**, so the honest fix is a verb
row (or re-authoring the sentences), not re-widening the adjective row — which
would make content contradict the recorded policy and re-open the census class
this card closed. Filed as `FIX-RU-LEX-SHORT-PARTICIPLE-COVERAGE-001`
(board `t_16c6bb8a`, child of this card). Scale: the pack already carries 782
untaught learner-text tokens at HEAD (measured by `t_670a6543`), so this adds 2,
not a class — and the alternative (keep PRTS) would have re-imported 88 verbal
surfaces and left all 19 rows flagged by the census under its own definition.

## 11. Gates
`battery/gate-battery.sh` = the parent lane's 10 steps plus this card's four
locks. First pass: 12/14 exit 0; the two reds were worktree environment, not
content — `langpack_test` failed on `error[media_unbuilt]` (5892 assets, none
present: pack audio is not committed; CI restores it from published archives) and
`writing_practice_pin` failed to compile on `tauri::generate_context!()` needing
the built frontend `apps/desktop/dist` (exists only in the shared tree).
`battery/gate-rerun.sh` re-ran exactly those two with the external assets
mirrored by symlink (nothing about the lexicon changed between runs);
`battery/exits-final.tsv` is the combined view and `battery/gates.log` carries
the reason inline.

One tooling defect found while banking this: `verify_policy.py` originally
compared the repaired rows against `HEAD`, which reported
`surfaces_removed: 0` once this lane had committed — a true statement about the
wrong thing. It now pins `BASE_REV` (default `002e6fc2`, the commit the card
opened at, overridable) and reports **391**, which is the claim the proof is
supposed to make. Any proof that compares a repair against `HEAD` goes stale the
moment the repair lands; pin the base.

## 12. How it was executed (shared-tree discipline)
`t_670a6543` had given up mid-flight and left **uncommitted** content in the
shared tree — `critical3/sci3/shopping/study2/synthesis4.jsonl`, `media/manifest.jsonl`
(278 lines) and WORD-TIMING-001 evidence — and two of this card's rows
(`ru.lex.critical3.podozrevaemyy/obvinyaemyy`) live in `critical3.jsonl`, the
same file that lane had dirty. Gate exits in the shared tree would have measured
both lanes at once.

So: worktree at the parent's ledger commit (`git worktree add
<scratch>/prtf-wt -b fix/ru-prtf-lexeme-scope 002e6fc2`), all edits and the whole
battery there. **Run 1 died at its iteration budget after `git update-ref`
(fast-forward `main` 002e6fc2→d187f92e) and before reconciling the working copy**,
and its `land_shared_tree.py` then false-aborted: a bare fast-forward leaves the
shared index on BASE, so porcelain reports this lane's own paths as staged — the
guard that is correct pre-fast-forward cannot tell that artifact from human
staging — and its `git checkout` used a hand-listed path subset that omitted the
evidence directory. **Run 2 completed the landing** with the fixed script (banked
here as `land_shared_tree.py`: path list derived from
`git diff --name-only 002e6fc2 d187f92e`, resumable row surgery, per-line
row-identity check): index re-read from HEAD, the 39 owned paths restored, the
2-row surgery applied to `critical3.jsonl`. Run 1's abort log is banked as
`land-shared-tree-run1-abort.log`, run 2's successful run as
`land-shared-tree-run2.log`, and `critical3-landed-verify.txt` is run 2's
verification (the reference to these files in §12 of the first draft pointed at
artifacts run 1 never produced; they now exist). The shared tree keeps the
sibling's WIP byte-for-byte — hash-stable across the landing (run-2 log),
`ustav` line 40 sha256[:16] `9bd03e6da40078b4` — with this card's 2 lines landed
under HEAD so a later commit by that lane cannot silently revert them.

**Hotspot for the next lane:** `languages/ru-RU/lexicon/critical3.jsonl` — two
live cards edit different lines (32–33 here, 40 there). Rebase on main first.

## 13. Files this card changes
- `scripts/derive-ru-forms.py` — docstring policy section + `LEXEME_SCOPE` + the
  member filter in `derive()`; behavior change is confined to adjective rows.
- 14 `languages/ru-RU/lexicon/*.jsonl` shards — 19 rows' `forms[]` + provenance note.
- `docs/04_LANGUAGE_PACK_SPEC.md` — lexeme-scope rule in the Lexicon section.
- `state/notes/FIX-RU-LEX-PRTF-LEXEME-SCOPE-001.md` (new) — decision record.
- `state/notes/FIX-WRITE-PRACTICE-FORMS-001.md` — the "whole lexeme" line marked
  superseded in part, pointing here.
- `tasks/ROADMAP.yaml`, `state/task-state.json`, `tasks/KANBAN.md` — ledger
  (this card's card already existed from the parent lane; the new follow-up card
  is registered).
- this evidence directory.
