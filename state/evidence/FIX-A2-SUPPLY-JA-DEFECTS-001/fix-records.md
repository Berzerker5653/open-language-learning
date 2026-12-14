# FIX-A2-SUPPLY-JA-DEFECTS-001 — per-row fix records + re-adjudication

Card: FIX-A2-SUPPLY-JA-DEFECTS-001 · board `t_055e6abd` · idempotency key `lts-FIX-A2-SUPPLY-JA-DEFECTS-001`
Contract: `state/notes/FIX-A2-SUPPLY-JA-DEFECTS-001.md` · worked 2026-12-14 on branch `main`
File owning every row: `languages/ja-JP/sentences/a2-supply-2026-11-30.jsonl` (185 rows)

Method. Scope was re-measured, not inherited: every ledger string was parsed programmatically
out of the M11/M12 ledgers and scanned over the whole `languages/ja-JP` pack (987 files) by
`tools/zero_surface_scan.py` (field-aware: learner-facing fields only, `notes`/`provenance`/
`sources`/`generation` excluded). The batch was additionally re-screened mechanically with the
audit lane's own screen (`FIX-SUPPLY-JA-BATCH-AUDIT-001/tools/screen_supply.py`, check B =
pykakasi kana-of-text vs `reading`, check C = romaji-of-reading vs `romaji`, check A = cloze
verbatim). Dictionary citations are jmdict-simplified 3.6.2, local cache
`tmp/jmdict/jmdict-eng-3.6.2.json` (the same build the audit lane cited), accessed 2026-12-14.

Pre-fix measurement (see `zero-surface.json`, `before` block): **15 learner-facing surfaces** of
the scope string set — 8 in the supply file, 7 in `media/manifest.jsonl` (the audio `text`
surface of the same rows). Two ledger strings measured **zero** surfaces at HEAD:
`ゴミはこがこのちかくにあります。` (M11-D-004) and both `一点点` rows (M11-D-014/-015 text) —
those fixes had already landed; they are recorded as verified, not re-done.
The mechanical screen independently found **one defect the ledgers never named**
(`ja.sent.a2sup.sport.08` reading voicing) — it is fixed here, because a half-fixed pair is the
exact failure this card exists to retire.

## A. Rows changed (learner-facing fields; audio re-baked)

| row | id (line) | field | before → after | audio |
|---|---|---|---|---|
| M11-D-014/-015 (+new finding) | `ja.sent.a2sup.sport.08` (149) | reading | `せっせんのすえ、いってん**て**まけました。` → `せっせんのすえ、いってん**で**まけました。` | re-baked |
| | | romaji | `sessennosueitten**te**makemashita` → `sessennosueitten**de**makemashita` | |
| | | manifest `text` | `…いってんてまけました。` → `…いってんでまけました。` | |
| M12-D-008 | `ja.sent.a2sup.food.04` (58) | reading | `きざむやさいはみじんきり**り**にしました。` → `きざむやさいはみじん**ぎり**にしました。` | re-baked |
| | | romaji | `kizamuyasaihamijin**kiriri**nishimashita` → `kizamuyasaihami**jingiri**nishimashita` | |
| | | manifest `text` | `…みじんきりりにしました。` → `…みじんぎりにしました。` | |
| M12-D-009 | `ja.sent.a2sup.shop.10` (135) | text | `くつ下をお手洗いで直しました。` → `くつ下を手縫いで直しました。` | re-baked |
| | | reading | `くつしたをおてあらいでなおしました。` → `くつしたをてぬいでなおしました。` | |
| | | romaji | `kutsushitawo**otearai**denaoshimashita` → `kutsushitawo**tenui**denaoshimashita` | |
| | | gloss | `I fixed my socks in the restroom.` → `I mended my socks by sewing them by hand.` | |
| | | cloze_targets | `[下, 手, 洗, 直]` → `[下, 手縫い, 直]` (`洗` dropped: surface no longer in the text; `手縫い` added so the taught compound is the blank) | |

Citations (jmdict-simplified 3.6.2, accessed 2026-12-14):

- `みじんぎり` — 微塵切り / みじん切り, kana **みじんぎり**, gloss "finely chopped (cooking)" (1 entry).
  The served surface `みじんきりり` (doubled り) prints **0 entries** — the M12-D-008 claim stands.
- `いってんで` — the defect is the postposition: text `一点で` is `いってん` + particle `で`;
  the reading carried voiceless `て`. jmdict: 一点 / １点, kana **いってん**, sense "one point (in a
  game, exam, etc.) / one mark". Objective detection: `screen_supply.py` check B reported
  `{"op": "replace", "text_kana": "で", "reading": "て"}` for this row (pre-fix screen output,
  `gates.log` §3) — a text/reading mismatch, not a jukujikun artifact. The audio at HEAD had been
  baked from the wrong reading (`refix-141` wave, 2026-12-13), so the wrong form was what learners
  heard; hence re-bake rather than text-only repair.
- `てぬい` — 手縫い / 手ぬい, kana **てぬい**, gloss "hand-sewn / sewn by hand". Chosen because the
  M12-D-009 claim is that `お手洗い` (jmdict お手洗い → "toilet, restroom, lavatory") was recorded as
  the instrument of mending, which teaches a collocation that does not exist. `手縫いで直す` is the
  natural instrument phrase for mending a sock; the id `ja.sent.a2sup.shop.10` and its unit claims
  (`curriculum/units/808-shop-find-item.yaml`) are unchanged, so no `allowed_vocab` edit is needed.
  (The vocab/new-lemma and uncovered-lemma sections of `tools/qa_stories.py` are RU-morphology
  machinery and are gated off for the ja pack by script, recorded as an explicit NOTE, so no
  lexicon entry is required for `手縫い` by the gate.)
- The M11-D-014/-015 cloze+answer PAIR: verified already repaired at HEAD (text `接戦の末、一点で
 負けました。`, cloze target `一点`), i.e. the pair is coherent on both sides; `一点点` measures
  **zero** surfaces. Note for the record: jmdict does carry `点点` as a spelling of the iteration-mark
  headword `点々` (`ちょぼちょぼ` / `てんてん`), but the served `一点点` was never a headword and the
  sentence means "lost by one point" — `一点【いってん】` is the attested word, so the landed text is
  correct and was left untouched.

## B. Rows adjudicated FALSE POSITIVE (learner fields byte-identical; ledger corrected here)

Each verdict below is stated once, with the citation, and the row's `notes` carry the same
sentence (documentation only — `notes` never carry a learner-facing string).

1. **M11-D-005 `ja.sent.a2sup.weather.06` — RE-ADJUDICATION (contract-mandated): the false
   positive STANDS. Content stays byte-identical.**
   Records read: M11 ledger row M11-D-005 + M11 adjudication `ja-029#1` (claim: "`おくないで` is not
   a valid conjugation; jmdict for おくない prints only 屋内【おくない】indoors … replace with
   `あせらないで`"); the audit override `FIX-SUPPLY-JA-BATCH-AUDIT-001/gates.log` §"Controller
   corrections" item 2 (reading "repair" to `うちで` REVERTED because it replaced the only valid
   reading with a different word) and the deferred-items line "LEARNER-REVIEW-M12-001: drop
   M11-D-005 re-count (superseded FP above)".
   Decision, re-derived and independent of the audit lane's prose: jmdict-simplified 3.6.2 lists
   屋内 with exactly one kana, **おくない**, gloss "indoors" (1 entry, queried live this lane), and
   `屋内で` is the ordinary locative of that noun. `あめがやむのを屋内で待ちました` = "I waited
   indoors for the rain to stop" — grammatical, gloss-consistent ("I waited inside for the rain to
   stop"), and its reading `あめがやむのをおくないでまちました。` is exactly the kana of the kanji
   text (the mechanical screen's only flag on this row is 止む → pykakasi `とむ` vs `やむ`, the
   documented homograph class). The month-12 re-count (M12 ledger "Dedup (NOT new rows)" first
   bullet, which repeats the M11 surface and calls it "surviving a2-supply defect, exposure month
   2") is a re-count of a claim that was already superseded — the lane had no way to see the
   override because it lives in the audit lane's gates.log. Ledger correction: an addendum was
   appended to `state/evidence/LEARNER-REVIEW-M12-001/defect-ledger.md` pointing this bullet at
   this record (append-only; the original text is left standing as the historical record).
2. **M11-D-003 `ja.sent.a2sup.food.02` — FALSE POSITIVE, no change.** The claim asserts `しおでし`
   is not a valid sequence and proposes the repair `まぜるやさいにはしおでしたあじをつけました。` —
   which is **byte-identical to the string it quotes as defective** (adjudication `ja-013#23`;
   verified by string equality this lane). The served reading is the exact kana of the valid text
   `混ぜる野菜には塩で下味をつけました。` segmented しお + で + したあじ, and jmdict gives 下味, kana
   **したあじ**, "seasoning of food" — so `でし` is a boundary artifact of the pack's
   space-free kana convention (0 of 185 batch readings carry spaces), not a word. Screen check B
   reports **zero** text/reading drift for this row.
3. **M11-D-008 `ja.sent.a2sup.admin.15` — FALSE POSITIVE, no change.** The claim's tail complaint
   (`かきかれました` "parses to no payment noun") comes from failing to segment はらう + か
   (interrogative particle) + きかれました (passive of 聞く "to ask"); the sentence and gloss agree
   ("I was asked whether to pay in cash"). The claim also quotes a surface with an extra `を` the
   pack never served — already recorded as a one-mora misquote at M11 close. Screen check B: zero
   drift.
4. **M11-D-011 `ja.sent.a2sup.shop.03` — FALSE POSITIVE on the "no such word" claim, no change.**
   jmdict: まとめ買い / 纏め買い, gloss "bulk buying / buying in quantity / stocking up (on)" — the
   object is a real headword, so the claim's premise ("parses to no word") is false; the audit lane
   had already reverted the earlier "repair" to `かいおき`. ADVISORY recorded for the next sweep
   (not a defect, not fixed here): jmdict prints that compound's kana as `まとめがい` (voiced) while
   this row serves `まとめかい` (the pykakasi/no-rendaku form the screen agrees with). Same
   rendaku-variant question already adjudicated once for `ゴミばこ` (where the dictionary form won);
   if the owner wants dictionary-kana uniformity across the batch, that is a separate measured
   sweep, not a defect fix inside this card.
5. **M11-D-004 `ja.sent.a2sup.city.04` — VERIFIED ALREADY LANDED, no change.** HEAD carries
   `ゴミばこがこのちかくにあります。` (jmdict ごみ箱, kana ごみばこ); the ledger's `ゴミはこ` surface
   measures **zero** learner-facing surfaces pre-fix. Its remaining screen flag is pykakasi's
   no-rendaku `はこ`, the same class already documented at audit close.

## C. Whole-batch re-scan (contract: do not trust the 8 ids)

`screen_supply.py` over the 185-row batch at HEAD before this lane's edits: cloze 0, romaji 0,
gloss 0, **reading flags 30** — the same count the audit lane recorded. 29 of the 30 are the
documented pykakasi classes (jukujikun 今日→きょう, 日→ひ, 人→ひと, 今→あいだ/まえ; homograph
止む→やむ, 断る→ことわる vs pykakasi た; rendaku ゴミばこ/まとめかい; 長音/ー handling in
セール; 一日→いつ/いちにち). Each of those was spot-checked against the row's text and is a
screen artifact, not a learner-facing defect; the one exception is `sport.08` (voicing), fixed in
§A. After the edit the screen reports 31 flags: sport.08's で/て drift is gone, and food.04 gains
the no-rendaku ぎ-vs-き flag for the same reason city.04 carries one — i.e. the row now agrees
with jmdict instead of with pykakasi. Check A (cloze verbatim) and check C (romaji == canonical
transliteration of reading) remain 0-flag over all 185 rows after the fix.

Second re-scan axis (the contract's "defect-ledger string set"): every ja string recorded in the
M9-M12 ledgers was parsed programmatically out of those ledgers and scanned pack-wide. Restricted
to this batch file, four month-10 strings hit readings; each is adjudicated:

| ledger row | batch surface | verdict |
|---|---|---|
| M10-D-006 | `ja.sent.a2sup.rel.16` reading `にじかいにもくるひとがいました。` | **FALSE POSITIVE by the month-10 lane, content correct as served** — the row's TEXT is `二次会にも来る人がいました。`: 二次会 (after-party) + dative `に` + `も` is grammatical and matches the gloss "Some people also came to the after-party."; the claim segmented the homograph as 二回 ("twice"), where a `に` would indeed be wrong, but that is not the served word. Nothing to fix; the fix lane's decision to leave it was right. |
| M10-D-016 | `ja.sent.a2sup.admin.03` reading | **documented NO-CHANGE** — stays by ruling (LEARNER-REVIEW-M11-001 ledger, carried-exposure section). |
| M10-D-030 | `ja.sent.a2sup.shop.05` reading `しちゃくしつ…` | **documented NO-CHANGE** — the all-kana loanword surface of 試着室 (R-6 cluster), ruled no-change. |
| M10-D-031 | 8 readings containing `きょ` | **NEEDLE ARTIFACT** — that ledger row's served column parses to the 2-character fragment `きょ`, which matches any reading carrying it; not a defect signal. |

So the batch re-scan found **zero additional real defects beyond the three fixed in §A** — but it
did prove the point the contract made: the eight ledger ids were not the whole story in either
direction (`sport.08`'s reading was unrecorded by the ledgers, and three of the flagged survivor
candidates turned out to be no-change rulings or parse artifacts).

## D. Republish honesty

This card publishes nothing and bumps no pack version. The post-fix zero-surface measurement
(`zero-surface.json`, `after` block, taken in a detached worktree of the fix commit) is the input
for the owner decision the M11 lane warned about: `0.4.15+` must not republish until this batch is
clean. What that measurement says: the three real defect strings measure zero learner-facing
surfaces, and the four adjudicated-correct strings persist **by verdict**, listed and justified in
§B and in `zero-surface.json`. Re-baked wavs ride the pending owner-gated republish; until then
the published 0.4.15 archive still carries the pre-fix audio of the three ids, so any republish
must be built from a tree at or after this commit.
