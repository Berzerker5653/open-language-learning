# FIX-ERROR-TEXT-HOME-001 — canonical error-message home in the frontend

Contract: board card `t_a5157768`; authority `state/notes/PROGRAM-REVIEW-2026-12-15.md` §5 tail
("~100 copy-pasted `String(e)` catch bodies, some rendering **raw engine error text to learners**
(real bug-in-waiting, canonical `errorMessage(e, ctx)` helper in primitives is the single home)").
Wave A of the review's sequencing (parallel-safe, no pack bytes).

## Scope

- One canonical helper: `errorMessage(e: unknown, context?: string): string` in
  `apps/desktop/src/app/primitives.ts` — the single home every learner-facing catch body renders
  through, so sanitization/localization has exactly one future landing point.
- Convert every learner-facing `String(e)` catch body in the desktop frontend to it.
- Learner-visible copy stays byte-identical except where the raw text was engine internals
  (see "Behaviour deltas").
- Out of scope (card): `languages/**`, `harness.tsx`, `journeys/`, zero Rust changes.

## Design decisions (frozen for this lane)

1. **Home = `primitives.ts`**, next to the existing `explainPackAbsence` — that file is already
   documented as "pure, side-effect-free helpers shared by the desktop host and its sibling
   modules", and the pack-absence translation is the one sanitization rule that already exists.
   No new module: a second error file would recreate the duplication this card is deleting.
2. **Signature**: `errorMessage(e, context?)`. `context` is the site's *friendly prefix*
   ("The pack list could not be re-read"); it renders `"<context>: <message>"`, so the
   prefix-and-colon idiom the copy already uses survives verbatim, in one spelling.
3. **Composition**: `errorMessage` = `explainPackAbsence` (known token → honest sentence) →
   engine-command-noise strip → optional context prefix. `explainPackAbsence` keeps its existing
   single job (it runs at the IPC boundary in `detectInvoke`) and keeps its existing tests.
4. **Engine-command-noise rule**: strip a leading `<kebab-case-command> failed: ` (regex
   `^[a-z][a-z0-9]*(?:-[a-z0-9]+)+ failed: `). This is the concrete raw-engine-text kill: the
   `#[tauri::command]` `spawn_blocking(...).await.map_err(|e| format!("{cmd} failed: {e}"))`
   wrappers (28 of them: `story-audio failed:`, `word-card failed:`,
   `install-catalog-pack failed:`, …) leak internal command ids into learner copy. The hyphen
   requirement is deliberate: single-word English roots the engine writes as prose
   (`fetch failed:`, `install failed`) keep their wording.
5. **Suffix copy stays at the site.** Where a site appends its own sentence after the error
   ("… You can try again; nothing was sent off this device."), the suffix stays inline:
   `` `${errorMessage(e, "Could not create the local profile")} You can try again; …` ``.
   Moving every sentence into a table is localization work for the later lane; this lane only
   makes one home exist.

## Site enumeration (measured, comment-free grep `String(e)` in non-test TS/TSX)

`grep -rn 'String(e)' apps/desktop/src packages --include=*.ts --include=*.tsx` minus test/journey
files → **100 lines, all in `apps/desktop/src`**, classified by what they render:

| Bucket | Count | Disposition |
| --- | --- | --- |
| bare raw into a learner error state (`set*Error(String(e))`, `error:`/`notice:` payloads, `fail(String(e))`) | 55 | `errorMessage(e)` |
| friendly prefix in a template (`` `Could not update that pack: ${String(e)}` ``) | 24 | `errorMessage(e, "…prefix…")` |
| friendly prefix **plus** trailing sentence | 5 | `errorMessage(e, "…prefix…")` + inline suffix |
| manual `e instanceof Error ? e.message : String(e)` | 2 | `errorMessage(e)` |
| inside the audio sanitizer (`audioFailureMessage(String(e))`, `isMediaMissing(String(e))`) | 4 | `audioFailureMessage(errorMessage(e))` |
| local `String(e).replace(/^install-catalog-pack failed:\s*/, "")` | 1 | `errorMessage(e)` (rule moved into the home) |
| **legitimate keeps** | 9 | documented below |

After the lane: **11 `String(e)` occurrences remain in non-test frontend code** — the 9 keep
lines above plus 2 prose mentions inside `errorMessage`'s own doc comment (they describe the
defect the home replaces). A kept checker pins the exact set, with each keep's reason, and FAILs
on a new raw site or on a stale entry:
`state/evidence/FIX-ERROR-TEXT-HOME-001/keep_list_check.py` (PASS: 11 sites, all documented).
Of the 100 measured lines, **91 were routed through the home** (see the dated correction below;
the first version of this paragraph said 89/90 and was wrong); `onboarding.tsx:810` (an
`err.message` render, outside the `String(e)` family) joins them, so **92** sites now share one
home.

> **CORRECTED 2026-12-16 by FIX-ERROR-TEXT-HOME-002 (review finding F-3).** The arithmetic this
> paragraph originally printed under-reported by two: "89 of the 100 … Total 90", keeps classified
> "6 code + 5 comment", and "`primitives.ts` ×2". Re-measured by the reviewer
> (`state/evidence/REVIEW-FIX-ERROR-TEXT-HOME-001/verdicts.md`, F-3) — and consistent with the
> site table above, whose 9 keeps plus 91 routed lines is the whole 100:
>
> - **91** `String(e)` occurrences removed, each replaced 1:1 by an `errorMessage(` call
>   (per-file removed-count equals added-call count in every file: 19/7/2/2/11/16/5/8/8/3/6/4).
> - The arithmetic closes exactly: **100 − 91 routed + 2 new prose lines in `primitives.ts` =
>   11 remaining**, and the live 11 split **7 code + 4 comment**, with `primitives.ts`
>   contributing **4** lines (1 code in the caught-`unknown` normalizer, 3 comment lines).
> - The count 11 and the checker's per-line reasons were always right; only this paragraph's
>   prose splits were not. `gates.log` stays as banked (immutable lane evidence).
>
> The live gate is now the successor `state/evidence/FIX-ERROR-TEXT-HOME-002/keep_list_check.py`:
> it keeps this family's keep list AND greps the `instanceof Error ? <x>.message :` family the
> `String(e)` instrument could not see (finding F-2, three LAN-panel sites in `settings.tsx`).
> The parent file remains untouched as lane evidence and is no longer the gate.

Learner-facing surfaces reached (all render the string they are given): language/pack errors
(`setLangError` in App/onboarding/pack-wiring), settings (`setSettingsError`,
`settings-audio-wiring`), practice/plan (`setPracticeError`), my-words and story
(`setMineError`/`setStoryError`/`setErrError`), scenarios (`setScenarioError` ×8), free
writing/speaking (`setFwPromptError`/`setFwCheckError`/`setFwJournalError`/`setFreePromptError`),
placement + kanji + shadowing + progress + writing (`App.tsx`), capstone result
(`home-wiring.ts` → `home.tsx` renders `Could not record the section review: …`),
AI-explain notice (`explain-wiring.ts`).

Also converted, outside the `String(e)` family but the same defect (raw engine text rendered to a
learner): `onboarding.tsx:810` serve-pairing `setError(err instanceof Error ? err.message : …)`
→ Error branch routed through `errorMessage`; the non-`Error` fallback `"Pairing failed."`
stays (an object/string throw must not print `[object Object]` on a pairing screen).

## Legitimate keeps (9 lines, each with its reason)

- `apps/desktop/src/app/primitives.ts` ×2 — inside the canonical home itself
  (`explainPackAbsence` normalizes the `unknown`).
- `apps/desktop/src/speech-readiness.tsx` ×1 — prose in a doc comment, not code.
- `apps/desktop/src/app/walkthrough.tsx` ×3 (`smoke_ack` notes, `scenario-step` note) — engine
  telemetry/diagnostics strings, never rendered to a learner; raw text is the point there.
- `apps/desktop/src/app/serve-probe.ts` ×1 — `/pairing required/i.test(String(e))` is
  control flow on the error text, not a message.
- `apps/desktop/src/history-screens.tsx` ×1, `apps/desktop/src/mobile-screens.tsx` ×1 —
  dev-only capture-harness drivers (`record()`/`report()` feed the capture script's audit
  output, not the app UI); left untouched to keep the harness diff-free like `harness.tsx`.

## Behaviour deltas (the only learner-visible changes)

1. A message shaped `"<kebab-cmd> failed: <reason>"` renders `<reason>`.
2. Because of (1), `audioFailureMessage(errorMessage(e))` now recognises the honest
   `media-asset-missing` sentence when the engine wrapped it
   (`speech-audio failed: media-asset-missing: …` used to defeat the token split at the first
   `": "` and print the whole raw chain to the learner).
3. Every non-IPC path (fake engine in vitest/journeys) now gets the pack-absence sentence for
   the bare `no active language pack` token, which before translated only inside
   `detectInvoke`-backed calls.
Everything else is byte-identical copy with the same prefixes and suffixes.

## Gates (lane tier; frontend-only card — zero Rust changes)

- grep: zero `set*Error(String(e))`-shaped sites; `String(e)` remaining == the 9 documented keeps.
- `npx tsc --noEmit` (apps/desktop) green; `npx vitest run` green; `npx prettier --check` on the
  touched files green; `python3 tools/validate_handoff.py --require-explicit-ledger-records` green.
- New pins: `apps/desktop/src/app/error-message.test.ts` (token translation, context prefix,
  command-noise strip, media-missing chain, non-`Error` throws).
- Evidence: `state/evidence/FIX-ERROR-TEXT-HOME-001/gates.log`.
