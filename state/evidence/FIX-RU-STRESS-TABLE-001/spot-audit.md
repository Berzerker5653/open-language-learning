# FIX-RU-STRESS-TABLE-001 — spot-audit: M4-D-003 / M5-D-003 served-token confirmations under the rebuilt table

Method: for each served token claimed by M4-D-003 / M5-D-003, compute its
placement with the gate's own `split_accent`, and evaluate it against all three
historical tables (RUN 0 `d6cd165c`, RUN 1 `d6bb9f66`, CURRENT `d7de48f7`),
plus external dictionaries. The M6-era rule: any FLIP must be flagged loudly.

| served token | placement | RUN 0 table | RUN 1 table | CURRENT table | external | verdict |
|---|---|---|---|---|---|---|
| `я́иц` (content-parity-2026-10-12.jsonl:39, media/labels.jsonl:930, media/words.jsonl:4704) | `яиц {1}` | `[[2]]` → VIOLATION | `[[2]]` → VIOLATION | `[[2]]` → VIOLATION | gramota: `яи́ц` (GEN pl, й drops: я1и2ц3) | **CONFIRMATION STANDS.** Wrong stress in all eras; allowlist rows present; real row error. |
| `короче́` (comparisons.jsonl:17, media/words.jsonl:284) | `короче {6}` | `[[4]]` → VIOLATION | `[[4]]` → VIOLATION | `[[4]]` → VIOLATION | RUN 2 spot-check: gramota `короче́` (modern norm), Zalizniak `_сравн._ коро́че` | **STANDS as a gate violation vs the pinned source, but is a documented SOURCE DISPUTE** — the row matches the modern external norm; do NOT row-fix off Zalizniak alone (RUN 2 adjudication unchanged). |
| `шире́` (comparisons.jsonl:18, media/words.jsonl:300) | `шире {4}` | `[[2]]` → VIOLATION | `[[2]]` → VIOLATION | `[[2]]` → VIOLATION | gramota shows `ши́ре` and `шире́` (variant norm) | **STANDS as a gate violation; variant-norm artifact class** — sidecar adjudication, per RUN 2. |
| `слаще́` (comparisons.jsonl:33, media/words.jsonl:301) | `слаще {5}` | `[[3]]` → VIOLATION | `[[3]]` → VIOLATION | `[[3]]` → VIOLATION | RUN 2 spot-check: gramota `слаще́` vs Zalizniak `сла́ще` | **STANDS as a gate violation; SOURCE DISPUTE**, as `короче́`. |
| `запча́сть` (served lesson_plan days 121-123 per M5-D-003; lexicon row `ru.lex.problems.zapchast` reading `запча́сть`) | `запчасть {5}` | `[[6]]` → VIOLATION | `[[6]]` → VIOLATION | `[[5]]` → **ATTESTED** | gramota paradigm: `запча́сть` (all cases); ru.wikt `за̀п-ча́сть` IPA `[ˌzapˈt͡ɕæsʲtʲ]`; Зализняк `за̀пча́сть ж 8e` (grave = secondary stress) | ⚠️ **FLIP — FLAGGED LOUDLY: the M5-D-003 запчасть "served defect" was a GATE ARTIFACT. The served form was correct in every era.** It was flagged only because the corrupt tables misplaced the placement at `[[6]]`. Removal from the allowlist already happened in `d7de48f7` with external spot-check; this audit independently re-confirms it. M5-D-003's defect count for allowlist tokens effectively reduces 4→3 (see also the source-dispute status of those 3). No content result changed — nothing was "fixed" for запчасть and nothing needs fixing. |

## Net effect on the two ledger entries

- **M4-D-003**: its 4 claims were `я́иц`, `короче́`, `шире́`, `слаще́` (запчасть
  was not in it). `я́иц` — confirmed defect, unchanged. The three comparatives —
  confirmed gate violations against the pinned Zalizniak source, and already
  adjudicated (RUN 2) as source-dispute / variant-norm against modern external
  norms. No flips caused by the rebuild.
- **M5-D-003**: `запча́сть` FLIPS OUT (gate artifact, form was norm-correct).
  The 3 comparatives remain allowlisted gate violations pending the
  verified-placement sidecar lane (FIX-M3-CONTENT-RU-002 contract, unchanged).
  The "zero audio, lesson_plan-only" exposure finding for the window is
  unaffected.
