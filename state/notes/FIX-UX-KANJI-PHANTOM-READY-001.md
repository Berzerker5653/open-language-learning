# FIX-UX-KANJI-PHANTOM-READY-001 — implementation contract

Opened 2026-12-23 (board `t_47f12dd5`) from the 2026-12-22 adversarial UX sweep
(`state/evidence/UX-ADVERSARIAL-2026-12-22/FINDINGS.md`, sweep output
`lts-ux-sweep-2026-12-22_23-02-28.md`, archive commit `39d64595`).

Base at measurement: `d95c618f` (the sibling FIX-UX-INSTALL-SELECT-DEADEND-001
lane — `c7387f18` + ledger `d95c618f` — is already merged here, so its line
numbers were re-derived, not inherited).

## The two sweep premises, re-measured before any code

Both premises were banked as hypotheses. Numbers below come from the in-tree
scratch journey probe (happy-dom, the real `src/journeys/harness.tsx` fake
engine); its raw output is banked verbatim in
`state/evidence/FIX-UX-KANJI-PHANTOM-READY-001/before-census.log`.

### Premise 1 — phantom Kanji affordance: CONFIRMED, and worse than reported

- `apps/desktop/src/App.tsx:573` — `const [kanjiAvailable, setKanjiAvailable] =
  useState(true)` (optimistic).
- `apps/desktop/src/App.tsx:1258-1271` — the probe effect re-arms `true` at the
  start of every `[inv, profileId, selectedPack]` pass, and its `catch` maps a
  **failed** probe to `true` as well.
- `apps/desktop/src/hub.tsx:122` `kanjiAvailable = true` default prop +
  `:159` `HUB_MODES.filter((m) => m.id !== "kanji" || kanjiAvailable)` — so
  "no answer yet" and "the engine refused" both mean *advertised*.

Measured (hub button labels, captured through the harness's `delayOnce`
in-flight window):

| scenario | in flight | after answer |
| --- | --- | --- |
| JA pack (has kanji) | Kanji offered | Kanji offered |
| RU pack (no kanji) | **Kanji offered — the phantom the sweep reported** | Kanji correctly absent |
| RU pack, probe rejects | — | **Kanji offered — permanently** |

So the defect is not only a flash: because the catch answers failure with `true`,
a failed capability read advertises a drill the learner's pack cannot serve for
the whole session.

### Premise 2 — raw 422 riding into the learner notice: FALSIFIED at this base

The sweep measured the engine with `curl` (`kanji_available` with no active pack
→ `422 {"error":"no active language pack"}`; `pronunciation_demo` for a
selected-but-not-installed pack → `422 {"error":"pack not installed"}`) and
inferred that the string reaches the learner. Rendered measurement at `d95c618f`:

- Boot call census for a healthy JA profile: `kanji_available=1`,
  `pronunciation_demo=0` — the demo read is refused by `packRequest`'s own guard
  (`apps/desktop/src/app/primitives.ts:150-158`) before any request when no pack
  is selected, so the boot path never asks.
- With the demo read forced to reject the engine token `pack not installed`
  (the shape `apps/desktop/src/ipc.ts` httpInvoke produces for a 422, and what
  `detectInvoke` hands the app), the rendered result is: **no** `p.notice`
  element at all, and the Pronunciation route renders its designed honest empty
  state — "The selected pack declares no pronunciation contrasts yet, so there
  is nothing to practice here." The rejection is swallowed at
  `apps/desktop/src/App.tsx:1856` (`.catch(() => live && setPronDemo(null))`).
- The rendered document contains neither `pack not installed` nor
  `no active language pack`. The audio notice stays empty on a healthy pack too.

What *is* real in premise 2: the app asks the engine for a pack-scoped contrast
it already knows the device cannot serve (a doomed 422 whenever the selected
pack is not on the device), and the Pronunciation empty state then attributes
that to the pack declaring no contrasts. Neither is a raw-string leak, and the
repo deliberately renders already-readable engine strings
(`apps/desktop/src/App.test.tsx:100-110` pins
`explainPackAbsence("pack not installed") === "pack not installed"`), so the
fix is not a copy rewrite.

## Census — every site that reads an availability flag before it resolves

Fixed by this card (2 sites, one fact, one shape):

1. `apps/desktop/src/App.tsx:573` + `:1258-1271` — optimistic `kanjiAvailable`,
   failure→true.
2. `apps/desktop/src/hub.tsx:122` + `:159` — the default and the filter both
   read "unknown" as "offered".

Excluded by measurement (each already renders unknown as not-offered):

| site | why it is not a phantom |
| --- | --- |
| `App.tsx:267 installedUnknown`, `:270 packsUnknown`, `:273 packsPending` | `hub`'s empty-state gate `:2195` requires `activeIds.length === 0 && !packsUnknown && !packsPending` — no pack-absent claim while a read is in flight (HOME-FLASH-001); `packsPending` is documented as "render neutral". |
| `apps/desktop/src/app/serve-probe.ts:61` `serveMicNamesAvailable: boolean \| null` + `primitives.ts:134 serveDegradedBadge` | null (unknown) and a failed capability read both render NO badge; only an explicit `microphone_names_available === false` degrades the copy. |
| `App.tsx:2308 wordAudioAvailable={storyWord !== null && storyWord.audioUrl !== null}` | derived from already-loaded data; `null` word / `null` url → no audio control (`reading.tsx:491`). |
| `App.tsx:1249-1254 buildIdentity` (null → `{version:"unknown"}` on failure) | the About panel prints the literal word `unknown`; nothing is advertised on the missing read. |
| `App.tsx:344 memoryStats` (null until read, failure stays silent), `alignerStatus`, `claims` | extras that withhold themselves when unknown — the strip/panel renders nothing. |
| `App.tsx:600 micEnabled` | a learner setting persisted per profile, not a capability probe. |
| `apps/desktop/src/app/explain-wiring.ts:131` `errorMessage(e)` in the unavailable branch | renders a *settled* failure, not a flag before it resolves; copy policy is pinned (see premise 2). Out of scope here. |

Test-side shape worth naming: `src/journeys/harness.tsx:1273-1291` answers
synchronously except for `delayOnce`, which is exactly the lever that makes the
in-flight window observable, and `failOnce`/an injected rejection for the
failure arm. No harness change was needed.

## Strategy (banked before code)

1. **Abstain-first availability.** `kanjiAvailable` becomes
   `boolean | null`: `null` = unknown (start of every pack/profile pass),
   the hub offers Kanji only on `kanjiAvailable === true`, and a failed probe
   lands `false` — no answer is not a yes. Matches the repo posture the card
   cites (My Words meter abstains on null, WARM-MOMENTS-001 zero-days,
   TODAY-SLIM-001 zero-signal).
   - **Call contract is untouched**: still exactly one `kanji_available` per
     `[inv, profileId, selectedPack]` change, so
     `journeys/idle-stability.journey.tsx` (1 after boot, 1 after idle/typing)
     and `journeys/language-switch.journey.tsx` (2 then 3, per-profile args)
     keep measuring the same thing.
   - Rejected alternative: keep the optimistic `true` and hide only on an
     explicit no. That preserves both measured failures — the in-flight phantom
     (RU learner) and the permanent phantom on a rejected probe — so it does not
     fix the defect it is aimed at.
   - Accepted cost, stated plainly: a pack that *does* have kanji loses the card
     while the read is in flight and after a failed read, until the next
     pack/profile change. The drill screen itself still reports the real engine
     error if it is ever reached, and the probe is a cheap local read, so
     advertising a mode the pack may not serve is the worse error.
2. **Do not ask for what the device does not have.** The
   `pronunciation_demo` effect (`App.tsx:1838-1860`) fires only once the
   selected pack is present in the engine's installed records, and abstains
   while the installed read is unknown (`installedUnknown`). Derived boolean
   (`selectedPackInstalled`) rather than the array, so the effect does not
   re-fire on every install refresh.
   - `apps/desktop/src/app/primitives.ts` (exact-token mapper) and the
     FIX-ERROR-TEXT-HOME-002 F-1 strip order are untouched invariants.
     FIX-WIREID-ENGINE-ERROR-PROSE-001's engine-side convergence
     (`6f546de6`) is not redone or moved.
   - Recorded as out of scope, with the measurement above: the Pronunciation
     empty state's "declares no pronunciation contrasts yet" is inaccurate for a
     pack that is not on the device. Fixing it means authoring new learner copy;
     this card touches none.
3. **Proof.** Red first: a DOM journey that (a) with `delayOnce` on
   `kanji_available` shows the hub offers NO Kanji card while the answer is in
   flight and offers it after a yes, and (b) with a rejecting probe shows no
   Kanji card and no raw engine token in any rendered element; plus a
   `hub.test.tsx` pin that unknown (`undefined`/`null`) offers no Kanji card.
   Assertions ride on interactive elements and the notice/empty-state elements,
   never `document.body.innerText` (the acceptance-banner trap).
4. Whole-tree sweep for `kanji_available` / `pronunciation_demo` / hub-mode
   shapes; any pin this change supersedes is re-pinned in the same commit with a
   comment naming the superseded contract. Known candidate:
   `journeys/kanji-decomp.journey.tsx:24-25` clicks the Kanji card without
   settling the capability answer — if the new gate makes that click impossible
   the journey waits for the read (the product now requires it), which is a
   re-pin, not a weakening.

## LANE-tier gates (full un-piped logs → `state/evidence/FIX-UX-KANJI-PHANTOM-READY-001/gates.log`)

`npx tsc --noEmit`; full `npx vitest run` in `apps/desktop` (reported against
base totals measured before editing); `npx eslint . --max-warnings 0`;
`npx prettier --check` on the touched files; `python3 tools/audit_learner_copy.py`;
`python3 tools/validate_handoff.py --require-explicit-ledger-records`. No Rust
touched → no cargo legs. Pure product code under `apps/` → no SIM entry.
