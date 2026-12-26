# REVIEW-FIX-UX-SPEECH-PICKER-OPTION-ID-001 — two-axis verdict (2026-12-25, board t_9a0287aa)

**Verdict: AXIS A SPEC PASS + AXIS B STANDARDS PASS — APPROVED. 0 blocking defects, 0 FIX cards,
4 OBS. Reviewer fixed nothing in the lane.** Reviewer-ledger ceremony `a4da8ba7`; evidence this
commit; close = the following ledger commit.

Reviewed lane (from git): `FIX-UX-SPEECH-PICKER-OPTION-ID-001` (board `t_db0095c3`, closed
2026-12-24), DEFECT-1 of review `REVIEW-UX-WIREID-SPEECH-MODEL-PROSE-001` (`t_69b17934`).
Working base `8f7d9d0f` = ceremony-parent; ceremony `93b8701a` (08:57:55) < code `e24c00ac`
(08:58:41) < test-shape `ec30594b` (08:59:26) < evidence `08c15b58` (09:00:57).

---

## AXIS A — SPEC

### A1 Interpolation census re-derived by a DIFFERENT method — PASS

Lane method (gates.log): direct read + `grep -rn` option-text shapes +
`{m.version}` renders-exactly-once + hand-built near-miss ledger. Reviewer method: full TSX
parse of the settings.tsx git blobs at base and tip with the repo's own TypeScript 6 compiler
(`reviewer-ast-census.mjs`; 5060 nodes, 0 parse diagnostics), every innermost
token-bearing JsxExpression/Template container classified by syntactic context
(`a-census.log`).

| epoch | unmapped learner-visible sites | mapped learner-visible lines | plumbing/comparison sites |
| --- | --- | --- | --- |
| base `8f7d9d0f` | **1** — L736 the `#speech-model` option TEXT (= DEFECT-1) | 6 (L264/265 readiness-branch, L798 per-locale option, L831 download row, L842/857 aria-labels) | L735/797 key+value, L830 key, L834 recommendation cmp, L841/856 onClick — line-for-line |
| tip `ec30594b` | **0** | 7 (**+L736**, now `{SPEECH_MODEL_LABELS[m.id] ?? m.id}`) | identical, unchanged |

`git diff 8f7d9d0f ec30594b -- settings.tsx` = exactly 1 hunk, 1 line (`a-census.log`):
all five sibling sites are byte-identical base→tip — nothing regressed. The census class is
complete: zero unmapped learner-visible render sites remain in the file at tip.

### A2 `??` polarity + catalog coverage — PASS

All 7 tip mapped expressions carry the `<map>[key] ?? <raw>` fallback shape (`a-census.log`
dumps each verbatim): the raw id is reachable **only** on map miss, i.e. for catalog ids the
map does not yet know — the banked doctrine holds. Reviewer measured the shipped bundled
catalog (`apps/desktop/src-tauri/models/catalog.json`: exactly the 4 ids
whisper-ggml-tiny/-base/-small + sherpa-whisper-tiny) against the `SPEECH_MODEL_LABELS` key
set at `settings.tsx:207` (the same 4 ids) — coverage 4/4, so the fallback is dormant-but-honest
today and forward-safe for catalog additions. Option VALUES still carry the raw id
(`value={m.id}` unchanged at L735/797) — selection/persistence plumbing intact in code.

### A3 Pin scoping — PASS

Select-id census at tip: `mic-device`, `speech-model` (global), `speech-model-${locale}`
(template, N per-locale siblings), `playback-device`. The pin's extraction pattern
`<select id="speech-model"` requires the CLOSING QUOTE, so `speech-model-<locale>` cannot
match — proven by running the pattern against synthetic html containing the global select plus
two per-locale siblings (`a34-scope-arms.log`): sibling options did not leak into the match.
The assertions query the extracted option TEXTS/VALUES arrays only — no page-level
`innerText` query anywhere in the pin.

### A4 Non-vacuity: red proof re-run at the FINAL shipped test shape — PASS

Different A/B than the lane's in-tree test-first run: in a detached worktree at `ec30594b`
byte-verified blob swaps (`red-proof-reviewer.log`):

- pre-fix `settings.tsx` from `8f7d9d0f` swapped in, **final** (post-test-shape) pin: exactly
  `1 failed | 26 passed (27)`, failing test name-for-name the new pin, failing arm the
  mapped-label `toContain` — reproducing the lane's claim (1 failed | 26 passed pre-fix);
- restore to the `ec30594b` blob (cmp-verified byte-identical): `27 passed (27)`.

Vitest truncates the received-array diff, so the reviewer banked the received data via an
execution probe using the PIN'S EXACT EXTRACTION REGEXES
(`reviewer-probe__revprobe.test.tsx`, data in `probe-texts.jsonl`):

- pre-fix option TEXT received: `org.openlanguage.speech.whisper-ggml-tiny — v1.0.0, MIT (not downloaded)`
  (`raw_id_in_texts: true`, `mapped_label_in_texts: false`) — the mapped-label `toContain`
  fails BECAUSE the raw id is the name, exactly DEFECT-1;
- tip option TEXT: `Whisper Tiny — smallest, lightest — v1.0.0, MIT (not downloaded)`
  (`raw_id_in_texts: false`, `mapped_label_in_texts: true`);
- VALUES carry the raw id at BOTH epochs (`raw_id_in_values: true` x2) — the plumbing arm
  passes honestly both ways; token order + installed suffix match the notes-contract decision.

### A5 Scope = exactly DEFECT-1 — PASS

`e24c00ac`: `settings.tsx` one line + `settings.test.tsx` +26/−0 (pure addition);
`ec30594b`: `settings.test.tsx` 4/7, extraction shape only — all 4 assertion arms survive
both shapes with byte-equal literals (`a34-scope-arms.log` arm census:
not.toBeNull / toContain(mapped full text) / some(raw).toBe(false) / toContain(raw) on VALUES;
the `?? ""` defaults only ever make degraded extraction fail the toContain first — the
non-vacuity claim holds). No other file, no other concern, nothing less than DEFECT-1.

---

## AXIS B — STANDARDS

### B1 Commit separation — PASS (`b-ledger.log`)

Epochs strictly monotonic ceremony < code < test-shape < evidence (08:57:55 < 08:58:41 <
08:59:26 < 09:00:57), `merge-base --is-ancestor` holds for the full chain, card-first
(ceremony first). File sets: ceremony = ledger-only (4 files); code = 2 app files; test-shape =
1 app file; evidence = 8 files under the lane's evidence dir. No commit mixes concerns.

### B2 Lane evidence paths exist — PASS: 10/10 by exact name (`b-ledger.log`).

### B3 Zero foreign ledger lines — PASS (`b-ledger.log`)

Only `93b8701a` touches ledger files; its deleted-line census = exactly 1 line,
`-  "active_task": null,` (card-owned flip). ROADMAP additions name only this card's id plus
its own parent references inside its own text. Code/test-shape/evidence commits touch no
ledger file.

### B4 optional_tasks pairing — PASS: yaml parse shows `required_for_desktop_1_0: false` and
`FIX-UX-SPEECH-PICKER-OPTION-ID-001` ∈ `execution_scope.optional_tasks` (`b-ledger.log`).

### B5 Battery claims re-run claim-for-claim (detached worktree @ ec30594b, full un-piped logs) — PASS

| lane claim | reviewer re-run | log |
| --- | --- | --- |
| tsc 0 | `tsc rc=0` | battery-tip-correction.log |
| full vitest 91 files / 796 tests | `91 passed (91)` / `796 passed (796)`, rc=0 | battery-tip-correction.log |
| baseline 91/795 (lane cited an ARCH-HOTSPOT bank) | independently re-measured at base `8f7d9d0f`: `91 passed (91)` / `795 passed (795)` rc=0 — delta exactly +1, this pin | battery-base-vitest.log |
| eslint --max-warnings 0 = 0 | rc=0 | battery-tip.log |
| prettier --check = 0 | rc=0 (`All matched files use Prettier code style!`) | battery-tip.log |
| audit_learner_copy 0 findings | `findings: 0`, rc=0 (77 source files scanned, 1872 pack files) | battery-tip.log |
| validate_handoff exit 0 x2 epochs | lane `validate-code-tree.log` + `validate-close.log` both `HANDOFF VALIDATION PASSED`, rc=0 | b-ledger.log (correction section) |
| red 1f/26p, green 27/27 | reproduced (A4 above) | red-proof-reviewer.log |

Note: the first tsc/vitest legs died on a SHARED-ENVIRONMENT harness artifact, not a lane
failure (OBS-1); the correction section re-ran them via direct entry points — full output
banked, original section left visible.

### B6 Validator — PASS at review close (verify.log, close commit).

---

## OBS census (non-blocking)

- **OBS-1 (shared-engine hazard, found + repaired by reviewer):** the pnpm cmd-shims at
  `apps/desktop/node_modules/.bin/{tsc,vitest}` had been regenerated by some 2026-12-25 lane
  working from a scratch worktree and hardcoded absolute targets under the since-deleted
  `~/.hermes/cache/scratch/lts-ux24/wt/` — `npx tsc`/`npx vitest` in the MAIN tree failed with
  MODULE_NOT_FOUND (impact-proved at review time). Not attributable to this lane (its own
  evidence ran green 2026-12-24). Reviewer repaired the main tree with
  `pnpm install --frozen-lockfile` (lockfile unchanged, poison count 0 after, shim re-probes
  green) while being the sole running worker; future lanes unaffected. Pitfall-class:
  scratch-worktree pnpm runs can bake absolute paths into SHARED untracked node_modules shims.
- **OBS-2 (cosmetic, lane gates.log):** the `== GREEN at code tree ==` per-gate section
  headers (lines 92-100) carry no bodies — the actual gate output sits above them in the
  first-pass block (lines 18-88). Everything claimed is present; the ordering just reads oddly.
- **OBS-3 (pin-family note):** the pin's expected option text embeds the test-fixture's
  `v1.0.0`/`MIT` tokens from `settings-test-fixture.ts` — changing the fixture model version
  or license requires a coordinated pin edit (normal for this static-pin family; banked so a
  future fixture bump does not read as pin rot).
- **OBS-4 (planner-template, third time):** this card repeated the `NO ROADMAP entry` clause;
  as banked by the last two reviews it is unsatisfiable with the validator, and the
  reviewer-lane precedent (ROADMAP entry + `optional_tasks` pairing, deviation disclosed in
  the notes contract + KANBAN row, `a4da8ba7`) was followed again. The template should drop
  the clause.

## SIM hook

This card changed no harness/config/skills/tooling and no product code (review card: ledger +
evidence only) — no `~/.hermes/sim/lts.md` entry per the pure-product-code rule. The OBS-1
node_modules repair touched only untracked local dependency state regenerated from the pinned
lockfile — no repo file, no sim entry.
