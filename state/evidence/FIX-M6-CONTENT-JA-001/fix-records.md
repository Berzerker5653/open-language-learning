# FIX-M6-CONTENT-JA-001 — fix records (row by row)

Runs: attempt 1 (board run 406, died at iteration cap 80/80 after the pack
edits + bake + ASR battery) and attempt 2 (run 407, controller takeover):
verified every row against the frozen contract (state/notes/FIX-M6-CONTENT-JA-001.md),
fixed the run-1 residue (3 unresolved references in reviews.jsonl), double-audited
the single ASR MISMATCH, and re-baked it after the reference model confirmed the
defect. Contract row 15 (label wording) is the unit-title fix; 14 content rows
total per the ledger.

## Row map (contract row → pack source change)

1. `ja-023#543 のみ` — `lexicon/verbs.jsonl`: `ja.lex.verbs.nomimasu` phrase
   slot-builder removed (`kind` phrase→word, bare-stem slot deleted) and the
   `のみ` alternative removed from `ja.lex.verbs.tabemasu` action-stem slot.
   A bare のみ tile reads as the "only" particle; the drinking verb is served by
   its own well-formed entry のみます.
2. `ja-024#560 かていにってい` — `lexicon/admin.jsonl`: row
   `ja.lex.admin.katei-nittei` RETIRED (non-word compound); unit 210
   content_refs/allowed_vocab entries removed. No replacement coined (the
   lesson lane keeps やくじこく/よやくじかん; inventing a household-schedule
   compound would be unverified authoring).
3. `ja-024#564 しな` — **P1-register**. `lexicon/city.jsonl`:
   `ja.lex.city.shina` → `ja.lex.city.chahan` チャーハン (food cluster per
   contract). Media re-baked (ASR heard チャーハン, ratio 1.0).
4. `ja-024#568 てんぽ` — `lexicon/city.jsonl`: row `ja.lex.city.tenpo`
   RETIRED; unit refs repointed to existing `ja.lex.food.tempura` (てんぷら)
   per contract. Media row for the retired id removed; no new bake needed
   (tempura clip already certified).
5. `ja-025#578 よやくじま` — `lexicon/admin.jsonl`: id+form →
   `ja.lex.admin.yoyaku-jikan` よやくじかん (予約時間). Media re-baked
   (ASR ようやく時間 = kanji-substitution form of the same words, ratio 0.92).
6. `ja-025#580 毎日 にってい を かきます。` — `sentences/entries.jsonl`:
   `ja.sent.daily-schedule` → `毎日 にっきを かきます。` Media re-baked +
   karaoke sidecar swapped (にっきを).
7. `ja-026#604 まいち` — `lexicon/admin.jsonl`: id+form →
   `ja.lex.admin.ichiba` いちば (市場). ADJUDICATION (recorded in the entry
   note): the contract proposed まいにち, but the entry gloss and hosting unit
   211-holidays summary ("Holiday, national holiday, market") establish market
   intent; まいにち would also triple-duplicate existing ja.lex.time.body
   mainichi surfaces. Media re-baked (best-of-2; take 1 gap-flagged, take 2
   heard 市場, ratio 1.0).
8-9. `ja-035#829/#838 分钟` — `sentences/a2-transactions.jsonl`:
   `ja.sent.a2.move.takes-ten-minutes` text 十分钟 → じゅっぷん (matches the
   recorded reading); cloze_targets reduced to 手続き. (Only one pack row
   carried 分钟; the ledger double-counted the drill surface — the sentence
   served twice in the walk.) Media see "Audio double-audit" below.
10. `ja-037#886 えいかんで` — `sentences/entries.jsonl`:
    `ja.sent.movie-cinema` えいかん → えいがかん (text+reading+cloze+romaji).
    Media re-baked + sidecar swapped.
11-12. `ja-039#914/#915 たいむ` — `lexicon/entertainment.jsonl`: row
    `ja.lex.ent.taimu` RETIRED (the "time" entry was served as team in the
    team-match unit); unit 182 refs repointed to existing
    `ja.lex.work.team` ちーむ. `sentences/entries.jsonl`:
    `ja.sent.team-match` たいむ → ちーむ (text+reading+cloze+romaji). Media
    re-baked + sidecar swapped; retired-id media row removed.
    (`ja.lex.media3.taimu` "time, current affairs" is a DIFFERENT, correct
    entry — kept.)
13. `ja-040#949 ぷりー` — `lexicon/entertainment.jsonl`: id+form →
    `ja.lex.ent.puremia` プレミア. ADJUDICATION: contract offered ぷりん/ぶり
    "per intent"; the entry gloss (premiere) + hosting units (186-theater,
    188-parties) establish premiere intent → registered loanword プレミア,
    katakana per pack loanword convention. Media re-baked (ASR ratio 1.0).
14. `ja-042#987 にょ` — no standalone にょ lexicon row exists in the tree;
    the only にょ orthography row is the legitimate hiragana youon drill
    (ja.orth.hira.nyo). The served truncation came from the retired purii/
    related drill surfaces above; post-fix grep of served surfaces shows no
    standalone にょ item remains (see gates.log verification grep).
15. label wording — `curriculum/units/047-adjective-not-and-was.yaml` title
    `Not ... and ... was: い-adjective endings` →
    `い-adjectives: negative and past (〜くない, 〜くなかった)`.

## Hygiene fixes (attempt 2, controller)

- `reviews.jsonl` rows rev-2026-11-20-a2-027/-179/-317 pointed at retired ids
  (katei-nittei / city.tenpo / ent.taimu) → repointed to the replacement
  entries (yoyaku-jikan / food.tempura / work.team) with provenance notes
  (same pattern as FIX-M5's yakushi→yakusu rename). This cleared 3 Error-level
  unresolved_reference diagnostics (langpack --test validate + desktop install
  test were RED at attempt-1 tree, GREEN after).

## Audio double-audit (ja.sent.a2.move.takes-ten-minutes)

Attempt-1 ASR battery flagged MISMATCH ratio 0.73 (heard 手続き20分くらい).
Double-audit per workflow: (a) re-gate local turbo — same 0.73, heard 20分
again; (b) reference model (TV-box faster-whisper large-v3 :8763,
~/mc-occupied=0 gate honored) — heard `手続き20分くらいかかります`. STABLE
across engines ⇒ genuine audio defect: the take said にじゅっぷん (20 min),
not じゅっぷん. (The pre-fix clip was audio-correct but the re-bake rolled a
wrong take.) Re-baked via bake-bestof K=8 (see gates.log for verdict).

## Version + verification

- `manifest.yaml` 0.4.9 → 0.4.10 (fix lane only; publish owner-gated).
- Verification grep over served files (all .jsonl/.yaml except reviews.jsonl
  prose): zero hits for かていにってい, てんぽ, よやくじま, まいち, 分钟,
  えいかん, たいむ(lex/team context), ぷりー, standalone にょ, and にってい
  in the daily-schedule surface. Remaining substring hits are legitimate
  words (ja.lex.media3.taimu time-segment, ja.lex.edu2.ryuji にってい schedule,
  ja.lex.admin.nittei, たんにょう, ja.orth.hira.nyo youon drill) — recorded so
  the next audit does not re-flag them.
