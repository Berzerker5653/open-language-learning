# REVIEW-MACOS-MIC-PLIST-001 — two-axis review verdicts

Board card: t_e032bdb3 · Reviewer: hermes-default (ai-assisted) · Date: 2026-12-14
Target: code `2c4e63c2` ("fix(desktop): macOS bundle carries NSMicrophoneUsageDescription and a 12.0 floor (MACOS-MIC-PLIST-001)") + ledger `93d2bdd2` ("ledger(MACOS-MIC-PLIST-001): close with evidence for code 2c4e63c2")
Contract source: `tasks/ROADMAP.yaml` card MACOS-MIC-PLIST-001 (acceptance bullets), not prose.
Independent re-verification battery: `state/evidence/REVIEW-MACOS-MIC-PLIST-001/verify.log` @ HEAD `351bc72c`.

**Outcome: approved-with-notes** (axis A SPEC PASS, axis B STANDARDS PASS; two non-blocking hygiene notes, no FIX card required).

---

## Axis A — SPEC: PASS

The diff is exactly the two changes the card asked for, nothing else, nothing missing.

**A1. Info.plist with the single mic key — PASS.**
Diff adds `apps/desktop/src-tauri/Info.plist` (new file, 22 lines: XML header, explanatory comment block, one dict entry):

    +  <key>NSMicrophoneUsageDescription</key>
    +  <string>Your microphone is used when you practice speaking.</string>

Acceptance bullet: "Info.plist adds the NSMicrophoneUsageDescription key with a plain learner-facing sentence and nothing else (tauri-build auto-merges it with the default plist)".
- plistlib exact-dict equality re-run at review time: file parses to exactly `{'NSMicrophoneUsageDescription': 'Your microphone is used when you practice speaking.'}` — "nothing else" holds mechanically (verify.log).
- "Plain learner-facing sentence": passes, and the lane ran `tools/audit_learner_copy.py` (findings: 0, gates.log).
- The comment block explicitly warns "this file carries ONLY the key the default plist lacks — do not re-author bundle identity here" — correct posture for a delta-merged plist.

**A2. bundle.macOS.minimumSystemVersion 12.0 — PASS.**
Diff hunk in `apps/desktop/src-tauri/tauri.conf.json`:

    +    "macOS": {
    +      "minimumSystemVersion": "12.0"
         }

Only that block was added (the `deb.depends` hunk context is unchanged). Current tree state re-read: `bundle.macOS == {"minimumSystemVersion": "12.0"}`; `bundle.targets` and `bundle.active` untouched — no version-string drift, no bundle-target drift.

**A3. No entitlements, no Windows/NSIS ride-along — PASS.**
`git show --stat 2c4e63c2` = exactly 2 files, 25 insertions: Info.plist + tauri.conf.json. No entitlements file added; `bundle.windows` / NSIS / deb blocks byte-identical. Key name `minimumSystemVersion` is exactly the camelCase form accepted by `MacConfig` (`tauri-utils-2.10.1/src/config.rs:615` `#[serde(rename_all = "camelCase", deny_unknown_fields)]`, re-read at review) — the lane's negative control (gates.log) proves the parse is real.

**A4. Lane gates green and logged — PASS.**
`state/evidence/MACOS-MIC-PLIST-001/gates.log` contains fmt / check --all-targets (forced tauri-build re-run + negative control exit 101) / clippy -D warnings / plistlib / learner-copy, with tsc/vitest explicitly stated N/A (no FE files). Independently re-run by this review at HEAD `351bc72c` in the main tree (tracked tree was clean): fmt exit 0, `touch build.rs` + `cargo check -p lts-desktop --all-targets` exit 0 with the build script re-executed (so `Config::parse` definitively ran on the shipped tauri.conf.json), `cargo clippy -p lts-desktop --all-targets -- -D warnings` exit 0, plistlib exact-equality OK. See verify.log.

**A5. Deferred .app proof — PASS as contracted.**
Acceptance bullet 5 asks exactly for "the merged key inside the built .app is deferred evidence named in the notes - final proof is the platform-bundles Info.plist, owner-inspectable". Notes record the deferred leg with the CI path (`.github/workflows/ci.yml:288` `platform-bundles`, macos-latest leg — both confirmed present at review) and the exact keys to check. gates.log states "honestly deferred, not passed". Correct honesty posture for a Linux box.

**Premise independently verified at `2c4e63c2^`:**
- `git show 2c4e63c2^:apps/desktop/src-tauri/Info.plist` → "exists on disk, but not in 2c4e63c2^" (file absent at base).
- base `bundle` keys = `[active, icon, linux, targets]`, `bundle.macOS` = None.
- `git grep NSMicrophone` over the base code tree → no hits ("no NSMicrophoneUsageDescription anywhere" holds).
- In-app WebKit handler premise holds: `lib.rs` `on_permission_request` → `PermissionKind::Microphone => Allow` (now at `lib.rs:13219-13220`).
- Mic path is audio-only: `capture.ts openMicrophone` calls `getUserMedia({ audio: ... })` with no video track → no NSCameraUsageDescription omission. Non-sandboxed default bundle (no `entitlements`/App Sandbox) → no `com.apple.security.device.audio-input` entitlement needed. **No key the mic path actually needs is missing.**

**Wiring into the bundle target (plist not orphaned) — verified mechanically as far as a Linux box can:**
- `tauri-utils-2.10.1/src/config.rs:667` (re-read): "Note that Tauri also looks for a `Info.plist` file in the same directory as the Tauri configuration file." (doc of `info_plist`, field at :669 — deliberately unset, beside-file lookup used).
- `tauri-build-2.7.1/src/codegen/context.rs:122-127` (re-read): under `#[cfg(target_os = "macos")]`, `config_parent.join("Info.plist")` is `cargo:rerun-if-changed` watched when it exists — the beside-config file is the recognized build input.
- tauri-bundler (the component that performs the actual key merge into `Contents/Info.plist`) is not vendored/available on this box, so the .app-level merge remains the contract's deferred CI leg — consistent, not a defect.

**Out-of-scope additions:** none. The only behavior change is the intended macOS floor raise (10.13 default → 12.0), which is the card's own second bullet ("replacing the silent 10.13 default"; default existence confirmed at `config.rs:694-696` `fn macos_minimum_system_version() { Some("10.13".into()) }`, and doc :637 confirms mapping to `LSMinimumSystemVersion`/`MACOSX_DEPLOYMENT_TARGET`, ignored in `tauri dev`).

---

## Axis B — STANDARDS: PASS (two notes)

**B1. Commit shape / pairing — PASS.**
- Code commit `fix(desktop): macOS bundle carries NSMicrophoneUsageDescription and a 12.0 floor (MACOS-MIC-PLIST-001)` — conventional `fix(desktop):` scope + card id tagged, matching sibling precedent `7a182754 fix(desktop): data_dir() ... (DATA-DIR-WIN-001)`.
- Ledger commit `ledger(MACOS-MIC-PLIST-001): close with evidence for code 2c4e63c2` — matches the `ledger(<CARD>):` convention; cites the code sha; `git rev-parse 93d2bdd2^` == `2c4e63c2` (consecutive, correct order); both `merge-base --is-ancestor HEAD` OK; zero file overlap between the two commits (code commit touches only product files, ledger commit only state/tasks files).

**B2. Ledger hygiene — PASS.**
- ROADMAP: surgical insertion immediately before `execution_scope:`, quoted plain scalars, `required_for_desktop_1_0: false` AND matching `execution_scope.optional_tasks` entry (validator rule satisfied); `read_first` entries both exist as files (`state/notes/MACOS-MIC-PLIST-001.md`, `apps/desktop/src/capture.ts`); yaml.safe_load re-parsed clean at review (fields complete: id/milestone M12/priority P1/title/dependencies []/read_first/acceptance×5/required flag).
- task-state: status `done`, attempts 1, top-level and entry `updated` are ISO dates, `active_task: null`, evidence = two paths that both EXIST and are tracked (`git ls-files` confirms `state/notes/MACOS-MIC-PLIST-001.md`, `state/evidence/MACOS-MIC-PLIST-001/gates.log`).
- `python3 tools/validate_handoff.py --require-explicit-ledger-records` re-run at review HEAD: **PASSED** (the lone WARN, `optional task STORY-LISTEN-001 has no explicit ledger record`, is pre-existing and unrelated to this lane).
- KANBAN.md got its row in the ledger commit (placement convention OK).
- gates.log is a full-output record with a controller summary section; no test/gate file was touched anywhere in the lane (diff confirms).

**B3. Stale-pin sweep (the "re-pinned contract leaves the OLD pin lying" check) — PASS, nothing to re-pin.**
Repo-wide grep (excluding .git/target/node_modules/dist/.venv) for `10.13|minimumSystemVersion|NSMicrophoneUsageDescription|LSMinimumSystemVersion|Info.plist` finds ONLY the lane's own new files plus third-party noise (venv, pnpm-lock). No test, snapshot, or script asserts the old bundle posture (10.13 floor or absence of `bundle.macOS`), and no test reads bundle config (the only `tauri.conf` consumers are `launch-preview.sh` reading `build.devUrl`, and sidecar-staging scripts that deliberately keep the base config payload-free — neither asserts bundle posture). No pin existed for the old values, so none was left lying; no new pin was required or added.

**B4. Notes/evidence consistency — PASS.**
`state/notes/MACOS-MIC-PLIST-001.md` states the shipped key/value byte-identical to the plist and 12.0 identical to the conf. Every vendored citation was independently re-read at review and is accurate: `config.rs:615` serde attrs; `:637` "Defaults to `10.13`"; `:665-669` auto-merge doc + field; `:694-696` the 10.13 default fn; `context.rs:122-127` macos-cfg plist watch; wry 0.57 macos-12 machinery (`build.rs` emits `macos_12_unavailable` when target macOS < 12; `src/wkwebview/class/wry_web_view_ui_delegate.rs:129-130` gates `webView:requestMediaCapturePermissionForOrigin:...` on `#[cfg(not(macos_12_unavailable))]`). Cargo.lock pins match cited versions (tauri-utils 2.10.1, tauri-build 2.7.1, tauri 2.12.1, wry 0.57.0).

---

## Notes (non-blocking, no FIX card — one-line ledger chores)

- **NOTE-1 (KANBAN.md row wording):** the closing ledger commit wrote the row as "**MACOS-MIC-PLIST-001 ACTIVE (board `t_c2e86c30`, in flight 2026-12-13)**" while its own commit message says "now-row for the card, closed at this commit"; the sibling precedent `cd2860e4` (DATA-DIR-WIN-001) worded its row "**DATA-DIR-WIN-001 DONE (code `7a182754`, ...)**" at close. Suggested one-line reword for the next ledger touch/planner reconcile: replace "ACTIVE (board `t_c2e86c30`, in flight 2026-12-13)" → "DONE (code `2c4e63c2`, ledger `93d2bdd2`, board `t_c2e86c30`, 2026-12-13)". Cosmetic only; roadmap/task-state are authoritative and already say done.
- **NOTE-2 (stale line pointer):** notes + KANBAN.md cite `lib.rs:13170` for the `on_permission_request` handler; at review HEAD the handler is at `lib.rs:13219-13220` (symbol correct, pointer drifted 49 lines from same-day code growth). Fix with NOTE-1's chore or drop the bare line number.

No defects of substance → no FIX card opened. Deferred .app proof stays as contracted (platform-bundles `workflow_dispatch`, owner-inspectable).
