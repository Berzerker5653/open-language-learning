#!/usr/bin/env bash
# FIX-WIREID-ENGINE-ERROR-PROSE-001 — Rust lane battery. Full un-piped logs.
set -u
R=/home/hunter/game-dev/LTS
E="$R/state/evidence/FIX-WIREID-ENGINE-ERROR-PROSE-001"
mkdir -p "$E"
step () { # name, then command...
  local name="$1"; shift
  "$@" > "$E/$name.log" 2>&1
  echo "$?" >> "$E/exits.tsv.step"
  echo "STEP $name exit=$?"
}
: > "$E/exits.tsv.step"
cd "$R"
step fmt cargo fmt --all --check
step test-scoped cargo test -p lts-desktop not_installed_without_the_pack_id
step clippy cargo clippy -p lts-desktop --all-targets -- -D warnings
echo "BATTERY_RUST_DONE"
