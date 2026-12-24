# FIX-UX-SPEECH-PICKER-OPTION-ID-001 — global Active-speech-model picker renders the raw wire id as option TEXT

DEFECT-1 of the APPROVED-with-1-defect review REVIEW-UX-WIREID-SPEECH-MODEL-PROSE-001
(board `t_69b17934`, closed 2026-12-24, `state/evidence/REVIEW-UX-WIREID-SPEECH-MODEL-PROSE-001/verdicts.md`
— DEFECT-1 section + symbol ledger line L736). This card: board `t_db0095c3`.
Parent class: UX-WIREID-SPEECH-MODEL-PROSE-001 (`b66ccac6`), whose OBS-2 census the
review re-derived; the lane's acceptance-3 sweep covered only the per-locale picker's
VALUE attributes — option TEXT is learner-visible, not plumbing.

## Premise (re-measured at this card's base `8f7d9d0f` — the card body was the hypothesis)

`apps/desktop/src/settings.tsx` direct read:

| site | line(s) | shape at base | learner-visible? |
|------|---------|---------------|------------------|
| GLOBAL Active speech model `<option>` text (`#speech-model`) | 734-738 | `{m.id} — v{m.version}, {m.license_code}` + `" (installed)"/" (not downloaded)"` suffix | **yes** — the raw wire id renders AS the model's name in the very picker the readiness line (`speechReadiness`) describes |
| per-locale `<option>` text | 798 | `{SPEECH_MODEL_LABELS[m.id] ?? m.id}` + ` (not downloaded)` | mapped (sibling 1) |
| download-list row text | 831 | `{SPEECH_MODEL_LABELS[m.id] ?? m.id} — {size} MB, {license}` | mapped (sibling 2) |
| remove-button `aria-label` | 842 | `Remove ${label}` | mapped (sibling 3) |
| download-button `aria-label` | 857 | `Download ${label}, about ...` | mapped (sibling 4) |
| readiness status branches | 264-265 | `SPEECH_MODEL_LABELS[chosen.id] ?? chosen.id` (fixed by the parent lane) | mapped (siblings 5+6) |

Non-sites, with reasons (same-file sweep, rest already banked by the parent lane in
its gates.log): `value={m.id}` on every option (734, 797) — plumbing, the ids the
picker selects/persists; `installingModelId` / `recommended_model` comparisons —
compared only, never interpolated; `alignerLine()` — renders runtime version + CPU
token, no model id.

Coverage measurement at base (review grep re-confirmed): **no test anywhere pins the
global picker's option text**. `settings-speech-catalog.test.tsx:60` pins the
per-locale option VALUES arrays (`["", "off", TINY]`) — plumbing, unaffected.
`settings.test.tsx` raw-id occurrences are only `not.toContain` absence pins of the
status-line sentence form. Zero coverage to delete; this card adds coverage.

JSX rendering fact (for the pin's exactness): the option children compile to
`[label-expr][" — v"][version][", "][license][installed-suffix]` — the newline/indent
between the license expression and the suffix expression is JSX-trimmed, and the
suffix string literals themselves carry their leading space (`" (installed)"`). So
the rendered option text is exactly `<label> — v<version>, <license> (installed|not downloaded)`.

## Decision (banked before code — acceptance 2)

**The mapped label comes first; the version and license tokens stay, ordered after
the label, in the existing separator shape; the installed suffix is untouched:**

```tsx
<option key={m.id} value={m.id}>
  {SPEECH_MODEL_LABELS[m.id] ?? m.id} — v{m.version}, {m.license_code}
  {m.installed ? " (installed)" : " (not downloaded)"}
</option>
```

Why this and not the alternatives:

- *Sibling-consistent default*: the sibling download row (831) already renders
  `{label} — {size} MB, {license_code}` — human label first, technical metadata
  riding after it behind the em dash. The picker adopts the same reading order.
- *Dropping version/license from the picker* (label-only, like the per-locale
  picker 798) was considered and rejected: the global picker is where the
  download list and the selection agree on WHICH build is active — the row list
  shows size, not version — and removing shipped informational tokens is a
  product-copy decision beyond a wire-id defect fix. Keeping them is the
  minimal-change, sibling-consistent default the review banked.
- *Unknown ids*: the `?? m.id` doctrine is untouched — an id the catalog adds
  later renders `<raw-id> — v..., ...` exactly as today, honestly.
- The map already covers 4/4 catalog ids (parent lane extended it for
  sherpa-whisper-tiny at `b66ccac6`) — no map change needed here; map stays the
  single source of truth.

## Test plan (coverage added in the code commit — acceptance 3)

Static contract pins live in `settings.test.tsx` (per the catalog test's own header).
Add one static-render test, scoped to the `#speech-model` select's options:

1. extract the global select's markup (`<select id="speech-model">` — the closing
   quote excludes the `speech-model-<locale>` siblings), then its option TEXTS;
2. assert the mapped full option text is present:
   `"Whisper Tiny — smallest, lightest — v1.0.0, MIT (not downloaded)"` (fixture:
   `settings-test-fixture.ts` model tiny v1.0.0 MIT not-installed);
3. scoped raw-id absence: no option TEXT contains
   `org.openlanguage.speech.whisper-ggml-tiny` (option text is learner-visible);
4. plumbing preserved: the option VALUES still contain the raw id (stays
   selectable/persistable — the id legitimately lives there, per the parent lane's
   scoped-absence doctrine).

`settings-speech-catalog.test.tsx` untouched (its VALUE pins are plumbing). Zero
`it()` blocks or assertions deleted; the sweep below proves no pre-existing pin
holds the old raw-id option text, so there is nothing to re-pin — pure addition.

Red proof in-tree (sole running worker, board `t_db0095c3`): land the test FIRST,
run `npx vitest run src/settings.test.tsx` against the unfixed `settings.tsx` — the
new test FAILS carrying the raw id in the option text (log banked), while every
other test passes; then apply the one-line fix and re-run green (log banked).

Non-ASCII transport guard (skill pitfall: typed em dashes can transport-mangle):
after patching, machine-verify the U+2014 bytes in the new test literals equal the
map values in `settings.tsx` (string extraction + equality + sha256s banked in
gates.log); a vitest green over the same literals is the behavioral double-check.

Whole-test-tree sweep for pins on the OLD option-text form (`— v` / option text +
raw id), journeys included: results recorded in gates.log.

## Gates (lane tier, full un-piped logs → `state/evidence/FIX-UX-SPEECH-PICKER-OPTION-ID-001/gates.log`)

1. `npx tsc --noEmit` (apps/desktop)
2. `npx vitest run` (apps/desktop, full)
3. `npx eslint <touched files> --max-warnings 0` + `npx prettier --check <touched files>`
4. `python3 tools/audit_learner_copy.py`
5. `python3 tools/validate_handoff.py --require-explicit-ledger-records`

Pure product code under `apps/` — SIM hook does NOT apply (no sim entry).
