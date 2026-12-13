# MACOS-MIC-PLIST-001 — macOS mic usage string + OS floor

Board: t_c2e86c30 · Card-first 2026-12-13 (worker run; code committed under this card)
Research: `/home/hunter/brain/research/lts-plat001-macos-windows-runtime-parity.md` (2026-12-13, macOS findings 1–3)
Parent epic: PLAT-001 (Windows/macOS desktop parity)

## Why

Every speech feature on macOS is `getUserMedia` in the WKWebView
(`apps/desktop/src/capture.ts:44,51`). The app-side permission handler is
already correct — `lib.rs:13170` `.on_permission_request(...)` allows
`PermissionKind::Microphone`, and wry 0.57 implements the macOS 12+
`WKUIDelegate.requestMediaCapturePermissionForOrigin` delegate. But macOS has
a SECOND permission layer below WebKit: the system TCC layer, which refuses
microphone access for any bundle whose `Info.plist` lacks
`NSMicrophoneUsageDescription`. No such key exists anywhere in this repo
(`apps/desktop/src-tauri/Info.plist` did not exist; `bundle.macOS` was unset),
so the first `getUserMedia` on a packaged macOS build fails regardless of the
correct in-app handler. A single plist file is the whole fix.

## Exact shipped values

1. `apps/desktop/src-tauri/Info.plist` (new file):
   - Key `NSMicrophoneUsageDescription` (String) =
     `Your microphone is used when you practice speaking.`
   - Nothing else — tauri's generated default Info.plist is the base; this file
     is merged INTO it, so only the delta key is authored here.
2. `apps/desktop/src-tauri/tauri.conf.json`:
   `bundle.macOS.minimumSystemVersion = "12.0"` (was unset → the tauri default
   `"10.13"` shipped, which silently promises a macOS version where
   WKWebView `getUserMedia` cannot exist — see citations).
3. No entitlements file: the default tauri bundle is not sandboxed
   (`bundle.macOS.entitlements` unset), so TCC needs only the usage string.
4. Windows/NSIS config untouched (the WebView2 permission path needs no plist).

## Mechanism citations (vendored sources = ground truth on this box)

- **Auto-merge of a plist beside the config** — `tauri-utils-2.10.1/src/config.rs:665-668`
  (the `MacConfig::info_plist` doc): “Path to a Info.plist file to merge with
  the default Info.plist. **Note that Tauri also looks for a `Info.plist` file
  in the same directory as the Tauri configuration file.**” The field itself is
  `config.rs:669` (`info_plist: Option<PathBuf>`); we deliberately do NOT set
  it — the beside-the-config lookup is what ships this key.
- **Build-script recognition** — `tauri-build-2.7.1/src/codegen/context.rs:122-127`:
  under `#[cfg(target_os = "macos")]`, `config_parent.join("Info.plist")` is
  watched (`cargo:rerun-if-changed`) when it exists — i.e. the file next to
  `tauri.conf.json` is the recognized input. The actual key merge into
  `Contents/Info.plist` happens in tauri-bundler's macOS bundle step
  (pulled by the tauri CLI at build time; not vendored on this Linux box).
- **The 10.13 default is real** — `tauri-utils-2.10.1/src/config.rs:694-696`:
  `fn macos_minimum_system_version() -> Option<String> { Some("10.13".into()) }`;
  the field doc (`config.rs:640-649`) says it translates to
  `LSMinimumSystemVersion` in the bundle Info.plist and
  `MACOSX_DEPLOYMENT_TARGET`, and is ignored in `tauri dev`.
- **camelCase config keys** — `MacConfig` is `#[serde(rename_all = "camelCase",
  deny_unknown_fields)]` (`config.rs:615-616`), so the JSON key is exactly
  `minimumSystemVersion`.
- **macOS 12 hard floor** — Apple `requestMediaCapturePermissionForOrigin` is
  `WK_API_AVAILABLE(macos(12.0))`; wry 0.57 gates the same delegate on a
  macos-12 cfg (`wry-0.57.0/build.rs`, per the research doc). Below 12 the mic
  cannot work; with `minimumSystemVersion = "12.0"` LaunchServices refuses the
  app with a clear message instead.

## Acceptance / evidence map

- [x] `cargo check -p lts-desktop --all-targets` green (log:
      `state/evidence/MACOS-MIC-PLIST-001/gates.log`).
- [x] LANE gates: `cargo fmt --all --check`, `cargo clippy -p lts-desktop
      --all-targets -- -D warnings`. No frontend files touched → tsc/vitest
      not applicable (logged as such).
- [x] This notes file records the exact key/value + mechanism citations.
- [ ] **Deferred final proof (owner-inspectable, platform CI only):** the
      merged key inside the built app — on the next `workflow_dispatch`
      `platform-bundles` run (`.github/workflows/ci.yml:288`, macos-latest
      leg runs `pnpm tauri build`), check
      `apps/desktop/src-tauri/target/release/bundle/macos/<App>.app/Contents/Info.plist`
      (or `plutil -p` / `codesign --display --entitlements -` on the DMG copy)
      for `NSMicrophoneUsageDescription = Your microphone is used when you
      practice speaking.` and `LSMinimumSystemVersion = 12.0`. This box is
      Linux — the bundle step is macOS-only, so this leg cannot run here; it
      is honest deferred evidence, not a pass.

## Burst rules for sibling lanes

Nothing here overlaps pack data, the FE tree, or `lib.rs`. If you see
`apps/desktop/src-tauri/Info.plist` dirty: it belongs to this card until its
ledger commit lands.
