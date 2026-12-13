# DATA-DIR-WIN-001 — per-platform profile-data directory

Board `t_4fc53fdb`. Code commit `7a182754`. Origin: top finding of the PLAT-001
macOS/Windows runtime-parity research (`/home/hunter/brain/research/lts-plat001-macos-windows-runtime-parity.md`).

## Bug

`data_dir()` (apps/desktop/src-tauri/src/lib.rs) hardcoded `$HOME/.local/share/openlang`
with an unguarded cwd fallback. Windows does not set `HOME`, so every desktop write
went to the current working directory: under `Program Files` the write is denied and
onboarding stalls; elsewhere profile data (`profiles.db`, pack installs) scattered
silently per launch location. A Git Bash/MSYS `HOME` made it worse in a different way:
a native Windows app honored a POSIX-style home.

## Shipped contract (resolve_data_dir, lib.rs)

Pure resolver `resolve_data_dir(os: &str, env: impl Fn(&str) -> Option<OsString>)`,
driven in production by `std::env::consts::OS` + a `std::env::var_os` wrapper closure
(the wrapper is load-bearing: a bare fn item fails the higher-ranked lifetime bound).
`data_dir()` keeps `create_dir_all` unchanged.

### Platform paths (record for the docs/13 platform addendum follow-up)

| platform | profile-data directory |
| --- | --- |
| Linux (and unknown os) | `$HOME/.local/share/openlang` — **byte-identical to the pre-card path; no migration, packaged dogfood profiles stay put** |
| macOS | `~/Library/Application Support/org.openlanguage.app` |
| Windows | `%APPDATA%\org.openlanguage.app`, falling back to `%LOCALAPPDATA%\org.openlanguage.app`, then `%USERPROFILE%\AppData\Roaming\org.openlanguage.app` |

- **Override:** `LTS_DATA_DIR` wins verbatim on every platform (serve mode pins it).
- Windows env lookup is case-insensitive at the OS level (`std::env::var_os`), which
  is the only host the windows branch runs on; the resolver matches standard spellings.
- All-Windows-vars-missing stays cwd-relative — unreachable in a real session
  (winlogon always provides `USERPROFILE`).
- HOME is never consulted on windows.
- One subtle ride-along: `HOME`/`LTS_DATA_DIR` are read with `var_os` (was `var`).
  Resolved paths are identical for UTF-8 values; the change only removes a needless
  cwd fallback on non-UTF-8 paths.

## Acceptance evidence

- Red-first: the 7 unit tests were run against the tree WITHOUT the resolver first
  (8 compile errors: 7x `E0425 cannot find function resolve_data_dir` + 1x `E0621` test-helper lifetime; exit 101) — logged in
  `state/evidence/DATA-DIR-WIN-001/gates.log`.
- Full package lib suite: 278 passed / 0 failed / 2 ignored.
- grep proof: `apps/desktop/src-tauri/src/lib.rs` holds the repo's only `fn data_dir`
  definition; `crates/` defines none — serve mode reuses this one.
- `state/notes/DATA-DIR-WIN-001.md` (this file) records the three platform paths
  above for the docs/13 platform addendum.

## Follow-up (for the planner / docs lane)

docs/13 platform addendum: add the three platform paths + the `LTS_DATA_DIR`
override row from the table above to the platform-support appendix. No code
dependency on this card's commit beyond the paths being final.
