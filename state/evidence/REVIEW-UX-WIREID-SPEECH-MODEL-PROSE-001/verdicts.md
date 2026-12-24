# REVIEW-UX-WIREID-SPEECH-MODEL-PROSE-001 — two-axis verdicts

Reviewed lane: UX-WIREID-SPEECH-MODEL-PROSE-001 (board `t_0760cf89`; ceremony
`70c60f41`, code `b66ccac6`, ledger close `7308af65`, lane working base
`a88233cb`). Reviewer board `t_69b17934`; reviewer ceremony `d7659bc4`.
Origin: OBS-2 of APPROVED review REVIEW-UX-WIREID-PACK-BANNERS-001.
Verdict 2026-12-24: **AXIS A SPEC PASS with 1 DEFECT (sweep incompleteness, out
of the shipped diff) · AXIS B STANDARDS PASS · DEFECT-1 spawns FIX card
`FIX-UX-SPEECH-PICKER-OPTION-ID-001` · 3 OBS · reviewer fixed nothing.**

---

## AXIS A — SPEC

### A1. Diff fidelity to the banked decision — PASS

`git diff b66ccac6^ b66ccac6` line-by-line against the contract decision
(`state/notes/UX-WIREID-SPEECH-MODEL-PROSE-001.md` §Decision):

- Both `speechReadiness()` status branches (installed + selected-not-installed)
  now interpolate exactly `SPEECH_MODEL_LABELS[chosen.id] ?? chosen.id` — the
  sibling inline doctrine; the map stays the single source of truth; the
  `?? chosen.id` raw-id doctrine is preserved for unknown ids.
- The map gains exactly ONE entry, `org.openlanguage.speech.sherpa-whisper-tiny`
  -> `"Whisper Tiny (sherpa-onnx) — smallest, lightest"` (the map-coverage
  measurement is true: scanner at base counts 3 map keys vs 4 catalog speech
  ids — `scanner-a88233cb.log`; at code/tip 4/4).
- Zero out-of-scope production hunks: numstat `settings.tsx` +3/−2,
  `settings.test.tsx` +17/−1; nothing else in the commit.
- `chosen.id === speechModel` in both branches holds by construction
  (`const chosen = speechModels.find((m) => m.id === speechModel)` at 259 with
  the null branch guarded) — the switch from `speechModel` to `chosen.id` is
  behavior-identical except the mapping.

### A2. Census re-derived with the reviewer's own scanner (different method) — PASS for the fixed class; 1 remaining site found (DEFECT-1)

Lane method: prose-tail string grep (`already on this device` /
`selected but not on this device`) + direct read + a hand-built near-miss
ledger. Reviewer method (`reviewer-scanner-census.py`, runs on git blobs at
four epochs): static interpolation classification — every `${...}` template
expression brace-matched and resolved against the id-carrying symbols
(`speechModel`, `chosen.id`, `m.id`, `installingModelId`, `recommended_model`),
classified MAPPED / RAW-ID-RENDER, plus a catalog-to-map coverage cross-check,
plus a symbol ledger of EVERY line mentioning those symbols.

| epoch | catalog ids | map keys | template RAW-ID-RENDER count |
|---|---|---|---|
| base `a88233cb` | 4 | 3 (sherpa missing) | **2** (the two status branches) |
| ceremony `70c60f41` | 4 | 3 | 2 (product untouched) |
| code `b66ccac6` | 4 | 4 | **0** |
| tip (review HEAD) | 4 | 4 | **0** |

The template pass reproduces the lane's census exactly (the 2 leak branches at
its banked lines 263/264, zero drift) and proves the fixed class complete.
**But the symbol ledger, not the template pass, carries the review's real
value**: adjudicating it line-by-line surfaced `settings.tsx:736-737` —
see DEFECT-1. Raw-id occurrences elsewhere at tip across
`apps/`+`packages/` test trees: free-speaking journey (engine-state input
data), `loading-feel.test.tsx` (model fixtures + `installingModelId` prop),
`language.test.tsx:339` (event subject data), `settings-speech-catalog.test.tsx`
(option VALUE array pin — plumbing), `settings.test.tsx` (the two
`not.toContain` absence pins — correct polarity). No other surface renders a
speech-model id into learner text.

### A3. Red proof re-run in a detached worktree with a DIFFERENT assertion family — PASS (A/B proven)

Scratch worktree `git worktree add --detach` at exactly `b66ccac6` (node_modules
symlink farm validated by a PROVEN empty `packages/` drift diff and the measured
tooling-only lockfile drift — `@pnpm/exe` platform binaries + the
`packageManager` pnpm pin only). Reviewer probe
(`reviewer-wireid-probe.test.ts`, exported `speechReadiness` DIRECT CALL, EXACT
whole-string `toBe` equality over every catalog id in both branches + raw-id
absence + fallback + static interpolation-expression extraction; sentence
fragments including the em dash extracted from shipped source bytes, never
retyped):

- **GREEN at the code tree**: 8 passed / 8 (`probe-vitest-codetree.log`).
- **RED against the pre-fix `settings.tsx` swapped into the same worktree**:
  4 failed / 4 passed (`probe-vitest-prefix.log`) — map-coverage (sherpa),
  installed exact-equality, not-installed exact-equality, and the STATIC
  interpolation arm all fail; 3 raw-id occurrences visible in the received
  lines. The 4 passes (fallback, off-branch, mic prefix, label!=id non-vacuity)
  are exactly the arms whose behavior the fix does not change — the A/B is
  precisely targeted.
- Corroboration in the same swap: the LANE's own pins reproduce claim-for-claim
  (`lane-pins-prefix.log`): `2 failed | 24 skipped (26)`, failing set
  name-for-name identical to the lane's banked red proof
  (`I03: readiness is stated...` + `I03: a ready device is reported as ready`).
- Restored tree re-run: probe + lane file 34/34 green
  (`probe-lane-green-after-restore.log`).

### A4. The `??` raw-id fallback pinned as fallback, not primary — PASS with OBS-1

Repo-test polarity at tip: the only raw-id sentences in the test file live
inside `not.toContain` arms (296-307, 327-332) — the raw-id FORM is pinned as
ABSENT, and the mapped label is the `toContain` primary in both tests. Measured
however: no repo test exercises an id missing from the map (grep of
`settings.test.tsx` for unknown/fallback fixtures: zero hits) — the fallback
behavior is pinned only by this review's probe (green at both trees: the
unknown-id branch renders the raw id exactly, both installed and missing). OBS-1.

### A5. Sibling sites byte-untouched — PASS

Line-exact extraction base->tip (`axisa-sibling-untouched.log`): the four
sibling render sites (per-locale option 797->798, download row 830->831, remove
aria 841->842, download aria 856->857) byte-identical (only the +1 shift from
the added map line); `alignerLine()` block byte-identical base->tip; mic/off
clauses count-unchanged. The tail-only pin at `settings.test.tsx:296` is kept
verbatim with the mapped head added beside it, as the contract planned.

### DEFECT-1 (DEFECT, spawns FIX card) — acceptance-3 sweep missed a same-kind learner-visible site

`settings.tsx:736-737` (also at tip): the GLOBAL "Active speech model" select
(`<option>`s of `#speech-model`, 728-740) renders its option TEXT as
`{m.id} — v{m.version}, {m.license_code}{m.installed ? " (installed)" : " (not downloaded)"}`
— the raw wire id shown to the learner AS the model's name in the very picker
the fixed readiness line describes. The lane's acceptance 3 required: sweep for
other learner-visible raw speech-model-id sites in settings.tsx and either fix
or bank a one-line reason. The gates.log near-miss ledger does not mention this
site: its "select/option value attributes (e.g. 793-797) are plumbing" entry
covers the per-locale picker's VALUE attributes — option TEXT is not a value
attribute and is learner-visible. The contract's sibling line "picker
`<option>` labels 797 (mapped already)" describes the PER-LOCALE picker
784-802, not this one; the global picker 734-738 appears nowhere in the lane's
census or ledger. Measured design signal: NO test pins the option text anywhere
(grep zero) — while the sibling per-locale picker, the download list, both
aria-labels and now the readiness line all go through `SPEECH_MODEL_LABELS`;
the raw-id option text is the odd one out, not a pinned contract.
FIX card: `FIX-UX-SPEECH-PICKER-OPTION-ID-001` (board; measured repro in its
body; this review lane fixes nothing). Note for the FIX card: it must decide
how the version/license tokens ride alongside the mapped label (the `?? `
fallback doctrine carries unknown ids).

**AXIS A VERDICT: SPEC PASS for the shipped diff (A1-A5 above), with DEFECT-1**
— the diff itself is exactly what the card asked and cannot be improved; the
defect is the lane's acceptance-3 sweep incompleteness (a remaining same-kind
site), remediated by the spawned FIX card rather than a re-open of this lane.

---

## AXIS B — STANDARDS — PASS

- **Card-first ordering** (`epochs.log`): board 07:44:08 < ceremony 08:29:57 <
  code 08:32:09 < ledger 08:36:26 < complete 08:36:43 MST, monotonic; ceremony
  verified ancestor of code via `git merge-base --is-ancestor`.
- **Code/ledger separation** (`axisb-commit-filesets.log`): ceremony = exactly
  the 4 ledger files; code = exactly the 2 product files; close = 9 evidence
  logs + task-state + KANBAN. No `git add -A` sweep signature anywhere.
- **All 9 task-state evidence paths exist exactly as referenced**
  (`axisb-evidence-paths.log`); `validate-close.log` in the evidence dir is an
  extra (the close commit's own validator log) — unreferenced, legal (OBS-3).
- **No pin loosened — proven from the deleted-assertion set**
  (`axisb-pin-census.log`): the code commit's only deletion over
  `settings.test.tsx` is the superseded raw-id `toContain` line; it() blocks
  26=26 base vs tip; expect() lines 148->151 (+3 — two mapped-label toContains
  and two scoped-absence not.toContains replace the one deletion). Zero
  coverage deleted; coverage strictly grows.
- **No foreign ledger lines swallowed** (`axisb-ledger-foreign-lines.log`):
  ceremony deletes ONE line (its own `active_task` flip); close deletes only
  this card's own task-state fields + this card's own KANBAN row. Every
  deletion adjudicated as card-owned.
- **Validator**: `--require-explicit-ledger-records` exit 0, 14762 files, same
  pre-existing WARN set (none naming either card) at pre-ceremony HEAD
  (`validate-pre-ceremony.log`) and at the post-ceremony review tree
  (`validate-post-ceremony.log`); post-flip re-run banked at ledger close.
- **Lane battery claim-for-claim re-measured by the reviewer at the detached
  code tree** (`battery-*.log`): full vitest **88 files / 785 tests exit 0**;
  `tsc --noEmit` 0; `eslint --max-warnings 0` 0; `prettier --check` 0;
  `audit_learner_copy` 76 source + 1872 pack files scanned, **0 findings** —
  identical to every lane claim.
- **Push claim verified TRUE**: all three lane shas are ancestors of
  `origin/main`.

---

## OBS list

- **OBS-1**: no repo test pins the `?? chosen.id` unknown-id fallback branch
  (grep zero); behavior proven only by this review's probe (green at both
  trees). A future test-only pin would lock the doctrine; low value, not a
  defect.
- **OBS-2**: the code commit message ASCII-renders the new label as
  "Whisper Tiny (sherpa-onnx) - smallest, lightest" (hyphen) while the shipped
  bytes use the U+2014 em dash — the gates.log non-ASCII guard banked the
  correct sha256s and the em-dash count, so the record is honest; message
  shorthand only.
- **OBS-3**: `validate-close.log` sits in the lane evidence dir unreferenced
  by task-state — legal, and actually useful (the close-tree validator run).

## Reviewer hygiene

Reviewer fixed nothing. Worktrees under scratch removed after banking;
no live product/ledger file touched outside this card's own ceremony/evidence/
ledger commits; scratch worktree used symlinks only for node_modules
(validated zero packages/ drift).
