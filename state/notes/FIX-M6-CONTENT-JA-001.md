# FIX-M6-CONTENT-JA-001 — fourteen served JA defects confirmed in month 6 (days 151-180)

P2 from LEARNER-REVIEW-M6-001 ledger M6-D-003 (+ the P1-register row しな).
All rows controller-adjudicated against the raw served strings + jmdict/normal
Japanese reference (state/evidence/LEARNER-REVIEW-M6-001/review/
EXTERNAL-SPOTCHECK.md; lane verdicts in review/verdicts/).

## Rows (chunk#item, served surface, day)

1. ja-023#543 d160 `のみ` — bare non-word practice item; restore a
   well-formed template (e.g. `______を のみま す。` per intent).
2. ja-024#560 d161 `かていにってい` — not a Japanese compound; replace per
   gloss (ひっこし / かてい class).
3. ja-024#564 d161 `しな` — **P1-register**: archaic/offensive term for
   China served as neutral food vocab; → ちゅうか/チャーハン (or ちゅうごく).
4. ja-024#568 d161 `てんぽ` — non-word in the food cluster; → てんぷら.
5. ja-025#578 d161 `よやくじま` — ends in non-word じま; → よやくじかん.
6. ja-025#580 d161 `毎日 にってい を かきます。` — → 毎日 にっきを かきます。
7. ja-026#604 d162 `まいち` — raw on-yomi fragment; → まいにち.
8. ja-035#829 d170 `______に十分钟くらいかかります。` — 分钟 Chinese; → じかん class.
9. ja-035#838 d170 `手続きに十分钟くらいかかります。` — same.
10. ja-037#886 d175 `えいかんで えいがを みます。` — 映画館 needs medial の:
    `えいがかんで` (lane wording said えいがん typo; raw shows えいかん).
11. ja-039#914 d177 `たいむ` (team-match unit) — → ちーむ.
12. ja-039#915 d177 `たいむの まっちを みます。` — → `ちーむの まっちを みます。`
13. ja-040#949 d178 `ぷりー` — maps to no word (→ ぷりん or ぶり per intent).
14. ja-042#987 d180 `にょ` — truncated non-word; complete the food entry
    (e.g. ぎゅうにゅう class).
15. (label wording, engine-side) ja-001#3 `Not ... and ... was: い-adjective
    endings` — opaque lesson label; reword, e.g. `い-adjectives: negative and
    past (〜くない, 〜くなかった)`.

## Contract

Fix at pack source (lexicon/labels/units) with these exact surfaces; re-bake
media rows where the surface carries audio; pack version bump; verification
grep: zero of the strings in a fresh served-text sample; gates.log under
state/evidence/FIX-M6-CONTENT-JA-001/. Publishing owner-gated (fix lane only).
Worker protocol per skill lts-concurrent-lane-commits; no publish/tag.

## Execution record (2026-11-30, attempt 2 controller takeover)

- Attempt 1 (run 406) died at the 80-iteration cap with the whole lane
  uncommitted; attempt 2 verified every row against this contract and shipped.
- Contract deviations adjudicated (full text in the pack-row notes +
  fix-records.md): row 7 まいち → いちば (market intent from gloss/unit, not
  the suggested まいにち — dedupe clash); row 13 ぷりー → プレミア (premiere
  intent from gloss/units, not the suggested food words); row 2 retired
  without coining a replacement (no verified word to substitute); row 14 had
  no standalone にょ lexicon row — the orthography youon drill is legitimate.
- Rows 8-9 were one pack row served twice (single 分钟 occurrence fixed).
- Row 15 label reword applied exactly as prescribed.
- Controller additions beyond the pack edits: reviews.jsonl repoint of 3
  rows off retired ids (gate-red fix) and audio double-audit → re-bake of
  ja.sent.a2.move.takes-ten-minutes (reference model confirmed the attempt-1
  take said にじゅっぷん). Gates + final ASR battery: gates.log.
