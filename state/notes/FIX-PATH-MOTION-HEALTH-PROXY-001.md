# FIX-PATH-MOTION-HEALTH-PROXY-001 — path-motion-capture homeHealthy() drops the dead version-skew proxy

Board `t_4df38931`, child of FIX-PATH-VISUAL-PIN-REPIN-001 (`t_6a7a05c3`).
Dev-only capture tooling: zero product code, zero `languages/**`, zero tests,
zero journeys. Scope discipline identical to the parent lane.

## Verdict

`scripts/path-motion-capture.mjs` homeHealthy() re-pinned to the exact
predicate `scripts/path-visual-capture.mjs` carries since the parent lane's
D3 — copied, not re-invented. The ONLY executable-line change in the whole
diff: the dead positive `t.includes('Russian Reference Pack')` replaced by
the transient rejection `!t.includes('Switching languages')`. 17 checks
before, 17 after, identical names in identical order; tripwire floor 17
untouched. Zero motion assertions changed, added, or loosened.

## The latent red (re-verified live on 2026-12-16 at HEAD 4963ce59)

Every claim in the board body was re-measured before editing, per the card's
own instruction:

- `grep -c 'Russian Reference Pack' apps/desktop/src/*.tsx` -> **0** (the
  only src hits repo-wide are `journeys/harness.tsx` fixture text, a file
  this lane must not touch and that never ships).
- The string reaches the DOM ONLY through the pack-UPDATE banner:
  `apps/desktop/src/home.tsx` renders `div.notice.pack-updates` only when
  `(p.updates ?? []).length > 0` (measured at home.tsx:383-391), printing
  `{u.display_name} version {u.installed_version} ... catalogue lists
  {u.available_version}`; `display_name` = `languages/ru-RU/manifest.yaml:3`
  "Russian Reference Pack". `p.updates` is the installed-vs-catalogue-pin
  comparison (apps/desktop/src-tauri/src/packs.rs `catalog_view_profile_with`
  comment: the banner fact is always the version the learner actually uses).
- Catalogue pin measured live: `catalog/packs.json` -> ru
  `0.5.6`; `gh release list` newest RU = 0.5.6 (2026-12-01); repo
  `languages/ru-RU/manifest.yaml` -> `0.5.7`. So the skew exists TODAY:
  a repo-pack profile renders the banner, and that is the ONLY reason the
  harness's old proxy had anything to match.
- The `'Switching languages'` transient is `home.tsx:355-359`
  (`p.packSwitching ? <p className="notice">Switching languages — ...`), a
  state the OLD proxy ACCEPTED as healthy (banner + rows + no error text can
  all hold during it).

Consequence if unfixed: the day RU 0.5.7 publishes and the catalogue
re-pins (RU-REPUBLISH-057-001's lane), the banner stops rendering,
`homeHealthy()` never reaches its 3-poll streak, and the harness throws
"navigation error: home never settled into a pack-loaded state" against a
perfectly healthy home — nightly `lts-capture-tripwire.timer` RED with
nothing wrong in the product.

## What changed (one predicate, docs around it)

`homeHealthy()` — reject 'No language is set', reject 'could not read which
language pack', reject the 'Switching languages' transient, require
`[data-unit]` rows rendered, hold 3 consecutive polls. All three call sites
(initial streak, post-tap navigation guard, reduced-motion streak) share the
predicate, so all three are fixed by the one edit. Header block + call-site
comment document the re-pin and the measurement, same shape as the parent's.

## Acceptance evidence (all in state/evidence/FIX-PATH-MOTION-HEALTH-PROXY-001/)

- **check-name diff** (`check-name-diff.txt`): 17 -> 17, lists identical,
  removed [], added [], order identical. Numeric-literal multiset delta
  traced to comment prose only (dates, card ids, "3 consecutive polls",
  "> 0" quoted from the banner condition); `git diff | grep -v comment`
  lands on exactly the one predicate line (the file itself).
- **Same-build pair** on the isolated tripwire build (commit `71f10d54`,
  binary sha256 `02c65b6a...` in `gates.log`, dist asset-manifest hash in
  gates.log): PRISTINE harness (the `71f10d54` file = HEAD's file, unchanged
  since the parent's green) **17 PASS / 0 FAIL, exit 0**
  (`pristine-run*/`); RE-PINNED harness, same binary + same dist,
  **17 PASS / 0 FAIL, exit 0** (`repinned-run*/`). The card's stated
  exception applies: pristine is GREEN today (measured, not assumed) — the
  latent red only bites when the skew vanishes, so there is no pristine red
  to manufacture, and none was.
- **Banner-independence proof** (the card's option: "running it against a
  catalogue-pinned install (no version skew -> no banner)"):
  `path-motion-capture-catalogpin-probe.mjs` is the re-pinned harness with
  EXACTLY two probe-only deltas — `install_pack` -> `install_catalog_pack`
  (after a `catalog_packs` warm-up; `install_catalog_pack` refuses cold:
  "no catalog cache; connect once first") and DOM sampling of the proxy
  string at both healthy points. Run against the same 71f10d54 binary+dist:
  installed pack versions `["0.5.6","current"]` (catalogue pin, NOT the
  repo's 0.5.7) and at BOTH healthy homes:
  `packStringElements: 0, bodyHasPackString: false` — the banner is absent —
  while `dataUnitRows: 12` and the full harness still finishes
  **17 PASS / 0 FAIL, exit 0** (`catalog-pin-variant*/`). The probe also
  evaluates the OLD predicate on the spot: `oldProxyPredicate: false` at
  both healthy homes — the pre-re-pin guard fails a healthy banner-free
  home RIGHT NOW, measured. Green therefore provably does not ride the
  banner, and the latent red is measured, not asserted.
- **Shipped tripwire**: `scripts/capture-tripwire.sh` at pushed
  `origin/main` `e58e092f` — **TRIPWIRE GREEN**: path-motion 17/17,
  path-visual 18/18, path-pin-consistency 10/10, every exit 0; `STATUS`
  flipped `RED 2026-12-15_210259 71f10d54` -> **`OK 2026-12-16_002907
  e58e092f`**. Report banked as
  `tripwire-report-2026-12-16_002907-at-e58e092f-GREEN.md`, path-motion
  console as `tripwire-path-motion-console.log`, full battery in `gates.log`
  section [6].
- Every harness invocation used an explicit `OUT_DIR` (each script's
  built-in default is another card's evidence dir).

## Floor / Do-NOT compliance

Tripwire check-count floor for path-motion stays 17 (unchanged, and the
harness still executes exactly 17). `languages/**`, `harness.tsx`,
`journeys/`, `capture-tripwire.sh` all untouched (`git show --name-only`
of the lane commits proves it). The catalogue and the repo version were
NOT touched — the fix is in the guard, not in pinning anything.

## Unrelated observation (not this lane, reported not actioned)

`~/.local/state/lts-capture-tripwire/STATUS` read
`RED 2026-12-15_210259 71f10d54` when this lane started: a
path-pin-consistency run at 71f10d54 (tree byte-identical in product +
harness code to the 20:36 GREEN) measured `chipPresent:false,
chipExpected:true, offerUnit=r-v-u-kh` where the 20:30 and 20:36 runs at
the same inputs measured `chipPresent:true` with the chip text — one red
among three otherwise-green same-tree runs. Nondeterministic next-up-chip
render (or its read timing) in path-pin-consistency, NOT path-motion and
NOT in any file this lane touched. This lane's shipped-tripwire run did NOT
reproduce it (path-pin-consistency 10/10 at `e58e092f`; banked), so the
live count is 3 green : 1 red on byte-identical trees — left reported for
the planner, not actioned here.
