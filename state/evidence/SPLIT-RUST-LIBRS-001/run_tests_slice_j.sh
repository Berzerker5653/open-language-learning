#!/usr/bin/env bash
# SPLIT-RUST-LIBRS-001 slice J test battery (gate 3 + gate 4).
# Runs detached (systemd-run); full cargo output goes to the evidence logs,
# never through tail (error[E...] blocks must stay diagnosable).
# Serial on purpose: concurrent cargo test runs are the forbidden pattern
# (REFACTOR-RUST-INFRA-001 S2 close note, run 665).
# Slice-specific log names per the hard rule (a later slice's commit must
# never overwrite an earlier slice's banked evidence).
set -u
REPO=/home/hunter/game-dev/LTS
EV="$REPO/state/evidence/SPLIT-RUST-LIBRS-001"
cd "$REPO" || exit 99

echo "=== gate 3: cargo test --workspace (start $(date -Iseconds)) ==="
cargo test --workspace > "$EV/test-workspace-slice-j.log" 2>&1
ws_exit=$?
echo "WORKSPACE_EXIT=$ws_exit (end $(date -Iseconds))" >> "$EV/test-workspace-slice-j.log"
echo "gate3 workspace exit=$ws_exit"

echo "=== gate 4: serve command-table walk test (start $(date -Iseconds)) ==="
cargo test -p lts-desktop --features serve \
    serve::tests::every_serve_command_name_resolves_through_the_wiring \
    > "$EV/test-serve-walk-slice-j.log" 2>&1
sv_exit=$?
echo "SERVE_WALK_EXIT=$sv_exit (end $(date -Iseconds))" >> "$EV/test-serve-walk-slice-j.log"
echo "gate4 serve-walk exit=$sv_exit"

echo "ALL_TESTS_DONE workspace=$ws_exit serve_walk=$sv_exit $(date -Iseconds)"
