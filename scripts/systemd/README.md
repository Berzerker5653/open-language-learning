# Preview auto-update (user-level)

`scripts/update-preview.sh` fast-forwards `main` (pulls from the first
configured remote when one exists), rebuilds the debug binary only when
HEAD changed, and restarts a running preview. It refuses to pull over
uncommitted changes and never merges non-fast-forward moves.

Install the timer (per user):

    cp scripts/systemd/lts-preview-update.{service,timer} ~/.config/systemd/user/
    systemctl --user daemon-reload
    systemctl --user enable --now lts-preview-update.timer

Runs every 15 minutes; `Persistent=true` catches up after boot gaps.
Override the tracked branch with `LTS_PREVIEW_BRANCH` in the unit.

The unit assumes the checkout lives at `~/game-dev/LTS` (`%h` specifier). For
any other path, override rather than editing the copy: `systemctl --user edit
lts-preview-update.service`, then set `WorkingDirectory` and `ExecStart`.
`update-preview.sh` pulls from the first configured remote, so a fork of a
public repo needs `LTS_PREVIEW_BRANCH` (or its own remote) to be meaningful.

# Capture-harness tripwire (user-level)

`scripts/capture-tripwire.sh` builds `lts-serve --features serve` +
`apps/desktop/dist` from a clean detached worktree of `origin/main` and runs the
dev-only path capture harnesses (`path-motion-capture.mjs`,
`path-visual-capture.mjs`, `path-pin-consistency-capture.mjs`) against it, then
writes a dated report naming every harness with exit code and PASS/FAIL counts.
It exits non-zero on any FAIL, navigation error, timeout, missing `result.json`,
or a check count below that harness's floor (a "green" that ran no checks).
This exists because `path-motion-capture.mjs` sat red at pristine main for
~3 weeks: nothing outside a human card ran it.

Install the timer (per user):

    cp scripts/systemd/lts-capture-tripwire.{service,timer} ~/.config/systemd/user/
    systemctl --user daemon-reload
    systemctl --user enable --now lts-capture-tripwire.timer

Runs nightly at 04:35 (+ up to 15 min jitter); `Persistent=true` catches up
after boot gaps. Reports and per-harness artifacts land under
`~/.local/state/lts-capture-tripwire/runs/<stamp>/` (`latest` symlinks the last
one; `STATUS` is one machine-readable `OK|RED|SKIP <stamp> <commit>` line). The
build tree is `~/.local/state/lts-capture-tripwire/worktree` with its own
`CARGO_TARGET_DIR`, so the run never overwrites the `lts-serve` unit's binary or
dist and never tests a lane's uncommitted tree.

Manual run: `scripts/capture-tripwire.sh` (same script the timer runs).
`LTS_TRIPWIRE_SYNC=0` keeps the worktree as it is — only for deliberately
editing a harness to prove the tripwire catches it; the timer never sets it.
Full contract: `state/notes/CHORE-CAPTURE-CI-TRIPWIRE-001.md`.

