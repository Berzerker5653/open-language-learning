# 13 — Release and Distribution

## Independent artifacts

Version separately:

1. application engine;
2. language packs;
3. model bundles;
4. optional voice packs.

## Desktop release

1.0 ships **Linux x86-64 only** (ADR-0039, 2026-10-20): signed/packaged Linux releases are the target; Windows and macOS builds stay compile-checked and may be published as explicitly untested trials, with real parity (`PLAT-001`) a post-1.0 milestone. Linux is the primary development reference and today the only supported platform.

### Platform status ladder (PLAT-001, owner decisions 2026-10-03 and 2026-10-07, ADR-0015)

Platform status is three-way and is **never inferred from a successful build**:

- **`tested_platforms` — maintainer/owner runtime evidence.** Linux only: CI runs
  the full test suite plus the xvfb desktop smoke (`desktop-smoke` job). This
  field is maintainer-owned; nothing a reporter writes can populate it.
- **`community_confirmed_platforms` — human runtime reports.** A platform is
  confirmed for a specific pack entry when a human who actually ran that build
  files a report in `docs/platform/PLATFORM_REPORTS.yaml` with outcome
  `works`/`works-with-issues`. `langpack catalog --platform-reports …` derives
  the field and refuses the build on any record that is malformed, duplicated,
  or not bound to the exact app build (`app_version` + `app_commit`) and the
  exact archive (`pack_version` + `pack_sha256`). A later `fails` record clears
  the confirmation. Confirmed is **not** tested: the UI and release notes keep
  saying "not tested by us, confirmed by N reporters".
- **`untested_platforms` — everything else.** Windows and macOS today. Per the
  owner's 2026-10-07 decision, builds for those systems **may** be published,
  but they ship labeled untested; CI compile-checks them (`platform-compile`)
  and bundle artifacts are produced so they can be tried, never promoted.

Invalidation: any change to the app build or the pack archive changes the
binding hashes, so prior confirmations stop matching and the platform falls
back to untested. Reporters re-run and re-report.

Promotion of a platform to `tested` requires a maintainer/owner-run runtime pass
(owner gate). Compile checks and reporter traffic never establish it.

Linux desktop renders through WebKitGTK's DMABUF/GBM path: on the proprietary NVIDIA
driver and under Xvfb it fails (`Failed to create GBM buffer of size WxH: Invalid argument`,
blank window). The binary forces `WEBKIT_DISABLE_DMABUF_RENDERER=1` itself unless the operator
already set it (`=0` asks for the accelerated path back); the xvfb `desktop-smoke` job rides it.

### Single app package (ADR-0024, owner decision 2026-10-10)

There is one app package. The TTS-bundled versus bare variant axis of
ADR-0009 is retired: no staged TTS payload, no
`scripts/build-tts-variants.sh`, no `dist/variants/tauri.tts.json`
overlay, no bring-your-own `LTS_TTS_DIR`, and no optional in-app
synthesis-model download. The app performs no speech synthesis at read
time; every clip a learner hears is baked language-pack media
(ADR-0016/ADR-0023, docs/05).

The shipped payload no longer carries the sherpa-onnx TTS runtime, the
Kokoro model/voices, or espeak-ng-data, and the model catalog's two
synthesis entries (`org.openlanguage.speech.kokoro-multi-lang`,
`org.openlanguage.speech.sherpa-onnx-runtime`) are gone; the catalog
keeps recognition entries only (`whisper-ggml` tiny/base/small and
`sherpa-whisper-tiny`). That takes roughly 400 MB off the app download;
language packs are unchanged in size. Because the app ships no GPL
payload, the espeak-ng GPL-3.0 obligations ADR-0009 carried
payload-scoped for the TTS variant — source offer, component license
texts, attribution UI entries — retire, and no GPL source offer ships
with the app; `third-party/notices/NOTICE.md` keeps the Kokoro/espeak-ng
history in a clearly-labeled build-time-tooling section and credits the
ADR-0023 bake engine. The application's own license
remains independent.

A user who installed the old synthesis payloads keeps them as dead
bytes: the catalog no longer names them, so they are never read,
updated, or removed automatically.

### Aligner sidecar payload (ADR-0019, owner decision 2026-10-08)

Speech input (constrained alignment for pronunciation feedback and
dictation) is a payload axis on the one binary (ADR-0024):
**aligner-bundled** or bare. Bare and dev builds — the default config —
carry no aligner runtime and abstain honestly with
`aligner-unavailable`, so the base
`apps/desktop/src-tauri/tauri.conf.json` must stay payload-free on
purpose; a release build opts in through the overlay emitted by
`scripts/stage-aligner-sidecar.sh overlay`.

The release sequence is stage, then overlay, then build with that
overlay:

```
scripts/stage-aligner-sidecar.sh stage    # cmake + network required:
                                          # clone/build the pinned
                                          # runtime, fetch weights
                                          # behind a sha256 gate,
                                          # stage apps/desktop/sidecar/
scripts/stage-aligner-sidecar.sh overlay  # verify every staged payload,
                                          # emit dist/variants/
                                          # tauri.aligner.json
pnpm --filter @openlang/desktop exec tauri build \
  --config dist/variants/tauri.aligner.json
```

`tauri build` also runs `build.beforeBuildCommand`, which is `pnpm build` —
so the machine doing a release build needs pnpm, or must override the hook
with `-c '{"build":{"beforeBuildCommand":"npx vite build"}}'`. `npx tauri`
only resolves inside `apps/desktop`, and from there the config path becomes
`../../dist/variants/tauri.aligner.json`. That override
is how the 2026-10-08 verification build was made here (same vite, different
package manager), and CI uses pnpm directly. That run produced a 78.80 MiB
deb and a 180.56 MiB AppImage, payload present inside both at
`usr/lib/open-language-learning-platform/aligner/linux-x64/`, and the
packaged binary walked its 13 routes reporting `aligner:yes:bundled`. Per
ADR-0015 that is an agent run, not the human runtime report a platform
"tested" claim needs.

The same packaging pass surfaced the **content** half of the defect
(K-59): `bundled_packs()` resolved pack candidates through the
compile-time `CARGO_MANIFEST_DIR`, and the verification binary embeds the
absolute build directory of whatever machine compiled it (`…/apps/desktop/src-tauri`) next to
`languages/ja-JP` — so the deb carried the aligner payload but could only
find a language pack on the machine whose tree built it. The base config
carries no pack resources on purpose; the published-catalog path is the live
content route instead (ADR-0027): a build with no `LTS_PACK_CATALOG_URL` falls
back to this repository's `catalog/packs.json` on `raw.githubusercontent.com`,
and an explicit value — including an empty one — still overrides it. The
owner's 2026-10-08 decision is the merged
resources-overlay route: the pack-bundled content variant below. The
The merged bundle build has since been run (2026-10-08): deb
337.55 MiB, AppImage 428.91 MiB, and the deb's extraction was inspected
byte-for-byte for the sidecar mapping. A second-machine run followed on
2026-10-09 (BOSGAME, no repo tree): the AppImage initially died because
it bundles `libwebkit2gtk`/`libjavascriptcoregtk` from this machine's
local `~/.wk41` build, whose helper-process paths are baked in — with
those two libs removed in favor of the system WebKit the app rendered
and the preload-trace proof fired: the packaged binary opened
`packs/BUNDLED.yaml` from its own resources (fd 33, no abstain path).
That AppImage defect (card K-59-follow) is now fixed by a finalize step:
`scripts/finalize-appimage.sh` drops those two libraries from the AppDir
and repacks via linuxdeploy with `--exclude-library`, so the AppImage
uses the target's system webkit2gtk-4.1 — the same runtime dependency
the deb has always declared. Re-run on 2026-10-09: 403,438,072 B
AppImage, zero bundled WebKit files, sidecar and 356 MB pack payload
intact; regression pinned by `scripts/test-finalize-appimage.sh`.
ADR-0015 platform status for the variant still awaits a human runtime
report.

The deb carries its own portability defect, closed the same way. The
tauri-generated `Depends:` names `libgtk-3-0`, which Ubuntu 24.04 and
Debian 13 renamed to `libgtk-3-0t64`, so installing the package on either
target fails on an unsatisfiable dependency (decision D12, 2026-10-16).
`scripts/finalize-deb.sh` rewrites that single entry to
`libgtk-3-0t64 | libgtk-3-0` — alternative first, so the older name still
resolves on pre-t64 systems — and changes nothing else. There is no dpkg on
the build host, so it unpacks the `ar` archive, patches `./control`, and
repacks with the compressor the bundle already used, asserting that the data
member's hash and every other control field are unchanged. It refuses a
non-`ar` input, leaves an unrelated `Depends` alone, and is byte-stable, so a
re-run cannot drift a published digest. Measured 2026-10-16 on the local
0.4.0-alpha.1 bundle: `libgtk-3-0` → `libgtk-3-0t64 | libgtk-3-0`, data
member `19288d37…` identical before and after, 12,493,922 B → 12,493,970 B;
the duplicate entries that artifact inherited from the reverted 2026-10-15
experiment are left in place because they are valid. Fixture test:
`scripts/test-finalize-deb.sh`. Run the finalizer after every deb bundle
build, before a package is offered to anyone.

The payload is `apps/desktop/sidecar/<platform>/`: `bin/`
(whisper-cli plus libwhisper.so.1, libggml.so.0, libggml-cpu.so.0,
libggml-base.so.0, libgomp.so.1 as real bytes, never symlinks),
`model/ggml-tiny.bin`, and `SIDECAR.yaml`. It is generated and
gitignored — `stage` refuses a payload root git could commit — and
never committed, so each staging run regenerates `SIDECAR.yaml`:
per-file sizes and hashes differ per build machine. `verify`
recomputes every declared size and sha256 and rejects symlinks,
missing files, and payload files the manifest does not list.
`overlay` runs that same gate over every staged platform and refuses
to write anything if a payload fails it or the MIT notice file is
missing, and it writes atomically, so a failed run leaves no partial
overlay a build could pick up. The overlay maps each staged platform
dir to bundle resource `aligner/<platform>` plus
`third-party/notices/whisper-cpp-MIT.txt` to
`aligner/LICENSE.whisper-cpp.txt`; the app resolves
`<resource_dir>/aligner/<host platform>/SIDECAR.yaml`.

At runtime the app gates a bundled payload on schema, component,
`built_for`, the declared CPU floor, and every declared file at its
declared size — and then takes one deep pass over the declared sha256
values, the model included, the first time a process touches that
payload (measured 0.05 s warm across the whole 82 MB, so it is paid
once rather than per probe). Declared sizes cannot see same-size
corruption, and weights with a flipped byte still load and return
confident nonsense, which is the worst thing a learning product can
do. That pass is integrity against damage, not a security boundary:
the manifest lives beside the files it attests, so package signing is
what carries authenticity. A payload failing any of these gates reads
as absent — `aligner-unavailable` — rather than running.

Cost: **+82 MB** of install size. Measured on the machine where the
payload was staged, the linux-x64 payload is 82,016,429 bytes — a
4,323,144-byte runtime closure, the 77,691,713-byte `ggml-tiny.bin`
weights, and the 1,572-byte `SIDECAR.yaml`. Those numbers are that
machine's; they are not a reproducible claim across build machines.

The payload has an explicit, host-independent instruction-set floor,
recorded in the manifest as `runtime.requires_cpu`: x86-64-v3
(SSE4.2, F16C, FMA, BMI2, AVX, AVX2; no AVX-512). The floor is a
measurement, not a performance guarantee: at the pinned commit, on
the same 2.2 s Japanese pack sample (2.2175 s of audio), a portable
baseline build took 3.6 s per utterance against 370–397 ms for the
x86-64-v3 build
(about 9×). A CPU below the floor gets `aligner-cpu-unsupported`
instead of a crawling aligner.

Only `linux-x64` is staged. `windows-x64` and macOS builds ship
without an aligner and abstain until that platform has been staged
and reported: no build script emits a `tested_platforms` claim, and
platform status comes only from human runtime reports (ADR-0015).
The staging script is pinned by `scripts/test-stage-aligner-sidecar.sh`
(hermetic: synthetic payload, no network/cmake/cargo), run in CI as
the "Aligner sidecar staging script regression test" step of the
rust job.

### Pack-bundled content variant (K-59, owner decision 2026-10-08)

The third variant makes a release bundle self-contained for **content**:
it embeds the reference pack AND the whisper sidecar in one artifact, so
the artifact is testable on a machine with no repo tree. Building it is
stage, then overlay, then build with BOTH overlays — Tauri
JSON-merge-patches each `--config` over the base config and over the
other overlays, so the two `bundle.resources` maps compose:

```
scripts/generate-pack-audio.py            # languages/ja-JP only: a fresh
                                          # checkout refuses install-mode
                                          # validation with media_unbuilt
                                          # (committed manifest, gitignored
                                          # .wav bytes — ADR-0016)
scripts/stage-pack-bundle.sh stage --locale ja-JP   # validate --mode install, refuse
scripts/stage-pack-bundle.sh stage --locale ru-RU   # both reference packs (PACK-BUNDLE-RU-001:
                                          # a default-only run staged ja alone, so fresh
                                          # installs never offered Russian)
scripts/stage-pack-bundle.sh overlay      # re-validate every staged pack,
                                          # emit dist/variants/
                                          # tauri.pack.json
scripts/stage-aligner-sidecar.sh stage && scripts/stage-aligner-sidecar.sh overlay
cargo tauri build --config dist/variants/tauri.pack.json \
  --config dist/variants/tauri.aligner.json
```

Pack resources exist **only** in builds that pass the pack overlay: the
base `tauri.conf.json` stays payload-free on purpose and bare/dev builds
keep abstaining honestly. `stage` refuses to stage anything its
`validate --mode install` gate rejects (installable gate, incl. the
ADR-0016 media pairing and ADR-0024 media coverage gates); it is idempotent — a re-run verifies and
keeps. `overlay` re-runs the same gate over the staged copies, refuses
when nothing is staged, and writes atomically (temp + mv), so a failed
run leaves no partial overlay a build could pick up. The staged root is
under `dist/` (gitignored); `stage` refuses roots git cannot prove
ignored.

Runtime resolution contract (implemented by the companion K-59 change in
`apps/desktop/src-tauri/src/lib.rs`, not by the staging script; this row
is the contract both sides quote):

| Build variant | bundle pack resources | runtime pack resolution |
| --- | --- | --- |
| bare / dev (base config, default) | none | today's behavior unchanged |
| pack-bundled (tauri.pack.json overlay) | `packs/<pack-id>/` under the resource dir, named by `packs/BUNDLED.yaml` (`schema_version: 1`; pack_id/locale/maturity per entry, written by `stage`) | at startup `BUNDLED_PACKS: OnceLock<PathBuf>` is set from `app.path().resource_dir().join("packs")` (same pattern as `BUNDLED_SIDECAR`); `bundled_packs()` prefers the repo tree when present (dev), else reads the sidecar and its `<pack-id>/` directories and fails closed — a missing, unparsable, wrong-version, or dangling sidecar yields no candidates and the app never guesses a locale or maturity; a bare build without the resource dir keeps today's behavior |

Evidence state, stated honestly: the staging/overlay scripts are pinned
by `scripts/test-stage-pack-bundle.sh` (hermetic: broken pack refused,
valid fixture staged, overlay JSON gate, idempotent re-stage, refusal
with nothing staged), run as the "Pack bundle staging script regression
The merged bundle build has been run here (deb 337.55 MiB, AppImage
428.91 MiB) and the packaged binary was proven on a second machine
(BOSGAME, no repo tree): it opened `packs/BUNDLED.yaml` from its own
resources — full write-up in `state/evidence/K59-bosgame-2026-10-09/`.
The AppImage carries an unrelated webkit-bundling defect (K-59-follow).
Per ADR-0015 platform status still comes only from human runtime reports.
It interacts with
K-68: baking lexicon audio into the pack grows the embedded payload;
the size consequences belong to that card, measured rather than guessed.

**Packaging question, resolved:** multiple `--config` overlays merge,
which is what the pack+aligner route above relies on, and the merged
bundle builds (2026-10-08/09) ran with exactly those two overlays.
ADR-0024 retired the synthesis overlay (`dist/variants/tauri.tts.json`
no longer exists), so pack+aligner is the complete overlay set and no
TTS-carrying combination remains to verify.

### Pre-archived pack bundle — OPEN (owner decision, INSTALL-UX-001 acceptance criterion 2)

As of 2026-10-15 this is **not specified and not implemented**, by design: the
card states a pre-archived bundle is specified only after the owner accepts
the distribution trade-off. Today every catalog install streams one pinned
`.lpk` archive from a GitHub release asset (`catalog/packs.json`; transport
and gates in `apps/desktop/src-tauri/src/packs.rs` — download, SHA-256
verification against the pin, unpack through the pack gate), with real
download progress, cancel honored during fetch, verify and unpack, and — as of
2026-10-15 — a retry that continues a download from the bytes already on disk,
re-verified against the pinned digest before anything installs. That resume is
client-side over the same single pinned archive, so it neither needs nor
pre-empts a bundle format; the open question below is payload layout, not
resume.
The open trade-off to accept or reject before anything is specified:
pre-archiving distribution payloads (pre-built archive sets, chunked assets,
or CDN-side layout) versus the single pinned archive — what that costs in
release-asset churn, pinning/republish rules, and install-side resume
behavior. Until the owner rules, nothing may be built toward a bundle format.

## Mobile

Tauri 2 supports Android/iOS targets, but mobile is a separate milestone because microphone permissions, app-store packaging, model memory/storage, background behavior, and native dependencies need validation.

Meanwhile a phone reaches the desktop instance through a private path, never a
public URL: the Tailscale walkthrough, home-Wi-Fi fallback, and the
public-publishing prohibitions are the user guide in `docs/22_REMOTE_ACCESS.md`
(survey decision record: `state/notes/REMOTE-ACCESS-SURVEY-2026-11.md`).

## Web/PWA

A web build may offer reduced-capability learning. Do not weaken privacy promises or force cloud speech solely to claim browser parity.

## Update channels

- stable;
- beta;
- development/nightly.

Reference language-pack updates can ship independently after compatibility validation.

## Model registry

Maintain a signed/verified metadata registry or static catalog describing compatible model bundles. Downloads are resumable and checksummed.

## First-run downloads

Base app should remain reasonably small. Prompt for optional speech-recognition model downloads only when the user selects capabilities needing them (ADR-0024 removed synthesis from the catalog). Display size, privacy/local status, and hardware recommendation.

## Reproducibility

CI should produce checksums, SBOM/dependency reports where practical, release notes, and pack/model manifests.

## Pack audio and archive integrity

A pack may ship generated audio. The committed `media/manifest.jsonl` is the
identity of that audio — hash, size, sample rate, synthesis chain, provenance —
while the `.wav` bytes stay out of git and are regenerated by
`scripts/generate-pack-audio.py` before the archive is built — `scripts/build-catalog.sh`
generates audio ahead of its `langpack build` calls, since an archive built
before synthesis could never carry audio.

Content coverage is a hard release gate (ADR-0024): every published pack
must pass install-mode `audit_media` media coverage, whose enumeration
of audio-addressable items (sentences, contrast items, script-tagged
lexicon entries) mirrors `scripts/generate-pack-audio.py` `targets()`.
Every item needs a manifest row **and** its wav, or install and
`langpack build` both refuse the pack:

- `media_asset_missing` — aggregated Error in every mode (first 8 ids
  named): a built or partially built manifest leaves addressable items
  uncovered, and nothing synthesizes at read time to cover them.
- `media_missing` — Error per item: a row is declared, its wav is
  absent while others are present (partial media build).
- `media_manifest_absent` / `media_unbuilt` — Error when media is
  expected (install/build), Info in a source checkout, where the `.wav`
  bytes stay gitignored.

The audio-less archive that `build` once emitted after a loud warning
is gone: with no runtime synthesis an uncovered item is permanent
silence, so failing the gate loudly at build/install is the honest
shape. Consequence: a pack can only publish after its bake has run. Both
reference packs were baked with 4,894 (ja-JP) and 4,846 (ru-RU) manifest rows
on 2026-10-13, which is what their published 0.4.0 archives carry.
A fresh checkout has the manifests **without** the gitignored `.wav` bytes, and
that is not a cosmetic gap: measured on the public repo 2026-10-13 (run
`38432671203`), `cargo test --workspace` fails 8 desktop tests that install the
reference pack and `scripts/smoke-desktop.sh` fails outright, because
`lts_langpack::archive::build` refuses to emit a silent archive
(`crates/langpack/src/archive.rs:97`).
Those tests pass locally only because untracked baked audio sits in the working
tree. `scripts/fetch-pack-audio.sh` closes the gap without putting 634 MB into
git: it reads `pack_id`+`version` from the pack's own `manifest.yaml`, resolves
that entry in `catalog/packs.json`, downloads the published `.lpk`, refuses any
archive whose size or sha256 differs from the pin (including a cached one),
unpacks it **through the langpack install gate** into a throwaway store, copies
only the files the tracked manifest names, then verifies every row — file
present, sha256 equal, byte length equal — naming offending ids and exiting
non-zero. `--verify-only` runs just that audit, offline and without cargo. A pack
version that has not been published yet fails with a message saying its archive
must be published first, which is the honest ordering: bake → publish → restore.
CI (`rust`, `desktop-smoke`) now restores both reference packs before the steps
that need them, caching the archives by `hashFiles('catalog/packs.json')` and
re-verifying on every cache hit, and because the audio is now present CI also
runs install-mode `test` for both packs instead of skipping it. Measured on this
tree: `--verify-only` reports `rows checked=4902 … rows failing=0` for ja-JP and
`rows checked=4856 … rows failing=0` for ru-RU (2026-10-14). A contributor needs
one command per pack before `cargo test --workspace`. The pairing itself stays
enforced on the
release path (`scripts/build-catalog.sh` bakes, then builds) and pinned by
`crates/langpack/tests/media.rs`.

The tree can also run **ahead** of a published archive, and the same step says
so: after the 2026-10-14 content-depth batch, the manifests declare 4,902 ja-JP
and 4,856 ru-RU rows while the pinned 0.4.0 archives carry 4,894 and 4,846, and
CI (`rust`, `desktop-smoke`) failed the restore with the eighteen unmatched ids
named (`the archive carries no ja.sent.office-notice-time.wav matching the
manifest row`). Refusing is correct — the alternative is a checkout whose
listening items have no audio. ADR-0032 (Proposed) recorded the temporary
answer: those 18 journey assets tracked in git by name, bounded and
enumerated in `.gitignore`, until both packs were republished at a version
whose archive covers them, at which point the tracked files and the negations
are deleted and ADR-0024's rule stands alone. **That end condition was met on
2026-10-16:** the published 0.4.1 archives contain all 18 ids, verified
member-by-member in `state/evidence/RC-0.4.1-2026-10-15/diff-041-{ja-JP,ru-RU}.txt`,
and the tracked copies plus the `.gitignore` negations were removed the same
day (queue item D4). The scope rule held throughout: republishing stayed an
owner act, and the owner authorized the publication and explicitly delegated
the tag-and-upload execution (`state/evidence/RC-0.4.1-2026-10-15/publication-2026-10-16.md`).

The app reads audio provenance from the manifest rather than assuming a file in
`media/` is a licensed recording, and resolves a media id through the manifest's
`file` field, so filenames stay pack data. Synthesis is not byte-reproducible: a
regeneration is a pack change (version bump, fresh catalog hashes, and any
platform report bound to the old `pack_sha256` stops confirming), never a no-op.
See `ADR-0016` and `ADR-0024`.

Two ways a learner gets a pack, at very different cost. **Catalog install**
fetches the archive in the Rust layer and holds one buffer (~300 MB for the
reference packs). **File import** goes through the web layer: the browser hands
over the file, the UI base64s it and the Rust layer decodes it, so the same
pack costs three buffers at once — measured 2026-10-12 on the 302 MB ru-RU
archive, process RSS went 780 MiB → 1,787 MiB (+1,007 MiB: 302 file + 403
base64 + 302 decoded) before Rust's own IPC copy and decode. Import is kept
because the web layer deliberately has no filesystem capability
(`src-tauri/capabilities/default.json`), so a path-based import needs an
owner-approved capability change; until then alpha users are pointed at the
catalog, and the cost is a PERF-tier input rather than a surprise.

## Release candidate and publication

`REL-001` produces a reviewable release candidate. Distribution to public channels, signing credentials and paid/store accounts require owner authorization. Resolve the source-code/original-content licenses before public redistribution. Mobile, optional AI, web and advanced content do not gate the desktop candidate.

All final audit reports bind to the exact application commit/build configuration, dependency lockfiles, pack hashes, model/provider hashes, review range, platform and hardware tiers. An affected update invalidates its previous evidence and reruns the relevant gates. Publish aggregate benchmark/review evidence without private recordings or reviewer identities.

### Alpha 0.5.0-alpha.1 — published build evidence (2026-11-26)

Built from release commit `47ad3036` (tag `open-language-learning-platform-0.5.0-alpha.1`),
which stamps desktop version `0.5.0-alpha.1`. Toolchain as before. Builds were run
**strictly serially** — a first attempt that overlapped base and aligner builds raced on the
shared `target/release` bundle dir and was discarded wholesale; both shipped variants were
then rebuilt clean from the release commit in one serial job (`tauri build` →
`scripts/finalize-appimage.sh` → copy to `dist/artifacts/alpha.13-0.5.0/`).

| artifact | bytes | sha256 |
| --- | --- | --- |
| base deb | 13,070,488 | `47c9ef024026fef76d75d2141a376ab08910e0feb57677010468d6096d5b7646` |
| base AppImage | 74,058,232 | `ca5e7a93a4865431389a07ebaf9ef994f0a81b7e21fae84cd8fbff8ee974e3b2` |
| aligner deb | 84,542,662 | `c1958b4ec92cd9b762f582bd61b456d0e8c0f9fe9ca8f62d245280ecaddbad3b` |
| aligner AppImage | 146,176,504 | `c366cbabaa2b3b78a68e7d818158ff5c0614916f740a482d50d8f74e07a6bbf1` |

Both AppImages finalized (WebKit dropped; system webkit2gtk-4.1 required, matching the deb
control deps `gstreamer1.0-plugins-good, libwebkit2gtk-4.1-0, libgtk-3-0`).

Payload-verified from the unpacked debs, not the build tree: the aligner deb unpacks
`usr/lib/open-language-learning-platform/aligner/linux-x64/` (whisper-cli, whisper/ggml/gomp
libraries, `model/ggml-tiny.bin`, `SIDECAR.yaml`) plus `aligner/LICENSE.whisper-cpp.txt`;
the base deb contains no aligner path. Deb control `Version: 0.5.0-alpha.1`; the shipped
base binary carries the commit string `47ad3036` and the `0.5.0-al…` version fragments.

Gates on the exact built tree (`state/evidence/RELEASE-0.5.0-alpha.1/gates.log`): workspace
tests: the full parallel workspace pass showed the single documented pre-existing
`dictation_check_matches_spoken_target` engine-error failure (140/1 in lts-desktop); the test
is green standalone 2/2 under identical conditions, so the documented re-run rule was applied
(distinguish flake from failure by re-running, not by suppression). All other 35 suites green., web suite
398/0, fmt/clippy/`-D warnings` clean, learner-copy audit 0 findings, handoff validation
PASSED (2,081 files).

GitHub re-hashed every uploaded asset to the same digests (API `digest` field,
`sha256:` prefixes `47c9ef02` / `ca5e7a93` / `c1958b4e` / `c366cbab`). The release is
pre-release `open-language-learning-platform-0.5.0-alpha.1` with the four artifacts attached
(provenance of the `gh release create` run kept in the session record). The aligner sidecar
is the same pinned payload as 0.4.x (whisper.cpp 1.9.4, ggml-tiny.bin `1d53a4e0…`, staged at
`apps/desktop/sidecar/linux-x64`).
### Alpha 0.4.0-alpha.1 — published build evidence (2026-10-13)

Built from commit `70ec683` with the pinned toolchain (Rust 1.97.1 from
`rust-toolchain.toml`, Node 26 + npm; the build runs
`npm run tauri -- build` with a `beforeBuildCommand` override because no pnpm is
installed on this host), then `scripts/finalize-appimage.sh` over both AppImages
so they use the target system's webkit2gtk-4.1 the way the deb does. Artifacts
live in `dist/artifacts/alpha.13/`:

| artifact | bytes | sha256 |
| --- | --- | --- |
| base deb | 12,309,544 | `f25dfd6de8cf98d220bb332004a3a40287e70890b3592097c3a6448d8dc586ec` |
| base AppImage | 72,739,320 | `8ec280f83715b6021121bd539700536449dd02d7356242e182e22b492c466457` |
| aligner deb | 83,781,498 | `158c079b80546fc956805dfcba6483d5d2b963a4fd2e79efcf5a8ef7d96465af` |
| aligner AppImage | 144,669,176 | `95581a7aa6c409cba8a9de7ec74c34658e5eaa25154afb20ce0604d56d600e56` |

The AppImages are ~49 MiB / ~40 MiB smaller than the 2026-10-12 builds because
those were **not** finalized: they bundled this machine's
`libwebkit2gtk-4.1`/`libjavascriptcoregtk-4.1`, whose helper-process paths are
baked in, which is exactly the K-59-follow defect that SIGABRTs a borrowed
AppImage on another machine. They are superseded, and nothing built from before
the lexicon repair should be handed out: the published `ja-jp-reference-0.3.0`
archive is now refused by the install gate (561 lexicon errors), so the alpha's
packs ship as 0.4.0.

Verified in the shipped payload, not just on disk: the binary inside the base deb
carries the stamped identity (`0.4.0-alpha.1` and commit `70ec683`) that
`build_identity` reports, which is what lets a runtime report bind to a build
(ADR-0015). The aligner deb unpacks the sidecar under
`usr/lib/open-language-learning-platform/aligner/linux-x64/` (`bin/whisper-cli`,
`libwhisper.so.1`, four `libggml*`/`libgomp` libraries, `model/ggml-tiny.bin`,
`SIDECAR.yaml`) plus `aligner/LICENSE.whisper-cpp.txt`, and the base deb unpacks
no aligner path at all.

Gates on the exact built tree: `cargo test --workspace --exclude lts-desktop`
249/0, `cargo test -p lts-desktop` 124/0, clippy `--workspace --all-targets
and eslint/prettier clean, `validate`/`lint`/`test`/`audit-curriculum`/
`audit-lexicon`/`audit-licenses` all 0 errors 0 warnings for both packs, python
tool suites 37 + 20 OK, `tools/validate_handoff.py` PASSED (1,905 data files),
gitleaks clean over the full history. `--release-readiness` still fails honestly
and on purpose: both packs are `experimental/unreviewed` and
`examples/minimal-language-pack` is a manifest-only fixture.

Nothing here is signed, and tagging/uploading is an owner action. The hashes above
are the values to publish; a superseded build invalidates them per the paragraph
above.

**Publication state (2026-10-13).** The repository is public and the four
artifacts above are attached to the pre-release
`open-language-learning-platform-0.4.0-alpha.1`; both reference packs are
attached to normal releases under their pack tags, and `catalog/packs.json`
points at those asset URLs. The public path was proven from outside the build
machine: unauthenticated `GET` of the raw catalog returns 200,
`ja-jp-reference-0.4.0.lpk` downloaded over its public release URL hashes to
`f0aa971f…b713a5f` — identical to the catalog pin — and
`langpack install --store <empty-store>` accepted it
(`installed org.openlanguage.ja-jp.reference v0.4.0`). GitHub computes the same
`sha256:` digests for every uploaded asset.

**Published reference-pack provenance (2026-10-16).** Both packs are now published at
**0.4.1**, and both tags resolve to the single commit whose tree pins them
(`20f994df05478f92b9d2399bbf655066e21ffda6`):

| release tag | asset | bytes | sha256 | immutable |
| --- | --- | --- | --- | --- |
| `org.openlanguage.ja-jp.reference-0.4.3` | `ja-jp-reference-0.4.3.lpk` | 292,899,604 | `90e6ab7928134399766d6b3da4338b3d3a6f972bf5eecec45495fa333da6fc4e` | yes |
| `org.openlanguage.ru-ru.reference-0.4.3` | `ru-ru-reference-0.4.3.lpk` | 268,517,933 | `dbfb63c3afb8987ad625a9e40816bbf5bf0c0ac0df8012ab96e0429772ac6544` | yes |
| `org.openlanguage.ja-jp.reference-0.4.2` | `ja-jp-reference-0.4.2.lpk` | 318,724,406 | `b03cf88671d86de2c4ef481c07b16fcb2725f0dcd61a71df0e2182a63d764a81` | yes |
| `org.openlanguage.ru-ru.reference-0.4.2` | `ru-ru-reference-0.4.2.lpk` | 318,491,600 | `3b3dc25694b60f899f675982721df23b7c5bb7a3471f0457298ae0e1e38386d4` | yes |
| `org.openlanguage.ja-jp.reference-0.4.1` | `ja-jp-reference-0.4.1.lpk` | 318,722,747 | `e697ee92f6602c3373ebe5910f0dfbee8e50edcb3e9a25b2890efba5a5964690` | yes |
| `org.openlanguage.ru-ru.reference-0.4.1` | `ru-ru-reference-0.4.1.lpk` | 318,489,935 | `9eb074fa8d59f508108bc0fa8c698e1ddbd7458648ee2d829edeb36fbcfc1d7a` | yes |
| `org.openlanguage.ja-jp.reference-0.4.0` (`70ec6830611ef67a2e54b0305c09f38b58798de6`) | `ja-jp-reference-0.4.0.lpk` | 317,429,131 | `f0aa971f30ec88c0f09ca86085d04133616944d9fff6a75345bf31931b713a5f` | no |
| `org.openlanguage.ru-ru.reference-0.4.0` (same older commit) | `ru-ru-reference-0.4.0.lpk` | 316,616,342 | `899e0c67a71d165a706afd216817c53b9ee9a56d34a99f1197aeec29a8ea3e14` | no |

The 0.4.1 pair was published under the owner's queue decision **D2**, with the owner
explicitly delegating the tag-and-upload act itself; the command transcript, the round-trip
re-download, and the member-level accounting that shows the served bytes are exactly the
candidate built from that tree (5,864/5,864 ja members and 5,788/5,788 ru members identical by
size and content hash) are in `state/evidence/RC-0.4.1-2026-10-15/publication-2026-10-16.md`.
The 0.4.1 rows stay listed for the same reason the 0.4.0 rows do: an installed pack
store keeps the version it installed, so a 0.4.1 store's rollback target has to remain
fetchable. The 0.4.1 and 0.4.2 pairs are both immutable under the ruleset below; the two
0.4.0 rows predate it, so they remain mutable — the ruleset is what limits them now.

The 0.4.1 pair is also the first proven through the **client** transport rather than only the
CLI: the ignored live-proof test fetched both pinned archives, installed them into a fresh
store, and each receipt's `sha256` equalled the catalogue pin with `github.com` as the source
host (162 s, `state/evidence/RC-0.4.1-2026-10-15/publication-2026-10-16.md` §4). That test had
pinned literal `0.4.0` versions and now derives them from the shipped catalogue, so the
assertion follows a release instead of blocking one.

**Published reference-pack provenance (2026-10-18).** The corrected pair is live at
`0.4.2`: `org.openlanguage.ja-jp.reference-0.4.2` and
`org.openlanguage.ru-ru.reference-0.4.2` both resolve to commit
`fb6858d3e42f9325682c080186ad71177028f205`
(`state/evidence/RC-0.4.2-2026-10-18/upload-transcript.txt`, `state.txt`). The two
archives are ja-JP `ja-jp-reference-0.4.2.lpk` (318,724,406 bytes, sha256
`b03cf88671d86de2c4ef481c07b16fcb2725f0dcd61a71df0e2182a63d764a81`) and ru-RU
`ru-ru-reference-0.4.2.lpk` (318,491,600 bytes, sha256
`3b3dc25694b60f899f675982721df23b7c5bb7a3471f0457298ae0e1e38386d4`), and the
accounting against 0.4.1 is exact: 5,865 ja-JP members against 4,902 manifest rows
(delta 0), 5,789 ru-RU members against 4,856 rows (delta 0), 5,857 ja-JP and 5,779
ru-RU entries byte-identical to 0.4.1, and every other difference named in
`diff-041-to-042-ja-JP.txt` / `diff-041-to-042-ru-RU.txt` — including the re-baked
`то́тчас` clip (`media/ru.lex.narration.totchas.wav`: 80,684 B
`abefb6819fea…` → 76,844 B `b4b4e4902b35…`). The candidate was built twice from
`5a0d1f0` byte-identically (`…/REPRODUCIBILITY.txt`). Both releases read back
non-draft and non-prerelease, and GitHub's own computed `sha256:` digest for each asset
equals the catalogue pin (`…/upload-transcript.txt`).

**CI on `main` is green again (run `38935030658`, head `06effd0`, 2026-10-16).** `rust`,
`web`, `schemas`, `security`, `desktop-smoke` and both `platform-compile` legs finished
`success`; the only non-green row is `platform-bundles` = `skipped`, which
`.github/workflows/ci.yml:179` gates on `workflow_dispatch` — it was `skipped` on the earlier
failing push runs too, so nothing is hiding there. The two prior push runs (`38924884357`,
`38927443654`) failed on `rust` + `desktop-smoke` at `Restore reference-pack audio` with
`curl: (22) … 404 … org.openlanguage.ja-jp.reference-0.4.1/ja-jp-reference-0.4.1.lpk`: the
restore gate refusing an unpublished pin, exactly as designed. With the 0.4.1 pair live, the
ordering this section insists on — bake → publish → restore — is satisfied end to end.
The same gate re-broke the moment the manifests named 0.4.2 while the catalog still
pinned 0.4.1 — run `39155073665`, `rust` and `desktop-smoke`, by design — and the
published 0.4.2 pair satisfies it again
(`state/evidence/RC-0.4.2-2026-10-18/build-rc-0.4.2.sh:10-11`).

**Published reference-pack provenance (2026-11-09).** The certified pair is live at
`0.4.3`: `org.openlanguage.ja-jp.reference-0.4.3` and `org.openlanguage.ru-ru.reference-0.4.3`.
The candidate was built by `state/evidence/RC-0.4.3-2026-11-09/build-rc-0.4.3.sh` from the
tracked tree at `60b5779` (pack-version bump; the only tree delta at build time was the
build script itself, untracked until after the run — recorded `dirty_paths=1`); every gate
(validate, lint, test, audit-curriculum/lexicon/licenses/sources, build, inspect, install
round-trip) exited 0, with manifest-row/member delta 0 on both packs
(`…/SUMMARY.txt`). What 0.4.3 carries over the published 0.4.2 pair: the November certified
audio repair campaign — member accounting vs 0.4.2 shows 1,973 ja and 1,572 ru media members
with new bytes, exactly the re-baked/Piper-repaired/resynced clips recorded row-by-row in
`languages/*/media/manifest.jsonl` by `23871bf`, the `ja-b00..b10` best-of batches,
`6d22be4` (manifest resync from re-baked media) and `1d4d48f` (function-word clips), all
re-audited under gate v5 — plus the optional word-timing sidecar `media/words.jsonl`
(one new member per pack; ru 4,819 rows = 99.2% coverage, ja 2,729 rows = 55.6% with the
abstain ledger of `state/evidence/WORD-TIMING-002/` — abstained clips render plain by
contract) and the tracked scenario/content files (ja member total 5,865 → 5,876, ru 5,789 →
5,790; identical-by-hash members: 3,892 ja, 4,217 ru — full per-member lists in
`…/diff-042-to-043-*.txt`). Install round-trip proved the sidecar lands in the store
(`…/install-*.txt` second block; the first block of each file is a stale append from an
aborted PATH-less first launch and is superseded by the second). GitHub's computed
`sha256:` digest for each asset equals the local sha256 and the catalog pin; both releases
read back non-draft, non-prerelease, `isImmutable: true`
(`…/upload-transcript.txt`). The 0.4.2 pair stays published and immutable as the rollback
target for installed 0.4.2 stores.

**ru-RU 0.4.5 published 2026-11-20** (owner instruction 2026-11-20; archive refresh,
ru-only — the ja-JP 0.4.3 pin is unchanged). Built by `state/evidence/RC-0.4.5-2026-11-20/build-rc-0.4.5.sh`
from HEAD 369aaba (seven gates exit 0; archive 294,200,156 bytes, sha256
`735df7035cd27ec780945dd494a7a32bb8cae2a05799f2228bef64782c2f0bf5`; manifest rows 5,018 == media members
5,018 delta 0; `words.jsonl` sidecar member present; install round-trip verified;
accounting vs the published 0.4.3 members: +183 members — the 17-story STORY-AUTHOR-001 slate audio and
the voice-consistency rebake rows; see `diff-043-to-045-ru-RU.txt`). GitHub asset digest equals the
catalog pin (immutable release, non-draft, non-prerelease). Why: the previously pinned 0.4.4 archive was
built 2026-11-18 15:48 MST and predates the final five stories (committed 2026-11-19 01:44 MST, 108
audio-addressable items), so every CI audio-restore leg validated stale rows (`media_asset_missing`).
Lesson banked: a pack build must be followed by a content freeze for that release — 0.4.4 was current
for nine hours. The 0.4.4 and 0.4.3 ru archives stay published and immutable as rollback targets.

**ru-RU 0.4.6 published 2026-11-21** (RU-REPUBLISH-046-001; owner dogfood showed installed
packs still serving pre-fix letter drills — the pinned 0.4.5 archive predates the
letter=sound-unit model 294d649). Built by `state/evidence/RC-0.4.6-2026-11-21/build-rc-0.4.6.sh`
from HEAD 96367af (seven gates exit 0; archive 294,200,200 bytes, sha256
`ea643982c390ccb7a5d9b0de0f6662c5d263c2087e3ad71491d34b15f27771d9`; manifest rows 5,018 == media
members 5,018 delta 0; `words.jsonl` sidecar present; install round-trip verified). Accounting vs
published 0.4.5: 5,958/5,973 members byte-identical — zero audio drift; exactly 14 content members
changed (12 curriculum units, `language/orthography.yaml`, `orthography/cyrillic.jsonl`), matching the
letter-fix diff scope exactly. Zero-case-drill proof both directions from the REAL published archives
(`publish-0.4.6.txt`): the downloaded 0.4.5 archive's `cyrillic.jsonl` carries 66 drill-junk readings,
the downloaded 0.4.6 archive carries 0. GitHub asset digest equals the catalog pin; release non-draft,
non-prerelease, immutable. The 0.4.5/0.4.4/0.4.3 ru archives stay published as rollback targets;
the ja-JP 0.4.3 pin is unchanged.

**ja-JP 0.4.4 published 2026-11-21** (JA-REPUBLISH-044-001; the pinned 0.4.3 archive
(2026-11-09) predates the whole ja review campaign). Built by
`state/evidence/RC-0.4.4-2026-11-21/build-rc-0.4.4.sh` from HEAD 8e54d27 — in an isolated
detached worktree at HEAD (sibling lanes held WIP in `crates/langpack`; a release archive is
built and gated by HEAD code), with the gitignored `.wav` bytes hardlinked from the main tree.
Seven gates exit 0; archive 298,271,601 bytes, sha256
`637d94495eed1a543cd347a7f800c3ad85b5a37f301a741891f87555408ad7f1`; manifest rows 4,935 == media
members 4,935 delta 0; `words.jsonl` sidecar present; install round-trip verified and the
installed tree byte-equal to the repo pack files (988/988 content files md5-equal). Accounting
vs published 0.4.3 (`diff-043-to-044-ja-JP.txt`): 5,876 -> 5,925 members, 5,352 byte-identical,
49 added (24 new audio clips + 25 new content files: `reviews.jsonl`, B1/B2 journey and revision
units, register scenario, dated sentence shards), 0 removed, 524 changed-bytes — of which exactly
**280 media wavs**, equal to the 280 `media/manifest.jsonl` row changes (re-bakes) measured from
git between the 0.4.3 tag and HEAD. Shipped delta: 3,019 band-review records (384
changes-requested fixes), 68 rewritten sentence texts, 280 re-baked clips. Both-direction proof
from the REAL published archives (`publish-0.4.4.txt`): installed 0.4.3 carries all 68 old
sentence texts and none of the new; installed 0.4.4 carries all 68 new texts, 0 old, with 280
changed + 24 added manifest rows. GitHub asset digest equals the catalog pin; release non-draft,
non-prerelease, immutable. The ja-JP 0.4.3/0.4.2/0.4.1/0.4.0 archives stay published as rollback
targets; the ru-RU 0.4.6 pin is unchanged.

**ru-RU 0.4.7 published 2026-11-22** (RU-CONTENT-FREEZE-047-001; the pinned
0.4.6 archive predates the 14 `ru.lex.stories202611` drill audio rows landed by
RU-STORIES-MEDIA-001, which turned every CI `Restore reference-pack audio` leg
red — `fetch-pack-audio.sh` reports manifest rows the archive does not carry).
Built by `state/evidence/RC-0.4.7-2026-11-21/build-rc-0.4.7.sh` from HEAD
6f489d4 in an isolated detached worktree (sibling lanes held WIP; gitignored
`.wav` bytes hardlinked from the main tree). Seven gates exit 0; archive
293,645,025 bytes, sha256 `b2f564a8eb3b88f0632c4a3909468e12a8a539b31ddd9afe47bf1a883f6050f2`;
manifest rows 5,032 == media members 5,032 delta 0; `words.jsonl` sidecar
present; install round-trip verified — an independent re-check of the installed
store against the manifest: 5,032/5,032 rows sha-match, 0 mismatches (the first
block of `install-ru-RU.txt` is a stale append from an aborted first launch and
is superseded by the verified second block). Accounting vs published 0.4.6
(`diff-046-to-047-ru-RU.txt`): 5,973 -> 5,987 members, +14 added — exactly the
14 stories202611 drill wavs — 0 removed, 28 changed wavs: the 8 sentence
re-bakes for text/stress changed in c347aa2 (pack narrator qwen3/ono_anna;
cp.p37 returned from an off-voice piper row to the narrator) and the 20
pre-existing stories202611 drill clips failing gate v5 (Piper ladder first per
owner policy; fonar+foye via bake-bestof K=8), plus `media/manifest.jsonl` and
the post-0.4.6 tracked content files. Content freeze for this release recorded
in `state/notes/RU-CONTENT-FREEZE-047-001.md`. GitHub asset digest equals the
catalog pin; release non-draft, non-prerelease, immutable. The
0.4.6/0.4.5/0.4.4/0.4.3 ru archives stay published as rollback targets; the
ja-JP 0.4.4 pin is unchanged.

**ru-RU 0.4.8 published 2026-11-22** (RU-REPUBLISH-048-001; the 0.4.7 archive
was published 07:38, *before* the ORTHO-LETTER-UNITS-001 per-case orthography
entity guard merged 09:18 the same day — install validation of the pinned 0.4.7
archive fails with 66 `per_case_orthography_entity` errors, so every CI
`Restore reference-pack audio` leg was red against it and owner installs of the
pinned version would fail too). Built by
`state/evidence/RC-0.4.8-2026-11-22/build-rc-0.4.8.sh` from HEAD 62aa6f75 in an
isolated detached worktree (gitignored `.wav` bytes hardlinked from the main
tree). Seven gates exit 0; archive 293,649,417 bytes, sha256
`4d25115adec2938700c991edba3cfe6ec5aceca1d261b7d9d811d69d6b05c3fb`; manifest
rows 5,032 == media members 5,032 delta 0; `words.jsonl` sidecar present;
install round-trip verified — 5,032/5,032 installed rows sha-match the
manifest, 0 mismatches. Accounting vs published 0.4.7
(`diff-047-to-048-ru-RU.txt`): 5,987 -> 5,987 members — 5,825 byte-identical,
162 content files changed-bytes (curriculum goals/units and
`orthography/cyrillic.jsonl` — the entity-shape fix itself), **0 media wav
changes and 0 net added/removed members**: 0.4.8 audio is byte-identical to
0.4.7. Post-publish proof (`publish-proof.txt`): GitHub asset digest equals the
catalog pin, release non-draft, non-prerelease, immutable; and the CI-equivalent
`scripts/fetch-pack-audio.sh --pack-dir languages/ru-RU` against the *published*
0.4.8 archive is green (rows checked 5,032, failing 0). The 0.4.7 release stays
published with its body prepended "SUPERSEDED — failed install validation
(per-case orthography entities); use 0.4.8" — assets kept for auditability, not
deleted. The 0.4.7/0.4.6/0.4.5/0.4.4/0.4.3 ru archives stay published as
rollback targets; the ja-JP 0.4.4 pin is unchanged.

**ru-RU 0.5.6 published 2026-12-01** (RU-REPUBLISH-055-001, board t_b9628f10;
owner grant O-05 2026-12-01, recorded verbatim on the board card and in
`state/evidence/RC-0.5.6-2026-12-01/publish-summary.md`). The catalog was pinned
at 0.5.4 while `main` had moved to 0.5.5 (ee01f4b5 RU-ASR-REPAIR-001) and 0.5.6
(7d599bf3 RU-ASR-REPAIR-002), so every CI `Restore reference-pack audio` ru leg
was red on manifest-row/archive-hash drift. (docs honesty: the interim published
versions 0.4.9–0.5.4 were recorded in the `tasks/KANBAN.md` ledger rows with
evidence dirs, not as paragraphs here; this paragraph resumes the convention.)
Built by `state/evidence/RC-0.5.6-2026-12-01/build-rc-ru-0.5.6.sh` from HEAD
6c4e2f43 in an isolated detached worktree (gitignored `.wav` bytes hardlinked
from the main tree). Seven gates exit 0; archive 306,410,093 bytes, sha256
`73da897bd12a202d6321a831977588f16a3371aae5b26f9be2ce5d9af802a5cf`; manifest
rows 5,291 == media members 5,291 delta 0; `words.jsonl` sidecar present;
install round-trip verified — 5,291/5,291 installed rows sha-match the manifest,
0 mismatches. Accounting vs published 0.5.4 (`diff-054-to-0.5.6-ru-RU.txt`,
re-run of the accounting block by `repair-accounting.py` after a baseline
filename slip): 5,987 → 6,248 members, 5,930 byte-identical, 57 paths
changed-bytes, 261 net added, 0 net removed — fully attributed: 30 changed wavs
(`ee01f4b5` cp.p18/p20/p21 + `9be22007` FIX-M3-CONTENT-RU-002 25 stress
re-bakes + `7d599bf3` RU-ASR-REPAIR-002 u247/podarok), 261 new wavs + 2 new
supply shards (`c806b37f` + `edb6f9e0` CONTENT-SUPPLY-RU-001), 25 curriculum
lexicon/unit/scenario files (`9be22007`/`c806b37f`), `media/manifest.jsonl`,
`media/labels.jsonl`, `media/words.jsonl` (`6f18d54d` karaoke-span repair),
`licenses.jsonl` (`d8f94d9f` voice licenses), `manifest.yaml` (0.5.4 → 0.5.6).
`ee01f4b5` repaired-row spot check against the INSTALLED archive: VERIFIED (all
three ids CHANGED vs the published 0.5.4 bytes; `repaired-rows-spotcheck.txt`).
Post-publish proof (`publish-redownload.txt`): GitHub asset digest equals the
local sha and the catalog pin, release non-draft, non-prerelease,
`isImmutable: true`, tag `org.openlanguage.ru-ru.reference-0.5.6` on remote main
head 6c4e2f43, public re-download byte-identical; and the CI-equivalent
`scripts/fetch-pack-audio.sh --pack-dir languages/ru-RU` against the *published*
0.5.6 archive is green (`publish-fetch-proof.txt`). The 0.5.5 archive built at
a2e7bca8 on 2026-11-30 was NEVER published — the scope reconcile in the grant
comment superseded it before publish. The 0.5.4/0.5.3/0.5.2 ru archives stay
published as rollback targets; the ja-JP 0.4.7 pin is unchanged (its 0.4.13
republish is owned by board t_42794c24).

**ru-RU 0.5.7 published 2026-12-16** (RU-REPUBLISH-057-001, board t_55446456;
owner grant 2026-12-16 21:24 MST "Yeah go ahead and publish.", recorded
verbatim on the board card and in
`state/evidence/RU-REPUBLISH-057-001/publish.log`). Payload over 0.5.6
(tag 6c4e2f43): 22 ru content commits — the RU-002/RU-003/RU-004 rolling
supply batches (422 sup2/sup3 wavs + 177 sup4), the sup5 open-class lexeme
batch 1 (19), slomat/ustat drill rows, the M12 defect rows, the p34 native
phrase rewrite + p36/p34 canary re-takes, the homograph POS adjudication
re-bakes, and the стои́т→сто́ит stress fix; member accounting 6248 → 6876
(621 truly new wavs, 11 re-baked wavs each with its manifest row rewritten
tag..HEAD, 0 removed). RC battery
`state/evidence/RC-0.5.7-2026-12-16/SUMMARY.txt`: 7 gates exit=0; archive
338,473,380 bytes sha256 `5feb5e4e83092fc7400aef79d8f8c9495e47cfcda50be07e7956609d8947ed79`;
media 5912 == manifest rows 5912; install round-trip 5912/5912 with 0
mismatches; `scripts/fetch-pack-audio.sh --pack-dir languages/ru-RU` against
the built archive exit=0; trv03.04 spot check and the 21/21 flagged-id carry
VERIFIED. Publish read-back: release_id 485841257, draft=false,
prerelease=false, tag landed on pushed main 1ac14100; GitHub digest ==
local == public download-back byte-identical. The catalog pin was re-set
from the PUBLISHED asset (4-line surgical repin; ja-JP entry untouched), and
0.5.6 was marked SUPERSEDED via release-body edit — kept published as the
rollback target. Desktop dev-pack install tests: 83 + 1 passed, 0 failed.

**ru-RU 0.5.8 published 2026-12-24** (REPUBLISH-RU-058-001, board t_6122ef3b; owner grant
O-05 recorded verbatim on the board card — "Publish it."). Republished because the 0.5.7
archive (cut 2026-12-17T04:27:29Z, tag 1ac14100) predates the December-22 supply batch 5 +
est split (`23020cef`, `f53a0903`) — 176 tracked manifest rows whose wavs the archive
physically lacked, so every CI `Restore reference-pack audio` leg failed with
`176 manifest row(s) could not be restored from ru-ru-reference-0.5.7.lpk` once the
stale-tree cache was scoped (`64890502`, FIX-CI-LEG-RED-A35A50A1-001). The archive was
REBUILT from post-drop public main (main `1a3b0c78`, after the EAR-ROUND-RU-LOMOTA-001
native-ear-BAD drop of `ru.lex.sup6.wb01.lomota`), so 0.5.8 carries the batch audio
WITHOUT the rejected clip. Battery `state/evidence/RC-0.5.8-2026-12-24/` (unit
lts-rc-ru058r2): all gates exit=0; install round-trip 6087 rows / 0 mismatches and
DROP_ABSENT VERIFIED per `member-change-attribution.txt` (dropped id in neither manifest,
store, nor archive). Release org.openlanguage.ru-ru.reference-0.5.8 (tag 174b420a):
draft=false, prerelease=false, isImmutable=true; asset ru-ru-reference-0.5.8.lpk
347,564,947 B sha256 `346bb373a0e6b4810fa9e3e3f63ec8b0d2e291091c0c56b49b8de88dbb3d7288`
— GitHub asset digest == the catalog pin (re-read live via gh 2026-12-24). Catalog repin
`bc031df8` surgical 4-line (sha256 / size_bytes / url / version → 0.5.8; ja-JP entry
byte-identical). CI arbiter run 51726440726 (pin push): ru restore green in all 6 jobs
(`summary languages/ru-RU: rows checked=6087 files valid=6087 rows failing=0`),
rust-test x4 + rust-conformance GREEN; desktop-smoke went green only after the audio-free
Kanji-walkthrough fix FIX-SMOKE-KANJI-WALKTHROUGH-001 (board t_65a06500) — run
51734416058 (headSha 18da5f2c) `SMOKE OK (13 routes walked)` with markers
`hub-absent:Kanji` + `kanji-both-arms:loop=drill,switch=abstain`, zero `walkthrough-error`.
The dead run-1 archive (sha 5086d73b, contained the dropped word) was never uploaded and
deleted; the 0.5.7 archive stays published as the rollback target.

**ja-JP 0.4.13 published 2026-12-01** (JA-REPUBLISH-013-001, board t_42794c24;
owner grant 2026-12-01 "Publish both now", recorded verbatim on the board card
and in `state/evidence/RC-0.4.13-2026-12-01/publish-summary.md`). The catalog
was pinned at 0.4.7 while `main` had moved through 0.4.8–0.4.12 to 0.4.13
(FIX-M5/JA-INTONATION/FIX-M6/FIX-M8/FIX-M7 defect lanes +
CONTENT-SUPPLY-JA-001), so every CI `Restore reference-pack audio` ja leg was
red on manifest-row/archive drift since cc653380. (docs honesty: the interim
version bumps 0.4.8–0.4.12 were never published as separate archives — 0.4.13
is the first archive since 0.4.7 and carries the whole chain.) Built by
`state/evidence/RC-0.4.13-2026-12-01/build-rc-ja-0.4.13.sh` from HEAD 7d9e1ab6
in an isolated detached worktree (gitignored `.wav` bytes hardlinked from the
main tree). Seven gates + ladder-reachability guard exit 0; archive 334,124,249
bytes, sha256 `a0f40d9a74cc2931fd7e7c60cc77448322106d232d9e13db6d987755e21764e3`;
manifest rows 5,350 == media members 5,350 delta 0; `words.jsonl` sidecar
present; install round-trip verified — 5,350/5,350 installed rows sha-match the
manifest, 0 mismatches. Accounting vs published 0.4.7
(`diff-047-to-0.4.13-ja-JP.txt`; added/removed/changed counted by path-set
semantics because the raw comm blocks double-list changed paths): 5,925 → 6,342
members, 5,858 byte-identical, 426 paths added — 418 supply-clip wavs (233
`ja.lex.supply.*` + 185 `ja.sent.a2sup.*`, `17ef6ee4` baked + ASR-gated) + 2
supply shards (`a36acd44`) + 6 re-anchored replacement drill wavs, 58 paths
changed-bytes — 23 re-baked/repair wavs + `media/manifest.jsonl` +
`media/words.jsonl` + `curriculum/goals.yaml` (`27d91274` ladder softening) +
19 curriculum units + 9 lexicon shards + 2 sentence shards + `reviews.jsonl` +
`manifest.yaml` (0.4.10 → 0.4.13 bump chain), 9 paths removed — retired lexicon
wavs whose ids were re-anchored by the defect/supply lanes. Spot checks vs the
INSTALLED archive (`supply-and-ladder-spotcheck.txt`): supply-row spot check
VERIFIED (all 234 `ja.lex.supply.*` rows sha-match; note the board card named
`ja.lex.supply.a2-sport.ekdek` — a typo, the real id is `…a2-sport.ekiden`);
ladder-softening check VERIFIED against the archive's `curriculum/goals.yaml`
(zero same-band goal→goal hard recall-meaning edges, 3 cross-band
comprehension-listening anchors + 2 cross-band recall hard gates remain) — the
first run of that check FAILed on a checker-expectation error and the corrected
RERUN block is labeled in-file. Post-publish proof (`publish-redownload.txt`):
GitHub asset digest equals the local sha and the catalog pin, release non-draft,
non-prerelease, `isImmutable: true`, tag `org.openlanguage.ja-jp.reference-0.4.13`
on remote main head 7d9e1ab6, public re-download byte-identical; the
CI-equivalent `scripts/fetch-pack-audio.sh --pack-dir languages/ja-JP` against
the *published* 0.4.13 archive is green (`publish-fetch-proof.txt`). The
superseded ja 0.4.10 archive built at a2e7bca8 on 2026-11-30 was NEVER
published. The 0.4.7/0.4.6/0.4.4 ja archives stay published as rollback
targets; the ru-RU 0.5.6 pin is untouched by this publish.

**Licensing paper corrected after publication.** The published ja-JP 0.4.0
archive carries three `licenses.jsonl` records. The tree now carries five: the
baked-audio record was corrected to name the Qwen3-TTS bake engine (ADR-0023; the
record still said kokoro/sherpa-onnx), and two `derived-from-source` records at
**CC-BY-SA-4.0** were added for the dictionary-sourced lexicon and kanji layers
with the EDRDG attribution — the pack README had asserted a dictionary-data record
that did not exist. So the downloadable 0.4.0 archive predates that correction and
understates a ShareAlike obligation; it should be republished as 0.4.1. The
paired **pack-level** decision (O-01(a)) was settled by the owner on 2026-10-13:
`languages/ja-JP/manifest.yaml` now declares **CC-BY-SA-4.0**, because its
lexicon and kanji layers descend from the EDRDG JMDict dictionary. The gap is now
checked rather than asserted: `audit-licenses` compares a declared licence with
the licences of the sources it derives from (ADR-0028) and reported this
mismatch at `info` severity on every run until the declaration was fixed.

### Immutability of published artifacts (measured 2026-10-15; **applied 2026-10-16**)

The catalog pins each archive by `sha256`, and installation re-verifies every member
digest (`crates/langpack/src/archive.rs:287`) — so a swapped asset **fails closed**. That
is detection on the consumer side, not prevention on the hosting side. Measured on this
repository: **zero rulesets**, **7 releases all `immutable: false`**, `main` "protected"
only by an effectively empty branch rule, and
`GET /repos/Berzerker5653/open-language-learning/immutable-releases` → `200
{"enabled":false,"enforced_by_owner":false}`. Today nothing blocks force-pushing a release
tag onto another commit, deleting and recreating it, `DELETE`-ing an asset and re-uploading
a different file under the same name (new asset id, new digest), or re-pointing a release
with `PATCH tag_name`.

Sequencing fact, because it is easy to get backwards: GitHub **immutable releases** lock the
Git tag *and* the assets and emit a release attestation, but apply only to **future**
releases — enabling them after an upload leaves that release mutable, and no republish
workflow is documented. A **tag ruleset** is what covers tags that already exist. Push
rulesets are irrelevant here (Team-plan, private/internal-only, and content-scoped) and
legacy tag-protection rules are GHES-only and deprecated.

**Applied 2026-10-16 under queue decision D3 ("enable both").** `immutable-releases` now reads
`{"enabled":true,"enforced_by_owner":false}`, and the `release-tags` ruleset (id 25246378,
`target: tag`, `enforcement: active`, `include: ["~ALL"]`, rules `update` + `deletion`) blocks
re-pointing or deleting any tag — the API rejects `ref_name` patterns for `target: tag`, so the
coverage is deliberately every tag rather than a pack-tag prefix. The 0.4.1 pair is the first
release under both mechanisms and reads back `isImmutable: true`. The seven older releases stay
editable as the sequencing paragraph predicted, which is why the ruleset was enabled first: it
is the only thing that constrains their tags. Applying this was a repository-settings write and
the owner performed/authorized it; read-back evidence: `state/evidence/O-08-2026-10-16/applied.md`.

## Authentic updates and interrupted downloads

Application updates use authenticated signed metadata/artifacts when that update channel exists; checksum-only metadata obtained from the same untrusted location is not publisher authentication. Trusted pack/model catalogs bind source URL, version, license/terms, size and digest to an authenticated catalog record. Third-party unsigned packs remain explicitly lower trust. Signature indicates publisher/integrity, not linguistic correctness.

Downloads stage to temporary storage, enforce length/hash limits, resume safely, support cancel, and activate atomically only after validation. Interrupted/disk-full/invalid-signature downloads keep the last working version. Keys live outside source/pack files; document rotation and recovery. Release-mode artifacts contain no debug driver or elevated test hooks. See the [Tauri updater reference](https://v2.tauri.app/plugin/updater/) when that provider is chosen.
