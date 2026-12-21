# UX-WIREID-PACK-BANNERS-001 — install cancel/fail banners and the claims aria-label leak the raw wire pack id

Card-first contract, written by the worker BEFORE the first code commit.
Board: kanban `lts` t_b189b9ee. Provenance: the 2026-12-21 adversarial UX sweep
(walk-verified at HEAD e578a08d; captures `state/evidence/ADVERSARIAL-UX-2026-12-21/{p1080,p768,pB}/`;
run report `~/.hermes/cron/output/172669da5894/2026-12-21_02-06-09.md`).

## Defect

Machine identifiers reach the learner surface. The pack-install CANCELLED and
FAILED banners and the claims-block `aria-label` print the raw wire pack id
(`org.openlanguage.ru-ru.reference`) in a place where the pack's human name is
already visible on screen. A learner has no idea what an inverted-domain
string means — it reads as an error, not as the pack they picked. The correct
shape already exists in the app: the pack-update notice on Today
(`home.tsx`) names the pack via `u.display_name`.

## MEASUREMENT-FIRST CENSUS (static sweep of `apps/desktop/src`, prod code only —
`*.test.*`, `*.journey.*` and `journeys/harness.tsx` excluded). Method: every
template-literal AND JSX-brace interpolation of `pack_id` / `packId` / `.id`
in rendered text, aria-labels, and titles.

LEAK SITES (raw wire id rendered as the pack's name to the learner):

1. `language.tsx` cancelled-install banner — ``Install of ${outcome.pack_id} was cancelled...``
   (named by the sweep) — FIXED.
2. `language.tsx` failed-install banner — ``Installing ${outcome.pack_id} failed: ...``
   (named by the sweep) — FIXED.
3. `language.tsx` claims block — `aria-label={`Content claims for ${c.pack_id}`}`
   (named by the sweep) — FIXED.
4. `language.tsx` install RECEIPT — `Installed <strong>{receipt.pack_id}</strong> v...`
   — NOT named by the sweep, FOLDED by the card's same-kind rule: byte-identical
   in kind (the raw wire id used as the pack's name in learner prose, same
   component, one screen below the banners). The sweep walked cancel/fail and
   the claims block but never completed a successful install, so it never saw
   the receipt.

NON-SITES, checked and left alone (out of kind, with reason):

- `settings.tsx` speech-model aria-labels interpolate `m.id` through the
  `SPEECH_MODEL_LABELS[m.id] ?? m.id` map — a DIFFERENT identifier (speech
  model, not pack), already label-mapped with a fallback; not a pack-name
  surface. Out of scope.
- `progress.ts` `progressLine` takes `EngineProgress.subject` but never
  renders it (COPY table keyed by `operation.stage`, verified by reading the
  module) — the in-flight line never shows an id.
- React `key={...pack_id}`, `onClick={() => ...pack_id}`, `aria-busy`,
  `data-*` and invoke-payload sites across `onboarding.tsx`, `settings.tsx`,
  `App.tsx`, `app/*-wiring.ts` — machine plumbing, never rendered text.
  `onInstallCatalog(outcome.pack_id)` stays raw on purpose: the retry button
  must address the engine, only its LABEL is human copy.
- `home.tsx` pack-update notice already renders `u.display_name` — correct
  precedent, untouched.
- `journeys/harness.tsx` `no such pack: ${packId}` throw and the harness id
  constants — test harness only.
- `mobile-screens.tsx` `pack "${packName}" not offered` throw — harness error
  keyed by pack NAME, not the wire id.
- The claims heading version `What this pack claims (0.5.7)` — OWNER TASTE
  decision, explicitly out of scope by card guard. Untouched.

## Fix shape (file ownership: `language.tsx` + `language.test.tsx` only)

New exported helper `packDisplayName(packId, installed, catalog)`: resolve the
human `display_name` from installed entries first, catalog entries second,
`null` when neither list knows the id. Every named site then branches:

- cancelled: named → `Install of <name> was cancelled. Nothing was installed, and installing again continues the download where it stopped.` / unknown → `The install was cancelled. ...` (identical tail, no id).
- failed: named → `Installing <name> failed: <engine message>` / unknown → `Installing the pack failed: <engine message>`.
- receipt: named → `Installed <strong><name></strong> v<version> — this is what was verified.` / unknown → `Installed v<version> — this is what was verified.`
- claims `aria-label`: named → `Content claims for <name>` / unknown → `Content claims for this pack`.

The raw id never appears in rendered text or the a11y tree in any branch.
The engine message in the failed banner stays verbatim (it is the engine's
own reason, never styled over — existing contract).

## Test pins (`language.test.tsx`)

Re-pinned superseded assertions in the SAME commit (the old pins locked the
defect in, per the re-pin rule):

- cancelled banner pin: expected the literal `Install of community.example.esperanto was cancelled.` → now expects the human name and asserts the raw id absent from the whole document.
- receipt pin: expected `toContain("community.example.esperanto")` → now expects `Esperanto Community Pack` and asserts the raw id absent.

New pins (UX-WIREID-PACK-BANNERS-001):

- both banners carry the human name and never the raw id — cancelled resolves via the INSTALLED entry (`org.openlanguage.ja-demo` → Japanese (demo lexicon)), failed resolves via a CATALOG-ONLY entry (installed list emptied) — covering both resolution paths; whole-document `not.toMatch(/org\.openlanguage\./)`.
- unknown id falls back to plain copy — a pack id in neither list renders the no-name copy and the id appears nowhere.
- claims aria-label carries the human name, never the raw id; unknown id → `Content claims for this pack`.

## Gates (lane tier, FE)

`npx tsc --noEmit`; full `npx vitest run` in `apps/desktop`; `npx eslint
--max-warnings 0` and `npx prettier --check` on the two touched files;
`python3 tools/audit_learner_copy.py` (cheap copy gate over the changed copy).
Logged to `state/evidence/UX-WIREID-PACK-BANNERS-001/gates.log`.

## Ledger

ROADMAP card (required_for_desktop_1_0: false, paired into
`execution_scope.optional_tasks` in the same commit), task-state record
(ready → in_progress → done with evidence paths), this notes contract, the
KANBAN.md `ux-wireid-pack-banners` row closed, code and ledger as separate
commits. No sim entry: pure product code under `apps/`.

## SHIPPED 2026-12-21

Commits: card-first `30ad8d93`, ledger flip `b494f48d`, code `0fe382a5` (language.tsx + language.test.tsx only).
Gates at the code tree (full battery in `state/evidence/UX-WIREID-PACK-BANNERS-001/gates.log`):
tsc 0; vitest 88 files / 783 tests (HEAD 780 + exactly the 3 new pins); eslint --max-warnings 0 and
prettier --check on both files; `tools/audit_learner_copy.py` 0 findings.
Red proof: scratch worktree at `0fe382a5` with `language.tsx` reverted to its pre-fix bytes ->
6 failed / 16 passed in `language.test.tsx`; the failing set is exactly the 3 re-pinned + 3 new
assertions. Board t_b189b9ee closed with these shas.
