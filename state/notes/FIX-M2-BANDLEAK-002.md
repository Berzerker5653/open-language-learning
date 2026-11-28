# FIX-M2-BANDLEAK-002 — re-gated B2 comprehension-listening rung is unearnable (RU hard, JA thin)

Source: REVIEW-FIX-M2-BANDLEAK-RU-001 DEFECT-1 (MAJOR) + DEFECT-2
(state/evidence/REVIEW-FIX-M2-BANDLEAK-RU-001/verdicts.md). Board t_15037de1.

## Frozen decisions (from the card)
- The 44 RU + 3 JA hard ladder edges stay on `comprehension-listening` (no
  revert to recall-meaning); the remedy must ADD listening prompt families,
  never lower `required_state`.
- `claimed_orphan_lexicon_words_seed_new_material_for_a_b1_band_profile`
  stays green UNEDITED (fixture grants zero listening evidence).
- A remedy that needs a pack version bump is owner-gated: record the
  candidate, do NOT publish.

## Measured route (RUN 1, 2026-11-28)
Pack-data remedy (>=2 authored listen-and-choose stages per word) is INERT:
word comprehension-listening evidence can only arrive through a PLAN ITEM of
(lexicon word, comprehension-listening), and no stream ever proposes one —
`add_new_item_candidates` seeds words with RecallMeaning only (lib.rs ~3108)
and the progression stream builder likewise (`vec![M::RecallMeaning]`, ~2695).
All play in the app is plan-driven (practice targets come from plan items;
the FE has no modality picker). So stage activities can only ever re-attribute
recall-meaning drills; they cannot mint listening evidence for a word at all.

Pack audio IS present: all 4,071 RU lexicon words and all 6 JA gate words
have baked word wavs in media/manifest.jsonl (0 lexicon words without audio).
The "words ship no audio" rationale in the seeding comment predates K-90
(the install gate now refuses packs whose audio-addressable items lack media).

=> Engine fix (b), four coordinated pieces:
1. Seed `ComprehensionListening` for lexicon words in BOTH new-item streams,
   gated on the pack declaring audio for that word (`audio_ids`).
2. Rotate the word listening drill across two honest prompts per day, exactly
   like the recall-meaning rotation the sibling FIX-M2-SUPPLY-RU-001 engine
   lane shipped in 8bcb9b9d (takeover-commit of the finished lane WIP):
   forward = hear the word, choose the gloss (meaning recognition);
   reverse = hear the word, choose the word form you heard (sound-to-form).
   Family ids `{word}.listen-to-meaning` / `{word}.listen-to-word` —
   dimension-disjoint from the `.drill-*` recall families by construction.
3. `practice_submit_inner` drill_family branch: stamp the listening family
   for lexicon ids so the two prompts are two families for the policy
   (MASTERY_POLICY independent: min_distinct_prompts=2).
4. Re-pin `proposed_listening_items_point_at_audio_the_pack_declares` to the
   NEW contract (every proposed listening item carries declared audio —
   strictly stronger than the old word-exclusion pin) and add the acceptance
   test: simulated two-prompt listening practice over the 4 RU + 6 JA gate
   words drives all 44 RU + 3 JA hard edges to satisfied.

## Sibling lane handoff
The dirty lib.rs at pickup was the finished FIX-M2-SUPPLY-RU-001 engine lane
(lex_drill_reverse / lex_drill_family + test). Verified green and
takeover-committed under its label as 8bcb9b9d (gate log:
state/evidence/FIX-M2-BANDLEAK-002/sibling-takeover-gates.log). Their supply
acceptance (m2probe re-check + re-walk) stays open on t_57092fec/t_12a2dc67.

## Acceptance (card)
1. Earnable-for-real: sim/replay shows the 44 RU + 3 JA edges reach satisfied
   after simulated listening practice (reuse m2probe.rs shape semantics).
2. claimed_orphan band-gate test green UNEDITED.
3. No version bump published; candidate recorded if one is implied.
   Engine-only fix => no pack bump implied.

## RUN 1 result (2026-11-28, board t_15037de1)
Shipped as ONE engine commit on main (label FIX-M2-BANDLEAK-002) on top of
the sibling takeover 8bcb9b9d. Family names final: `{word}.listen-to-meaning`
(hear->choose gloss) / `{word}.listen-to-word` (hear->choose word form),
rotated by `lex_drill_reverse` day key. Tests:
- NEW `simulated_word_listening_practice_unlocks_the_hard_comprehension_rungs`:
  2-prompt practice per gate word derives Independent, 44/44 RU + 3/3 JA hard
  edges satisfied.
- `proposed_listening_items_point_at_audio_the_pack_declares` RE-PINNED to the
  stronger media-coverage contract (word exclusion predated word audio; JA
  fixture word positivity is kana-gated and asserted on RU instead).
- `recorded_attempts_keep_retry_practice...` RE-PINNED: item-as-family pin was
  stranded bookkeeping of the takeover 8bcb9b9d (rotation makes the family the
  day's drill prompt); retry-identity invariant preserved, now names the prompt.
- `claimed_orphan_lexicon_words_seed_new_material_for_a_b1_band_profile`:
  green UNEDITED (still-locked-for-B1 direction).
Final gate numbers + logs: state/evidence/FIX-M2-BANDLEAK-002/gates.log.
JA word listening proposals ride the K-70 learned-kana gate — correct pacing
(B2 goals arrive long after kana fluency), noted for the supply lane.

## RUN 2 close (2026-11-28, takeover of the iteration-cap death)
RUN 1 died at the 80/80 cap mid-verification. Re-verified its in-tree lane,
then iterated the acceptance test's REACHABILITY half to an honest scope:
- Day-0 fresh-profile stream census proposed ZERO ru.lex words (all RU
  lexicon words are ladder-locked at day 0 — correct pacing, not a leak), so
  the "fresh profile sees word listening items" assertion was measuring
  ladder pacing, not this fix.
- A post-practice goal-lock/practice-pools assertion ALSO failed:
  `goal_locked_new_content` opens only for a FULL ladder walk (every prereq
  dimension of every hosting unit), not from the 44 listening edges alone —
  an almost-empty sim profile keeps unrelated prerequisites locked.
- Final shape: the test proves the ENGINE half (runner mints two listening
  families; those two families alone drive 44/44 RU + 3/3 JA hard edges to
  satisfied), with an in-test NOTE that full-walk reachability verification
  belongs to the m2probe replay harness on the supply lane (t_57092fec —
  its post-merge re-walk will show words arriving in real listening streams).
Gate logs: state/evidence/FIX-M2-BANDLEAK-002/gates.log.
