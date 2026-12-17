# FIX-RU-AUDIT-R2-TRV03-04-001 — bake log: ru.sent.sup4.trv03.04 stress re-bake

Date: 2026-12-16 (run 2 — run 1 crashed at 18:47 MST mid-report, repetition loop;
its work is incorporated and superseded below). Board card `t_7fdc6b23`, lane rules
per lts-concurrent-lane-commits. Sentence: «Спинка стула была сломана.»
supply text sha256(utf8) = `2c6d02e9a94fb581efeadbb4a5cad458f6a55a7cc1ac373cf7341309eaecf639`
(supply row == manifest row, verified byte-identical text).

## 1. Root cause of the R2 failure — RESOLVED by waveform forensics

The R2 wav Ksenka flunked (`RU-SUPPLY-AUDIT-BATCH-001R2/ru.sent.sup4.trv03.04.wav`,
sha256 `24dda31aad7107107ba428e74fa50eb45922af1ed8c2858ff9d753c8917f3f79`, 64200 frames)
was re-rendered on BOSGAME from candidate IPAs and Pearson-correlated against it
(`scripts/trv0304_forensic.py`, results `forensic-results.json`):

| candidate | IPA | frames | corr vs R2 wav |
|---|---|---|---|
| **r2_literal (recorded injection)** | `spʲˈinkə stulˈa bylˈa slɐmɐˈnə.` | 64200 | **0.9952** |
| engine prediction | `spʲˈinkə stˈulˈɑ bylˈɑ slˈomənə.` | 66000 | -0.0762 |
| determinism baseline (same IPA, 2nd render) | — | — | 0.9938 |

**The R2 wav IS the rendering of the recorded injected IPA** (corr exceeds the same-boot
determinism baseline, frame count matches exactly). The injection DID take effect —
so Ksenka heard `stulˈa` (стула́, FINAL stress) + `slɐmɐˈnə` (сломана́, FINAL stress)
and judged BOTH words' stress wrong. Her complaint was valid against both readings.
(The builder's hypothesis that the injection failed is retracted — the forensics
disprove it; the real failure is that the injected targets themselves were wrong.)

## 2. Target adjudication — BOTH final-stress targets retracted

Card body parenthetical «стул/genitive стула = first syllable» — void as a target per
the orchestrator amendment, and CONFIRMED as the correct target by dictionary:

- **сту́ла (FIRST syllable / root)**: gramota.ru metaslovar paradigm for стул
  (родительный: **сту́ла**; the word never shifts in oblique cases), ru.wiktionary.org
  «стул» (Р. **сту́ла**), kartaslov.ru (ст у́ ла). Engine default G2P for unmarked
  «стула» also = `stˈulə` (root) — fresh run 2026-12-16.

Orchestrator amendment targets «стула́ and сломана́ — BOTH FINAL-syllable» —
**retracted on BOTH words**:

- стула́ (final): wrong per the three dictionaries above.
- **сломана́ (final): wrong.** The correct norm is **сло́мана (FIRST syllable / root)**:
  1. ru.wiktionary.org «сломанный» entry: «Кратк. форма, **сло́ман, сло́мано, сло́мана,
     сло́маны**» — all short forms root-stressed.
  2. «Правила русской орфографии и пунктуации» (1956, АН СССР), §65 example set:
     «**сло́ман, сло́мана, сло́мано**».
  3. Full-form participle is root-stressed: **сло́манный** (gramota metaslovar full
     paradigm: сломанная, сломанное, … all сло́-); the short forms keep the stem stress.
  4. kokoro-ru-v2 RuG2P default for unmarked «сломана» = `slˈomənə` (first syllable) —
     fresh run 2026-12-16 (`verify-results.json`).
  5. Native reviewer testimony: she heard final-stressed `slɐmɐˈnə` (forensically
     proven, section 1) and called the stress wrong.

- Vendored Zalizniak table CANNOT corroborate inflected readings — measured:
  `positions` keys are headwords only (стул [[3]], спинка [[3]], сломать [[5]];
  стула/сломана ABSENT; `lines` is a count, `heads` plain strings). Same measurement
  the builder's PIN comment made. External dictionary path (gramota/wiktionary) used
  per the owner-ear hypothesis rule.

- The R2 lane's engine-prediction audit had flagged `slOmana` (first-syllable) as a
  DEFECT — that flag was itself wrong (same unsourced belief); the engine default was
  right for сломана. The double-stressed `stˈulˈɑ` for MARKED «стула́» is a real
  espeak/RUAccent mark-handling defect, but it only fired because the lane fed a
  WRONG mark.

**Convergent final targets: сту́ла (root) + сло́мана (root) + была́ (final) +
спи́нка (first).** Both problem words are root-stressed.

## 3. Bake (ship candidate v2)

Engine: kokoro-ru-v2 dima on BOSGAME (unchanged — no engine switch), `~/kokoro-work`
snapshot, `~/.venvs/kokoro-ru/bin/python`. Script: `scripts/trv0304_final_v2.py`
(BOSGAME `~/trv0304_final_v2.py`).

- Input: the pack supply text VERBATIM (`Спи́нка стула была сломана.`, sha256 above;
  codepoints recorded in `v2-verify.json`) — NO manual marks, NO IPA hand-editing.
  The engine's own G2P for the unmarked text produces the dictionary-verified
  stresses; run-1/run-2's "injection" approach is abandoned because its targets
  were wrong (section 2).
- Fresh G2P output: `spʲˈinkə stˈulə bylˈɑ slˈomənə.` — asserted codepoint-equal to
  the expected string built from chr(); stress positions machine-verified
  (`stress_positions_verified: true`: ˈ before u in стул, ˈ before o in сломана,
  ˈ before ɑ in была, ˈ before i in спинка). `g2p_matches_expected: true`, oov [].
- Render: `model(ipa, pack[len(ipa)-1], 1.0)` → RMS-normalize 0.050 + 0.70 peak
  ceiling (ceiling NOT applied; raw_rms 0.0495) → 24 kHz mono PCM_16 — same
  loudness recipe as the R2 batch (measured R2 rms 0.0530).
- **Ship wav**: `ru.sent.sup4.trv03.04.wav` (this dir; also
  `~/trv0304_out/hand_correct_v2.wav` on BOSGAME)
  sha256 `2250d8056c6edc7e7da05bd2f409a956e2013faf0faa3523d239bf6facdc70a4`,
  128444 bytes, 64200 frames, 2.675 s, peak 0.2717, rms 0.0500.

### Superseded candidate (run 1) — NOT served
`~/trv0304_out/hand_correct_final.wav` sha256
`2f6a731142c556bc7ec4ba14e9399ced4d045b4a4c8eabf2a86d359cc97a67ec` — run 1 fixed
стул to root stress (`stˈulə` ✓) but kept сломана FINAL-stressed (`slɐmɐnˈɑ` ✗ =
the exact defect Ksenka flunked). Its wav was briefly in the audition kit; replaced
by v2 before any reviewer exposure (verdicts file never created — confirmed).

## 4. Mark-consumption + distinctness proofs

- Marks are first-class model input (run-1 battery, `verify-results.json`):
  removing all ˈ from the shipped-shape IPA changes duration 2.675→2.425 s and
  waveform corr → -0.016; moving the mark position (same characters) changes
  duration 2.675→2.725 s and the envelope (`stressprobe-results.json`,
  `envedump-results.json` — RMS-direction reading is supplementary only; the
  ear round is the perceptual gate).
- v2 is a genuinely new audio configuration: corr vs R2 flunked wav = 0.0336,
  corr vs superseded run-1 candidate = 0.1757 (`v2-verify.json`).
- Determinism note: same-IPA re-render corr 0.992-0.994 (statistical, not
  byte-exact — CPU float nondeterminism). Byte forensics across pipelines are
  therefore correlation-based, which is what section 1 uses.

## 5. ASR gate (production) — PASS

`asr-round.jsonl` (this dir). whisper-cli turbo (`~/lts-qa/whisper-gate.sh`,
LD_LIBRARY_PATH build/bin, -ng CPU) + production `verdict()`/`duration_cap()` from
`~/lts-qa/scripts/qa-asr.py` md5 `97effccf0dce9a80902c0b11549dffe9` == repo
`scripts/qa-asr.py` (staleness check per skill):
status ok, ratio 1.0, heard «Спинка стула была сломана.» (exact), reasons [],
dur 2.675 s ≤ cap 5.35 s. ASR is stress-blind — it certifies word identity and
delivery, not stress; the stress proof is section 2 + the ear round.

## 6. Audition kit + server

Single-clip kit `items.json` (id ru.sent.sup4.trv03.04, label «Спинка стула была
сломана.», q «Предложение синтезировано нейросетью. Произношение и ударения
правильные?»). Server: `audition_server.py --port 8795` (bind 0.0.0.0), started
18:47 MST by run 1, still live; it reads wavs from disk per request, so the v2
swap is served without restart. Verified: page 200 (correct label), wav GET 200
128444 b sha256 == v2, RIFF magic, Range 206; POST /v self-test landed a row then
the file was removed (`rm`, not grep -v) — page shows no done-mark, round is
pristine. Reviewer access path unchanged from R2 (same port/host that banked the
16:05 verdicts).

## 7. Battery note

This lane touches NO pack-tree files (the close-time pack copy happens only after
the 👍). The run's verification battery = sections 1-5 above (all green); the
langpack/manifest battery runs at close together with the 13-row pack copy per the
R2-decision.md close recipe.

## 8. Close recipe (on 👍 no-comment for trv03.04)

Per card body + builder PIN close-time note + R2-decision.md:
1. Copy the v2 wav (sha `2250d805…`) to `languages/ru-RU/media/ru.sent.sup4.trv03.04.wav`
   and the 12 R2 GOOD wavs from `RU-SUPPLY-AUDIT-BATCH-001R2/` over their pack files
   (the pack manifest rows still carry R1-era qwen3 audio for ALL 13 ids — measured
   2026-12-16; the close copy covers all 13 rows, NOT just trv03.04).
2. Rewrite the 13 manifest rows: synthesizer {runtime "kokoro", model
   "kokoro-ru-v2-dima", voice "dima"} + sha/bytes/sr from disk truth; top-level
   `notes` on trv03.04 recording the fed-text deviation (unmarked supply text,
   engine G2P, stress adjudication citations) — synthesizer block keeps ONLY
   voice/runtime/model/model_sha256 keys (schema law).
3. Name the final trv03.04 sha in a card comment for the RU-REPUBLISH-057-001
   worker's archive spot-check (a stale-but-consistent manifest row would pass its
   integrity check).
4. Run the langpack build check + PACK-VERSION-BUMP per R2-decision.md; flip
   RU-SUPPLY-AUDIT-001 gate (all 13 GOOD) there.
## 9. CLOSE executed (2026-12-16, controller-inline)
Ear round: GOOD no-comment 2026-12-16T21:12:37-07:00 (verdicts.jsonl). §8 recipe applied in
full: v2 wav (2250d805…a4) copied to pack + 12 R2 GOOD wavs (corn=v1); 13 manifest rows
rewritten (disk truth, date-only generated, canary-precedent synthesizer shape, provenance
notes incl. this card's adjudication chain); battery green (validate_handoff PASSED, langpack
validate/lint/test 0 errors, stress gate PASS, census 5912==5912, integrity 13/13); no further
version bump (manifest.yaml already 0.5.7 = publish target). Full record: R2-decision.md
"Round-2 CLOSE executed". Final sha named in card comments for the republish spot-check.
