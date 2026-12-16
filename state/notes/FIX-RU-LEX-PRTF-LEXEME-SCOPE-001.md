# FIX-RU-LEX-PRTF-LEXEME-SCOPE-001 — lane notes (decision record)

Board `t_c8a4fd7d`. Base for every `HEAD` comparison below: `002e6fc2`, the
parent lane's ledger commit — pinned as `BASE_REV` in `verify_policy.py`, because a
`HEAD` comparison goes stale the moment this lane commits (it reported 0 removals
after the commit landed, which is a true statement about the wrong thing).
Origin: `FIX-RU-SUP4-BRUISE-FORMS-001` (board `t_3fec2078`,
code `fcbe9656`) which repaired the ушиб/ушибить homograph row and censused the
whole ru lexicon. Evidence: `state/evidence/FIX-RU-LEX-PRTF-LEXEME-SCOPE-001/`.

## Defect
19 `part_of_speech: adjective` rows are participles used as adjectives
(взвешенный "balanced", продуманный "well-thought-out", обвиняемый "defendant",
гарантированный "guaranteed", …). Each one's `forms[]` contained the **finite
paradigm of the source verb**: взвесил / взвесит / взвесить, обвиняет / обвинять,
гарантировать. Measured on HEAD: 1071 credited surfaces across the 19 rows, of
which 391 are not adjectival at all.

This is a different bug from the homograph tie the parent fixed. The top parse
is a genuine participle, so `POS_CLASS_COMPAT` correctly accepts it for an
adjective row — the overreach is one level deeper: pymorphy3's `Parse.lexeme`
for a participle spans the **whole source verb**, so the append inherited the
verb's paradigm. The parent's guard cannot see this class; that is why this card
exists.

## Why it matters (the consumer)
`used_targets` / `build_writing_tasks` credit a written token to a card only when
it equals a normalized surface in that card's `forms[]`. So while «взвешенный»
listed «взвесил», a learner who wrote *he weighed* lit the card teaching
*balanced*. That is not harmless over-credit: the credit is the app's way of
saying "yes, that word you wrote is the word this card teaches", and for a
finite verb form the claim is false — it belongs to another lexeme. Decision:
**reject candidate (b) (keep current behavior)**; the wrong card lighting is a
correctness defect in the credit path, not a bonus.

## Decision: adjectival surfaces only (candidate (a))
A `part_of_speech: adjective` row credits lexeme members whose own
dictionary-attested parse is in **{ADJF, ADJS, COMP, PRTF}**
(`LEXEME_SCOPE` in `scripts/derive-ru-forms.py`):

| class | verdict | example (обвиняемый "defendant") | reason |
|---|---|---|---|
| ADJF | credit | сдержанный, сдержанного | the adjectival paradigm |
| PRTF | credit | обвиняемого, обвиняющий, обвинявшая | full participial forms, incl. the participle's own active forms and every case form of the taught surface — this is what keeps substantivised participles writable |
| ADJS / COMP | credit | сдержан, примирим | short adjective, comparative |
| VERB / INFN | **refuse** | обвиняет, обвинять | the source verb's finite paradigm — a different lexeme |
| GRND | **refuse** | обвиняв, взвесив | gerund: an adverbial form of the verb, never an inflection of the adjective |
| PRTS | **refuse** | обвиняема, взвешена | short passive participle: the verb's voice paradigm. This also keeps generator, content and the lane's own census on one class set (`POS_CLASS_COMPAT["adjective"]` already excludes PRTS), so the census can actually close the class instead of re-flagging it under a second definition |

Only `adjective` is keyed in `LEXEME_SCOPE`. Any other declared POS keeps the
previous whole-lexeme behavior, so no row nobody adjudicated changes content, and
the `pos-mismatch` refusal and the dictionary-attested-only doctrine are
untouched.

## Applied to content
`state/evidence/FIX-RU-LEX-PRTF-LEXEME-SCOPE-001/repair_prtf_rows.py` — one-time
repair, dry-run by default. It imports `LEXEME_SCOPE` from the generator (one
source of truth), refuses to rewrite a row whose untouched round-trip is not
byte-identical, never removes a headword (18 of these 19 rows do not set
`is_primary`), and **fails hard if it removes a surface the generator would want
to re-append** — i.e. the repair and the filter are proved to agree before
anything is written.

Measured: 19 rows, forms 1071 → 680 kept / 391 removed (254 VERB/INFN/NOUN-only,
88 PRTS, 49 GRND). Each touched row carries a dated provenance sentence. All rows
stay multi-form and `status: draft`.

## The lock that makes it stick
`scripts/derive-ru-forms.py --check` is the repo-level invariant, not just an
idempotence check: after the repair it re-evaluates what the generator would
append to each row, and every removed surface is still in the lexeme — so if the
scope filter did not actually exclude those classes, `--check` would report drift
and go red. Green at `entries 4651, touched 0, multi_before 4406 ==
multi_after 4406`. `check_idempotence.py` re-runs the repair and requires 0 rows
still out of policy.

## Accepted consequence (measured, escalated, not absorbed)
Removing a surface removes its writing-practice credit. `coverage_census.py`:
pack-credited surfaces 72,765 → 72,548; 217 surfaces no longer credited
anywhere; **2 of them are used by the pack's own learner text** —
`сломан` (`ru.sent.sup.problems.06`) and `сломана`
(`ru.sent.sup.travel.03`, `ru.sent.sup4.trv03.04`), the short passive
participle of сломать used predicatively ("the chair back was broken"). No
lexicon row teaches them: there is no сломать row at all.

This is the policy working as intended — a short passive participle belongs to
the **verb**, so the fix is a verb row, not a widening of the adjective row. It
is escalated as `FIX-RU-LEX-SHORT-PARTICIPLE-COVERAGE-001` (board `t_16c6bb8a`,
child of this card) rather than patched into the adjective row, which would make
content contradict the recorded policy and re-open the census class. Context:
the pack already carries 782 untaught learner-text tokens at HEAD (measured by
`FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001`), so this adds 2, not a class.

## Audio
Forms-only change: the primary surface, readings and `manifest.jsonl` are
byte-identical to HEAD, and `generate-pack-audio.py` feeds the engine from those
fields — so no clip input moved and nothing is re-baked. Verified rather than
assumed: `verify_policy.py` hashes all 19 clips on disk against their manifest
`sha256` (19/19 match) and diffs `media/manifest.jsonl` against the base commit
(identical).

## Verification
`gate-battery.sh` = the parent lane's 10 steps plus this card's own locks
(`policy_proof`, `repair_idempotence`, `sweep_wt_root`, `writing_practice_pin`);
see `battery/gates.log`.

Sweep counters (`sweep_pos_forms.py`, ROOT pointed at this tree, same script as
the parent lane's): `B_other_pos_foreign_surfaces 23 → 4`,
`B_rows_with_pos_impossible_surface 24 → 5`, `B_impossible_surface_count
479 → 137`. The arithmetic cross-checks: the census only counted the 342 surfaces
outside `{ADJF, ADJS, COMP, PRTF, GRND}`, exactly this lane's 391 removals minus
the 49 gerunds the census tolerated. The 4 survivors
(устав, отлив, дорого́й, петля) are `FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001`
(board `t_670a6543`), not this class.

## Shared-tree note (how this was executed, and why)
`FIX-RU-LEX-HOMOGRAPH-POS-REPAIR-001` had given up mid-flight and left
**uncommitted** content in the shared tree: `critical3/sci3/shopping/study2/
synthesis4.jsonl`, `media/manifest.jsonl` (278 lines), plus `WORD-TIMING-001`
evidence. Two of this card's rows (`ru.lex.critical3.podozrevaemyy`,
`ru.lex.critical3.obvinyaemyy`) live in `critical3.jsonl`, the same file that
lane had dirty — so gate exits measured in the shared tree would not have been
attributable to either lane.

This card therefore ran all edits and the whole battery in a throwaway worktree
at the parent's ledger commit (`git worktree add <scratch>/prtf-wt -b
fix/ru-prtf-lexeme-scope 002e6fc2`), then landed the same content in the shared
tree with explicit pathspecs, taking `critical3.jsonl` from the worktree blob so
the sibling's uncommitted ustav line was **not** committed or overwritten
(evidence: `land-shared-tree.log`, `critical3-landed-verify.txt`).

**HOTSPOT** `languages/ru-RU/lexicon/critical3.jsonl` — two live lanes edit
different lines of this one file. Next worker there: rebase on main before
touching it, and re-check lines 32–33 (this card) against line 40 (ustav).
