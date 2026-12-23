# UX-WIREID-SPEECH-MODEL-PROSE-001 — speech-model status prose renders the raw model id

Banked candidate OBS-2 from the APPROVED review REVIEW-UX-WIREID-PACK-BANNERS-001
(board `t_707173ed`, closed 2026-12-23, `state/evidence/REVIEW-UX-WIREID-PACK-BANNERS-001/`).
This card: board `t_0760cf89`.

## Premise (measured at base `a88233cb` — the card body was the hypothesis)

The reviewer's claim re-derived at this base by direct read of
`apps/desktop/src/settings.tsx` plus a whole-test-tree sweep:

| site | line(s) | shape today | learner-visible? |
|------|---------|-------------|------------------|
| `speechReadiness()` status prose, installed branch | 263 | `` `Speech model: ${speechModel} is already on this device.` `` | **yes** — the readiness line renders above the picker; the raw id reads as the model's name |
| `speechReadiness()` status prose, selected-not-installed branch | 264 | `` `Speech model: ${speechModel} is selected but not on this device yet — ...` `` | **yes** — same line |
| picker `<option>` labels | 797 | `{SPEECH_MODEL_LABELS[m.id] ?? m.id}` | mapped already (sibling) |
| download-list row label | 830 | `{SPEECH_MODEL_LABELS[m.id] ?? m.id} — {size} MB` | mapped already (sibling) |
| remove-button `aria-label` | 841 | `Remove ${SPEECH_MODEL_LABELS[m.id] ?? m.id}` | mapped already (sibling) |
| download-button `aria-label` | 856 | `Download ${SPEECH_MODEL_LABELS[m.id] ?? m.id}, about ...` | mapped already (sibling) |

Non-sites in the same file, with reasons (sweep per acceptance 3):

- `installingModelId` (177, 826-827, App.tsx 2708): compared against `m.id` to
  drive an "installing" row state; never interpolated into copy.
- `deviceTier?.recommended_model === m.id` (833): comparison; the badge renders
  static text ("recommended for this device").
- `<select>`/`<option>` `value` attributes (e.g. 793-797): plumbing — the ids the
  picker selects and persists. `settings-speech-catalog.test.tsx:60` asserts the
  option VALUES array (`["", "off", TINY]`) — a plumbing pin, unaffected, stays.
- `alignerLine()` (216-231): renders runtime version + CPU token, no model id.
- `speech-readiness.tsx` (separate module): audio-miss token parsing only, no
  model rendering — checked, untouched.

**Map-coverage measurement (acceptance 2 "extend if a model id is missing"):**
`src-tauri/models/catalog.json` ships FOUR models — the three mapped
whisper-ggml tiny/base/small plus `org.openlanguage.speech.sherpa-whisper-tiny`
(runtime sherpa-onnx, tier development). The missing id means the four mapped
siblings already fall back to the RAW id for sherpa. Fix therefore also extends
`SPEECH_MODEL_LABELS` with that entry; the unknown-id `?? m.id` fallback stays
for ids the catalog may add later (existing honesty doctrine).

## Test-tree sweep for pins on the OLD form

Whole-tree grep (`apps/`, `packages/`, journeys included) for
`already on this device` / `selected but not on this device`:

- `settings.test.tsx:316` — the superseded pin:
  `expect(html).toContain("org.openlanguage.speech.whisper-ggml-tiny is already on this device.")`
  → RE-PIN to the mapped label in the same commit (never delete coverage).
- `settings.test.tsx:296` — pins only the sentence TAIL (no id), unaffected by
  the fix; EXTEND in the same commit with the mapped-label head so both branches
  prove the mapping.
- No other positive assertion anywhere pins the id-bearing form (journey harness
  and speech-readiness.test.tsx use the id only as input data / plumbing).

## Decision (banked before code)

Single source of truth stays `SPEECH_MODEL_LABELS`, same inline doctrine as the
four siblings — in the two status branches use
`` `${SPEECH_MODEL_LABELS[chosen.id] ?? chosen.id}` `` (`chosen` is narrowed
non-null there; `chosen.id === speechModel` in those branches):

```tsx
? `Speech model: ${SPEECH_MODEL_LABELS[chosen.id] ?? chosen.id} is already on this device.`
: `Speech model: ${SPEECH_MODEL_LABELS[chosen.id] ?? chosen.id} is selected but not on this device yet — download it below, or speaking checks abstain.`;
```

and extend the map:

```tsx
"org.openlanguage.speech.sherpa-whisper-tiny": "Whisper Tiny (sherpa-onnx) — smallest, lightest",
```

Reads-cleaner measurement (acceptance 2 alternative "reuse the chosen entry's
label"): the label tail IS the map value, and the sibling aria-labels already
render the full label inside sentences ("Download Whisper Tiny — smallest,
lightest, about 74 megabytes"), so the full label reads consistently across all
six sites. A short-name extraction (split on the em dash) would fork label
logic into a second place — rejected. The sentence
"Speech model: Whisper Tiny — smallest, lightest is already on this device."
reads a little long; consistency and the single-map doctrine win.

Pin re-wire (settings.test.tsx, same code commit):

- :316 → assert `"Whisper Tiny — smallest, lightest is already on this device."`
  AND assert absence of the id-bearing sentence form
  (`"org.openlanguage.speech.whisper-ggml-tiny is already on this device."`).
  Whole-document id-absence is NOT possible here (the fixture id legitimately
  rides option `value` attributes — plumbing), so the absence assertion is
  scoped to the status-line sentence form, per acceptance 4.
- :290-297 test → add the mapped head
  `"Whisper Tiny — smallest, lightest is selected but not on this device yet"`,
  keep the existing tail pin, add the same scoped absence for the id form.
- Non-ASCII transport guard: after patching, machine-verify the label bytes in
  the test file equal the map value in settings.tsx (string-extraction +
  equality assert), and record both sha256s in gates.log.

## Gates (lane tier, full un-piped logs → `state/evidence/UX-WIREID-SPEECH-MODEL-PROSE-001/gates.log`)

1. `npx tsc --noEmit` (apps/desktop)
2. `npx vitest run` (apps/desktop, full)
3. `npx eslint <touched files> --max-warnings 0` + `npx prettier --check <touched files>`
4. `python3 tools/audit_learner_copy.py`
5. `python3 tools/validate_handoff.py --require-explicit-ledger-records`

Pure product code under `apps/` — SIM hook does NOT apply (no sim entry).
