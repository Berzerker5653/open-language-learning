# FIX-M3-CONTENT-RU-002 RUN 5 — row+bake lane fix records (2026-11-30)

Frozen contract: `state/notes/FIX-M3-CONTENT-RU-002.md` §"RUN 5 ORDER OF WORK".
All fixes landed at pack source + sidecars; every touched audio row re-baked on
the pack narrator (qwen3-tts ono_anna, `generate-pack-audio.py --force --only`)
and ASR-gated. Allowlist retired to ZERO. M4-D-012 citations in
`external-spotcheck-2026-11-30-run5.md` + the RUN 3/4 spotcheck files.

## Sentence rows (`sentences/content-parity-2026-10-12.jsonl` + cloze verbatim)

| id | before → after | cloze | audio |
|---|---|---|---|
| ru.sent.cp.p03 | `При́вет!` → `Привéт!` | `При́вет`→`Привéт` | re-baked |
| ru.sent.cp.p16 | `без са́хара` → `без сахара́` | `са́хара`→`сахара́` | re-baked |
| ru.sent.cp.p19 | `Ябло́ко` → `Я́блоко` | — (мёдом) | re-baked |
| ru.sent.cp.p22 | `Се́годня` → `Сего́дня` | — (сне́г) | re-baked |
| ru.sent.cp.p25 | `Се́годня` → `Сего́дня` | — (на́дену) | re-baked |
| ru.sent.cp.p26 | `зелено́` → `зе́лено` | — (лесу́) | re-baked |
| ru.sent.cp.p33 | `мо́лочный` → `моло́чный` | — (купи́л) | re-baked |
| ru.sent.cp.p37 | `хо́лодное` → `холо́дное` (text already carried corrected горя́чий/молоко́ — cp.p37 drift now closed end-to-end) | — (горя́чий) | re-baked |
| ru.sent.cp.p39 | `я́иц` → `яи́ц` | — (сыра́) | re-baked |
| ru.sent.cp.p40 | `Вечеро́м`→`Ве́чером` + `пи́ем`→`пьём` (M7-D-004 in same row) | `пи́ем`→`пьём` | re-baked |

## Lexicon rows (forms/reading; `script:"cyrillic"` added so the bake lane feeds the MARKED reading — 10 rows previously fed UNMARKED)

| id | before → after | sense note |
|---|---|---|
| ru.lex.comparisons.korotche | reading `короче́`→`коро́че` | ru.wiktionary `ко-ро́-че` (RUN 4 dispute resolution) |
| ru.lex.comparisons.slashche | reading `слаще́`→`сла́ще` | ru.wiktionary `сла́ще` |
| ru.lex.critical3.ustav | forms=устать-participle mess → noun-charter paradigm; reading `уста́в`→`у́став` | gloss "charter, statute" — noun sense confirmed |
| ru.lex.cult.postmodern | `постмо́дерн`→`постмодéрн` | Zalizniak |
| ru.lex.cult.antigeroy | `антиге́рой`→`антигеро́й` | gramota `антигеро́й` |
| ru.lex.cult.antiutopiya | `антиутопи́я`→`антиуто́пия` | Zalizniak |
| ru.lex.soc.zakonoproekt | `законопро́ект`→`законопрое́кт` | gramota paradigm (RUN 3) |
| ru.lex.soc.maloveryatnyy | `маловеро́ятный`→`маловероя́тный` | gramota paradigm (RUN 3) |
| ru.lex.synthesis4.zamer | verb+participle forms → noun paradigm; reading `заме́р`→`замере́` | gloss "measurement" — NOUN sense, gramota `замере́` (RUN 4 homograph pick) |
| ru.lex.synthesis4.marker | `марке́р`→`ма́ркер` | gramota (RUN 2) |
| ru.lex.pastevents.eshche | `еще́`→`е́щё` | M7-D-001 (ru.wiktionary: ещо is older variant) |
| ru.lex.shopping.eshchyo | `еще́`→`е́щё` | same |
| ru.lex.future.zavisit | `за́висит`→`зависи́т` | M7-D-001 (зависеть [[4]]) |
| ru.lex.future.pomozhet | `по́может`→`помо́жет` | M7-D-001 (помочь) |
| ru.lex.future.pomeshaet | `поме́шает`→`помеша́ет` | M7-D-001 |

## Sidecar licences added (rows CORRECT — no row/audio change)

- `по́зже` (lemma поздний) — gramota metaslovar `п о́ зже` + орфографический `ПО́ЗЖЕ см. по́здно` (RUN-4 saved page, scanned 2026-11-30)
- `полномо́чия` (lemma полномочие) — gramota `полномо́чие`, `мн. полномóчия` (same batch)

## Extra drift found in-lane and fixed (no audio change needed)

- `media/words.jsonl:4677` + `media/labels.jsonl:902` (ru.sent.cp.p11): sidecar
  carried `У́рок` while the sentence row, manifest text and audio already said
  `Уро́к` — token-only sidecar fix, audio untouched (row text proves the feed
  was marked correct at bake time).
- `activities/scenarios/greetings.yaml`: served pack line + coach text
  `При́вет` → `Привéт` (2 places).
- `activities/scenarios/everyday.yaml`: served line + coach text
  `без са́хара` → `без сахара́` (3 places).

## Second-round repair chain (ASR triage 2026-11-30)

First ASR audit (`asr-run5.jsonl`): 10/25 pass; 15 failures triaged by
class — 4 garbles + 11 duration-suspect; no false-verdict class found.

1. `bake-bestof.py --k 8` on all 15 (`bestof-run5.jsonl`): 14 pass@K
   (manifest rows updated atomically by the ladder);
   `ru.lex.shopping.eshchyo` exhausted at K=8.
2. **GATE DEFECT found mid-lane** (named per GATE INTEGRITY): the ladder's
   `grade()` omitted qa-asr's duration cap, so 3 ladder passes
   (`pastevents.eshche`, `synthesis4.marker`, `sent.cp.p25`) flipped to
   duration-suspect on the production re-gate (`asr-run5-final.jsonl`).
   Fix shipped in `scripts/bake-bestof.py` (`take_within_duration_cap`,
   unit tests `scripts/test_bake_bestof.py`, SIM entry 2026-11-30); the 3
   re-rolled under the corrected ladder (`bestof2-run5.jsonl`).
3. `eshchyo` → Piper ladder (`piper-bestof.py`,
   `piper-bestof-eshchyo.jsonl`): pass@ru_RU-ruslan-medium; applied inline
   (atomic row rewrite sha/bytes/sr + schema-legal `synthesizer` + notes),
   wav hash verified against the row. Drill-word voice mixing is
   owner-approved policy (lts-pack-audio-qa).

Final: all 25 rows ASR-`ok` + sha256/bytes-verified
(`asr-run5-recheck.jsonl` + `gates.log`).

## Allowlist program ledger

156 → 93 (run 1) → 81 (run 2) → 58 (run 3) → 49 (run 4) → **0 (run 5)**.
`scripts/data/ru-stress-allowlist.jsonl` emptied in the lane commit; retired
copy preserved at `state/evidence/FIX-M3-CONTENT-RU-002/ru-stress-allowlist.pre-run5.jsonl`.
