# FIX-M10-RU-ADDENDUM4-RESIDUE-001 — class-C1 per-row adjudication

Measured at worker base **2f3efb74** (includes the landed RU-003 lane c5692a46;
planner base b36f4889 is an ancestor) by the committed runner `probe_c1.py`
(machine-readable output: `c1-adjudication.json`). Method per the frozen
contract: every Cyrillic search string built in code from `\uXXXX` escapes;
live counts = byte-occurrences under `languages/` (skipping
.git/target/node_modules/dist/media); sidecar membership tested by **exact
token** against `scripts/data/ru-stress-verified.jsonl` (56 records);
allowlist `scripts/data/ru-stress-allowlist.jsonl` is **empty (0 entries)** and
contains none of these forms; attribution by `git log -S` pickaxe (full
history, `--all`) with per-commit add/remove occurrence counts.

## Verdict

**Zero unfixed C1 residue exists at this base.** The card's measured-residue
premise — two double-stressed eshcho READING surfaces — is **already fixed**:
commit `f25f659f` (board lane CONTENT-SUPPLY-RU-002, 2026-12-03) rewrote both
readings from `\u0435\u0301\u0449\u0451` (combining acute on е **and** precomposed
ё) to the dictionary norm `\u0435\u0449\u0451` (stress carried solely by the
precomposed yo character), moved the `media/manifest.jsonl` text fields with
the readings (K-65) in the same commit, and left the `forms` fields untouched
(they were already clean). The planner's "still live at exactly two lexicon
reading surfaces" signal was a **notes-field artifact**: f25f659f itself added
the defect's documentation to each row's `notes`, and a whole-line grep (the
probe method) matches that documentation even though the `readings[0].text`
field parses clean. Field-level JSON parsing is the disambiguating check and
was performed here. No product bytes were changed by this card; nothing was
owed a re-bake (see audio).

## Per-row adjudication

Live = byte-occurrences under `languages/` at 2f3efb74 (excluding media/).
"Never-landed" = full-history `git log --all -S` finds no occurrence in any
commit except the planner's card-stock commit 89987dd4 (which embeds the probe
table itself) — i.e. the marked bytes were never served pack bytes; those M10
ledger counts come from the `sim/exposure.json` walk of **generated** lesson
surfaces, not file bytes (the M10 defect ledger itself marks only крова́ть and
де́длайн as "file-live").

| # | marked form (codepoints) | live @base | location / attribution | sidecar (exact token) | state |
|---|---|---|---|---|---|
| 1 | Добр́о (е-акцент на р: U+0414 U+043E U+0431 U+0440 U+0301 U+043E) | 0 | never-landed | no | RESOLVED (no surface) |
| 2 | тяжелее́ | 0 | **fixed f25f659f** (removed 4 occurrences); norm тяже́лее live `lexicon/comparisons.jsonl:25` | no (sidecar verifies norm тяже́лее) | RESOLVED (fixed) |
| 3 | обе́д | 3 | `lexicon/workstudy.jsonl:12`, `lexicon/routines.jsonl:6,50` | **yes** | RESOLVED (live+verified) |
| 4 | плате́ж | 1 | `lexicon/services.jsonl:17` | **yes** | RESOLVED (live+verified) |
| 5 | счет́ (acute after т) | 0 | never-landed | no | RESOLVED (no surface) |
| 6 | врачи́ха | 1 | `lexicon/wellbeing.jsonl:10` | **yes** | RESOLVED (live+verified) |
| 7 | вы́берите | 1 | `lexicon/classroom.jsonl:3` | **yes** | RESOLVED (live+verified) |
| 8 | побед́а (acute after д) | 0 | never-landed | no | RESOLVED (no surface) |
| 9 | аќция | 0 | never-landed | no | RESOLVED (no surface) |
| 10 | крова́ть | 1 | `lexicon/home.jsonl:11` | **yes** | RESOLVED (live+verified) |
| 11 | де́длайн | 0 | **fixed f25f659f** (removed 1); norm дедла́йн live `lexicon/work.jsonl:18` | no (norm дедла́йн) | RESOLVED (fixed) |
| 12 | со́звон | 0 | **fixed f25f659f** (removed 4); norm созво́н live `lexicon/messages.jsonl:47` | no (norm созво́н) | RESOLVED (fixed) |
| 13 | трина́дцать (unprobed by planner) | 1 | `lexicon/personal.jsonl:39` | **yes** | RESOLVED (live+verified) |
| 14 | Хоро́шее (unprobed) | 0 | never-landed | no | RESOLVED (no surface) |
| 15 | прие́мная (unprobed) | 1 | `lexicon/services.jsonl:47` | **yes** | RESOLVED (live+verified) |
| 16 | непри́вычно (unprobed) | 0 | **fixed f25f659f** (removed 4); norm непривы́чно live `lexicon/experiences.jsonl:13` | no (norm) | RESOLVED (fixed) |
| 17 | при́вычно (unprobed) | 0 | **fixed f25f659f** (removed 8); norm привы́чно live `lexicon/experiences.jsonl:12,13` | no (norm) | RESOLVED (fixed) |
| 18 | е́щё double-stress (U+0435 U+0301 U+0449 U+0451), M10-D-040 | 2 line-hits | `lexicon/pastevents.jsonl:33` + `lexicon/shopping.jsonl:7` — **`notes` field only** (f25f659f's own fix record quotes the served bytes); `readings[0].text` codepoints at base: `U+0435 U+0449 U+0451` = clean norm in BOTH rows | n/a | **ALREADY FIXED** at base (f25f659f) |
| 19 | Е́щё (capital variant) | 0 | never-landed | no | RESOLVED (no surface) |
| 20 | е́що (e+acute+plain-о defensive variant) | 0 | never-landed | no | RESOLVED (no surface) |

Split at this base: **0 live-and-unfixed**, 7 live-and-sidecar-verified,
5 fixed-at-f25f659f (with the corrected norms live and sidecar-verified),
8 never-landed (walk-count artifacts). The 2 eshcho rows are the fixed pair.

## Method note on the planner table

The planner table recorded `in ru-stress-verified.jsonl: True` for
тяжелее́ / де́длайн / со́звон; **exact-token** membership is False for those
three marked forms — the loose test matches the corrected norms quoted in the
sidecar records' prose (e.g. a note citing `тяже́лее`). Exact-token is the
operative membership for the gate, and the zero-live rows are attributed by
pickaxe rather than sidecar state, so the difference changes no disposition.

## Eshcho rows — full trace (the actual closure evidence)

- `f25f659f` diff (`git show -U0`), both rows:
  `- "readings": [{"text": "\u0435\u0301\u0449\u0451", ...}]` →
  `+ "readings": [{"text": "\u0435\u0449\u0451", ...}]`; `forms` lines
  byte-identical across the commit (already clean `ещё`).
- Dictionary norm: ru.wiktionary `е·щё`, МФА [ɪ̯ɪˈɕːɵ] — stress on the second
  syllable, carried by the precomposed `ё` (U+0451); no combining acute on `е`.
  Same citation as M10-D-040's verdict. Zalizniak (`zalizniak-2010`) head clean.
- K-65 honored at f25f659f: manifest `text` fields moved `е́щё → ещё` in the
  same commit for both clip ids (`pastevents.eshche`, `shopping.eshchyo`);
  `sha256` fields **unchanged** — the clip bytes were not re-baked because the
  audio was spoken from the clean norm (the earlier lane
  FIX-M3-CONTENT-RU-002 RUN 5 had already fixed+re-baked the row surface;
  `piper-bestof-eshchyo.jsonl` provenance for the shopping clip).

## Audio disposition (no re-bake owed)

No reading changed in this lane, so no clip is owed a bake. Proof instead
(`sim/media-invariance.json`, runner `media_invariance.py`): all 5,715 manifest
rows hashed against disk wavs — sha/bytes 100% match, row count == disk wav
count. Manifest `text` vs pack reading at lexicon clips: 2,655 deltas, **all**
classified stress-representation-only (2,632 pre-stress-sweep legacy bake texts
without combining marks, e.g. `адвокат` vs later reading `адвока́т`; 23 `ё` ↔
`е`+U+0301 splits at the same stressed-vowel position, e.g. `учёт` vs `уче́т`)
— pre-existing at HEAD, zero true CONTENT deltas; flagged to the planner as a
K-65 hygiene lead (manifest text records what the engine was actually fed, so
these are honest records, not corruptions; re-baking them is not owed and was
not in this card). Targeted: `ru.lex.pastevents.eshche` (qwen3-tts, on-disk sha
== manifest sha `6b954f19…`) and `ru.lex.shopping.eshchyo` (piper
ruslan-medium per the recorded qwen-exhausted best-of-K provenance, sha
`1223e56f…` == manifest), both `text == readings[0].text` byte-identical
(codepoints `U+0435 U+0449 U+0451`). Media tree byte-identical to HEAD. No
baking was run in this card — nothing to claim on the BOSGAME lane.

## Gates

See `gates.log` (lane tier, logs unpiped; the media checker shows its honest
v1→v3 refinement trail in-log — v1's rc=1 was a too-strict text rule, documented
inline). Summary: pack lint **0 errors / 0 warnings**; RU stress-vs-paradigm
battery **0 new violations (0 allowlisted)**, tokens checked 6,062 — SUSPECT
48 vs the FIX-M11 lane's 45 at its base. **Pinned**: the battery re-run at the
M11 base `1a4e82a4` (scratch worktree, same `.venv`) reproduces 5,687 tokens /
SUSPECT 45 exactly; the only `languages/` diff since is the RU-003 landing
`c5692a46` (42 files) — the +3 SUSPECT and −2 VERIFIED ride that already-landed
supply wave (sidecar also grew +4 records), not this lane, which changed zero
bytes; RU-003's own lane ran the stress-class lint 0/0
(`state/evidence/CONTENT-SUPPLY-RU-003/gates.log`). Gate invariant green at
both bases. Further: qa_stories **20 stories, 0 FAIL**; `cargo test -p
lts-langpack` green; `cargo test -p lts-desktop --lib russian` 4 passed /
276 filtered; media manifest invariance PASS (above); `validate_handoff
--require-explicit-ledger-records` run at the ledger commit (section 7).

Stress-lint treatment of the precomposed yo: rule `crates/langpack/src/audit.rs`
L728 (`inherent_yo`), L739 (`vowels >= 2 && marks == 0 && !inherent_yo` —
run-2 correction; attempt 1 wrote the approximate "L726–731") — a Cyrillic word
containing `ё/Ё` sets `inherent_yo` and is exempt from `lexicon_stress_missing`
(exactly the `ещё` reading shape: 2 vowels, zero combining marks, no warning);
`lexicon_stress_multiple` errors on >1 combining acute (L752) — pinned by the
rule test `lexicon_script_contamination_and_stress_defects_are_caught`
(`crates/langpack/tests/validate.rs:525`, assertion at :536–537 "double stress
mark must be an error"). Empirically the live pack lint at this base reports 0
errors / 0 warnings with both `ещё` readings under the same rule.

## Run-2 verification addendum (same board card, second worker run, 2026-12-15)

Attempt 1 (this document + `gates.log` §1–6c) shipped evidence `3a7556a0` and
the ledger flip `63d835d0`, then hit the 80-iteration cap. Run 2 did **not**
close on that self-report: it re-measured every named lane gate at HEAD
`63d835d0` and independently re-checked the two load-bearing claims. Full
detail in `gates.log` §7–8; raw unpiped log `gates-run2.log`.

* **Pack-tree identity:** `git diff --stat 2f3efb74 HEAD -- languages/` is
  empty — attempt 1's base is pack-equivalent to HEAD, so its measurements had
  to reproduce, and they did.
* **Adjudication reproduces exactly:** a scratch re-run of the committed
  `probe_c1.py` at HEAD produced **0 field-level diffs** against
  `c1-adjudication.json` (codepoints, live counts, `file:line` locations,
  sidecar membership, pickaxe attributions; sidecar 56 records / allowlist 0
  both runs).
* **Attribution verified from the diff, not inferred:** `f25f659f` shows both
  readings rewritten `U+0435 U+0301 U+0449 U+0451` → `U+0435 U+0449 U+0451`,
  `forms` byte-identical across the commit, and both `manifest.jsonl` text
  fields moved in the same commit with `sha256`/`bytes`/`sample_rate`
  unchanged — the K-65 and no-re-bake records are diff-true.
* **Field-level clean at HEAD:** both readings == `U+0435 U+0449 U+0451` with
  zero combining marks; the defect bytes live only in each row's `notes`
  fix-record. Pack-wide extension: **no lexicon reading anywhere carries both
  a precomposed `ё` and a combining acute**, so the M10-D-040 double-stress
  class is empty in served bytes.
* **Gates re-run at HEAD, all rc=0:** lint ru-RU `0 error(s), 0 warning(s)`;
  stress battery tokens 6,062 / SUSPECT 48 / `0 new violations`; battery unit
  tests + table invariant PASS; `qa_stories` 20 stories 0 FAIL;
  `cargo test -p lts-langpack` **162 passed / 0 failed / 1 ignored** across 22
  binaries (attempt 1's log had only a tail excerpt); `lts-desktop --lib
  russian` 4 passed / 276 filtered; media invariance via the committed runner
  5,715 == 5,715 rows/wavs, sha mismatches 0, CONTENT deltas 0, PASS; and the
  previously **missing** `validate_handoff --require-explicit-ledger-records`
  section — `HANDOFF VALIDATION PASSED (14510 data files checked)` at the
  ledger commit.

Run-2 verdict: the adjudication-only close stands, confirmed rather than
carried over. Nothing in this card changed product bytes; the only repairs run
2 made were to this lane's own evidence completeness.
