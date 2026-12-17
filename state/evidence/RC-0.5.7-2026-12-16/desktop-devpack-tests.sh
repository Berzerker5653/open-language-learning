#!/usr/bin/env bash
# Desktop dev-pack install tests (card step d) — main tree, committed ru tree.
# Precedent: JA-REPUBLISH-0418-001 desktop-devpack-install.log + RU-004 handoff
# (installing_a_pack_warms + bundled + russian 6/0).
set -uo pipefail
cd /home/hunter/game-dev/LTS
export PATH="$HOME/.cargo/bin:$HOME/.npm-global/bin:$HOME/.local/bin:/usr/local/bin:/usr/sbin:/usr/bin:/bin"
E=/home/hunter/game-dev/LTS/state/evidence/RC-0.5.7-2026-12-16
: >"$E/desktop-devpack-install.log"
echo "\$ cargo test -p lts-desktop --lib pack" >>"$E/desktop-devpack-install.log"
cargo test -p lts-desktop --lib pack >>"$E/desktop-devpack-install.log" 2>&1
echo "DESKTOP_PACK_EXIT=$?" >>"$E/desktop-devpack-install.log"
echo "\$ cargo test -p lts-desktop --lib russian_reference" >>"$E/desktop-devpack-install.log"
cargo test -p lts-desktop --lib russian_reference >>"$E/desktop-devpack-install.log" 2>&1
echo "DESKTOP_RU_EXIT=$?" >>"$E/desktop-devpack-install.log"
echo DESKTOP_DONE >>"$E/desktop-devpack-install.log"