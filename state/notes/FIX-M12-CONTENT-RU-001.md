# FIX-M12-CONTENT-RU-001 — implementation contract

Card: FIX-M12-CONTENT-RU-001 · board idempotency key `lts-FIX-M12-CONTENT-RU-001` · milestone M12 · P1 ·
required_for_desktop_1_0 **false** (optional; listed in `execution_scope.optional_tasks`).

Source of truth: `state/evidence/LEARNER-REVIEW-M12-001/defect-ledger.md` (rows M12-D-001, -004, -005, -006)
plus the convention lesson in `state/evidence/AUDIT-RU-STRESS-TABLE-001/findings.md`.
Precedent for the whole shape of this lane: `state/notes/FIX-RU-STRESS-STOIT-COST-001.md` and
`state/evidence/FIX-M11-CONTENT-RU-001/gates.log`.

## Scope — 4 served RU rows, MEASURED LIVE at HEAD on 2026-12-14 (planner scan)

| row | served string | correct norm (ledger class) | live surfaces found at HEAD (id-keyed, re-measure per id) | audio |
|---|---|---|---|---|
| M12-D-001 | `сыра́` (ru.sent.cp.p39) | partitive `сы́ра` (gramota.ru quote) | `sentences/content-parity-2026-10-12.jsonl:39` (text + `cloze_targets`), `media/labels.jsonl:930`, `media/words.jsonl:4703`, `media/manifest.jsonl:5318` | yes → re-bake |
| M12-D-004 | `готово` (ru.lex.instructions.gotovo) | `гото́во` (ru.wiktionary + same-root table `гото́вый/гото́вить`) | `lexicon/instructions.jsonl:50`, `sentences/entries.jsonl:154` (ru.sent.a2.u188), `media/labels.jsonl:197`, `media/words.jsonl:4044` and `media/words.jsonl:4736` (the lexeme mirror already prints `го́тово` — reconcile, do not double-mark), `media/manifest.jsonl:1203` + `:4581` | yes → re-bake |
| M12-D-005 | `радиаля` (ru.lex.sup2.transport.radialya) | not a Russian word → `радиа́льная линия` / `радиа́лка` | `lexicon/supply-2026-12-03.jsonl:82`, `media/manifest.jsonl:3636` | yes → re-bake |
| M12-D-006 | `завтрака́ем` (ru.sent.cp.p09) | stem-stressed `за́втракаем` (ru.wiktionary основа=за́втрака) | `sentences/content-parity-2026-10-12.jsonl:9` (text + `cloze_targets`), `media/labels.jsonl:900`, `media/words.jsonl:4674`, `media/manifest.jsonl:5288` | yes → re-bake |

Line numbers are the planner measurement, not the contract: enumerate **by id**, per field, because shards
and appends move. The lexeme row `ru.lex.food.sir` (`lexicon/food.jsonl`) carries an unmarked `сыра` form —
decide explicitly whether that field is stress-bearing and say so in the evidence; do not mark it "by symmetry".

## Out of scope — prove untouched, do not "help"

* **M12-D-002** is RETRACTED (served `хлеба́` is corroborated by `scripts/data/ru-stress-verified.jsonl:15` and
  ru.wiktionary хлеб) — applying `хле́ба` would corrupt corroborated content.
* **M12-D-003** is a VARIANT DISPUTE (`шире́` is a licensed variant) — owner/native pick, never auto-fix.
* **M12-D-007** is LOW-CONFIDENCE (dated `вари́т` vs `вáрит`) — owner/native pick, never auto-fix.
* standing `стои́т` (стоя́ть) surfaces — already decided by FIX-RU-STRESS-STOIT-COST-001.
* pack version bumps, archives, publishing (owner gate; REL-001).

gates.log must record these rows byte-identical before/after (grep counts + the line shas).

## Mechanism rules (repo-burned, not optional)

1. **Field-aware edits.** `forms` / `readings` / `text` / `cloze_targets` / `glosses` are learner-facing and
   audio-bound; `notes` is documentation. A defect string may survive in `notes` only as a *retirement
   description*, never as a raw quotation (precedent + wording: FIX-M11-RU-ZERO-SURFACE-001).
2. **Shard sweep.** ru sentence rows live in `sentences/entries.jsonl` AND `content-parity-*.jsonl` AND
   `journeys-*.jsonl`. Patch every shard by JSON round-trip (never sed), then re-align `cloze_targets` —
   `pack.rs` checks them verbatim against the marked surface, and a sentence-initial target carries its capital.
3. **Stress provenance.** A `table_placements_for_base` print is a 1-based character index, **not** a
   dictionary verdict (AUDIT-RU-STRESS-TABLE-001). Cite ru.wiktionary / gramota.ru with URL + access date in
   the row notes. `scripts/check-ru-stress-paradigm.py --check` may only be satisfied through the
   lemma-scoped VERIFIED sidecar mechanism (`scripts/data/ru-stress-verified.jsonl`), which must refuse the
   opposite lemma; never edit the table, never add a raw allowlist.
4. **Audio.** Re-render every audio-bearing id under the best-of-K lane rules (skill `lts-pack-audio-qa`):
   bake-bestof, manifest row rewritten **by the lane tool**, then verify manifest sha == on-disk sha. A
   duration-cap FAILED clip leaves a runaway wav on disk — never record a manifest row for it; overwrite it.
   `cargo test -p lts-desktop --lib russian` (K-65 audio-manifest-vs-reading) must go green.
5. **Pack-install validator.** A `content_ref` must also appear in that unit's `generation_contract.allowed_vocab`.
   That validator runs in the pack install path, so a content lane must run a desktop test that INSTALLS the
   dev pack — `cargo test -p lts-langpack` alone does not cover it.
6. Cyrillic literals with combining stress marks are not byte-safe through shell/tool transport: build match
   and replace strings from explicit `\uXXXX` escapes and assert `count()==expected` plus the changed-line
   index set, so a one-field fix stays a one-field fix.

## Acceptance (evidence dir `state/evidence/FIX-M12-CONTENT-RU-001/`)

1. Per-row proof: id, every surface enumerated, before-bytes → after-bytes, and a **zero-live-surface rescan**
   over a `git worktree add --detach HEAD` of the fix commit (learner-facing fields only). No learner surface
   may still serve the pre-fix string.
2. Gates, full output in `gates.log`: `tools/qa_stories.py` ru 20/0, `scripts/check-ru-stress-paradigm.py --check`
   0 new violations, langpack suite, desktop dev-pack-install russian tests, media manifest rows == wavs
   sha-verified, `cargo fmt --all --check`, scoped clippy `-p` with `-D warnings` after `--`.
   If a named script does not exist, run the predecessor lane's battery and record the substitution explicitly
   (`check-pack-data.py` was the precedent for that trap — it does not exist).
3. The three out-of-scope rows proved byte-identical.
4. Ledger: task-state flipped to `done` with EXISTING evidence paths, `tasks/KANBAN.md` row,
   `python3 tools/validate_handoff.py --require-explicit-ledger-records` green.
5. No publish. gates.log states plainly that the new wav bytes ride the pending owner-gated republish (REL-001).

## Budget and handoff

~45 min. Work one row at a time and write the row proof as you go, so a death costs at most one row. On
iteration pressure: numbered REMAINING RECIPE in this file + block `--kind transient` (a successor must not
re-derive scope). Stage only: `languages/ru-RU/**` for your ids, `scripts/data/ru-stress-verified.jsonl`
(sidecar append only), `state/evidence/FIX-M12-CONTENT-RU-001/**`, this file, `state/task-state.json`,
`tasks/KANBAN.md`. NEVER `git add -A`.
