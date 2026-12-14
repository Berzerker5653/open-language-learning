# LEARNER-REVIEW-M12-001 — month-12 learner experience review (days 331-360)

Closed by takeover B (board t_7aaaea39) after parent t_e7444151 and takeover A
t_0769386f both died without closing (2× iteration-cap, 2× infrastructure crash).
Walk leg banked by the parent; adjudication/index/headlines/ledger closed here.
Chain: `~/.hermes/sim-chains/lts-m12` (copy of lts-m11, lts-m11 untouched).

## Headline 1 — R-15 escalation follow-through: RU still under floor, recovery PARTIAL

| metric (frozen rule: first-seen served learner-facing texts over the 360-day chain) | value |
|---|---|
| RU textnew days 331-360 | **493** (max 103/day) |
| JA textnew days 331-360 | **601** (max 61/day) |
| RU trajectory | M10 591 → M11 229 → **M12 493** (third consecutive month under the 550 floor, +264 vs M11) |
| JA trajectory | M11 305 → **M12 601** (first month at/above the 550 floor) |
| day-330 frontier pools at walk start | RU **257** / JA **229** (`state/evidence/ESCALATE-R15-DEPTHS-001/census-day330.json`) |
| walk days with new non-review items / starvation run | ru 30/30, run 0; ja 30/30, run 0 |

Both numbers re-computed here over `sim/raw/` + `sim/raw-seed/` from the actual call shape
(`{cmd,args,resp}`; text keys from the frozen `iter_texts` TEXT_KEYS), reproducing
`sim/exp-metrics.json` exactly (ru 493, ja 601). Fidelity gate for the method: parent's
selfcheck re-parsed M11's own logs and reproduced window 301-330 exactly
(ru textnew 229/229, newitems 290/290; ja 305/305, 300/300).

**Supply-landing check (required by the escalation addendum):** the RU served pack
(0.5.6 published archive + HEAD text overlay, built 2026-12-11) DID carry fresh supply —
`CONTENT-SUPPLY-RU-001` (c806b37f, landed 2026-11-30) and `CONTENT-SUPPLY-RU-002`
(f25f659f, landed 2026-12-03, 155 lex + 70 sent frontier rows). The JA served pack
(0.4.17 built from HEAD 2026-12-11) carried only `a2-supply-2026-11-30`
(a36acd44, landed 2026-11-30); `CONTENT-SUPPLY-JA-002` landed **2026-12-13 (ff18cc08),
after pack prep, so it was NOT in the served JA pack**.

Reading per the escalation diagnosis (one batch ≈ one recovery month): RU's +264 with
fresh supply inside the served pack is the expected partial recovery, not a new mystery —
but the floor is still breached a third month running, and the day-330 pools (257/229)
are both **below the 350 runway tripwire**, so
**`SUPPLY-RUNWAY-WATCH` is carried as a headline this month** (rolling 2-week cadence;
follow-up cards CONTENT-SUPPLY-RU-002 / CONTENT-SUPPLY-JA-002 / SUPPLY-CADENCE-OPS-001).
JA's 601 was reached **without** new in-pack supply — with a 229-item frontier that is not
repeatable: the JA floor breach risk is now the larger of the two.

## Headline 2 — republish window: still open, JA now 5 versions behind

Re-measured at close (never recalled): `catalog/packs.json` pins unchanged —
`org.openlanguage.ru-ru.reference 0.5.6`, `org.openlanguage.ja-jp.reference 0.4.13`.
Local archives verified byte-identical to the banked published proof:
`dist/rc-0.5.6/…lpk` sha256 `73da897b…a5cf`, `dist/rc-0.4.13/…lpk` sha256 `a0f40d9a…64e3`
(match `sim/published-archive-proof.json`). HEAD moved once since the parent's Dec-11
measurement: `ff18cc08` (2026-12-13 — FIX-M11 RU+JA rows, 190 ja2 clips, ja 0.4.18 bump).

Consequences: RU published 0.5.6 ≠ HEAD (HEAD still pins the 0.5.6 version string; the
bump is uncommitted) — the addendum-4 / е́щё rows plus the M12 RU rows keep riding.
JA published 0.4.13 vs HEAD **0.4.18**: five version-bumps of landed fixes
(FIX-M9-CONTENT-JA-001, FIX-M11-CONTENT-JA-001, the M10-D shipped rows, ja2 media) are
unshipped, and the published JA pack still serves those defect strings — measured
published-side hits in `sim/zero-surface-head-m12.json`. Republish remains owner-gated;
the supply-audit gate from M11 still applies (see headline 4 / R-19).

## Headline 3 — M11-D-001..023 + M9-D re-count (fresh measurement, not recall)

`sim/zero-surface-head-m12.json` — every M11-D defect string counted over BOTH the
sha-verified published archive members and a detached HEAD worktree, NFC+NFD, with the
row's own exact/substr mode:

- **15 / 23 rows prove ZERO live surfaces at HEAD.**
- 8 rows still live, fully attributed:
  - 2 are documented **false positives** where hits are expected: M11-D-002 (`にょ`
    orth-drill, 5 hits in HEAD) and M11-D-009 (`エア`, a real dictionary word, 4 hits).
  - 4 are **a2-supply supply-audit rows** (M11-D-003/005/008/011) in
    `sentences/a2-supply-2026-11-30.jsonl` — FIX-SUPPLY-JA-BATCH-AUDIT-001 (t_358a62b1)
    scope extension still unlanded: **exposure month 2**.
  - **2 are RU rows of FIX-M11-CONTENT-RU-001: the fix is LANDED but NOT at zero live
    surfaces.** M11-D-021 (`а́ккуратно`) survives in `lexicon/instructions.jsonl` +
    `media/manifest.jsonl`; M11-D-022 survives in `media/manifest.jsonl`. The lane
    stripped the curriculum surfaces and missed the lexicon + audio-manifest surfaces →
    **follow-up card required** (audio-manifest rows cannot be rewritten without re-bake,
    so part of the residue is republish-bound, but the `instructions.jsonl` text surface
    is fixable now).
- M9-D queue-gap: **FIX-M9-CONTENT-JA-001 landed but did not reach the lexicon surface** —
  M9-D-008's string `いあんしょ` is still served at HEAD
  (`lexicon/formal2.jsonl` + media rows) and was served again in the M12 walk. See R-21.

Walk-day exposure (days 331-360, `sim/exposure.json`, re-run this close):
M11-D-005 89 hits/25 days, M11-D-003 37/16, M11-D-010 35/13, M11-D-011 35/13,
M11-D-023 24/8, documented-FP M11-D-002 17/5, M11-D-009 8/1; the landed JA fix pairs
(012/013, 016, 017/020, 018/019) **ZERO in walk days**. Note granularity: the exposure
tool counts served-day bytes (pack as served 2026-12-11), the zero-surface file counts
HEAD bytes — the two disagree only for rows whose fix landed between 12-11 and close.

## Headline 4 — carried rows

- **R-6 / R-10 (owner surface-policy ruling, 6th month pending).** JA known-limit items
  137 of 1,723 JA items (7.9%) — all one of the two policy classes: all-hiragana loanword
  cluster (すぷん, べんぴ-style), or mixed-script segmentation/word-spacing choices.
  RU marked/unmarked stress-pair class: 366 of 2,083 RU items (17.6%) recorded
  known-limit. No new surface class appeared; the backlog is a decision, not a bug.
- **R-7 (post-RU-002 re-check): FAILS.** RU-002 landed, yet 2 of 3 M11-D RU strings are
  still live at HEAD on surfaces the fix lane did not touch (headline 3).
- **R-9 (path locks).** `exp-metrics.json`: locked path units ru 823/158, ja 819/203 —
  identical on the first and last walk day: no unlock progress across the month, and no
  learner-visible change. Still open, unchanged.
- **R-12 (due accumulation):** not re-measured this close — no due-queue metric exists in
  the banked M12 artifacts, and inventing one now would be an unvalidated number.
  **Carried as a measurement gap**: M13 should add a due-queue/day counter to the walk.
- **R-16 (RU strip max_run-2 WATCH + orth.z ceiling 24 FLAT):** not re-measured this
  close for the same reason (unit-level strip telemetry is not in the M12 walk artifacts);
  the adjacent measure — RU stress known-limit volume 366 items — is reported above.
  Carried; needs a telemetry hook in M13.
- **R-18:** closed in an earlier month; no regression signal in the M12 verdicts —
  keeping it in the report per contract.
- **R-19 (supply QA gap) — NOT closed, and it widened.** M11 proved 6 surviving strings
  in the audited a2-supply WIP. The M12 walk served two **new** defect strings from the
  same `a2-supply-2026-11-30` batch (M12-D-008 `みじんきりり`, M12-D-009
  `くつ下をお手洗いで直しました。`) and re-served M11-D-005. Closure must not be
  claimed: the audit's surviving-string list is a lower bound, which strengthens the
  M11 rule that this batch must not republish before its scope extension lands.
- **R-21 (queue-gap fix verification): PARTIAL.** M9-D-008 survives on the lexicon
  surface at HEAD (headline 3); the JA M11-D fixed pairs are proven ZERO.
- **SUPPLY-RUNWAY-WATCH:** carried (frontier 257/229 < 350 at walk start — headline 1).

## Method / trust notes

- No writes under `languages/**` anywhere in this close; HEAD-byte reads went through a
  detached `git worktree` at HEAD, removed afterwards.
- Format-only fix here: 27 verdict files had no trailing newline, which made the
  controller regex miss their last item line; appending the newline (no verdict content
  changed) cleared `number_gaps` 18 → 0.
- ASR tail: **deferred, measured reason** — see `gates.log` (BOSGAME CPU lane free, but
  the `~/lts-qa` ASR lane no longer exists on that box after the Arch reinstall).
