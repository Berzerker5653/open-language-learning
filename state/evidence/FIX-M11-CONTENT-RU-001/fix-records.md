# FIX-M11-CONTENT-RU-001 — fix records (rows landed on main via ff18cc08; closeout by TAKEOVER-FIX-M11-CONTENT-RU-001-A, board t_f185d44d)

Month-11 learner review (`LEARNER-REVIEW-M11-001`) filed three served RU rows. The
fix lane (board `t_e05278ca`) died twice at the 80/80 iteration cap with its edits
banked only in the working tree; those edits rode the JA-MEDIA-BAKE-001 lane commit
`ff18cc08` (planner directive on `t_e05278ca`, 2026-12-13 04:40 and 16:50 MST —
measure before redoing anything). This file carries the ROADMAP acceptance bullet
"citations quoted verbatim in fix-records.md"; every block quote below is copied
byte-for-byte from `state/notes/FIX-M11-CONTENT-RU-001.md`, and every annotation
quote is read back from the row on main.

Row-level machine proof: `row-proof.json` (same directory). Gates: `gates.log`.

---

## M11-D-021 — `ru.lex.instructions.akkuratno` (wrong lexical stress)

* **Served before:** reading `а́ккуратно` (claims stress placement 1).
* **Fixed to:** `аккура́тно` (placement 6), `languages/ru-RU/lexicon/instructions.jsonl`.
* **Verbatim citation** from the contract note:

> `table_placements_for_base("аккуратно") = []` (base not in table) but the
> paradigm head IS in the table: `аккура́тный` → base `аккуратный`
> `table_placements_for_base = [[6]]`, in_heads=true; the adverb surface
> `аккура́тно` claims the same placement [6]; the served `а́ккуратно` claims
> [1] — unsupported. Dictionary norm аккура́тно (Zalizniak class of аккура́тный;
> ru.wiktionary по-слогам ак|ку|ра́т|но).

* **Annotation actually on main** (this row's `notes` field, read back at HEAD):

  > FIX-M11-CONTENT-RU-001 (2026-12-03): M11-D-021 stress fixed а́ккуратно -> аккура́тно (Zalizniak-2010 vendored table: table_placements_for_base('аккуратный')=[[6]] in_heads, adverb surface claims same placement 6; served placement 1 unsupported; ru.wiktionary ак|ку|ра́т|но)

* **Audio:** re-baked 2026-12-03 on the pack narrator; manifest sha256
  `27fcb97455647aa3…`, 69,164 B, 1.44 s; disk sha matches. Karaoke `words.jsonl`:
  `аккура́тно` s=0.0 e=1.44.
* **ASR round-trip:** `ok`, ratio 1.00, heard “Аккуратно.” (`asr-final.jsonl`).

## M11-D-022 — `ru.lex.routines.vykhodnye` (wrong plural stress + false manifest provenance)

* **Integrity finding:** `f25f659f` (CONTENT-SUPPLY-RU-002, 2026-12-03) rewrote the
  lexicon reading and the manifest *text* to `выходны́е` **without re-baking** — the
  wav still carried the old sha `a6569d2f…` (generated 2026-10-12) and spoke the old
  stress, so the manifest provenance was false.
* **Fixed by:** honest re-bake of the corrected reading. Manifest row at HEAD: text
  `выходны́е`, sha256 `206b2cd9083e15a2…` (≠ the stale `a6569d2f…`), 65,324 B, 1.36 s,
  generated 2026-12-03; disk sha matches → the provenance note is now true.
* **Verbatim citation** from the contract note:

> Evidence: `выходно́й` → base `выходной` table `[[7]]` in_heads=true; plural
> surface `выходны́е` claims [7] (matches); served `выхо́дные` claims [4].
> Internal proof: ru.lex.pastevents.vyhodnye serves `выходны́е` correctly.

* **Annotation provenance:** the lexicon row's `notes` carry
  `FIX-M10-CONTENT-RU-002 (2026-12-03): M8-D-001 nominal weekend fixed to ending stress выходны́е (Zalizniak выходно́й class; adjectival вы́ходные elsewhere untouched)` — that display-text fix belongs to the supply lane (`f25f659f`); this
  card's contribution for this row is the honest re-bake plus the manifest/words
  re-record, so the absence of a FIX-M11 note on the *lexicon* row is expected, not
  a gap. The re-take itself is recorded in the media manifest row and
  `bestof-vykhodnye.jsonl` (`pass@1`, `rescued: false`).
* **Karaoke:** `words.jsonl` `выходны́е` s=0.0 e=1.12. Measured with
  `ffmpeg silencedetect`: speech ends at 1.120 s and the clip carries 0.240 s of
  trailing silence (container 1.36 s) — the karaoke end is speech-accurate while the
  manifest `seconds` is the container length. Recorded so the pair is never "fixed"
  into a wrong 1.36.
* **ASR round-trip:** `ok`, ratio 1.00, heard “Выходные.” (`asr-final.jsonl`).

## M11-D-023 — `ru.sent.sup.services.06` (broken sentence, missing prefix)

* **Served before:** `Посылку пришли курьером, упако́вка была́ целая.` — perfective
  `пришли` cannot govern the accusative object.
* **Fixed to:** `Посылку привезли́ курьером, упако́вка была́ целая.` with gloss “The
  parcel was delivered by courier, the packaging was intact.”
  (`languages/ru-RU/sentences/supply-2026-11-30.jsonl`).
* **Verbatim citation** from the contract note:

> Evidence: `привезти́` → base `привезти` table `[[8]]` in_heads=true (past
> plural привезли́ carries the same stem stress).

* **Audio:** re-baked 2026-12-03; manifest sha256 `906e405c9b9aa3c5…`, 207,404 B,
  4.32 s; disk sha matches. No karaoke row for a sentence id (by design; unit 131
  references ids only — verified in the contract note).
* **ASR round-trip:** `ok`, ratio 0.98, heard “Посылку привезли к курьерам. Упаковка
  была целая.” (`asr-final.jsonl`).

## Version + publication posture

`languages/ru-RU/manifest.yaml` is `0.5.7` at HEAD (bumped 0.5.6 → 0.5.7 inside
`ff18cc08`). The published ru archive still carries the pre-retake bytes for these
three ids; republish stays an owner decision (REL-001 posture). This closeout card
published nothing, tagged nothing, and touched no published pack.
