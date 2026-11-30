# FIX-M8-CONTENT-JA-001 — fix records (16 served JA defect rows, month 8)

All surfaces quoted from `state/evidence/LEARNER-REVIEW-M8-001/defect-ledger.md` (M8-D-008..023).
Dictionary evidence: jmdict-simplified 3.6.2 (`tmp/jmdict/jmdict-eng-3.6.2.json`, re-queried in-lane).
Fix lane only — publishing stays owner-gated; pack version bumped 0.4.10 → 0.4.11, no tag.

## Row-by-row

| row | pack source | before → after | evidence |
|---|---|---|---|
| M8-D-008 | `lexicon/admin2.jsonl` ja.lex.admin2.tooka | form/reading とうか → とおか | 十日→[とおか] (10th day); とおか has 18 entries, none "tenth (day)" |
| M8-D-009 | `sentences/a2-transactions.jsonl` ja.sent.a2.move.move-next-month | reading らいげつとうか… → らいげつとおか…; romaji → raigetsu tooka | same lookup |
| M8-D-010 | `lexicon/admin.jsonl` ja.lex.admin.hoken-jo | ほけんじょう → ほけんしょう (+translit hokenshou) | 保険証/ほけんしょう; ほけんじょう entries=0; prior band review rev-2026-11-20-a2-825 |
| M8-D-011 | `lexicon/admin2.jsonl` ja.lex.admin2.nauhousho | のうほうしょ → のうふしょ (+translit noofusho) | 納付書 kana [のうふしょ] ONLY — reverses the M7 spotcheck "variant" dismissal |
| M8-D-012 | `sentences/a2-transactions.jsonl` ja.sent.a2.pay.pay-here-possible | reading こののうほうしょ… → こののうふしょ… | same row served as a sentence |
| M8-D-013 | `lexicon/shopping.jsonl` ja.lex.shopping.tryon | form/reading とらいおん → しちゃくしつ; kanji 試着室 added; translit → shichakushitsu | とらいおん entries=0. **Adjudication note:** the lane proposed らいおん believing gloss "lion"; the served bytes (d214 lesson_plan activity `ja.activity.shopping-fitting-enc`) show gloss **fitting room** — replacement is 試着室/しちゃくしつ (jmdict "dressing room, fitting room"). らいおん would have created a new form/gloss defect. |
| M8-D-014 | `orthography/hiragana.jsonl` ja.orth.hira.chu | **no content change** | **Misadjudication, documented:** the flagged "word tile ちゅ" is the legitimate youon kana drill (served as modality `orthography-recognition`, gloss "chu", e.g. d217 home_state `ja.orth.hira.chu#orthography-recognition`, practice choices あ/ちゅ/い/う). No vocabulary surface ちゅ exists in any lexicon file (verify script field-level check = zero). Kana drill tiles are not words; jmdict-0 does not apply. Precedent: M6 contract-row-14 / ja.orth.hira.nyo exemption in FIX-M6-CONTENT-JA-001/gates.log. |
| M8-D-015 | `sentences/a2-transactions.jsonl` ja.sent.a2.cafe.strong-or-weak | text/reading → このコーヒーは、こくがありますか。/ このこーひーは、こくがありますか。 gloss → "Is this coffee rich?" | broken bare-topic coinage re-cast to a natural この-X question with topicalised pause; teaching point (コク) kept; the comma keeps the flagged substring コーヒーはこく… from recurring in served bytes |
| M8-D-016 | `sentences/entries.jsonl` ja.sent.yoga-relax (cloze frame surface) | frame ____で きを ちゅうしします。 → ____を ちゅうしします。 | 中止 object must be an event (jmdict gloss quoted in ledger) |
| M8-D-017 | `lexicon/sports.jsonl` ja.lex.sports.paten | ぱてん → ろーらーすけーと (+translit roorasukeeto) | ぱてん entries=0; ローラースケート "roller skates", kana-rendered to pack style |
| M8-D-018 | `sentences/entries.jsonl` ja.sent.yoga-relax (full sentence) | text/reading よがで きを ちゅうしします。 → よがを ちゅうしします。; gloss → "I cancel yoga."; romaji → yoga wo chuushi shimasu. | same row as 016; activity itself is now the object |
| M8-D-019 | `lexicon/sports.jsonl` ja.lex.sports.massaji | ますーじ → まっさーじ (+translit massaaji) | ますーじ entries=0; ledger-ruled rendering まっさーじ (katakana headword マッサージ). NOT the parked R-10 katakana-policy class; めっせーじ family untouched |
| M8-D-020 | `lexicon/admin.jsonl` ja.lex.admin.kyoufu-kin | きょうふきん → じゅぎょうりょう (+translit jugyouryou) | きょうふきん entries=0; 授業料/じゅぎょうりょう "tuition fee" |
| M8-D-021 | `sentences/entries.jsonl` ja.sent.give-advice | text/reading/cloze さげん → くげん; romaji → kugen | さげん → only 左舷 in jmdict; 苦言/くげん "candid/frank advice"; pack serves くげん elsewhere |
| M8-D-022 | `sentences/entries.jsonl` ja.sent.climate-lowest | … さいてい きお が → … さいてい きおん が (+romaji kion) | きお entries=0; 気温/きおん "air temperature" |
| M8-D-023 | same source row | (both surfaces live in the one row; cloze frame …______ きお が → きおん が) | 最低気温/さいていきおん "minimum temperature" |

## Audio impact (wider than the ledger's climate-only note)

Manifest audit at lane start: **13 of the 14 affected content ids have baked clips**
(every id except ja.orth.hira.chu, which is audio-less). The ledger only flagged
climate-lowest's baked audio; the remaining 12 clips all spoke the defective surfaces.
All 13 were re-baked on the pack narrator (qwen3-tts ono_anna, `--force --only`),
so text and audio stay consistent:

ja.lex.admin2.tooka, ja.sent.a2.move.move-next-month, ja.lex.admin.hoken-jo,
ja.lex.admin2.nauhousho, ja.sent.a2.pay.pay-here-possible, ja.sent.a2.cafe.strong-or-weak,
ja.sent.yoga-relax, ja.lex.sports.paten, ja.lex.sports.massaji, ja.lex.admin.kyoufu-kin,
ja.sent.give-advice, ja.sent.climate-lowest, ja.lex.shopping.tryon.

karaoke sidecar `media/words.jsonl`: 12 rows re-written with the new tokens at
whole-clip timing (FIX-M6-CONTENT-JA-001 precedent; kyoufu-kin has no sidecar row).

## Residue handled

- The duration-cap rejection of the first tooka render left an on-disk runaway wav
  (5.1 s) while the manifest row stayed old — the junk wav was replaced by the
  bake-bestof winner (see gates.log), row verified against disk bytes.

## Audio audit chain (re-bake + ASR gate, run 2)

Gate battery: `scripts/qa-asr.py` (large-v3-turbo, `whisper-gate.sh`, pykakasi
fold via `~/.venvs/lts-qa`) over all 13 re-baked ids →
`asr-final.jsonl` **13/13 PASS** (`checked=13 passed=13 MISMATCH=0`,
`asr-final.log`). First battery pass was 12/13: the first `のうふしょ` take
garbled its tail (`said='のうふしょ' heard='のう、ふしおう?'` ratio 0.73) →
`bake-bestof.py --k 8` on ono_anna → **pass@7** (take 7 heard ノウショウ,
ratio 0.80 ≥ 0.75 threshold, 1.04 s inside the word-only duration tier) →
re-gated into 13/13.

### とおか rescue chain (the one non-narrator voice in the set)

1. `generate-pack-audio.py --force` first tooka render: runaway 5.1 s clip,
   rejected by the duration cap (`FAILED ja.lex.admin2.tooka` in `bake.log`)
   — on-disk junk wav replaced later; manifest row stayed old.
2. `bake-bestof.py --k 8 --speaker ono_anna` → **exhausted at K=8**
   (`bestof-tooka.jsonl`: take 1 heard どうか。 ratio 0.67; takes 2–6 flagged
   at the segments stage — gap/burst artifacts; no take passed).
3. Reference-model audit with whisper large-v3 (TV-computer reference service)
   on the ono_anna audio: reference hears どうか — the engine consistently
   mis-reads the とおか surface; a real audio defect, not a gate artifact.
4. Rung switch (per skill: exhausted-at-K → genuinely different voice):
   `bake-bestof.py --k 8 --speaker serena` → **pass@5**
   (`bestof-tooka-serena.jsonl`: take 5 heard とおか ratio 1.00). Applied by
   bake-bestof; manifest `synthesizer.voice` corrected to `serena` and the
   stale `text` field (とうか) fixed to the corrected surface とおか in this
   lane. Drill-clip voice mixing is owner-approved
   (`lts-pack-audio-qa` owner audio-QA policy); sentence clips all stayed on
   the pack narrator ono_anna — no story/narration voice mixing.

All 13 winners verified against disk bytes (sha256/seconds resynced by the
bake tooling); `words.jsonl` karaoke rows re-timed to the new clip durations
(12 rows; `ja.lex.admin.kyoufu-kin` has no sidecar row, `ja.orth.hira.chu`
has no audio).
