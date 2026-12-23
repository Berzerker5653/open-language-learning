# REVIEW-UX-WIREID-PACK-BANNERS-001 — two-axis review verdicts

**Verdict: APPROVED both axes.** Axis A (SPEC) PASS. Axis B (STANDARDS) PASS.
0 blocking defects, 0 FIX cards from this card's own scope, 3 non-blocking
observations (1 ledger-accuracy correction, 2 follow-up card candidates for the
planner). The reviewer fixed nothing and touched no reviewed-lane ledger line.

Reviewed lane: `UX-WIREID-PACK-BANNERS-001` (board `t_b189b9ee`, closed
2026-12-21; card-first `30ad8d93` 10:08:42, ledger flip `b494f48d` 10:09:36,
code `0fe382a5` 10:11:29, ledger close `5cad7c0c`).
Reviewer tip for every re-run below: `2b458648`.
Method contract: `state/notes/REVIEW-UX-WIREID-PACK-BANNERS-001.md`.

---

## Axis A — SPEC: PASS

### A1. Census re-derived independently — the lane's 4 sites are the whole census

`state/evidence/REVIEW-UX-WIREID-PACK-BANNERS-001/reviewer-sweeps.log`, SWEEP 1/1b
(reviewer's own scanner, not the lane's):

- 111 prod files scanned under `apps/` + `packages/` (test/journey/harness
  excluded); **44** lines interpolate a pack identifier at all.
- Restricted to TSX-rendered shapes (JSX text, `aria-label`, `title`): **2**
  lines survive at tip — `apps/desktop/src/home.tsx:438` and
  `apps/desktop/src/hub.tsx:170`, and both are `key={u.pack_id}` on a `<p>`
  whose body renders `<PackText>{u.display_name}</PackText>`. Plumbing, not copy.
- Therefore: zero remaining rendered-text raw-pack-id-as-name sites at tip. The
  census of the 4 fixed sites (cancelled banner, failed banner, claims
  `aria-label`, install receipt) is complete; no same-kind site was missed and
  no out-of-scope site was added by the lane.
- `hub.tsx` is the unlisted twin of the `home.tsx` non-site the lane's notes
  name — same correct `display_name` pattern, measured clean, no finding.
- Non-site attributions spot-checked against source: `progress.ts:32-36`
  `progressLine` composes only `COPY[operation.stage]` + percent and never
  renders `subject`; `home.tsx:439` / `hub.tsx:171` render `display_name`.

### A2. Scope guard honored (claims heading + version text untouched)

`git diff -w --ignore-blank-lines 0fe382a5^ 0fe382a5 -- language.tsx` (whitespace
ignored, so the prettier re-indent of the claims block cannot hide a semantic
change) shows the ONLY semantic edits are: the new `packDisplayName` helper; the
two derived names (`outcomeName`, `receiptName`); the cancelled/failed copy
branches; the receipt copy branch; the claims `aria-label` plus the
`.map((c) => { const claimsName = …; return (…) })` wrapper the label needs.
`<h3>What this pack claims ({c.version})</h3>` appears as unchanged context.
The claims block's ~110 re-indented lines are prettier-forced by that wrapper:
semantic-free under the whitespace-ignoring diff.

### A3. Superseded pins were RE-PINNED, not deleted (machine answer)

`git show 0fe382a5 -- apps/desktop/src/language.test.tsx | grep -E '^-[^-]'`
(SWEEP 3) — the entire deleted-line set of the code commit is two lines:

```
-    expect(html).toContain("Install of community.example.esperanto was cancelled.");
-    expect(html).toContain("community.example.esperanto");
```

Both re-pinned to the new contract inside the same commit; zero `it(` blocks
removed; suite arithmetic 780 (base) → 783 (lane) = exactly the 3 new pins, no
test removed or weakened.

### A4. Resolution paths proven by the new pins (fixture-level adjudication)

From the fixture at `language.test.tsx` head: `installed` = {ja-demo, esperanto},
`catalog` = {esperanto} only.

- **installed-first** — proven unambiguously: the cancelled pin uses
  `org.openlanguage.ja-demo`, which is in `installed` and ABSENT from `catalog`,
  so `Japanese (demo lexicon)` can only come from the installed list.
- **catalog-second** — proven: the failed pin renders with `installed: []` and
  `activeIds: []` against `community.example.esperanto`.
- **unknown id** — proven for all three surfaces (cancelled, failed, receipt)
  with `org.openlanguage.ru-ru.reference` (in neither list) plus
  `not.toContain(unknown)` and the exact plain copy expected.
- **claims landmark** — proven named (`aria-label="Content claims for Japanese
  (demo lexicon)"`) and unknown (`"Content claims for this pack"`), each with a
  whole-document `not.toMatch(/org\.openlanguage\./)`.
- Seat noted, no action: catalog-only resolution is exercised at the failed
  banner but not separately at the claims site; both call the one shared
  `packDisplayName`, so the branch is covered by construction.

### A5. Pin non-vacuity re-run BY THE REVIEWER (red proof reproduced)

Scratch `--detach` worktree at tip `2b458648`, `apps/desktop/src/language.tsx`
replaced by its pre-fix bytes (`git show 0fe382a5^:apps/desktop/src/language.tsx`),
`node_modules` symlinked from the main tree, live tree never mutated
(`git worktree remove --force` after):

```
Test Files  1 failed (1)
     Tests  6 failed | 16 passed (22)
```

`state/evidence/REVIEW-UX-WIREID-PACK-BANNERS-001/red-proof-reviewer.log`.
The failing set matches the lane's banked set in
`state/evidence/UX-WIREID-PACK-BANNERS-001/gates.log` **name for name** (cancelled
banner, failed banner, receipt, and the three new UX-WIREID pins). Every touched
assertion fails against the defective code and passes against the fix.

### A6. OBS-1 (non-blocking) — ledger prose overstates the re-pin count by one

The commit message, the task-state `notes` and the `tasks/KANBAN.md` row all say
"three superseded raw-id pins re-pinned (cancelled banner, failed banner,
receipt)". Measured: at `0fe382a5^` exactly **two** raw-id assertions existed
(`language.test.tsx:404` cancelled banner, `:440` receipt). The failed-install
test at base (lines 415-426) pinned only `role="alert"`, the engine message and
`Try again` — no id assertion — and the lane *added* a display-name pin plus an
id-absence pin there, which is why it reddens in the red proof (the lane's own
gates.log lists it by name, so its evidence is honest). Substance is stronger
than the prose: a previously silent site now pins the human name. Nothing was
weakened, deleted or made falsely green, so this is not a functional defect.
Proposed remedy (planner's call, one cheap card): correct the live ledger
wording in `state/task-state.json` and `tasks/KANBAN.md` to "two superseded
raw-id pins re-pinned + one extended"; the commit message stays as-is (no
public-history rewrite).

---

## Axis B — STANDARDS: PASS

### B1. Commit / ledger hygiene

- Card-first `30ad8d93` precedes code `0fe382a5` by ~3 min; code commit touches
  exactly the two lane-owned files (`language.tsx`, `language.test.tsx`) —
  file-ownership honored; ledger close is a separate commit `5cad7c0c`.
- task-state record: `done`, `attempts: 1`, `updated: "2026-12-21"` (ISO date),
  both `evidence` paths exist on disk.
- ROADMAP card: `required_for_desktop_1_0: false` AND present in
  `execution_scope.optional_tasks` (verified by `yaml.safe_load`, not grep).
- `tasks/KANBAN.md` row `ux-wireid-pack-banners` present and closed.
- `python3 tools/validate_handoff.py --require-explicit-ledger-records` → exit 0
  at tip, WARN-only, WARN set unchanged from base
  (`validate-tip.log`, `validate-ledger-open.log`).

### B2. Test-tree hygiene (whole tree, journeys included)

`reviewer-sweeps.log` SWEEP 2: 91 test/journey/spec files scanned for assertion
lines naming a raw wire id → **5** hits: four are the lane's own NEW id-absence
pins in `language.test.tsx` (407/431/463/527) and one is
`settings.test.tsx:316` pinning a *speech-model* id sentence → OBS-2. No
leftover assertion anywhere in the tree pins the old pack raw-id surface, and
the re-pinning is inside the code commit itself (A3).

### B3. CODING_STANDARDS.md section-B walk

- *Tests assert behavior, not implementation trivia*: the new pins assert
  rendered learner copy and the accessible landmark name, not internals. PASS.
- *Accessibility lands with the component*: the fix is the a11y tree (the
  landmark's `aria-label`) as well as prose; no deferral. PASS.
- *Out-of-scope additions*: none (A2). PASS.
- *Commit-message honesty — a commit may assert only verifications that
  actually ran*: every gate number in the lane's message/gates.log reproduced
  independently (A5, B4). One wording inaccuracy (re-pin count) → OBS-1.
- *Persisted data / schema / privacy / offline / provenance*: untouched by this
  diff — nothing to adjudicate. PASS.

### B4. Reviewer machine pass at the tip (full un-piped logs, this reviewer's run)

| gate | command | result |
| --- | --- | --- |
| types | `npx tsc --noEmit` (apps/desktop) | exit 0 (`tsc.log`) |
| suite | `npx vitest run` (apps/desktop, full) | **88 files / 785 tests**, exit 0 (`vitest.log`) |
| lint | `npx eslint --max-warnings 0 <2 touched files>` | exit 0 (`eslint.log`) |
| format | `npx prettier --check <2 touched files>` | exit 0, "All matched files use Prettier code style!" (`prettier.log`) |

Suite-count reconciliation (no recall): the lane measured 783 at its tree
(base 780 + its 3 new pins); the tip measures 785. The +2 delta belongs to
lanes merged after `0fe382a5`: the two reviewed files are byte-identical
lane→tip (sha256 `02f56ec1166d0f60…` and `9fa906d51816ca01…`, SWEEP 5) and
`git log 0fe382a5..HEAD -- <both files>` is empty, so no later lane re-touched
a reviewed pin.

---

## Follow-up card candidates (planner stocks; this reviewer fixed nothing)

### OBS-2 — `UX-WIREID-SPEECH-MODEL-PROSE-001`

`apps/desktop/src/settings.tsx:263-264` renders a raw inverted-domain machine id
as the model's NAME in learner prose, with no label map:

```
? `Speech model: ${speechModel} is already on this device.`
: `Speech model: ${speechModel} is selected but not on this device yet — download it below, or speaking checks abstain.`;
```

The four sibling sites in the same file (797/830/841/856) all go through
`SPEECH_MODEL_LABELS[m.id] ?? m.id`; this sentence does not, and
`settings.test.tsx:316` pins the raw-id sentence. It is a DIFFERENT identifier
class than this card's pack ids and outside the lane's census method (which
keyed on `pack_id`/`packId`), so it is NOT a defect of this lane — but it is the
same defect kind, and the lane's non-site note ("speech-model aria-labels are
already label-mapped") does not describe this line. A fix reuses the
`packDisplayName` shape (label map + plain copy) and re-pins `settings.test.tsx:316`.

### OBS-3 — `FIX-WIREID-ENGINE-ERROR-PROSE-001`

The engine welds pack ids into error strings — `apps/desktop/src-tauri/src/lib.rs:486`,
`:908`, `:1681`, `explain_pack.rs:81`, `scenarios.rs:224`, `:774` all build
`format!("pack {pack_id} not installed")` / `pack {pack_id} is not installed`.
`apps/desktop/src/app/primitives.ts:49` maps learner-facing absence copy only on
an EXACT token match (`PACK_ABSENCE_TOKENS = ["no active language pack"]`), and
`explainPackAbsence` (:58-61) returns the message verbatim otherwise — so an
id-bearing engine message reaches the learner-facing failure copy unchanged.
Same defect kind, different mechanism, currently owned by no card. Two honest
shapes: the Rust strings stop embedding the id, or the FE normalizes the
`pack <id> not installed` family (the `ENGINE_COMMAND_NOISE` regex next door is
the precedent for cutting engine vocabulary once, centrally).
