# Native ear round — ru.lex.sup6.wb01.lomota (EAR-ROUND-RU-LOMOTA-001)

Board: `t_b4b98b03` (child of `t_a7fb123a` / CONTENT-SUPPLY-RU-005). Purpose: the
acceptance rung for the one ASR-no-signal adjudicated lex clip before the next RU
republish. Native ear verdict CANNOT be self-certified by an agent.

## Clip identity (verified at arm time, 2026-12-22 02:32 MST)

- File: `languages/ru-RU/media/ru.lex.sup6.wb01.lomota.wav`
- sha256: `96914d607548082b632b10fc31f1c068346ec4086be4042d4f6c189fc68a8776` — disk
  sha AND bytes (62444) verified == `media/manifest.jsonl` row at arm time.
- Why no-signal: shipped kokoro-ru-v2 dima take is stress-correct BY CONSTRUCTION
  (fed IPA `lɐmˈotə` = Zalizniak `лом́та`), but turbo AND reference large-v3 both
  transcribe the phonetically-correct reduction as `Ламота.` — the documented
  marked-text reduction false-fail class. Full evidence chain + ladder exhaustion
  in this directory: `lex-report.jsonl`, `lo-bestof.jsonl`, `asr-ru5.jsonl`, and the
  manifest row notes.

## Harness (desktop quick-audition variant, lts-pack-audio-qa doctrine)

- Dir: `state/evidence/CONTENT-SUPPLY-RU-005/ear-lomota/`
  - `audition_server.py` — stdlib-only; ASCII source, all Russian UI strings built
    from codepoints (transport-corruption guard); `--selftest` prints them for
    review; one-card page, `GET /`, `GET /a/<wav>` (unquote + Range/206),
    `POST /v` appends `{id,verdict,comment,ts}` to `verdicts.jsonl` (fsynced).
  - `items.json` — `{id, kind:word, file, label:'ломота', q:'Слово произнесено правильно?'}`;
    label sourced programmatically from the lexicon shard primary form (never typed).
  - Buttons: `👍 Так произносят` / `👎 Не так` + optional comment box (Russian UI only).
- Server: unit `lts-ear-lomota.service` (systemd-run --user), bound
  `127.0.0.1:8795`; log `ear-lomota/server.log`.
- Opened on the reviewer's desktop session:
  `WAYLAND_DISPLAY=wayland-1 XDG_RUNTIME_DIR=/run/user/1000 setsid -f zen-browser http://127.0.0.1:8795/`
  at 2026-12-22 02:35 MST (zen-bin process + tab confirmed; no headless Wayland
  window check exists — server verified instead, per doctrine).

## Server verification (all objective evidence)

- `GET /` → 200, 3706 B; page contains the three Russian strings byte-exact (grep).
- `GET /a/ru.lex.sup6.wb01.lomota.wav` → 200, 62444 B, RIFF magic 1179011410.
- `Range: bytes=0-99` → 206 Partial Content.
- Page `<script>` passes `node --check`.
- Real-browser end-to-end button test (browser-use): page title/label/question and
  all three buttons present in Russian; 👍 click → server log `VERDICT ...` +
  `POST /v 200` + row landed in `verdicts.jsonl`
  (`{"id":"ru.lex.sup6.wb01.lomota","verdict":"good","ts":"2026-12-22T02:34:45-0700"}`)
  → TEST ROW PURGED via truncate; file back to 0 rows before the reviewer page opened.

## VERDICT

**LANDED — BAD** (2026-12-24 18:29:38 MST, native reviewer clicked the phone-served
audition page). Machine record:

    {"id": "ru.lex.sup6.wb01.lomota", "verdict": "bad", "comment": "", "ts": "2026-12-24T18:29:38-0700"}

Reviewer rationale (comment box unused; relayed verbatim by the owner from the native
speaker): «Ударение на последний слог» — the stress belongs on the last syllable;
the shipped kokoro-ru-v2 dima take stresses the word elsewhere.

Doctrine note (honest): this clip had been adjudicated a marked-text reduction
FALSE-FAIL because turbo and reference large-v3 both transcribed "Ламота.". The
native ear confirms the take IS mis-stressed — for this clip the fold transcription
was SIGNAL, not noise. False-fail adjudications elsewhere in the supply batches
deserve an ear audit before further bake cycles (lesson banked to lts-pack-audio-qa).

Drop-everywhere applied 2026-12-24 per the frozen rule below: lexicon shard row
(112→111), `140-wellbeing-01.yaml` content_refs + allowed_vocab items (lines 58/88),
manifest row, media wav. Gates: cargo test -p lts-langpack 8/0; ru frontier
970→969; zero orphan wavs. See `ear-lomota/gates-verify.log`.

### Decision rule (frozen, from the card body)

- 👍 `good`, with or without comment ⇒ **GOOD**: bank the verdict here, done.
  A comment that contradicts the 👍 counts as REJECTION (comment outranks thumb).
- 👎 `bad` ⇒ **BAD**: drop the row EVERYWHERE:
  1. lexicon shard row in `languages/ru-RU/lexicon/supply-2026-12-22-ru6.jsonl` (id `ru.lex.sup6.wb01.lomota`),
  2. unit `languages/ru-RU/curriculum/units/140-wellbeing-01.yaml` — BOTH the
     `content_refs` list item (activity `ru.activity.a2.lexclaim-ru6-wb01-01`, line ~58 at arm)
     and the `generation_contract.allowed_vocab` list item (line ~88 at arm),
  3. manifest row `ru.lex.sup6.wb01.lomota` in `languages/ru-RU/media/manifest.jsonl`
     + delete `languages/ru-RU/media/ru.lex.sup6.wb01.lomota.wav`,
  4. re-run `cargo test -p lts-langpack` and the pool census
     `.venv/bin/python tools/pool_census.py . --chain lts-m11` (frontier drops by 1:
     970 → 969, still >> 900 floor),
  5. record the drop + re-run outputs in this file; media dir must hold zero wavs
     without manifest rows before commit.

### Resume recipe (if this record is still PENDING)

- Server usually still live: `systemctl --user status lts-ear-lomota`; if dead:
  `systemd-run --user --unit=lts-ear-lomota sh -c 'exec python3 /home/hunter/game-dev/LTS/state/evidence/CONTENT-SUPPLY-RU-005/ear-lomota/audition_server.py --dir /home/hunter/game-dev/LTS/state/evidence/CONTENT-SUPPLY-RU-005/ear-lomota --media /home/hunter/game-dev/LTS/languages/ru-RU/media --port 8795 > /home/hunter/game-dev/LTS/state/evidence/CONTENT-SUPPLY-RU-005/ear-lomota/server.log 2>&1'`
  (fresh unit name if the old one lingers: `lts-ear-lomota2`).
- Re-open for reviewer: `WAYLAND_DISPLAY=wayland-1 XDG_RUNTIME_DIR=/run/user/1000 setsid -f zen-browser http://127.0.0.1:8795/`
- Verdict lands at: `state/evidence/CONTENT-SUPPLY-RU-005/ear-lomota/verdicts.jsonl`
  (one row per click; latest row per id wins; resumable page hides already-rated ids).
- On landed row: apply the decision rule above, append the verdict section here,
  commit `evidence(EAR-ROUND-RU-LOMOTA-001): ...` (pack changes, if BAD, ride as a
  separate content commit per lane rules), then close board `t_b4b98b03` naming the
  sha(s). A verdict row present but this section still PENDING = work NOT done.
